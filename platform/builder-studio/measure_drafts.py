"""Refresh the Studio's focused Leave draft API sample with coverage.py and Ruff."""

import hashlib
import json
import os
import re
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
API = "apps/leave/api/"
MODULES = [API + name + ".py" for name in ("drafts", "draft_context", "draft_choices")]
TESTS = [
    API + "tests/test_" + name + ".py"
    for name in ("drafts", "draft_context", "draft_choices", "draft_input")
]


def fingerprints():
    return {
        name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        for name in MODULES + TESTS
    }


def measure():
    sources = fingerprints()
    with tempfile.TemporaryDirectory() as temp:
        scratch = Path(temp)
        coverage = [str(ROOT / API / ".venv/bin/python"), "-B", "-m", "coverage"]
        env = {
            **os.environ,
            "COVERAGE_FILE": str(scratch / ".coverage"),
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        suite_file = scratch / "suite.xml"
        status = subprocess.run(
            coverage
            + [
                "run",
                "--branch",
                "--include=" + ",".join(MODULES),
                "-m",
                "pytest",
                "-q",
                "-p",
                "no:cacheprovider",
                *TESTS,
                f"--junitxml={suite_file}",
            ],
            cwd=ROOT,
            env=env,
            check=False,
        ).returncode
        if status not in (0, 1):
            raise SystemExit("The test run did not produce a completed suite.")
        report = scratch / "coverage.json"
        subprocess.run(
            coverage + ["json", "-o", str(report)], cwd=ROOT, env=env, check=True
        )
        measured = json.loads(report.read_text())
        suite = ElementTree.parse(suite_file).getroot().find("testsuite")
        diagnostics = subprocess.check_output(
            [
                "ruff",
                "check",
                "--isolated",
                "--no-cache",
                "--select",
                "C901",
                "--config",
                "lint.mccabe.max-complexity=10",
                "--output-format",
                "json",
                "--exit-zero",
                *MODULES,
            ],
            cwd=ROOT,
        )
    methods = []
    for diagnostic in json.loads(diagnostics):
        name = Path(diagnostic["filename"]).relative_to(ROOT).as_posix()
        line = diagnostic["location"]["row"]
        complexity = int(re.search(r"\((\d+) > 10\)", diagnostic["message"])[1])
        method, data = next(
            (key, value)
            for key, value in measured["files"][name]["functions"].items()
            if key and value["start_line"] == line
        )
        coverage_counts = data["summary"]
        methods.append(
            {
                "file": name,
                "method": method,
                "line": line,
                "complexity": complexity,
                "branches": coverage_counts["num_branches"],
                "covered": coverage_counts["covered_branches"],
            }
        )
    if sources != fingerprints():
        raise SystemExit(
            "An input changed during measurement. The previous sample was preserved."
        )
    return {
        "measured_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "coverage_version": measured["meta"]["version"],
        "ruff_version": subprocess.check_output(
            ["ruff", "--version"], text=True
        ).strip(),
        "inputs": sources,
        "methods": methods,
        "tests": {
            k: int(suite.attrib[k]) for k in ("tests", "failures", "errors", "skipped")
        },
    }


if __name__ == "__main__":
    result = json.dumps(measure(), indent=2) + "\n"
    with tempfile.NamedTemporaryFile(mode="w", dir=HERE, delete=False) as output:
        output.write(result)
    Path(output.name).replace(HERE / "draft-quality.json")
