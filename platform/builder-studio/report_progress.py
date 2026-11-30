#!/usr/bin/env python3
"""Observe commands or record explicit approval boundaries for Builder Studio."""

import argparse
import os
import signal
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from time import monotonic
from uuid import uuid4

import progress_records as records

ROOT = Path(__file__).resolve().parents[2]


def observe(root, apps, stage, check, command, scoped):
    """Run an owner operation with its original result and exception behavior."""
    store = []
    for app in apps:
        item = {
            "version": 1, "kind": "attempt", "application": app, "id": uuid4().hex,
            "source": "local", "stage": stage, "check": check, "result": "running",
            "started_at": records.now(), **scoped,
        }
        if save(root, app, item):
            store.append((app, item))
    result = "failed"
    started = monotonic()
    try:
        status, cancelled = run_command(command)
        if cancelled or status < 0:
            result = "cancelled"
        elif status == 0:
            result = "passed"
        return status
    except KeyboardInterrupt:
        result = "cancelled"
        raise
    finally:
        elapsed = round(monotonic() - started, 6)
        finished_at = records.now()
        for app, item in store:
            save(root, app, {
                **item, "result": result, "finished_at": finished_at,
                "elapsed_seconds": elapsed,
            })


def save(root, app, item):
    try:
        records.write(root, app, item)
    except (OSError, TypeError, ValueError, KeyError):
        print("Studio progress could not be recorded.", file=sys.stderr)
        return False
    return True


def run_command(command):
    child = None
    pending = None
    cancelled = False

    def forward(signum, _frame):
        nonlocal pending, cancelled
        cancelled = True
        if child is None:
            pending = signum
        else:
            child.send_signal(signum)

    previous = signal.signal(signal.SIGTERM, forward)
    try:
        child = subprocess.Popen(command)
        if pending is not None:
            child.send_signal(pending)
        status = child.wait()
        return status, cancelled
    except FileNotFoundError:
        print("Studio check command was not found.", file=sys.stderr)
        return 127, cancelled
    except OSError:
        print("Studio check command could not start.", file=sys.stderr)
        return 126, cancelled
    finally:
        signal.signal(signal.SIGTERM, previous)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=ROOT, type=Path)
    commands = parser.add_subparsers(dest="operation", required=True)
    run = commands.add_parser("run", help="run an existing command with its inherited I/O")
    run.add_argument("--app", action="append", required=True)
    run.add_argument("--stage", choices=sorted(records.STAGES), required=True)
    run.add_argument("--check", required=True)
    run.add_argument("--story")
    run.add_argument("--rollout")
    run.add_argument("--epic", type=int)
    run.add_argument("command", nargs=argparse.REMAINDER)

    gate = commands.add_parser("gate", help="mark an actual approval request or grant")
    gate.add_argument("--app", required=True)
    gate.add_argument("--rollout", required=True)
    gate.add_argument("--epic", type=int)
    gate.add_argument("--gate", required=True)
    gate.add_argument("--at", help="timezone-aware boundary from the owning evidence")
    gate.add_argument("boundary", choices=("request", "grant"))

    args = parser.parse_args()
    root = args.root.resolve()
    if args.operation == "run":
        command = args.command[1:] if args.command[:1] == ["--"] else []
        if not command:
            parser.error("supply the existing command after --")
        try:
            story = args.story
            if not story and args.epic is None and args.rollout is None:
                story = os.environ.get("STUDIO_PROGRESS_STORY")
            scoped = records.scope(story, args.epic, args.rollout)
        except ValueError:
            print("Studio progress scope is invalid.", file=sys.stderr)
            scoped = None
        if scoped is None:
            status, _ = run_command(command)
        else:
            status = observe(
                root, dict.fromkeys(args.app), args.stage, args.check, command, scoped,
            )
        if status < 0:
            child_signal = -status
            if child_signal not in {signal.SIGKILL, signal.SIGSTOP}:
                signal.signal(child_signal, signal.SIG_DFL)
            os.kill(os.getpid(), child_signal)
        return status

    try:
        scoped = records.scope(epic=args.epic, rollout=args.rollout)
        if not records.matches(records.IDENTIFIER, args.gate):
            raise ValueError("invalid approval gate")
        digest = sha256(f"{args.rollout}\0{args.gate}".encode()).hexdigest()
        at = args.at or records.now()
        identity = {"id": f"gate-{digest}", "gate": args.gate, **scoped}
        if args.boundary == "request":
            records.write(root, args.app, {
                **identity, "kind": "gate", "application": args.app,
                "version": 1, "started_at": at,
            }, repeat_request=args.at is None)
        else:
            records.write(root, args.app, {**identity, "finished_at": at}, finish_gate=True)
        return 0
    except (OSError, TypeError, ValueError, KeyError):
        print("Studio approval boundary could not be recorded.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
