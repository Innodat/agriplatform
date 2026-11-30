#!/usr/bin/env python3
"""Apply BMAD start and completed-review transitions to one application tracker."""

import argparse
import fcntl
import os
import re
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

import progress_records as records

ARTIFACTS = "_bmad-output/implementation-artifacts"
SUFFIX = "-sprint-status.yaml"
HEADER = re.compile(r"^development_status:[ \t]*(?:#[^\r\n]*)?\r?$", re.MULTILINE)
ENTRY = re.compile(
    r"^ {2}(?P<key>[a-z0-9_-]+):[ \t]*(?P<quote>['\"]?)(?P<state>[a-z-]+)"
    r"(?P=quote)[ \t]*(?:#[^\r\n]*)?\r?$", re.MULTILINE,
)
SCALAR = r"(?P<quote>['\"]?)(?P<value>[^'\"\r\n#]+?)(?P=quote)[ \t]*(?:#[^\r\n]*)?\r?$"


def tracker_entries(text):
    headers = list(HEADER.finditer(text))
    if len(headers) != 1:
        return {}
    start = headers[0].end()
    section = re.search(r"^[^\s#]", text[start:], re.MULTILINE)
    end = start + section.start() if section else len(text)
    found = {}
    for entry in ENTRY.finditer(text, start, end):
        found.setdefault(entry["key"], []).append(entry)
    return found


def tracker_states(text):
    return {key: matches[0]["state"] for key, matches in tracker_entries(text).items()
            if len(matches) == 1}


def frontmatter(spec):
    text = spec.read_text(encoding="utf-8")
    match = re.match(r"\A---\n(.*?)^---[ \t]*$", text, re.MULTILINE | re.DOTALL)
    if not match:
        raise ValueError("spec frontmatter is unavailable")
    return match[1]


def field(header, name):
    matches = list(re.finditer(rf"^{name}:[ \t]*{SCALAR}", header, re.MULTILINE))
    if len(matches) > 1:
        raise ValueError("spec scope is ambiguous")
    return matches[0]["value"].strip() if matches else None


def context_apps(header):
    context = re.search(r"^context:[ \t]*\n((?:[ \t]+[^\n]*\n)+)", header, re.MULTILINE)
    if not context:
        return set()
    return set(re.findall(
        r"^\s+-\s+['\"]?(?:\{project-root\}/)?apps/([a-z0-9][a-z0-9_-]{0,63})/",
        context[1], re.MULTILINE,
    ))


def read_tracker(path):
    if path.resolve() != path:
        raise ValueError("tracker is outside its repository path")
    try:
        return path.read_bytes().decode("utf-8")
    except FileNotFoundError:
        return None


def resolve(root, spec, transition):
    header = frontmatter(spec)
    application = field(header, "application")
    story = field(header, "story_key")
    if (story is not None and not records.matches(records.STORY, story)
            or application is not None and not records.matches(records.APP, application)):
        raise ValueError("invalid application or story key in spec")
    position = re.match(r"^spec-([1-9][0-9]*)-([1-9][0-9]*[a-z]?)-", spec.name)
    implied = context_apps(header)
    if not (story or position and (application or implied)):
        return None

    artifacts = root / ARTIFACTS
    owners = (
        {application} if application else implied or {
            path.name.removesuffix(SUFFIX)
            for path in artifacts.glob(f"*{SUFFIX}")
        }
    )
    candidates = []
    for owner in sorted(owners):
        if not records.matches(records.APP, owner):
            continue
        app = root / "apps" / owner
        # Existing trackers can describe work applicable before an app is scaffolded.
        if any(path.is_symlink() or (path.exists() and not path.is_dir())
               for path in (app, app.parent)):
            continue
        path = artifacts / f"{owner}{SUFFIX}"
        text = read_tracker(path)
        if text is None:
            if (owner == application and story and transition == "start"
                    and field(header, "status") == "in-progress"):
                candidates.append((owner, path, story, None))
            continue
        entries = tracker_entries(text)
        for key, matches in entries.items():
            numbered = records.STORY.fullmatch(key)
            if key == story or (
                story is None and numbered and numbered.group(1, 2) == position.group(1, 2)
            ):
                candidates.extend((owner, path, key, text) for _ in matches)
    if len(candidates) != 1:
        reason = "absent" if not candidates else "ambiguous"
        raise ValueError(f"story resolution is {reason}; trackers were preserved")
    return candidates[0]


