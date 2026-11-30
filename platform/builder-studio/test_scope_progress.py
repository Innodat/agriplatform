import json
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

import studio


class Timelines(HTMLParser):
    """Read stage states by their scope, independently of surrounding text."""

    def __init__(self, html):
        super().__init__()
        self.tracks = {}
        self.scope = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "data-stage-scope" in attrs:
            self.scope = attrs["data-stage-scope"]
            self.tracks[self.scope] = []
        if self.scope and "data-stage-state" in attrs:
            self.tracks[self.scope].append(attrs["data-stage-state"])


class ScopeProgressTests(unittest.TestCase):
    def test_pilot_does_not_complete_whole_application_or_epic(self):
        html = studio.render(portfolio_only=True)
        self.assertIn('id="app-leave" data-group="active"', html)
        self.assertIn(">In development<", html)
        tracks = Timelines(html).tracks
        self.assertEqual(
            tracks["app-leave"], ["done", "active", "partial", "unknown", "unknown"]
        )
        self.assertEqual(tracks["app-leave-epic-1"], tracks["app-leave"])
        self.assertEqual(
            tracks["app-leave-epic-2"], ["done", "todo", "todo", "unknown", "unknown"]
        )
        self.assertIn('data-open-timeline="app-leave-tab-timeline"', html)

    def test_only_target_bound_milestones_can_confirm_release(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            app = root / "apps/demo"
            milestones = app / "studio-milestones"
            milestones.mkdir(parents=True)
            artifacts = root / "_bmad-output/implementation-artifacts"
            artifacts.mkdir(parents=True)
            source = {
                "rows": [
                    {
                        "tracking_position": f"{n}.1",
                        "sprint_key": f"{n}-1-item",
                        "title": f"Item {n}",
                        "delivery_id": f"item-{n}",
                    }
                    for n in (1, 2)
                ]
            }
            (artifacts / "demo-sprint-source-map.json").write_text(json.dumps(source))
            (artifacts / "demo-sprint-status.yaml").write_text(
                "development_status:\n  epic-1: done\n  1-1-item: done\n  epic-2: backlog\n  2-1-item: backlog\n"
            )
            release = {
                "version": 1,
                "scope": "Limited pilot",
                "as_of": "2026-11-30",
                "epic": 1,
                "stages": {
                    "release": {"state": "done", "summary": "Deployed"},
                    "production": {"state": "done", "summary": "Hosted checks passed"},
                },
            }
            (app / "studio-delivery.json").write_text(json.dumps(release))
            for name in ("application", "epic-1", "epic-2"):
                (milestones / f"{name}.json").write_text(json.dumps(release))

            def tracks():
                return Timelines(studio.render(root, portfolio_only=True)).tracks

            for states in tracks().values():
                self.assertEqual(states[-2:], ["unknown", "unknown"])
            release.update(
                scope="Entire epic 1", scope_level="epic", application="demo"
            )
            for name in ("application", "epic-1", "epic-2"):
                (milestones / f"{name}.json").write_text(json.dumps(release))
            results = tracks()
            self.assertEqual(results["app-demo-epic-1"][-2:], ["done", "done"])
            self.assertEqual(results["app-demo-epic-2"][-2:], ["unknown", "unknown"])
            self.assertEqual(
                results["app-demo"][1:], ["active", "unknown", "unknown", "unknown"]
            )
            del release["epic"]
            release.update(
                scope="Entire app", scope_level="application", application="unrelated"
            )
            (milestones / "application.json").write_text(json.dumps(release))
            self.assertEqual(tracks()["app-demo"][-2:], ["unknown", "unknown"])
            release["application"] = "demo"
            (milestones / "application.json").write_text(json.dumps(release))
            self.assertEqual(tracks()["app-demo"][-2:], ["done", "done"])
