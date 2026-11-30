"""Local, read-only Machon Builder Studio. Uses only the Python standard library."""

import argparse
import hashlib
import json
import os
import re
from datetime import datetime, timezone
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from string import Template
from urllib.parse import quote, urlsplit

import delivery_evidence
import lifecycle
import roadmap
import story_evidence
from watch_github_progress import ProductionWatch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
LEAVE = "apps/leave/docs/"
DECISIONS = "platform/docs/architecture/decisions/"
BROWSER = "platform/deployment/.local/e1-d2-b/proof-0wqp8A/native/editor-browser-result"
RUN = ".local/e1-opening-both-scale-20261122/"
STUDY = "_bmad-output/implementation-artifacts/factory-improvement-status.md"

# Only these named reading materials can be requested over HTTP.
SOURCES = {
    **delivery_evidence.SOURCES,
    **story_evidence.SOURCES,
    "editor-qualification": LEAVE + "testing/e1-editor-opening-evidence.md",
    "story-map": "_bmad-output/implementation-artifacts/leave-sprint-source-map.json",
    "sprint": "_bmad-output/implementation-artifacts/leave-sprint-status.yaml",
    "epic-names": "_bmad-output/planning-artifacts/leave-sprint-input.md",
    "draft-quality": "platform/builder-studio/draft-quality.json",
    "study": STUDY,
    "handoff": LEAVE + "activation-next-session.md",
    "plan": LEAVE + "testing/e1-acceptance-map.md",
    "spine": LEAVE + "architecture/ARCHITECTURE-SPINE.md",
    "autosave": LEAVE + "architecture/decisions/0118-revision-safe-draft-autosaving.md",
    "revisions": DECISIONS + "0013-explicit-revisions-for-reviewed-changes.md",
    "employment": DECISIONS + "0040-shared-employment-core-and-application-settings.md",
    "access": DECISIONS + "0046-application-availability-and-access-scopes.md",
    "persistence": LEAVE
    + "architecture/contracts/e1-draft-persistence-and-recovery.md",
    "api-evidence": LEAVE + "testing/e1-d2-a-evidence.md",
    "editor-evidence": LEAVE + "testing/e1-d2-b-evidence.md",
    "editor-spec": "_bmad-output/implementation-artifacts/spec-1-21-e1-d2-b-edit-autosave-close-and-reopen.md",
    "resolver-spec": "_bmad-output/implementation-artifacts/spec-access-resolver-portable-controls.md",
    "resolver-verification": ".local/e1-access-resolver-controls/20261118T161044Z/verification.md",
    "opening": LEAVE + "architecture/contracts/e1-editor-opening.md",
    "outcome": RUN + "native-outcome.md",
    "mutation": ".local/e1-b1-resume/20261117T022744Z/d03-retry/primary-result.json",
    "attribution": RUN + "attribution-readiness.md",
    "desktop": BROWSER + "-desktop-1.png",
    "narrow": BROWSER + "-narrow-1.png",
    "charter": "platform/builder-studio/README.md",
}

CATALOGUE = {
    "Applications": {
        "Leave": "apps/leave/README.md",
        "KDG Capture": "apps/kdg-capture/docs/next-session.md",
        "PtS": "apps/pts/README.md",
        "Scribeswell": "apps/scribeswell/README.md",
        "Expense": "apps/expense/docs/next-session-prompt.txt",
        "Reference": "apps/reference/README.md",
    },
    "Shared services and capabilities": {
        "Access": "services/access/CURRENT-ACCESS.md",
        "App Directory": "services/app-directory/docs/app-directory.md",
        "Content": "services/content-service/CURRENT-CONTENT.md",
        "People": "services/people/README.md",
        "Identity": "apps/leave/docs/testing/e1-identity-baseline-evidence.md",
    },
}


def catalogue_id(name):
    return "owner-" + name.lower().replace(" ", "-")


for group in CATALOGUE.values():
    SOURCES.update({catalogue_id(name): path for name, path in group.items()})


def existing_file(root, relative):
    path = (root / relative).resolve()
    return path if path.is_relative_to(root.resolve()) and path.is_file() else None


def read(root, relative):
    path = existing_file(root, relative)
    return path.read_text(encoding="utf-8") if path else ""


def receipt(root, relative):
    try:
        data = json.loads(read(root, relative))
        return data if isinstance(data, dict) else {}
    except (ValueError, OSError):
        return {}


