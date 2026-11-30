"""Store and read the selected fields exposed by Studio's delivery producers."""

import fcntl
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path

APP = re.compile(r"[a-z0-9][a-z0-9_-]{0,63}")
IDENTIFIER = re.compile(r"[a-z0-9][a-z0-9_-]{0,119}")
STORY = re.compile(r"([1-9][0-9]*)-([1-9][0-9]*[a-z]?)-[a-z0-9][a-z0-9_-]{0,117}")
STAGES = {"development", "testing", "release", "production"}
SOURCES = {"local", "github-actions"}
OUTCOMES = {"running", "passed", "failed", "cancelled", "skipped", "unknown"}
LOCK_PATH = ".local/builder-studio/progress"


def now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def timestamp(value):
    date = datetime.fromisoformat(value)
    if date.utcoffset() is None:
        raise ValueError("timezone required")
    return date


def matches(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def app_directory(root, application):
    if not matches(APP, application):
        raise ValueError("invalid application")
    apps = root / "apps"
    app = apps / application
    if apps.is_symlink() or app.is_symlink() or not app.is_dir():
        raise ValueError("application does not exist")
    return app


def scope(story=None, epic=None, rollout=None):
    if story is not None:
        if not matches(STORY, story) or epic is not None or rollout is not None:
            raise ValueError("invalid story scope")
        return {"story": story}
    if epic is not None and (type(epic) is not int or not 1 <= epic <= 999999):
        raise ValueError("invalid epic")
    if rollout is not None and not matches(IDENTIFIER, rollout):
        raise ValueError("invalid rollout")
    return {
        key: value for key, value in (("epic", epic), ("rollout", rollout))
        if value is not None
    }


def validated(record, app):
    """Return only recognized fields for the reader and reject malformed evidence."""
    if type(record["version"]) is not int or record["version"] != 1:
        raise ValueError("invalid progress version")
    kind = record["kind"]
    identifier = record["id"]
    if record["application"] != app or not matches(IDENTIFIER, identifier):
        raise ValueError("invalid progress identity")
    scoped = scope(*(record.get(key) for key in ("story", "epic", "rollout")))
    start = record["started_at"]
    timestamp(start)
    data = {
        "version": 1, "application": app, "kind": kind, "id": identifier,
        "started_at": start, **scoped,
    }
    end = record.get("finished_at")
    if end is not None:
        if timestamp(end) < timestamp(start):
            raise ValueError("progress ended before it started")
        data["finished_at"] = end
    if kind == "gate":
        if "rollout" not in scoped or not matches(IDENTIFIER, record["gate"]):
            raise ValueError("invalid approval gate")
        data["gate"] = record["gate"]
    elif kind == "attempt":
        stage, check, source, result = (
            record[field] for field in ("stage", "check", "source", "result")
        )
        if (stage not in STAGES or not matches(IDENTIFIER, check)
                or source not in SOURCES or result not in OUTCOMES):
            raise ValueError("invalid check observation")
        if (result == "running") != (end is None):
            raise ValueError("invalid check timestamps")
        data.update(stage=stage, check=check, source=source, result=result)
        elapsed = record.get("elapsed_seconds")
        if elapsed is not None:
            if source != "local" or result == "running" or type(elapsed) not in (int, float) or not 0 <= elapsed <= 31557600000:
                raise ValueError("invalid elapsed time")
            data["elapsed_seconds"] = elapsed
        runner_attempt = record.get("runner_attempt")
        if runner_attempt is not None:
            if source != "github-actions" or type(runner_attempt) is not int or not 0 < runner_attempt < 10000:
                raise ValueError("invalid runner attempt")
            data["runner_attempt"] = runner_attempt
    else:
        raise ValueError("invalid progress type")
    return data


def epic_for(record):
    if "story" in record:
        return int(STORY.fullmatch(record["story"])[1])
    return record.get("epic")


def snapshot_path(app, record):
    if "rollout" in record:
        return app / "studio-delivery.json"
    epic = epic_for(record)
    name = "application" if epic is None else f"epic-{epic}"
    return app / "studio-milestones" / f"{name}.json"


def initial_snapshot(app, record):
    epic = epic_for(record)
    snapshot = {
        "version": 1, "scope": "Command observations", "as_of": record["started_at"],
        "stages": {}, "activity": {}, "observations_only": True,
    }
    if "rollout" not in record:
        snapshot.update(
            application=app, scope_level="application" if epic is None else "epic"
        )
        if epic is not None:
            snapshot["epic"] = epic
    return snapshot


def read_snapshot(path):
    if path.resolve() != path:
        raise ValueError("progress storage must be in the checkout")
    snapshot = json.loads(path.read_text(encoding="utf-8"))
    if (type(snapshot["version"]) is not int or snapshot["version"] != 1
            or not isinstance(snapshot.get("stages"), dict)
            or not isinstance(snapshot.get("activity", {}), dict)):
        raise ValueError("invalid owner snapshot")
    return snapshot


def write(root, app, record, *, finish_gate=False, repeat_request=False):
    """Serialize per-app updates and append evidence to its existing scope."""
    if not finish_gate:
        record = validated(record, app)
    app_path = app_directory(root, app)
    folder = root / LOCK_PATH / app
    if folder.resolve() != folder:
        raise ValueError("progress lock must be in the checkout")
    folder.mkdir(parents=True, exist_ok=True)
    identifier = record["id"]
    if not matches(IDENTIFIER, identifier):
        raise ValueError("invalid progress identity")
    path = snapshot_path(app_path, record)
    lock_path = folder / ".lock"
    if lock_path.is_symlink():
        raise ValueError("invalid progress lock")
    with lock_path.open("a", encoding="utf-8") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            snapshot = read_snapshot(path)
        except FileNotFoundError:
            if finish_gate:
                raise ValueError("approval request evidence is required") from None
            snapshot = initial_snapshot(app, record)
        if "rollout" not in record:
            target_fields = ("application", "scope_level", "epic")
            expected = initial_snapshot(app, record)
            if any(snapshot.get(key) != expected.get(key) for key in target_fields):
                raise ValueError("owner milestone has a different scope")
        activity = snapshot.setdefault("activity", {})
        if "rollout" in record:
            scopes = {
                prior.get("epic") for prior in activity.values()
                if isinstance(prior, dict) and prior.get("rollout") == record["rollout"]
                and prior.get("application") == app
            }
            if scopes:
                if len(scopes) != 1:
                    raise ValueError("rollout epic association is ambiguous")
                epic = scopes.pop()
                if record.get("epic", epic) != epic:
                    raise ValueError("rollout epic association conflicts with existing evidence")
                if epic is not None:
                    record = {**record, "epic": epic}
        old = activity.get(identifier)
        if old is not None:
            old = validated(old, app)
        if finish_gate:
            if not old or old["kind"] != "gate":
                raise ValueError("approval request evidence is required")
            record = validated({**old, **record}, app)
        if old:
            identity = {"result", "finished_at", "elapsed_seconds"}
            if repeat_request:
                identity.add("started_at")
            if {k: v for k, v in old.items() if k not in identity} != {
                k: v for k, v in record.items() if k not in identity
            }:
                raise ValueError("progress identity conflicts with a recorded observation")
            if old == record or "finished_at" in old or repeat_request:
                return
        activity[identifier] = record
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, staging = tempfile.mkstemp(dir=path.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as output:
                if path.exists():
                    os.fchmod(output.fileno(), path.stat().st_mode & 0o777)
                output.write(json.dumps(snapshot, indent=2) + "\n")
                output.flush()
                os.fsync(output.fileno())
            os.replace(staging, path)
        finally:
            Path(staging).unlink(missing_ok=True)


def load(root, app):
    try:
        folder = app_directory(root, app)
    except ValueError:
        return []
    milestones = folder / "studio-milestones"
    paths = [folder / "studio-delivery.json", milestones / "application.json"]
    if not milestones.is_symlink():
        paths.extend(milestones.glob("epic-*.json"))
    items = []
    for path in paths:
        try:
            activity = read_snapshot(path).get("activity", {})
        except (OSError, TypeError, ValueError, KeyError):
            continue
        for identifier, entry in activity.items():
            try:
                item = validated(entry, app)
                if item["id"] == identifier and snapshot_path(folder, item) == path:
                    items.append(item)
            except (TypeError, ValueError, KeyError):
                continue
    return sorted(items, key=lambda item: (timestamp(item["started_at"]), item["id"]))
