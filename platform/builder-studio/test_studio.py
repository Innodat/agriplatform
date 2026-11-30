import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import studio


class StudioTests(unittest.TestCase):
    def test_risk_uses_scoped_branch_counts_and_suppresses_stale_results(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sample = root / studio.SOURCES["draft-quality"]
            sample.parent.mkdir(parents=True)
            (root / "module.py").write_text("original")
            sample.write_text(
                json.dumps(
                    {
                        "inputs": {
                            "module.py": hashlib.sha256(b"original").hexdigest()
                        },
                        "measured_at": "2026-11-22",
                        "methods": [
                            {
                                "file": "module.py",
                                "line": 4,
                                "method": "save",
                                "complexity": 13,
                                "branches": 22,
                                "covered": 0,
                            }
                        ],
                        "tests": {
                            "tests": 14,
                            "failures": 2,
                            "errors": 1,
                            "skipped": 2,
                        },
                    }
                )
            )
            page = studio.render(root)
            self.assertIn("182.0", page)
            self.assertIn("3 of 12 executed cases failed", page)
            (root / "module.py").write_text("new revision")
            changed = studio.render(root)
            self.assertIn("Inputs changed", changed)
            self.assertNotIn("182.0", changed)

    def test_roadmap_keeps_delivery_ids_dependencies_and_tracker_states(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            inputs = {
                "story-map": json.dumps(
                    {
                        "rows": [
                            {
                                "delivery_id": "E1-D3",
                                "title": "E1-D3 — Switch organization",
                                "tracking_position": "1.22",
                                "sprint_key": "1-22-switch",
                                "dependencies": [],
                            },
                            {
                                "delivery_id": "2.11",
                                "title": "2.11 — Add employee",
                                "tracking_position": "2.1",
                                "sprint_key": "2-1-add",
                                "dependencies": ["E1-D3"],
                            },
                            {
                                "delivery_id": "2.14",
                                "title": "2.14 — Departments",
                                "tracking_position": "2.2",
                                "sprint_key": "2-2-departments",
                                "dependencies": [],
                            },
                        ]
                    }
                ),
                "sprint": "development_status:\n  epic-1: in-progress\n  1-22-switch: review\n  epic-2: backlog\n  2-1-add: backlog\n  epic-2-retrospective: optional\naction_items:\n  2-2-departments: done\n",
                "epic-names": "## Epic 1: Safe drafts\n## Epic 2: Organization setup\n",
            }
            for key, content in inputs.items():
                path = root / studio.SOURCES[key]
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)
            page = studio.render(root)
            self.assertIn('id="story-2.11"', page)
            self.assertIn('href="#story-E1-D3"', page)
            self.assertIn("Organization setup", page)
            self.assertIn("1 in review", page)
            self.assertIn("1 status unknown", page)
            self.assertNotIn("1 done", page)

    def test_strategy_library_links_to_scoped_findings_and_qualified_results(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            empty = studio.render(root)
            self.assertIn('href="#use-editor-blind-hunter"', empty)
            self.assertIn('id="use-resolver-blind-hunter"', empty)
            self.assertNotIn("Two implementation defects corrected", empty)
            path = root / studio.SOURCES["resolver-spec"]
            path.parent.mkdir(parents=True)
            path.write_text((studio.ROOT / studio.SOURCES["resolver-spec"]).read_text())
            page = studio.render(root)
            self.assertIn("Two implementation defects corrected", page)
            self.assertNotIn("No supported findings reported", page)
            path.write_text("Review still planned.")
            self.assertNotIn(
                "Two implementation defects corrected", studio.render(root)
            )

    def test_model_context_uses_only_the_matching_measured_work(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            work = {"usage_report": "usage.json", "usage_spec": "resolver-spec"}
            report = {
                "spec": "unrelated-story.md",
                "attribution": "spec_start_marker",
                "usage_available": True,
                "by_configured_model": {"example/high": {"request_count": 2}},
            }
            (root / "usage.json").write_text(json.dumps(report))
            self.assertNotIn("example/high", studio.model_context(root, work))
            report["spec"] = studio.SOURCES["resolver-spec"]
            (root / "usage.json").write_text(json.dumps(report))
            self.assertIn("example/high · 2 requests", studio.model_context(root, work))

    def test_mutation_result_requires_the_expected_behavioral_witness(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / studio.SOURCES["mutation"]
            path.parent.mkdir(parents=True)
            report = {
                "status": "passed",
                "mutant_failures": 1,
                "control_passes": 10,
                "mutant_passes": 9,
                "failed_case": "some_unrelated_case",
            }
            path.write_text(json.dumps(report))
            self.assertNotIn("Mutant detected", studio.render(root))
            report["failed_case"] = (
                "test_malformed_foreign_owner_row_never_authorizes[org_id-value2]"
            )
            path.write_text(json.dumps(report))
            self.assertIn("Mutant detected", studio.render(root))

    def test_journey_preserves_short_failure_before_repeat_and_separates_gate(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / studio.SOURCES["editor-evidence"]
            source.parent.mkdir(parents=True)
            source.write_text(
                (studio.ROOT / studio.SOURCES["editor-evidence"]).read_text()
            )
            page = studio.render(root)
            journey = page.split('id="journey-events"', 1)[1].split("</ol>", 1)[0]
            self.assertLess(
                journey.index("proof-ojkHFl"), journey.index("proof-sPcg26")
            )
            self.assertIn("3,436 ms", journey)
            self.assertIn("Passed · short run only", journey)
            self.assertNotIn("Current acceptance gate", journey)
            self.assertIn("Current acceptance gate", page)

    def test_empty_checkout_keeps_intent_and_marks_missing_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            page = studio.render(Path(directory))
            self.assertIn("Revision-safe draft saving", page)
            self.assertIn("Browser receipt unavailable", page)
            self.assertIn("Current checkpoint unavailable", page)
            self.assertNotIn("All browser checks passed", page)

    def test_resume_table_is_scoped_and_preserves_source_claim(self):
        source = """## Resume here

| Field | Current state |
| --- | --- |
| Latest result | Measured **two** slow saves. [Evidence](evidence.md) |
| Next action | Diagnose. |

## History
| Latest result | Old result |
"""
        self.assertEqual(
            studio.current_fields(source)["Latest result"], "Measured two slow saves."
        )

    def test_listed_paths_stay_inside_repo(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "repo"
            root.mkdir()
            outside = Path(directory) / "secret.md"
            outside.write_text("private", encoding="utf-8")
            (root / "report.md").symlink_to(outside)
            self.assertIsNone(studio.existing_file(root, "report.md"))
            self.assertIsNone(studio.existing_file(root, "../secret.md"))

    def test_recorded_checks_do_not_turn_a_failed_run_into_a_pass(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            browser = root / (studio.BROWSER + ".json")
            browser.parent.mkdir(parents=True)
            browser.write_text(
                json.dumps({"status": "failed", "checks": ["completed first group"]})
            )
            page = studio.render(root)
            self.assertIn("Failed · 1 recorded check<", page)
            browser.write_text("{")
            self.assertIn("Browser receipt unavailable", studio.render(root))

    def test_status_fields_are_escaped_in_html(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            status = root / studio.STUDY
            status.parent.mkdir(parents=True)
            status.write_text(
                "## Resume here\n\n| Latest result | Observed <example> |\n"
            )
            self.assertIn("Observed &lt;example&gt;", studio.render(root))


if __name__ == "__main__":
    unittest.main()
