import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).with_name("sprint_tracker.py")


class SprintTrackerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.artifacts = self.root / "_bmad-output/implementation-artifacts"
        self.artifacts.mkdir(parents=True)
        for app in ("leave", "example_shell"):
            (self.root / "apps" / app).mkdir(parents=True)
        self.spec = self.artifacts / "spec-1-21-e1-d2-b-edit-autosave-close-and-reopen.md"
        self.key = "1-21-e1-d2-b-edit-autosave-close-and-reopen-my-draft"
        self.leave = self.artifacts / "leave-sprint-status.yaml"
        self.other = self.artifacts / "example_shell-sprint-status.yaml"
        self.original = (
            "# owner comments\nlast_updated: '2026-11-17' # date\n"
            "development_status:\n  epic-1: backlog\n"
            f'  {self.key}: "ready-for-dev" # source evidence\n'
            "  1-22-next: ready-for-dev\n  epic-2: backlog\n"
        )
        self.leave.write_text(self.original)

    def run_hook(self, transition, *options):
        return subprocess.run(
            [sys.executable, "-B", str(HOOK), "--root", str(self.root),
             "--spec", str(self.spec), transition, *options],
            capture_output=True, text=True, check=False,
        )

    def spec_frontmatter(self, fields):
        self.spec.write_text("---\nstatus: in-progress\n" + fields + "---\n# Owner spec\n")

    def test_leave_explicit_story_with_competing_tracker(self):
        self.other.write_text(self.original)
        self.spec_frontmatter(
            f"story_key: {self.key}\ncontext:\n"
            "  - '{project-root}/AGENTS.md'\n"
            "  - '{project-root}/apps/leave/docs/testing/e1.md'\n"
        )
        start = self.run_hook("start")
        self.assertEqual(start.returncode, 0, start.stderr)
        self.assertEqual(start.stdout.strip(), f"leave {self.key} in-progress")
        self.assertIn('in-progress" # source evidence', self.leave.read_text())
        self.assertIn("epic-1: in-progress", self.leave.read_text())
        self.assertIn("epic-2: backlog", self.leave.read_text())
        self.assertEqual(self.other.read_text(), self.original)
        finish = self.run_hook("review")
        self.assertEqual(finish.returncode, 0, finish.stderr)
        finished_bytes = self.leave.read_bytes()
        self.assertIn(b'review" # source evidence', finished_bytes)
        self.assertEqual(self.run_hook("start").returncode, 0)
        self.assertEqual(self.leave.read_bytes(), finished_bytes)

    def test_first_story_and_unknown_or_ambiguous_story_resolution(self):
        self.spec_frontmatter(f"story_key: {self.key}\n")
        self.other.write_text(self.original)
        self.assertNotEqual(self.run_hook("start").returncode, 0)
        self.assertEqual(self.leave.read_text(), self.original)
        self.assertEqual(self.other.read_text(), self.original)
        self.spec_frontmatter("application: example_shell\nstory_key: 1-1-first-story\n")
        self.assertNotEqual(self.run_hook("start").returncode, 0)
        self.assertEqual(self.other.read_text(), self.original)
        self.other.unlink()
        self.assertEqual(self.run_hook("start").returncode, 0)
        self.assertIn("1-1-first-story: in-progress", self.other.read_text())
        self.assertEqual(self.run_hook("review").returncode, 0)
        self.assertIn("1-1-first-story: review", self.other.read_text())

    def test_parallel_bmad_starts_preserve_both_story_updates(self):
        from concurrent.futures import ThreadPoolExecutor

        self.spec_frontmatter(f"application: leave\nstory_key: {self.key}\n")
        next_spec = self.artifacts / "spec-1-22-next.md"
        next_spec.write_text(
            "---\nstatus: in-progress\napplication: leave\nstory_key: 1-22-next\n---\n"
        )
        with ThreadPoolExecutor(2) as pool:
            first = pool.submit(self.run_hook, "start")
            second = pool.submit(subprocess.run, [
                sys.executable, "-B", str(HOOK), "--root", str(self.root),
                "--spec", str(next_spec), "start",
            ], capture_output=True, text=True)
        self.assertEqual(first.result().returncode, 0, first.result().stderr)
        self.assertEqual(second.result().returncode, 0, second.result().stderr)
        self.assertIn(f'{self.key}: "in-progress" # source evidence', self.leave.read_text())
        self.assertIn("1-22-next: in-progress", self.leave.read_text())

    def test_planner_write_and_build_transition_share_the_same_lock(self):
        from concurrent.futures import ThreadPoolExecutor
        from time import monotonic, sleep

        self.spec_frontmatter(f"application: leave\nstory_key: {self.key}\n")
        entered = self.root / "entered"
        resume = self.root / "resume"
        writing = subprocess.Popen([
            sys.executable, "-B", str(HOOK), "--root", str(self.root), "run-plan", "--",
            sys.executable, "-c",
            ("from pathlib import Path; from time import sleep; import sys\n"
             "tracker, entered, resume = map(Path, sys.argv[1:])\n"
             "before = tracker.read_text()\nentered.touch()\n"
             "while not resume.exists(): sleep(.01)\n"
             "tracker.write_text(before + '  2-1-planned: backlog\\n')"),
            str(self.leave), str(entered), str(resume),
        ])
        try:
            deadline = monotonic() + 4
            while not entered.exists() and monotonic() < deadline:
                sleep(.02)
            self.assertTrue(entered.exists())
            with ThreadPoolExecutor(1) as work:
                build = work.submit(self.run_hook, "start")
                try:
                    with self.assertRaises(TimeoutError):
                        build.result(timeout=0.15)
                finally:
                    resume.touch()
                self.assertEqual(writing.wait(timeout=4), 0)
                result = build.result(timeout=4)
                self.assertEqual(result.returncode, 0, result.stderr)
        finally:
            resume.touch(exist_ok=True)
            if writing.poll() is None:
                writing.wait(timeout=4)
        self.assertIn(f'{self.key}: "in-progress"', self.leave.read_text())
        self.assertIn("2-1-planned: backlog", self.leave.read_text())

    def test_first_story_bootstraps_before_its_app_is_created(self):
        app = self.root / "apps/example_shell"
        app.rmdir()
        self.spec_frontmatter("application: example_shell\nstory_key: 1-1-create-app\n")
        started = self.run_hook("start")
        self.assertEqual(started.returncode, 0, started.stderr)
        self.assertRegex(self.other.read_text(), r"generated: \d{2}-\d{2}-\d{4} \d{2}:\d{2}")
        self.assertIn("1-1-create-app: in-progress", self.other.read_text())
        app.mkdir()
        reviewed = self.run_hook("review")
        self.assertEqual(reviewed.returncode, 0, reviewed.stderr)
        self.assertIn("1-1-create-app: review", self.other.read_text())

    def test_numbered_legacy_spec_with_two_possible_owners_reports_ambiguity(self):
        self.other.write_text(self.original)
        self.spec_frontmatter(
            "context:\n  - '{project-root}/apps/leave/AGENTS.md'\n"
            "  - '{project-root}/apps/example_shell/AGENTS.md'\n"
        )
        result = self.run_hook("start")
        self.assertEqual(result.returncode, 2)
        self.assertIn("ambiguous", result.stderr)
        self.assertEqual(self.leave.read_text(), self.original)
        self.assertEqual(self.other.read_text(), self.original)