def plain(value):
    # Source links have a dedicated route in Studio. Avoid rendering arbitrary Markdown HTML.
    value = re.sub(r"\[([^\]]+)\]\([^)]+\)", "", value)
    return value.replace("**", "").replace("`", "").strip(" ·\t\r\n")


def current_fields(source):
    section = re.search(
        r"^## Resume here\s*$(.*?)(?=^## |\Z)", source, re.MULTILINE | re.DOTALL
    )
    if not section:
        return {}
    return {
        name.strip(): plain(value)
        for name, value in re.findall(
            r"^\| ([^|]+?) \| (.*?) \|$", section[1], re.MULTILINE
        )
    }


def timestamp(path):
    if not path:
        return "Source unavailable"
    return datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).strftime(
        "%d %b %Y · %H:%M UTC"
    )


def checkpoint(root):
    fields = current_fields(read(root, STUDY))
    keys = {
        "question": "Question",
        "result": "Latest result",
        "next": "Next action",
        "dependency": "Leave dependency",
    }
    record = {
        key: fields.get(source) or "Current checkpoint unavailable"
        for key, source in keys.items()
    }
    record["recorded"] = timestamp(existing_file(root, STUDY))
    return record


def mutation_observation(root):
    result = receipt(root, SOURCES["mutation"])
    if not result:
        return "Mutation result unavailable", {}
    expected_case = "test_malformed_foreign_owner_row_never_authorizes[org_id-value2]"
    if (
        result.get("status") == "passed"
        and result.get("failed_case") == expected_case
        and result.get("control_passes") == 10
        and result.get("mutant_passes") == 9
        and result.get("mutant_failures") == 1
    ):
        return "Mutant detected", {
            "Observation": "All 10 control cases passed. With the organization guard removed, the expected cross-organization case failed.",
            "Impact": "The suite caught this one deliberate fault. The experiment reports no overall mutation score.",
        }
    return "Expected mutation outcome unconfirmed", {}


def model_context(root, work):
    if "usage_report" not in work:
        return ""
    usage = receipt(root, work["usage_report"])
    groups = usage.get("by_configured_model")
    entries = []
    if (
        usage.get("attribution") == "spec_start_marker"
        and usage.get("spec") == SOURCES[work["usage_spec"]]
        and usage.get("usage_available") is True
        and isinstance(groups, dict)
    ):
        for model, counts in groups.items():
            if isinstance(counts, dict) and type(counts.get("request_count")) is int:
                entries.append(f"{escape(model)} · {counts['request_count']} requests")
    observed = ", ".join(entries) or "Attributed usage unavailable"
    return f'<p class="note"><strong>Configured model for the measured work</strong> · {observed}</p>'


def assurance_views(root, link, observations):
    index = json.loads((HERE / "assurance.json").read_text(encoding="utf-8"))
    strategies = index["strategies"]
    examples = {key: [] for key in strategies}
    work_views = []
    model_sample = "Measured model context unavailable."
    for work_id, work in index["work"].items():
        name = escape(work["name"])
        uses = []
        for key, use in work["uses"].items():
            strategy = strategies[key]
            anchor = f"use-{work_id}-{key}"
            examples[key].append(f'<a href="#{anchor}">{name}</a>')
            if "observation" in use:
                result, evidence = observations[use["observation"]]
            else:
                source_text = " ".join(read(root, SOURCES[use["source"]]).split())
                if all(witness in source_text for witness in use["witnesses"]):
                    result, evidence = use["result"], use["evidence"]
                else:
                    result, evidence = "Supporting evidence unavailable", {}
            rows = "".join(
                f'<div class="row"><dt>{escape(label)}</dt><dd>{escape(value)}</dd></div>'
                for label, value in evidence.items()
            )
            links = [link(use["source"], "Work record")]
            if "support" in use:
                links.append(link(use["support"], "Verification evidence"))
            if "destination" in use:
                links.append(f'<a href="#{use["destination"]}">Inspect run →</a>')
            links.append(f'<a href="#strategy-{key}">Strategy and other uses →</a>')
            if "usage_report" in work and key == "blind-hunter":
                verdict = (
                    '<span class="signal good">Repair verified</span>'
                    if evidence.get("Recheck")
                    else '<span class="signal neutral">Unverified</span>'
                )
                model_sample = (
                    verdict
                    + model_context(root, work)
                    + f"<p>{escape(result)}. {escape(evidence.get('Recheck', ''))}</p>"
                    + f'<a href="#{anchor}">Inspect the review and repairs →</a>'
                )
            uses.append(
                f'<details id="{anchor}"><summary>{escape(strategy["name"])}'
                f" <span>· {escape(result)}</span></summary><p>{escape(strategy['purpose'])}</p>"
                f'<dl>{rows}</dl><div class="links">{" ".join(links)}</div></details>'
            )
        work_views.append(
            f'<section class="case" id="work-{work_id}"><h3>{name}</h3>'
            f"<small>{escape(work['scope'])}</small>{''.join(uses)}{model_context(root, work)}</section>"
        )
    library = []
    for key, strategy in strategies.items():
        library.append(
            f'<details id="strategy-{key}"><summary>{escape(strategy["name"])}'
            f" <span>· {escape(strategy['stage'])}</span></summary>"
            f'<p>{escape(strategy["purpose"])}</p><div class="links">{" ".join(examples[key])}</div></details>'
        )
    return {
        "strategy_library": "".join(library),
        "work_assurance": "".join(work_views),
        "model_sample": model_sample,
    }


