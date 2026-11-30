#!/usr/bin/env python3
"""Copy allowlisted production workflow step observations using read-only metadata."""

import argparse
import hashlib
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

import progress_records as records

WORKFLOW = ".github/workflows/production.yml"
PUBLIC_APPS = ("pts", "scribeswell")
STEPS = {
    "Build isolated production static artifact": (PUBLIC_APPS, "development", "static-build"),
    "Scribeswell browser acceptance": (("scribeswell",), "testing", "browser"),
    "PtS browser acceptance": (("pts",), "testing", "browser"),
    "Scribeswell session acceptance": (("scribeswell",), "testing", "browser-session"),
    "Scribeswell release browser acceptance": (("scribeswell",), "testing", "browser-release"),
    "Gateway acceptance": (PUBLIC_APPS, "testing", "shared-gateway"),
    "Build immutable hosted runtime images": (PUBLIC_APPS, "development", "shared-image-build"),
    "Isolated API container health": (PUBLIC_APPS, "testing", "shared-api-health"),
    "Activate approved hosted runtime images": (PUBLIC_APPS, "release", "shared-api-activation"),
    "Publish production frontend": (PUBLIC_APPS, "release", "frontend-publication"),
    "Verify published frontend and production API": (PUBLIC_APPS, "production", "public-readback"),
    "Verify retained frontend and production API": (PUBLIC_APPS, "production", "public-readback"),
}
STEP_ALIASES = {
    "Build immutable silo images": "Build immutable hosted runtime images",
    "Migrate and activate production APIs": "Activate approved hosted runtime images",
}
RESULTS = {
    "success": "passed", "failure": "failed", "timed_out": "failed",
    "cancelled": "cancelled", "action_required": "failed", "startup_failure": "failed",
}
MAX_BYTES = 1024 * 1024


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("metadata endpoint redirected")


def read_json(stream):
    data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("metadata exceeds the import bound")
    return json.loads(data)


def valid_repository(repository):
    return bool(
        re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}", repository)
        and repository.rsplit("/", 1)[1] not in {".", ".."}
    )


def github_json(repository, endpoint):
    if not valid_repository(repository):
        raise ValueError("invalid repository")
    token = (os.environ.get("STUDIO_GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
             or os.environ.get("GITHUB_TOKEN"))
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if token:
        headers["Authorization"] = "Bearer " + token
    address = f"https://api.github.com/repos/{repository}/actions/{endpoint}"
    opener = urllib.request.build_opener(NoRedirect)
    request = urllib.request.Request(address, headers=headers, method="GET")
    with opener.open(request, timeout=15) as response:
        return read_json(response)


def fetch(repository, run, attempt):
    path = f"runs/{run}/attempts/{attempt}"
    return {"run": github_json(repository, path),
            "jobs": github_json(repository, path + "/jobs?per_page=30")}


def select(payload, repository, run_id, attempt):
    run = payload["run"]
    if (run["id"] != run_id or run["run_attempt"] != attempt
            or run["path"] != WORKFLOW or run["head_branch"] != "main"
            or run["repository"]["full_name"].lower() != repository.lower()):
        raise ValueError("metadata does not identify the selected production workflow attempt")
    head = run["head_sha"]
    if not records.matches(re.compile(r"[0-9a-f]{40}"), head):
        raise ValueError("invalid release source identity")
    job_data = payload["jobs"]
    jobs = job_data["jobs"]
    if (not isinstance(jobs, list) or type(job_data["total_count"]) is not int
            or len(jobs) > 30 or job_data["total_count"] != len(jobs)):
        raise ValueError("job list is incomplete or exceeds the import bound")
    release = [job for job in jobs if job["name"] == "release"]
    if len(release) > 1:
        raise ValueError("production release job is ambiguous")
    if not release:
        return []
    job = release[0]
    if job["run_id"] != run_id or job["head_sha"] != head:
        raise ValueError("release job does not match the selected workflow attempt")
    steps = job["steps"]
    if not isinstance(steps, list) or len(steps) > 100:
        raise ValueError("release steps exceed the import bound")
    selected = []
    seen = set()
    repo = hashlib.sha256(repository.lower().encode()).hexdigest()[:16]
    rollout = f"github-{repo}-{run_id}"
    for step in steps:
        name = step["name"]
        mapping = STEPS.get(STEP_ALIASES.get(name, name))
        if not mapping:
            continue
        number = step["number"]
        if type(number) is not int or not 1 <= number <= 100 or number in seen:
            raise ValueError("release step identity is invalid or repeated")
        seen.add(number)
        state = step.get("status")
        start = step.get("started_at")
        finish = step.get("completed_at")
        if state == "completed" and start and finish:
            result = RESULTS.get(step.get("conclusion"))
        elif state == "in_progress" and start:
            result, finish = "running", None
        else:
            continue
        if not result:
            continue
        apps, stage, check = mapping
        identifier = f"{rollout}-{attempt}-{number}"
        for app in apps:
            record = {
                "version": 1, "kind": "attempt", "source": "github-actions",
                "id": identifier, "application": app, "rollout": rollout,
                "stage": stage, "check": check, "result": result,
                "started_at": start, "runner_attempt": attempt,
            }
            if finish is not None:
                record["finished_at"] = finish
            selected.append((app, records.validated(record, app)))
    return selected


def save_selection(root, entries):
    written = 0
    failed = set()
    for app, record in entries:
        if app in failed or not (root / "apps" / app).is_dir():
            continue
        try:
            records.write(root, app, record)
            written += 1
        except (OSError, ValueError, TypeError, KeyError):
            failed.add(app)
    if failed:
        raise ValueError("could not save all app observations")
    return written


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=Path(__file__).resolve().parents[2], type=Path)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--run-id", required=True, type=int)
    parser.add_argument("--attempt", required=True, type=int)
    parser.add_argument("--metadata", type=Path, help="read an existing local run and jobs metadata fixture")
    args = parser.parse_args()
    if (
        not valid_repository(args.repository)
        or not 0 < args.run_id < 10**18 or not 0 < args.attempt < 10000
    ):
        parser.error("invalid repository, run, or attempt")
    try:
        if args.metadata:
            with args.metadata.open("rb") as fixture:
                payload = read_json(fixture)
        else:
            payload = fetch(args.repository, args.run_id, args.attempt)
        selection = select(payload, args.repository, args.run_id, args.attempt)
        written = save_selection(args.root.resolve(), selection)
    except (OSError, KeyError, TypeError, ValueError, AttributeError):
        print("Studio did not import production workflow metadata.", file=sys.stderr)
        return 2
    print(f"Observed {written} app-scoped workflow step outcomes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
