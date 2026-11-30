import json
import tempfile
import unittest
from pathlib import Path

import studio


class EpicDrilldownTests(unittest.TestCase):
    def test_real_leave_row_has_all_epics_and_scoped_story_evidence(self):
        rows = studio.render(portfolio_only=True)
        mapped = studio.receipt(studio.ROOT, studio.SOURCES["story-map"])["rows"]
        total = len({row["tracking_position"].split(".")[0] for row in mapped})
        self.assertEqual(rows.count('class="inline-epic"'), total)
        self.assertGreaterEqual(rows.count('class="inline-story"'), len(mapped))
        self.assertIn("Pilot timeline", rows)
        self.assertIn("103.610 s", rows)
        self.assertIn("November 8 post-review short pair", rows)
        self.assertIn("Opening qualification", rows)

    def test_epic_map_is_scoped_to_its_app(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for app in ("weather", "ledger"):
                (root / "apps" / app).mkdir(parents=True)
            base = root / "_bmad-output"
            (base / "implementation-artifacts").mkdir(parents=True)
            (base / "planning-artifacts").mkdir()
            source = {
                "rows": [
                    {
                        "tracking_position": "2.1",
                        "delivery_id": "A-1",
                        "title": "A-1 — <Wind>",
                        "dependencies": [],
                        "sprint_key": "2-1-wind",
                    }
                ]
            }
            (
                base / "implementation-artifacts/weather-sprint-source-map.json"
            ).write_text(json.dumps(source))
            (base / "implementation-artifacts/weather-sprint-status.yaml").write_text(
                "development_status:\n  epic-2: in-progress\n  2-1-wind: blocked\n"
            )
            (base / "planning-artifacts/weather-sprint-input.md").write_text(
                "## Epic 2: Forecasts\n"
            )
            rows = studio.render(root, portfolio_only=True)
            self.assertIn('id="app-weather-epic-2"', rows)
            self.assertIn("1 blocked", rows)
            self.assertIn("1 of 1 epic in progress", rows)
            self.assertIn("&lt;Wind&gt;", rows)
            self.assertNotIn('id="app-ledger-epic-2"', rows)
            self.assertNotIn("Pilot timeline", rows)

    def test_unavailable_register_keeps_tracker_and_scoped_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "apps/leave").mkdir(parents=True)
            for key in ("story-map", "sprint", "epic-names"):
                relative = Path(studio.SOURCES[key])
                (root / relative).parent.mkdir(parents=True, exist_ok=True)
                (root / relative).write_bytes((studio.ROOT / relative).read_bytes())
            register = (
                root
                / "_bmad-output/planning-artifacts/whole-product-delivery-register.json"
            )
            register.write_text('{"nodes": null}')
            rows = studio.render(root, portfolio_only=True)
            self.assertIn('id="app-leave-epic-1"', rows)
            self.assertNotIn("103.610 s", rows)
            self.assertIn("No execution evidence indexed", rows)