def draft_signals(root):
    report = receipt(root, SOURCES["draft-quality"])
    empty = {
        "risk_label": "Unmeasured",
        "risk_state": "neutral",
        "risk_detail": "Focused complexity and coverage sample unavailable.",
        "test_label": "Unmeasured",
        "test_state": "neutral",
        "test_detail": "",
    }
    inputs = report.get("inputs")
    if not isinstance(inputs, dict) or not inputs:
        return empty
    for name, digest in inputs.items():
        path = existing_file(root, name)
        if not path or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            return {
                **empty,
                "risk_label": "Inputs changed",
                "risk_detail": "Refresh the focused sample for this checkout.",
                "test_label": "Previous revision",
            }
    results = []
    for method in report.get("methods", []):
        complexity, total, covered = (
            method[k] for k in ("complexity", "branches", "covered")
        )
        if total > 0 and 0 <= covered <= total:
            score = complexity + complexity**2 * (1 - covered / total) ** 3
            results.append((score, method))
    results.sort(key=lambda item: item[0], reverse=True)
    high = sum(score >= 30 for score, _ in results)
    rows = "".join(
        f'<tr><th scope="row">{escape(m["method"])}</th><td>{m["complexity"]}</td>'
        f"<td>{m['covered']}/{m['branches']}</td><td>"
        + (
            f'<span class="signal warn" aria-label="{score:.1f}, inspect">{score:.1f}</span>'
            if score >= 30
            else f"{score:.1f}"
        )
        + "</td></tr>"
        for score, m in results
    )
    tests = report["tests"]
    executed = tests["tests"] - tests["skipped"]
    failed = tests["failures"] + tests["errors"]
    return {
        "risk_label": f"{high} to inspect" if high else "No flagged methods in sample",
        "risk_state": "warn" if high else "neutral",
        "risk_detail": (
            "<table><thead><tr><th>Method</th><th>Complexity</th><th>Branches hit</th><th>CRAP</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>"
            if rows
            else "No scored methods in this sample."
        ),
        "test_label": (
            f"{failed} of {executed} executed cases failed ({failed / executed:.0%})"
            if failed and executed
            else f"All {executed} executed cases passed"
            if executed
            else "No executed cases"
        ),
        "test_state": "warn" if failed else "good" if executed else "neutral",
        "test_detail": f"{tests['skipped']} skipped · Four draft API test modules · {escape(report['measured_at'][:10])}",
    }


def editor_short_attempts(record):
    # The published November 8 table survives cleanup of the disposable fixtures.
    section = record.partition(
        "## Local closure and current continuation — 2026-11-08"
    )[2]
    section = section.split("\n## ", 1)[0]
    table = section.partition("| Current post-review short attempt |")[2].split(
        "\n\n", 1
    )[0]
    attempts = []
    for line in table.splitlines():
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) != 5 or not re.fullmatch(r"`proof-[\w-]+`", cells[0]):
            continue
        timings = re.fullmatch(r"(\d+) / (\d+) / (\d+)", cells[2])
        if not timings:
            continue
        result = cells[4]
        if result.startswith("NONPASS:"):
            result = "Failed · " + result.partition(":")[2].strip()
        elif result == "PASS short only":
            result = "Passed · short run only"
        metrics = " / ".join(f"{int(value):,} ms" for value in timings.groups())
        attempts.append(
            (
                cells[0].strip("`"),
                result,
                f"Save / Open / Close p95: {metrics}. Samples: {cells[1]}.",
            )
        )
    return attempts


