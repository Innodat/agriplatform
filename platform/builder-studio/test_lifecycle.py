import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

import studio


class LifecycleTests(unittest.TestCase):
    def test_normal_entry_includes_every_app_and_scoped_records(self):
        page = studio.render()
        self.assertIn('id="lifecycle"', page)
        for owner in [
            "expense",
            "kdg-capture",
            "leave",
            "pts",
            "reference",
            "scribeswell",
            "wsa-finance",
        ]:
            self.assertIn(f'id="app-{owner}"', page)
        self.assertIn("Field Journal", page)
        self.assertIn("Sagelift", page)
        self.assertIn("Browser suite", page)

    def test_new_app_without_evidence_is_unknown(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "apps" / "weather").mkdir(parents=True)
            page = studio.render(root)
            self.assertIn('id="app-weather"', page)
            self.assertIn("No delivery recorded", page)

    def test_owner_record_timing_and_escaping(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            owner = root / "apps/weather"
            owner.mkdir(parents=True)
            record = {
                "version": 1,
                "scope": "Field <pilot>",
                "as_of": "2026-11-30",
                "next_action": "Verify the forecast",
                "stages": {
                    "testing": {
                        "state": "done",
                        "summary": "Testing <radar>",
                        "technique": "Browser checks",
                        "started_at": "2026-11-30T02:00:00Z",
                        "finished_at": "2026-11-30T02:01:15Z",
                    }
                },
            }
            p = owner / "studio-delivery.json"
            p.write_text(json.dumps(record))
            page = studio.render(root)
            self.assertIn("Testing &lt;radar&gt;", page)
            self.assertIn("1m 15s", page)
            self.assertNotIn("Testing <radar>", page)
            record["stages"]["testing"]["finished_at"] = "2026-11-30T01:00:00Z"
            p.write_text(json.dumps(record))
            self.assertNotIn("1m 15s", studio.render(root))
            p.write_text("{")
            self.assertIn("Invalid delivery record", studio.render(root))

    def test_later_handoff_keeps_stage_filter_and_suppresses_obsolete_next_action(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff = root / studio.SOURCES["kdg-handoff"]
            handoff.parent.mkdir(parents=True)
            handoff.write_text(
                "## Follow-up observation\n\n## Integrated gateway rehearsal and shared release gap — 2026-11-30\n"
            )
            rows = studio.render(root, portfolio_only=True)
            self.assertIn('data-group="blocked"', rows)
            self.assertIn("Follow-up observation", rows)
            self.assertNotIn("<b>Next</b>Qualify", rows)
            handoff.unlink()
            self.assertNotIn(
                "Recorded 2026-11-30", studio.render(root, portfolio_only=True)
            )

    def test_new_scope_uses_its_evidence_and_observed_time(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            owner = root / "apps/leave"
            owner.mkdir(parents=True)
            (owner / "README.md").write_text("New scope")
            item = {
                "state": "active",
                "summary": "Building settings",
                "source": "owner-leave",
                "started_at": "2026-11-30T09:03:00+01:00",
            }
            record = {
                "version": 1,
                "scope": "Epic 2 settings",
                "as_of": "2026-11-30T08:04:12Z",
                "stages": {"development": item},
            }
            (owner / "studio-delivery.json").write_text(json.dumps(record))
            rows = studio.render(root, portfolio_only=True)
            self.assertIn('href="/source/owner-leave"', rows)
            self.assertNotIn("E1 stories", rows)
            self.assertIn("1m 12s", rows)
            self.assertIn("To checkpoint", rows)
            item["source"] = "../../secret"
            (owner / "studio-delivery.json").write_text(json.dumps(record))
            self.assertIn(
                "Invalid delivery record", studio.render(root, portfolio_only=True)
            )

    def test_unreadable_private_receipt_preserves_public_proof(self):
        receipt_path = Mock()
        receipt_path.read_bytes.side_effect = PermissionError()
        result = studio.delivery_evidence.bound_pts_receipt(
            Path("."), {}, "candidate-tests.json", lambda *_: receipt_path
        )
        self.assertEqual(result, {})
