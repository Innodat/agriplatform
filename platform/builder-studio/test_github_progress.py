import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import studio


class GitHubProgressTests(unittest.TestCase):
    def test_sync_uses_the_named_app_boundaries_and_preserves_attempts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for owner in ("pts", "scribeswell", "leave"):
                (root / "apps" / owner).mkdir(parents=True)
            fixture = root / "metadata.json"
            sha = "a" * 40
            run = {
                "id": 70, "head_sha": sha, "head_branch": "main",
                "path": ".github/workflows/production.yml",
                "repository": {"full_name": "owner/repository"},
                "run_attempt": 1, "created_at": "2026-11-30T00:00:00Z",
            }
            job = {
                "name": "release", "run_id": 70, "head_sha": sha,
                "started_at": "2026-11-30T01:00:00Z", "steps": [],
            }

            def sync(attempt, result, image_build="Build immutable silo images",
                     activation="Migrate and activate production APIs"):
                run["run_attempt"] = attempt
                base = f"2026-11-30T0{attempt}:00:"
                job["steps"] = [
                    {"name": name, "number": number, "status": "completed",
                     "conclusion": outcome, "started_at": base + "00Z",
                     "completed_at": base + "12Z"}
                    for number, (name, outcome) in enumerate((
                        ("Unallowlisted private artifact", "success"),
                        ("Scribeswell browser acceptance", "success"),
                        ("PtS browser acceptance", result),
                        (image_build, "success"),
                        (activation, "success"),
                        ("Verify retained frontend and production API", "success"),
                        ("Publish production frontend", "skipped"),
                    ), 1)
                ]
                fixture.write_text(json.dumps({"run": run, "jobs": {"jobs": [job], "total_count": 1}}))
                return subprocess.run(
                    [sys.executable, "-B", str(Path(__file__).with_name("sync_github_progress.py")),
                     "--root", str(root), "--repository", "owner/repository", "--run-id", str(run["id"]),
                     "--attempt", str(attempt), "--metadata", str(fixture)],
                    capture_output=True, text=True, check=False,
                )

            for attempt, outcome in ((2, "success"), (1, "failure"), (1, "failure")):
                synced = sync(attempt, outcome)
                self.assertEqual(synced.returncode, 0, synced.stderr)
            pts = json.loads((root / "apps/pts/studio-delivery.json").read_text())
            browser = [item for item in pts["activity"].values() if item["check"] == "browser"]
            self.assertEqual({(item["runner_attempt"], item["result"]) for item in browser},
                             {(1, "failed"), (2, "passed")})
            self.assertFalse((root / "apps/leave/studio-delivery.json").exists())
            html = studio.render(root, portfolio_only=True)
            self.assertIn("Browser · 2 attempts · 1 retry", html)
            self.assertIn("Public frontend and shared API readback", html)
            self.assertNotIn("Approval wait", html)
            self.assertNotIn("Unallowlisted private artifact", html)
            self.assertNotIn("Frontend publication", html)
            run["path"] = ".github/workflows/other.yml"
            before = (root / "apps/pts/studio-delivery.json").read_bytes()
            self.assertEqual(sync(3, "success").returncode, 2)
            self.assertEqual((root / "apps/pts/studio-delivery.json").read_bytes(), before)

            run.update(id=71, path=".github/workflows/production.yml")
            job["run_id"] = 71
            retained = sync(1, "success", "Build immutable hosted runtime images",
                            "Activate approved hosted runtime images")
            self.assertEqual(retained.returncode, 0, retained.stderr)
            for app in ("pts", "scribeswell"):
                activity = json.loads((root / f"apps/{app}/studio-delivery.json").read_text())["activity"]
                common_checks = {"shared-image-build", "shared-api-activation"}
                for run_id in (70, 71):
                    observed = {item["check"] for item in activity.values() if item["rollout"].endswith(f"-{run_id}")}
                    self.assertLessEqual(common_checks, observed)

            run["id"] = job["run_id"] = 72
            replay = sync(1, "success", "Load recorded runtime digests without rebuilding",
                          "Activate approved hosted runtime images")
            self.assertEqual(replay.returncode, 0, replay.stderr)
            pts = json.loads((root / "apps/pts/studio-delivery.json").read_text())["activity"]
            replay_checks = {item["check"] for item in pts.values() if item["rollout"].endswith("-72")}
            self.assertIn("shared-api-activation", replay_checks)
            self.assertNotIn("shared-image-build", replay_checks)
            self.assertFalse((root / "apps/leave/studio-delivery.json").exists())

    def test_import_allowlist_matches_actual_workflow_commands(self):
        import re

        from sync_github_progress import STEPS

        workflow = (studio.ROOT / ".github/workflows/production.yml").read_text()
        names = re.findall(r"^      - name: (.+)$", workflow, re.MULTILINE)
        self.assertTrue(set(STEPS) <= set(names))
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(STEPS["PtS browser acceptance"], (("pts",), "testing", "browser"))
        self.assertEqual(STEPS["Scribeswell browser acceptance"],
                         (("scribeswell",), "testing", "browser"))