def journey_event(date, kind, title, result, detail, links):
    return (
        f'<li data-kind="{kind}"><small>{escape(date)}</small>'
        f"<details><summary>{escape(title)} <span>· {escape(result)}</span></summary>"
        f'<p>{escape(detail)}</p><div class="links">{links}</div></details></li>'
    )


def render(root=ROOT, output_dir=None, *, portfolio_only=False, hosted_status=""):
    def url(key):
        path = existing_file(root, SOURCES[key])
        if not path:
            return None
        if output_dir is not None:
            return quote(os.path.relpath(path, output_dir), safe="/")
        return "/source/" + key

    def link(key, label):
        dest = url(key)
        if not dest:
            return f'<span class="missing">{escape(label)} · unavailable here</span>'
        return f'<a class="source" href="{escape(dest)}" target="_blank" rel="noreferrer">{escape(label)} ↗</a>'

    def load_roadmap(slug):
        base = "_bmad-output/"
        source_map = receipt(
            root, f"{base}implementation-artifacts/{slug}-sprint-source-map.json"
        )
        tracker = read(
            root, f"{base}implementation-artifacts/{slug}-sprint-status.yaml"
        )
        headings = read(root, f"{base}planning-artifacts/{slug}-sprint-input.md")
        return roadmap.collect(source_map, tracker, headings)

    leave_epics = load_roadmap("leave")

    def portfolio_roadmap(slug, delivery, activity):
        epics = leave_epics if slug == "leave" else load_roadmap(slug)
        nodes = {}
        planned_ids = set()
        if slug == "leave":
            register = receipt(
                root,
                "_bmad-output/planning-artifacts/whole-product-delivery-register.json",
            )
            entries = register.get("nodes")
            nodes = {
                node["id"]: node
                for node in (entries if isinstance(entries, list) else [])
                if isinstance(node, dict) and isinstance(node.get("id"), str)
            }

            if register.get("status") == "approved-planning-baseline-readiness-pass":
                planned_ids = set(nodes)

        def milestones_for(epic):
            name = "application" if epic is None else f"epic-{epic}"
            path = existing_file(root, f"apps/{slug}/studio-milestones/{name}.json")
            if not path:
                return {}, ""
            observed = lifecycle.owner_snapshot(path, SOURCES, target=(slug, epic))
            if not observed["as_of"]:
                return {}, f"Invalid scope or format in {name}.json."
            return observed["stages"], ""

        if not epics:
            stages, issue = milestones_for(None)
            if stages or issue:
                return {"stages": stages, "issue": issue}
            return {}

        def evidence_for(story_id):
            if slug != "leave":
                return [], ""
            facts, sources = story_evidence.fields(
                story_id, lambda k: read(root, SOURCES[k])
            )
            return facts, " · ".join(link(key, label) for key, label in sources)

        return roadmap.inline_roadmap(
            slug, epics, nodes, evidence_for, planned_ids, delivery, milestones_for, activity
        )

    epics = roadmap.render(leave_epics)
    rows_html = lifecycle.render(
        root,
        SOURCES,
        read,
        receipt,
        existing_file,
        link,
        epics["e1_summary"],
        portfolio_roadmap,
    )
    if hosted_status:
        rows_html += f'<p class="milestone-note">{escape(hosted_status)}</p>'
    if portfolio_only:
        return rows_html

    catalogue = []
    for group, entries in CATALOGUE.items():
        rows = []
        for name in entries:
            detail = (
                '<a href="#overview">Open E1 workspace →</a>'
                if name == "Leave"
                else link(catalogue_id(name), "Owner record")
            )
            rows.append(f"<li><strong>{escape(name)}</strong>{detail}</li>")
        catalogue.append(
            f'<section><h3>{group}</h3><ul class="owners">{"".join(rows)}</ul></section>'
        )

    scenarios = []
    for line in read(root, SOURCES["plan"]).splitlines():
        match = re.match(r"^\| (E1-AC-\d+) \| (.*?) \| (.*?) \| (.*?) \|$", line)
        if match:
            identifier, question, sources, stage = map(escape, match.groups())
            scenarios.append(
                f"<details><summary>{identifier} <span>{question}</span></summary><p>{stage}</p><small>{sources}</small></details>"
            )

    browser = receipt(root, BROWSER + ".json")
    checks = browser.get("checks")
    browser_status = browser.get("status")
    if (
        browser_status in {"passed", "failed", "incomplete"}
        and isinstance(checks, list)
        and all(isinstance(c, str) for c in checks)
    ):
        noun = "check" if len(checks) == 1 else "checks"
        browser_summary = (
            f"{browser_status.capitalize()} · {len(checks)} recorded {noun}"
        )
        browser_checks = "".join(f"<li>{escape(c)}</li>" for c in checks)
    else:
        browser_summary, browser_checks = "Browser receipt unavailable", ""
    test_run = receipt(root, RUN + "reconciliation.json")
    phases = test_run.get("phases")
    run_rows = []
    if isinstance(phases, list):
        for phase in phases:
            if not isinstance(phase, dict) or not all(
                isinstance(phase.get(k), int)
                for k in ("employees", "offers", "acknowledgements")
            ):
                continue
            run_rows.append(
                f"<tr><td>{phase['employees']:,}</td><td>{escape(str(phase.get('phase', '')))}</td><td>{phase['offers']:,}</td><td>{phase['acknowledgements']:,}</td></tr>"
            )
    run_status = {
        "failed": "Failed",
        "passed": "Passed",
        "incomplete": "Incomplete",
    }.get(test_run.get("proof_status"), "Receipt unavailable")
    run_facts = plain(
        read(root, SOURCES["outcome"]).partition("\n\n")[2].split("\n[")[0]
    ).replace("\n", " ")
    editor_record = read(root, SOURCES["editor-evidence"])
    attempts = editor_short_attempts(editor_record)
    journey = []
    if "four medium patch findings were fixed and verified" in editor_record:
        journey.append(
            journey_event(
                "8 Nov 2026 · E1-D2-B",
                "development",
                "Editor review and repair",
                "Four fixes verified",
                "The changes cover keyboard focus, Review recovery, date clearing and a browser evidence gap.",
                '<a href="#work-editor">Inspect strategies and fixes →</a>',
            )
        )
    if browser_summary != "Browser receipt unavailable":
        journey.append(
            journey_event(
                "8 Nov 2026 · E1-D2-B",
                "verification",
                "Browser correctness",
                browser_summary,
                "Post-review run proof-0wqp8A exercised the draft editor.",
                '<a href="#browser-tests">Inspect browser checks →</a>',
            )
        )
    for proof, result, metrics in attempts:
        journey.append(
            journey_event(
                "8 Nov 2026 · E1-D2-B",
                "performance",
                "Short performance regression",
                result,
                f"{proof} · {metrics}",
                link("editor-evidence", "Short workload evidence"),
            )
        )
    if run_facts or run_status != "Receipt unavailable":
        journey.append(
            journey_event(
                "22 Nov 2026 · E1 qualification",
                "performance",
                "Full workload attempt",
                run_status,
                "proof-Vqo8Vp · "
                + (run_facts or "See the phase measurements for this attempt."),
                '<a href="#investigation">Inspect the qualification run →</a>',
            )
        )
    short_results = (
        " → ".join(result for _, result, _ in attempts)
        or "Short workload evidence unavailable"
    )
    captured = []
    for key, label in (("desktop", "Desktop"), ("narrow", "Narrow viewport")):
        dest = url(key)
        if dest:
            captured.append(
                f'<figure><a href="{escape(dest)}" target="_blank" rel="noreferrer"><img loading="lazy" src="{escape(dest)}" alt="{label} capture of the scaffolded Leave editor"></a><figcaption>{label} · November 8 run</figcaption></figure>'
            )
        else:
            captured.append(f"<p>{label} capture unavailable in this checkout.</p>")

    values = {
        "catalogue": "".join(catalogue),
        **epics,
        "delivery_rows": rows_html,
        "delivery_css": (HERE / "lifecycle.css").read_text(),
        "delivery_js": (HERE / "lifecycle.js").read_text(),
        **draft_signals(root),
        **{key: escape(value) for key, value in checkpoint(root).items()},
        "plan_rows": "".join(scenarios) or "<p>Acceptance map unavailable.</p>",
        "browser_result": browser_summary,
        "browser_checks": browser_checks,
        "short_sample": (
            f"{sum(result.startswith('Failed') for _, result, _ in attempts)} of {len(attempts)} recorded short runs missed their target"
            if attempts
            and all(
                result.startswith(("Passed", "Failed")) for _, result, _ in attempts
            )
            else "Short workload sample unavailable"
        ),
        **assurance_views(
            root,
            link,
            {
                "editor-browser": (browser_summary, {}),
                "editor-performance": (short_results, {}),
                "org-mutation": mutation_observation(root),
                "opening-run": (
                    run_status,
                    {"Observation": run_facts} if run_facts else {},
                ),
            },
        ),
        "journey_events": "".join(journey)
        or "<li>No recorded checkpoints available in this checkout.</li>",
        "run_status": run_status,
        "run_facts": escape(run_facts or "Run summary unavailable."),
        "run_rows": "".join(run_rows)
        or '<tr><td colspan="4">Phase measurements unavailable</td></tr>',
        "captures": "".join(captured),
        "run_class": run_status.lower().split()[0],
    }
    labels = {
        "sprint": "Sprint tracker",
        "story-map": "Story and dependency map",
        "draft-quality": "Measured inputs and result",
        "study": "Factory investigation",
        "handoff": "Leave handoff",
        "plan": "Acceptance map",
        "spine": "Architecture overview",
        "autosave": "Leave ADR-0118",
        "revisions": "Platform ADR-0013",
        "employment": "Employment ownership",
        "access": "Access scopes",
        "persistence": "Persistence contract",
        "api-evidence": "API verification",
        "editor-evidence": "Editor verification and review",
        "opening": "Opening criteria",
        "outcome": "Terminal result",
        "attribution": "Investigation notes",
        "charter": "Studio purpose and roadmap",
    }
    values.update(
        {
            "link_" + key.replace("-", "_"): link(key, label)
            for key, label in labels.items()
        }
    )
    return Template((HERE / "studio.html").read_text(encoding="utf-8")).substitute(
        values
    )


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        port = self.server.server_port
        if self.headers.get("Host", "") not in {
            f"127.0.0.1:{port}",
            f"localhost:{port}",
        }:
            self.send_error(403)
            return
        path = urlsplit(self.path).path
        watch = getattr(self.server, "production_watch", None)
        hosted_status = watch.status if watch else ""
        if path == "/":
            body, mime = render(hosted_status=hosted_status).encode(), "text/html; charset=utf-8"
        elif path == "/delivery-rows":
            body, mime = (
                render(portfolio_only=True, hosted_status=hosted_status).encode(),
                "text/html; charset=utf-8",
            )
        elif path == "/checkpoint":
            body = json.dumps(checkpoint(ROOT)).encode()
            mime = "application/json; charset=utf-8"
        elif path.startswith("/source/") and path[8:] in SOURCES:
            file = existing_file(ROOT, SOURCES[path[8:]])
            if not file:
                self.send_error(404)
                return
            body = file.read_bytes()
            mime = "image/png" if file.suffix == ".png" else "text/plain; charset=utf-8"
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--export",
        type=Path,
        metavar="FILE",
        help="write a local HTML snapshot with links into this checkout",
    )
    parser.add_argument("--port", type=int, default=8786)
    parser.add_argument(
        "--github-repository", default=os.environ.get("STUDIO_GITHUB_REPOSITORY"),
        metavar="OWNER/REPO", help="sync recent production workflow results while serving",
    )
    args = parser.parse_args()
    if args.export:
        dest = args.export.resolve()
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(render(output_dir=dest.parent), encoding="utf-8")
        print(dest)
        return
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        watch = None
        if args.github_repository:
            try:
                watch = ProductionWatch(ROOT, args.github_repository)
            except ValueError as error:
                parser.error(str(error))
            server.production_watch = watch
            watch.start()
        print(
            f"Machon Builder Studio at http://127.0.0.1:{server.server_port}",
            flush=True,
        )
        try:
            server.serve_forever()
        finally:
            if watch:
                watch.stop()


if __name__ == "__main__":
    main()
