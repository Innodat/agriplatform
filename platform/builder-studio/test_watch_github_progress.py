import io
import tempfile
import unittest
from functools import partial
from pathlib import Path
from threading import Event
from unittest.mock import Mock, patch
from urllib.error import HTTPError

import studio
from watch_github_progress import ProductionWatch


class ProductionWatchTests(unittest.TestCase):
    def test_configured_server_imports_before_serving_refreshed_rows(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "apps/scribeswell").mkdir(parents=True)
            repo = "owner/field-apps"
            run = {
                "id": 77,
                "run_attempt": 1,
                "status": "completed",
                "head_sha": "b" * 40,
                "path": ".github/workflows/production.yml",
                "head_branch": "main",
                "repository": {"full_name": repo},
            }
            job = {
                "name": "release",
                "run_id": 77,
                "head_sha": run["head_sha"],
                "steps": [
                    {
                        "name": "Gateway acceptance",
                        "number": 5,
                        "status": "completed",
                        "conclusion": "success",
                        "started_at": "2026-11-30T08:00:00Z",
                        "completed_at": "2026-11-30T08:00:05Z",
                    }
                ],
            }
            imported = Event()
            poll = ProductionWatch.poll

            def poll_fixture(watch):
                poll(
                    watch,
                    Mock(return_value={"workflow_runs": [run]}),
                    Mock(
                        return_value={
                            "run": run,
                            "jobs": {"jobs": [job], "total_count": 1},
                        }
                    ),
                )
                imported.set()

            # Process HTTP bytes with the real handler and keep the test offline.
            class Server:
                server_port = 8786

                def serve_forever(server):
                    self.assertTrue(
                        imported.wait(timeout=3), "configured sync never started"
                    )
                    wire = Mock()
                    wire.makefile.return_value = io.BytesIO(
                        b"GET /delivery-rows HTTP/1.0\r\nHost: localhost:8786\r\n\r\n"
                    )
                    response = io.BytesIO()
                    wire.sendall.side_effect = response.write
                    studio.Handler(wire, ("127.0.0.1", 1234), server)
                    body = response.getvalue()
                    self.assertTrue(body.startswith(b"HTTP/1.0 200"))
                    self.assertIn(b"Attempt 1", body)
                    self.assertIn(b"Hosted sync checked owner/field-apps", body)

            with (
                patch.object(studio, "ThreadingHTTPServer") as server_class,
                patch.object(studio, "ROOT", root),
                patch.object(studio, "render", partial(studio.render, root)),
                patch.object(ProductionWatch, "poll", poll_fixture),
                patch.object(studio.Handler, "log_message"),
                patch("sys.argv", ["studio.py", "--github-repository", repo]),
                patch("sys.stdout", new_callable=io.StringIO),
            ):
                server_class.return_value.__enter__.return_value = Server()
                studio.main()

    def test_discovers_running_step_then_publishes_completion_without_a_run_id(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "apps/pts").mkdir(parents=True)
            repo = "owner/field-apps"
            run = {
                "id": 42,
                "run_attempt": 1,
                "status": "in_progress",
                "head_sha": "a" * 40,
                "path": ".github/workflows/production.yml",
                "head_branch": "main",
                "repository": {"full_name": repo},
            }
            step = {
                "name": "PtS browser acceptance",
                "number": 9,
                "status": "in_progress",
                "started_at": "2026-11-30T08:00:00Z",
            }
            job = {
                "name": "release",
                "run_id": 42,
                "head_sha": run["head_sha"],
                "steps": [step],
            }
            runs = Mock(return_value={"workflow_runs": [run]})
            attempt = Mock(
                return_value={"run": run, "jobs": {"jobs": [job], "total_count": 1}}
            )
            watch = ProductionWatch(root, repo)
            watch.poll(runs, attempt)
            self.assertIn(
                "Started · outcome pending", studio.render(root, portfolio_only=True)
            )
            run["status"] = "completed"
            watch.poll(runs, attempt)
            step.update(
                status="completed",
                conclusion="success",
                completed_at="2026-11-30T08:00:09Z",
            )
            watch.poll(runs, attempt)
            watch.poll(runs, attempt)
            self.assertEqual(attempt.call_count, 3)
            html = studio.render(root, portfolio_only=True, hosted_status=watch.status)
            self.assertIn("Hosted sync", html)
            self.assertIn("Attempt 1 · Passed", html)
            self.assertIn("9s", html)
            watch.poll(Mock(side_effect=OSError("private detail")), attempt)
            self.assertIn("retry", watch.status.lower())
            self.assertNotIn("private detail", watch.status)
            watch.poll(Mock(side_effect=HTTPError("fixture", 401, "", {}, None)), attempt)
            self.assertIn("Actions read access", watch.status)
            self.assertIn("HTTP 401", watch.status)
            self.assertIn(
                "Attempt 1 · Passed", studio.render(root, portfolio_only=True)
            )
