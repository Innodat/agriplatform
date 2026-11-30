import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import studio
from test_scope_progress import Timelines

REPORTER = Path(__file__).with_name("report_progress.py")


class ProgressReportingTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)
        (self.root / "apps/scope_test").mkdir(parents=True)
        artifacts = self.root / "_bmad-output/implementation-artifacts"
        artifacts.mkdir(parents=True)
        (artifacts / "scope_test-sprint-status.yaml").write_text(
            "development_status:\n  epic-1: in-progress\n  1-1-capture: in-progress\n"
            "  epic-2: backlog\n  2-1-review: backlog\n"
        )

    def report(self, *arguments):
        return subprocess.run(
            [sys.executable, str(REPORTER), "--root", str(self.root), *arguments],
            capture_output=True, text=True, check=False,
        )

    def test_scoped_retry_is_visible_in_live_and_exported_views(self):
        check = ("run", "--app", "scope_test", "--stage", "testing", "--check", "client",
                 "--story", "1-1-capture", "--", sys.executable, "-c")
        failed = self.report(*check, 'print("private-payload"); raise SystemExit(19)')
        self.assertEqual(failed.returncode, 19, failed.stderr)
        self.assertIn("private-payload", failed.stdout)
        passed = self.report(*check, "pass")
        self.assertEqual(passed.returncode, 0, passed.stderr)
        live = studio.render(self.root, portfolio_only=True)
        export = studio.render(self.root, output_dir=self.root)
        for html in (live, export):
            self.assertIn('id="app-scope_test-story-1-1-capture"', html)
            self.assertIn("Client · 2 attempts · 1 retry", html)
            self.assertIn("Attempt 1 · Failed", html)
            self.assertIn("Attempt 2 · Passed", html)
            self.assertNotIn("private-payload", html)
        tracks = Timelines(live).tracks
        self.assertEqual(tracks["app-scope_test-epic-1"][2:], ["partial", "unknown", "unknown"])
        self.assertEqual(tracks["app-scope_test-epic-2"][1:], ["todo", "todo", "unknown", "unknown"])

    def test_overlapping_rollouts_keep_gate_and_execution_at_their_own_scope(self):
        import os
        from time import monotonic, sleep

        args = ["gate", "--app", "scope_test", "--epic", "1",
                "--rollout", "pilot-a", "--gate", "operator-go"]
        self.assertNotEqual(self.report(*args, "grant").returncode, 0)
        self.assertEqual(
            self.report(*args, "--at", "2026-11-30T08:00:00Z", "request").returncode, 0
        )
        self.assertIn("Awaiting grant", studio.render(self.root, portfolio_only=True))
        self.assertEqual(
            self.report(*args, "--at", "2026-11-30T08:05:00Z", "grant").returncode, 0
        )

        marker, resume = self.root / "started", self.root / "resume"
        detached = [sys.executable, str(REPORTER), "--root", str(self.root), "run",
                    "--app", "scope_test", "--stage", "release", "--check", "activate",
                    "--epic", "1", "--rollout", "pilot-a", "--", sys.executable, "-c",
                    ("from pathlib import Path; from time import sleep; import sys\n"
                     "Path(sys.argv[1]).touch()\nwhile not Path(sys.argv[2]).exists(): sleep(.01)"),
                    str(marker), str(resume)]
        pending = subprocess.Popen(detached, stderr=subprocess.PIPE, start_new_session=True)
        try:
            deadline = monotonic() + 4
            while not marker.exists() and monotonic() < deadline:
                sleep(.02)
            self.assertTrue(marker.exists())
            during = Timelines(studio.render(self.root, portfolio_only=True)).tracks
            self.assertEqual(during["app-scope_test-rollout-pilot-a"][-2:], ["active", "unknown"])
            b = self.report("run", "--app", "scope_test", "--stage", "release",
                            "--check", "activate", "--rollout", "pilot-b",
                            "--", sys.executable, "-c", "raise SystemExit(13)")
            self.assertEqual(b.returncode, 13, b.stderr)
            resume.touch()
            _, err = pending.communicate(timeout=4)
            self.assertEqual(pending.returncode, 0, err)
        finally:
            if pending.poll() is None:
                os.killpg(pending.pid, 9)
                pending.communicate(timeout=4)
        readback = self.report("run", "--app", "scope_test", "--stage", "production",
                               "--check", "public-readback", "--epic", "1",
                               "--rollout", "pilot-a", "--", sys.executable, "-c", "pass")
        self.assertEqual(readback.returncode, 0, readback.stderr)
        html = studio.render(self.root, portfolio_only=True)
        self.assertIn("Operator go · 5m 00s · granted", html)
        self.assertIn("Public frontend and shared API readback", html)
        self.assertEqual(html.count("Activate · 1 attempt · 0 retries"), 2)
        tracks = Timelines(html).tracks
        self.assertEqual(tracks["app-scope_test-rollout-pilot-a"][-2:], ["done", "done"])
        self.assertEqual(tracks["app-scope_test-rollout-pilot-b"][-2:], ["blocked", "unknown"])
        self.assertEqual(tracks["app-scope_test-epic-1"][-2:], ["unknown", "unknown"])

    def test_sagelift_and_parent_scopes_survive_new_rollout(self):
        from shutil import copyfile

        owner = self.root / "apps/leave"
        owner.mkdir()
        source_root = studio.ROOT
        for relative in ("leave-sprint-status.yaml", "leave-sprint-source-map.json"):
            copyfile(source_root / "_bmad-output/implementation-artifacts" / relative,
                     self.root / "_bmad-output/implementation-artifacts" / relative)
        for relative in studio.delivery_evidence.SOURCES.values():
            source = source_root / relative
            if source.is_file():
                target = self.root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                copyfile(source, target)
        previous = studio.render(self.root, portfolio_only=True)
        self.assertIn("Sagelift restricted pilot", previous)
        result = self.report("run", "--app", "leave", "--stage", "testing",
                             "--check", "separate-check", "--epic", "1",
                             "--rollout", "separate-rollout", "--", sys.executable, "-c", "pass")
        self.assertEqual(result.returncode, 0, result.stderr)
        html = studio.render(self.root, portfolio_only=True)
        self.assertIn("Sagelift restricted pilot", html)
        self.assertIn("separate-rollout", html)
        for scope in ("app-leave", "app-leave-epic-1", "app-leave-epic-2"):
            self.assertEqual(Timelines(previous).tracks[scope], Timelines(html).tracks[scope])

    def test_unmapped_application_preserves_its_full_scope_milestone(self):
        import json

        application = self.root / "apps/only_runs"
        milestones = application / "studio-milestones"
        milestones.mkdir(parents=True)
        milestone = milestones / "application.json"
        original = {
            "version": 1, "application": "only_runs", "scope_level": "application",
            "scope": "Whole app", "as_of": "2026-11-30",
            "stages": {"testing": {"state": "done", "summary": "Qualified full testing"}},
        }
        milestone.write_text(json.dumps(original))
        result = self.report("run", "--app", "only_runs", "--stage", "testing", "--check",
                             "client", "--", sys.executable, "-c", "raise SystemExit(19)")
        self.assertEqual(result.returncode, 19, result.stderr)
        html = studio.render(self.root, portfolio_only=True)
        self.assertIn("Application checks", html)
        self.assertIn("Qualified full testing", html)
        self.assertIn("Attempt 1 · Failed", html)
        self.assertEqual(Timelines(html).tracks["app-only_runs"][2], "done")
        updated = json.loads(milestone.read_text())
        self.assertEqual({k: updated[k] for k in original}, original)

    def test_reporting_error_preserves_command_exit_and_existing_evidence(self):
        milestones = self.root / "apps/scope_test/studio-milestones"
        milestones.mkdir()
        corrupt = milestones / "application.json"
        corrupt.write_bytes(b"Unparseable existing owner evidence\n")
        run = self.report("run", "--app", "scope_test", "--stage", "testing", "--check",
                          "client", "--", sys.executable, "-c", "raise SystemExit(17)")
        self.assertEqual(run.returncode, 17)
        self.assertIn("Studio progress could not be recorded.", run.stderr)
        self.assertEqual(corrupt.read_bytes(), b"Unparseable existing owner evidence\n")

    def test_new_activation_requires_its_own_hosted_readback(self):
        def rollout(stage, check):
            result = self.report("run", "--app", "scope_test", "--rollout", "pilot-a",
                                 "--stage", stage, "--check", check,
                                 "--", sys.executable, "-c", "pass")
            self.assertEqual(result.returncode, 0, result.stderr)
        rollout("release", "activate")
        rollout("production", "authenticated-readback")
        rollout("release", "activate")
        html = studio.render(self.root, portfolio_only=True)
        self.assertIn("Authenticated app verification · 1 attempt · 0 retries", html)
        self.assertIn("Activate · 2 attempts · 0 retries", html)
        self.assertEqual(Timelines(html).tracks["app-scope_test-rollout-pilot-a"][-2:],
                         ["done", "unknown"])
        rollout("production", "authenticated-readback")
        html = studio.render(self.root, portfolio_only=True)
        self.assertEqual(Timelines(html).tracks["app-scope_test-rollout-pilot-a"][-2:],
                         ["done", "done"])

    def test_untracked_epic_and_story_records_keep_their_precise_scope(self):
        for scope, outcome in (
            (["--story", "1-2-different-story"], 8),
            (["--epic", "1"], 0),
            (["--epic", "9"], 0),
            (["--story", "9-1-unknown"], 0),
        ):
            run = self.report("run", "--app", "scope_test", "--stage", "testing",
                              "--check", "client", *scope,
                              "--", sys.executable, "-c", f"raise SystemExit({outcome})")
            self.assertEqual(run.returncode, outcome)
        html = studio.render(self.root, portfolio_only=True)
        for label in ("Story 1-2-different-story checks", "Epic 1 checks",
                      "Epic 9 checks", "Story 9-1-unknown checks"):
            self.assertIn(label, html)
        self.assertEqual(html.count("Client · 1 attempt · 0 retries"), 4)
        self.assertNotIn("app-scope_test-epic-9", Timelines(html).tracks)

    def test_terminating_an_observer_reaps_its_running_command(self):
        import os
        import signal
        from time import monotonic, sleep

        pid_file = self.root / "running"
        observer = subprocess.Popen([
            sys.executable, str(REPORTER), "--root", str(self.root), "run",
            "--app", "scope_test", "--stage", "release", "--check", "activate",
            "--rollout", "cancelled-pilot", "--", sys.executable, "-c",
            ("import os, sys, time; from pathlib import Path; "
             "Path(sys.argv[1]).write_text(str(os.getpid())); time.sleep(60)"),
            str(pid_file),
        ], start_new_session=True)
        try:
            deadline = monotonic() + 4
            while not pid_file.exists() and monotonic() < deadline:
                sleep(.02)
            pid = int(pid_file.read_text())
            observer.terminate()
            self.assertEqual(observer.wait(timeout=4), -signal.SIGTERM)
            with self.assertRaises(ProcessLookupError):
                os.kill(pid, 0)
            self.assertIn("Attempt 1 · Cancelled", studio.render(self.root, portfolio_only=True))
        finally:
            if observer.poll() is None:
                os.killpg(observer.pid, signal.SIGKILL)
                observer.wait(timeout=4)

    def test_contended_terminal_writes_save_both_records(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Event
        from unittest.mock import patch

        import progress_records as records

        app = "scope_test"
        first_snapshot_read = Event()
        second_write_started = Event()
        resume_first = Event()
        read_original = records.read_snapshot

        def item(identifier):
            return {
                "version": 1, "application": app, "kind": "attempt", "id": identifier,
                "source": "local", "stage": "testing", "check": "client", "result": "running",
                "started_at": "2026-11-30T08:00:00Z",
            }

        for identifier in ("run-a", "run-b"):
            records.write(self.root, app, item(identifier))

        def locked_read(path):
            snapshot = read_original(path)
            if not first_snapshot_read.is_set():
                first_snapshot_read.set()
                if not resume_first.wait(timeout=4):
                    raise TimeoutError("test did not release the first writer")
            return snapshot

        def finish(identifier, result):
            if identifier == "run-b":
                second_write_started.set()
            records.write(self.root, app, {
                **item(identifier), "result": result, "finished_at": "2026-11-30T08:00:01Z",
            })

        with patch.object(records, "read_snapshot", side_effect=locked_read), ThreadPoolExecutor(2) as pool:
            first = pool.submit(finish, "run-a", "failed")
            try:
                self.assertTrue(first_snapshot_read.wait(timeout=4))
                second = pool.submit(finish, "run-b", "passed")
                self.assertTrue(second_write_started.wait(timeout=4))
                with self.assertRaises(TimeoutError):
                    second.result(timeout=0.15)
            finally:
                resume_first.set()
            first.result(timeout=4)
            second.result(timeout=4)
        self.assertEqual({item["id"]: item["result"] for item in records.load(self.root, app)},
                         {"run-a": "failed", "run-b": "passed"})