def date_value(before, current):
    if re.fullmatch(r"\d{2}-\d{2}-\d{4} \d{2}:\d{2}", before):
        return current.strftime("%m-%d-%Y %H:%M")
    if ":" in before:
        return current.isoformat(timespec="seconds")
    return current.date().isoformat()


def change_tracker(text, app, story, transition):
    epic = f"epic-{records.STORY.fullmatch(story)[1]}"
    current = datetime.now(timezone.utc)
    if text is None:
        stamp = current.strftime("%m-%d-%Y %H:%M")
        return (
            f"generated: {stamp}\nlast_updated: {stamp}\nproject: {app}\nproject_key: NOKEY\n"
            f"tracking_system: file-system\nstory_location: {ARTIFACTS}/{app}-stories\n"
            f"development_status:\n  {epic}: in-progress\n  {story}: in-progress\n"
            f"  {epic}-retrospective: optional\n"
        ), "in-progress"
    entries = tracker_entries(text)
    match = entries[story][0]
    state = match["state"]
    target = "in-progress" if transition == "start" else "review"
    legacy = {"drafted": "ready-for-dev", "contexted": "in-progress"}
    state = legacy.get(state, state)
    if state == target or state in {"done", "review"}:
        return text, state
    permitted = {"backlog", "ready-for-dev"} if transition == "start" else {"in-progress"}
    if state not in permitted:
        raise ValueError("tracker story cannot make the BMAD transition")
    changes = [(match.start("state"), match.end("state"), target)]
    if transition == "start" and len(entries.get(epic, [])) == 1:
        parent = entries[epic][0]
        if parent["state"] == "backlog":
            changes.append((parent.start("state"), parent.end("state"), "in-progress"))
    updated = list(re.finditer(rf"^last_updated:[ \t]*{SCALAR}", text, re.MULTILINE))
    if len(updated) == 1:
        match = updated[0]
        changes.append((match.start("value"), match.end("value"), date_value(match["value"], current)))
    for start, end, value in sorted(changes, reverse=True):
        text = text[:start] + value + text[end:]
    return text, target


def replace_tracker(path, updated):
    fd, temporary = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as output:
            if path.exists():
                os.fchmod(output.fileno(), path.stat().st_mode & 0o777)
            output.write(updated.encode("utf-8"))
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


@contextmanager
def tracker_lock(root):
    locks = root / records.LOCK_PATH
    if locks.resolve() != locks:
        raise ValueError("BMAD hook must stay in its checkout")
    locks.mkdir(parents=True, exist_ok=True)
    lock_path = locks / "sprint-tracker.lock"
    if lock_path.is_symlink():
        raise ValueError("invalid sprint tracker lock")
    with lock_path.open("a", encoding="utf-8") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def sync(root, spec, transition):
    if not spec.is_relative_to(root):
        raise ValueError("BMAD spec must stay in its checkout")
    with tracker_lock(root):
        resolved = resolve(root, spec, transition)
        if not resolved:
            return None
        app, path, story, text = resolved
        updated, state = change_tracker(text, app, story, transition)
        if text != updated:
            replace_tracker(path, updated)
        return f"{app} {story} {state}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=Path(__file__).resolve().parents[2], type=Path)
    parser.add_argument("--spec", type=Path)
    parser.add_argument("transition", choices=("start", "review", "run-plan"))
    parser.add_argument("planner", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        if args.transition == "run-plan":
            command = args.planner[1:] if args.planner[:1] == ["--"] else args.planner
            if not command or args.spec:
                parser.error("supply the BMAD planner command after --")
            with tracker_lock(root):
                return subprocess.run(command, check=False).returncode
        if args.spec is None or args.planner:
            parser.error("--spec is required for a BMAD story transition")
        message = sync(root, args.spec.resolve(), args.transition)
    except ValueError as exc:
        print(f"Studio sprint tracking: {exc}.", file=sys.stderr)
        return 2
    except OSError:
        print("Studio sprint tracking could not access the local records.", file=sys.stderr)
        return 2
    if message:
        print(message)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
