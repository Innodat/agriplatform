"""Install registered frontends, sharing one locked install for npm workspaces."""
import subprocess

from release import ROOT, load_manifests

workspace_paths = []
for app in load_manifests():
    frontend = app.get("frontend")
    if not frontend:
        continue
    if frontend["install"] == "workspace":
        workspace_paths.append(frontend["path"])
    else:
        subprocess.run(["npm", "ci", "--prefix", frontend["path"]], cwd=ROOT, check=True)

if workspace_paths:
    subprocess.run(
        ["npm", "ci", *("--workspace=" + path for path in workspace_paths), "--include-workspace-root"],
        cwd=ROOT,
        check=True,
    )
