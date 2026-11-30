"""Acceptance for manifest-selected, locked frontend dependency installation."""
from pathlib import Path
import json
import runpy
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "platform/deployment"))


class Install(unittest.TestCase):
    def install(self, manifests):
        with patch("release.load_manifests", return_value=manifests), patch("subprocess.run") as run:
            runpy.run_path(str(ROOT / "platform/deployment/install-frontends.py"), run_name="__main__")
        return run

    def test_registered_frontend_paths_and_install_modes_drive_commands(self):
        manifests = [
            {"frontend": {"path": "apps/new-one/web", "install": "prefix"}},
            {"frontend": {"path": "apps/new-two/web", "install": "workspace"}},
            {"id": "private-service"},
            {"frontend": {"path": "apps/new-three/web", "install": "workspace"}},
        ]
        run = self.install(manifests)
        self.assertEqual([call.args[0] for call in run.call_args_list], [
            ["npm", "ci", "--prefix", "apps/new-one/web"],
            ["npm", "ci", "--workspace=apps/new-two/web", "--workspace=apps/new-three/web", "--include-workspace-root"],
        ])
        for call in run.call_args_list:
            self.assertEqual(call.kwargs, {"cwd": ROOT, "check": True})

    def test_workspace_only_uses_one_root_locked_install(self):
        run = self.install([
            {"frontend": {"path": path, "install": "workspace"}}
            for path in ["apps/pts/web", "apps/scribeswell/web"]
        ])
        run.assert_called_once_with([
            "npm", "ci", "--workspace=apps/pts/web", "--workspace=apps/scribeswell/web", "--include-workspace-root",
        ], cwd=ROOT, check=True)

    def test_no_frontends_does_not_install_root(self):
        self.install([{"id": "private-service"}]).assert_not_called()

    def test_prefix_only_keeps_each_owner_lock(self):
        run = self.install([
            {"frontend": {"path": path, "install": "prefix"}}
            for path in ["apps/first/web", "apps/second/web"]
        ])
        self.assertEqual([call.args[0] for call in run.call_args_list], [
            ["npm", "ci", "--prefix", "apps/first/web"],
            ["npm", "ci", "--prefix", "apps/second/web"],
        ])

    def test_install_failure_stops_later_installs(self):
        manifests = [{"frontend": {"path": path, "install": "prefix"}} for path in ["apps/a/web", "apps/b/web"]]
        with patch("release.load_manifests", return_value=manifests), patch("subprocess.run", side_effect=subprocess.CalledProcessError(1, "npm")) as run:
            with self.assertRaises(subprocess.CalledProcessError):
                runpy.run_path(str(ROOT / "platform/deployment/install-frontends.py"), run_name="__main__")
        self.assertEqual(run.call_count, 1)

    def test_pts_uses_root_workspace_and_keeps_dependency_ranges(self):
        package = json.loads((ROOT / "package.json").read_text())
        manifest = json.loads((ROOT / "apps/pts/deployment/manifest.json").read_text())
        pts = json.loads((ROOT / "apps/pts/web/package.json").read_text())
        self.assertIn("apps/pts/web", package["workspaces"])
        self.assertEqual(manifest["frontend"]["install"], "workspace")
        self.assertEqual(pts["devDependencies"]["typescript"], "^5.9.2")
        self.assertEqual(pts["dependencies"]["react"], "^19.1.1")
