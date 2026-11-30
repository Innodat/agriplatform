"""Render a compact, read-only timeline of observed application delivery scopes."""

import json
import re
from datetime import date, datetime
from heapq import heappop, heappush
from html import escape

import delivery_evidence as evidence
import progress_records

STAGES = {
    "planning": "Planning",
    "development": "Development",
    "testing": "Testing",
    "release": "Release",
    "production": "Verify production",
}
STATES = {
    "done": "Complete",
    "active": "In progress",
    "todo": "To do",
    "partial": "Partial evidence",
    "blocked": "Blocked",
    "unknown": "Unreported",
}
SYMBOL = {
    "done": "✓",
    "active": "•",
    "todo": "",
    "blocked": "!",
    "unknown": "–",
    "partial": "◐",
}
APP_ORDER = [
    "kdg-capture",
    "leave",
    "pts",
    "scribeswell",
    "reference",
    "expense",
    "wsa-finance",
]


def interval(start, finish):
    try:
        a, b = [
            datetime.fromisoformat(value.replace("Z", "+00:00"))
            for value in (start, finish)
        ]
        if a.utcoffset() is not None and b.utcoffset() is not None and b >= a:
            return (b - a).total_seconds()
    except (ValueError, AttributeError, TypeError, OverflowError):
        pass
    return None


def duration(seconds):
    if type(seconds) not in (int, float) or not 0 <= seconds <= 31557600000:
        return ""
    if seconds < 60:
        return f"{seconds:.2f}".rstrip("0").rstrip(".") + "s"
    minutes, secs = divmod(round(seconds), 60)
    hours, mins = divmod(minutes, 60)
    if hours:
        return f"{hours}h {mins:02}m"
    return f"{minutes}m {secs:02}s"


def owner_snapshot(path, sources, *, target=None):
    """Accept a versioned, owner-written snapshot. Only named display fields cross into HTML."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if (
            type(data["version"]) is not int
            or data["version"] != 1
            or not isinstance(data["stages"], dict)
        ):
            raise ValueError
        if target is not None:
            app, epic = target
            level = "application" if epic is None else "epic"
            if (
                data.get("application") != app
                or data.get("scope_level") != level
                or data.get("epic") != epic
            ):
                raise ValueError
        as_of = data["as_of"]
        if interval(as_of, as_of) is None:
            date.fromisoformat(as_of)
        if (
            not isinstance(data["scope"], str)
            or not data["scope"].strip()
            or not isinstance(data.get("next_action", ""), str)
        ):
            raise ValueError
        steps = {}
        for key, item in data["stages"].items():
            if (
                key not in STAGES
                or not isinstance(item, dict)
                or item.get("state") not in STATES
            ):
                raise ValueError
            if not isinstance(item.get("summary"), str) or not item["summary"].strip():
                raise ValueError
            accepted = {
                field: item[field]
                for field in (
                    "state",
                    "summary",
                    "technique",
                    "signal",
                    "source",
                    "started_at",
                    "finished_at",
                )
                if field in item
            }
            if any(not isinstance(value, str) for value in accepted.values()):
                raise ValueError
            if "source" in accepted and accepted["source"] not in sources:
                raise ValueError
            if (
                "finished_at" in accepted
                and interval(accepted.get("started_at"), accepted["finished_at"])
                is None
            ):
                raise ValueError
            if "started_at" in accepted and "finished_at" not in accepted:
                start = accepted["started_at"]
                if interval(start, start) is None:
                    raise ValueError
                if (
                    accepted["state"] in {"active", "blocked"}
                    and interval(start, as_of) is not None
                ):
                    accepted.update(
                        seconds=interval(start, as_of), timing_label="To checkpoint"
                    )
            steps[key] = accepted
        record = evidence.snapshot(
            data["scope"], data["as_of"], data.get("next_action", ""), steps
        )
        if "epic" in data:
            if type(data["epic"]) is not int or data["epic"] < 1:
                raise ValueError
            record["epic"] = data["epic"]
        return record
    except (OSError, ValueError, KeyError, TypeError):
        return evidence.snapshot(
            "Invalid delivery record",
            "",
            "Check the application's studio-delivery.json.",
            {},
        )


def dot(state):
    return f'<i class="stage-dot {state}" aria-hidden="true">{SYMBOL[state]}</i>'


def stage_track(scope_id, steps, *, inline=False):
    slots = []
    for key, label in STAGES.items():
        step = steps.get(key, {})
        state = step.get("state", "unknown")
        meaning = f"{label} · {STATES[state]}"
        detail = step.get("summary")
        if detail:
            meaning += " · " + detail
        readable = f'<span class="phase-label">{label}</span>' if inline else ""
        slots.append(
            f'<span class="slot {state}" data-stage-state="{state}" title="{escape(meaning)}">'
            f'{dot(state)}{readable}<span class="sr-only">{escape(meaning)}</span></span>'
        )
    style = "epic-track" if inline else "track"
    return (
        f'<span class="{style}" data-stage-scope="{scope_id}">{"".join(slots)}</span>'
    )


def roadmap_status(steps):
    states = {key: item["state"] for key, item in steps.items()}
    if "blocked" in states.values():
        return "blocked", "Blocked"
    if states.get("development") == "active":
        return "active", "In development"
    for key, label in (
        ("production", "Verifying production"),
        ("release", "Releasing"),
        ("testing", "In testing"),
        ("planning", "In planning"),
    ):
        if states.get(key) == "active":
            return "active", label
    if states.get("production") == "done":
        return "verified", "Verified"
    if states.get("release") == "done":
        return "pending", "Released"
    if states.get("development") == "done":
        return "pending", "Development complete"
    if states.get("development") == "todo" or states.get("planning") == "done":
        return "pending", "Planned"
    return "unknown", "Partial record" if "partial" in states.values() else "Unreported"


def progress(steps):
    states = [steps.get(key, {}).get("state", "unknown") for key in STAGES]
    if "blocked" in states:
        return "blocked", "Blocked"
    if "active" in states:
        return "active", "In progress"
    if steps.get("production", {}).get("state") == "done":
        return "verified", "Verified"
    if "todo" in states:
        return "pending", "Queued"
    return "unknown", "Partial record" if {"done", "partial"}.intersection(
        states
    ) else "Unreported"


OBSERVATION_RESULTS = {
    "passed": "Passed", "failed": "Failed", "running": "Started · outcome pending",
    "cancelled": "Cancelled", "skipped": "Skipped", "unknown": "Outcome unreported",
}
OBSERVATION_SOURCES = {"local": "Local command", "github-actions": "GitHub Actions"}
CHECK_NAMES = {
    "public-readback": "Public frontend and shared API readback",
    "authenticated-readback": "Authenticated app verification",
    "public-gateway-readback": "Public gateway readback",
    "public-pilot-readback": "Public pilot frontend and API readback",
}


def operation_name(value):
    return CHECK_NAMES.get(value, re.sub(r"[-_]+", " ", value).capitalize())


def observation_details(items):
    checks = {}
    for item in items:
        key = (item["stage"], item["check"], item["source"])
        checks.setdefault(key, []).append(item)

    rows = []
    skipped = {"skipped", "unknown"}
    for (stage, check, source), attempts in checks.items():
        attempts = [a for a in attempts if a["result"] not in skipped]
        if not attempts:
            continue
        retries = 0
        lines = []
        finishes = []
        last_finish = None
        last_failed = False
        first_runner_attempt = None
        for position, attempt in enumerate(attempts):
            start = progress_records.timestamp(attempt["started_at"])
            while finishes and finishes[0][0] <= start:
                end, failed = heappop(finishes)
                last_failed = failed or (end == last_finish and last_failed)
                last_finish = end
            runner_attempt = attempt.get("runner_attempt")
            runner_retry = False
            if runner_attempt is not None:
                if first_runner_attempt is None:
                    first_runner_attempt = runner_attempt
                runner_retry = runner_attempt > first_runner_attempt
                first_runner_attempt = min(first_runner_attempt, runner_attempt)
            retries += bool(last_failed or runner_retry)
            if attempt.get("finished_at"):
                heappush(finishes, (progress_records.timestamp(attempt["finished_at"]),
                                    attempt["result"] in {"failed", "cancelled"}))
            elapsed = duration(attempt.get("elapsed_seconds")) or duration(
                interval(attempt["started_at"], attempt.get("finished_at"))
            )
            lines.append(
                f'<li>Attempt {position + 1} · {OBSERVATION_RESULTS[attempt["result"]]}'
                f'<small>{elapsed or "Elapsed unreported"} · {escape(attempt["started_at"])}'
                f'{f" · runner attempt {runner_attempt}" if runner_attempt else ""}</small></li>'
            )
        count = len(attempts)
        attempt_text = "1 attempt" if count == 1 else f"{count} attempts"
        retry_text = "1 retry" if retries == 1 else f"{retries} retries"
        rows.append(
            f'<div class="observation-check"><strong>{escape(operation_name(check))} · '
            f'{attempt_text} · {retry_text}</strong> <small>{STAGES[stage]} · '
            f'{OBSERVATION_SOURCES[source]}</small><ul>{"".join(lines)}</ul></div>'
        )
    return "".join(rows)


def scoped_observations(items):
    checks = {}
    for item in items:
        key = (item.get("story"), item.get("epic"))
        checks.setdefault(key, []).append(item)
    panels = []
    for (story, epic), attempts in checks.items():
        activity = observation_details(attempts)
        if not activity:
            continue
        caption = f"Story {story} checks" if story else f"Epic {epic} checks"
        panels.append(
            f'<section class="delivery-inspect observation-panel"><h4>{escape(caption)}</h4>'
            + activity + "</section>"
        )
    return "".join(panels)


def check_items(items):
    return [item for item in items if item["kind"] == "attempt"]


def rollout_steps(items):
    latest = {(item["stage"], item["check"], item["source"]): item for item in items
              if item["result"] not in {"skipped", "unknown"}}
    steps = {}
    last_release = max(
        (progress_records.timestamp(item.get("finished_at", item["started_at"]))
         for item in latest.values() if item["stage"] == "release"),
        default=None,
    )
    for stage in progress_records.STAGES:
        scoped = [item for item in latest.values() if item["stage"] == stage]
        if stage == "production" and last_release is not None:
            scoped = [item for item in scoped
                      if progress_records.timestamp(item["started_at"]) >= last_release]
        results = {item["result"] for item in scoped}
        if not results:
            continue
        if "running" in results:
            state = "active"
        elif results & {"failed", "cancelled"}:
            state = "blocked"
        else:
            state = "partial" if stage == "testing" else "done"
        labels = ", ".join(operation_name(item["check"]) for item in scoped)
        steps[stage] = {"state": state, "summary": labels}
    return steps


def rollouts_view(slug, items):
    rollouts = {}
    for item in items:
        if "rollout" in item:
            rollouts.setdefault(item["rollout"], []).append(item)
    rows = []
    for rollout, entries in reversed(list(rollouts.items())):
        checks = check_items(entries)
        gate_rows = []
        for gate in (item for item in entries if item["kind"] == "gate"):
            elapsed = duration(interval(gate["started_at"], gate.get("finished_at")))
            status = f"{elapsed} · granted" if elapsed else "Awaiting grant"
            gate_rows.append(
                f'<li>{escape(operation_name(gate["gate"]))} · {status}</li>'
            )
        gates = (
            f'<div class="observation-check"><strong>Approval wait</strong><ul>{"".join(gate_rows)}</ul></div>'
            if gate_rows else ""
        )
        marker = escape(rollout)
        epics = sorted({item["epic"] for item in entries if "epic" in item})
        association = f' · {", ".join(f"E{epic}" for epic in epics)}' if epics else ""
        rows.append(
            f'<details class="delivery-inspect observation-panel" id="app-{slug}-rollout-{marker}">'
            f'<summary><strong>{marker}</strong>{association}</summary>'
            f'{stage_track(f"app-{slug}-rollout-{marker}", rollout_steps(checks), inline=True)}'
            f'{observation_details(checks)}{gates}</details>'
        )
    if rows:
        return '<div class="command-observations"><h4>Recorded rollouts</h4>' + "".join(rows) + "</div>"
    return ""


def app_view(slug, record, link, epic_summary, roadmap, activity):
    app_name = evidence.NAMES.get(slug, re.sub(r"[-_]+", " ", slug).title())
    initials = {"kdg-capture": "KD", "wsa-finance": "WF", "pts": "Pt"}.get(
        slug, app_name[:2]
    )
    steps = record["stages"]
    group, status = progress(steps)
    badge = f'<span class="delivery-badge {group}">{status}</span>'
    details = []
    for key, label in STAGES.items():
        item = steps.get(key, {})
        state = item.get("state", "unknown")
        summary = escape(
            item.get("summary", "Stage evidence unavailable for this delivery.")
        )
        technique = escape(item.get("technique", ""))
        signal = escape(item.get("signal", ""))
        more = []
        if technique:
            more.append(f'<span class="method">{technique}</span>')
        if item.get("source"):
            more.append(link(item["source"], "Evidence"))
        if record.get("pilot") and key == "development" and epic_summary:
            more.append(
                f'<a href="#epic-1">E1 stories</a><span>{escape(epic_summary)}</span>'
            )
        if record.get("pilot") and key == "testing":
            more.append('<a href="#verification">Inspect checks</a>')
        if signal:
            summary += f'<div class="run-note"><b>Run note</b> {signal}</div>'
        elapsed = duration(item.get("seconds")) or duration(
            interval(item.get("started_at"), item.get("finished_at"))
        )
        timing_note = (
            escape(item.get("timing_label", "Stage elapsed"))
            if elapsed
            else "Unmeasured"
        )
        details.append(
            f'<li class="step-detail"><div class="step-name">{dot(state)}<div><b>{label}</b><small>{STATES[state]}</small></div></div>'
            f'<div class="step-work">{summary}<div class="step-meta">{"".join(more)}</div></div>'
            f'<div class="step-time"><b>{elapsed or "—"}</b><small>{timing_note}</small></div></li>'
        )
    foot = ""
    if record.get("next_action"):
        foot += f"<p><b>Next</b>{escape(record['next_action'])}</p>"
    if record.get("span"):
        span = duration(interval(*record["span"]))
        if span:
            foot += f"<p><b>Observed span</b>{span} from image publication start to hosted readback. Wait time is unclassified.</p>"
    if record.get("update"):
        foot = (
            "<p><b>Later handoff</b>"
            + escape(record["update"])
            + " · "
            + escape(record.get("latest_note", ""))
            + " "
            + link("handoff" if slug == "leave" else "kdg-handoff", "Open record")
            + "</p>"
            + foot
        )
        badge = f'<span class="delivery-badge {group}">{status} · Update</span>'
    scope = escape(record["scope"])
    date_text = (
        "Recorded " + escape(record["as_of"])
        if record.get("as_of")
        else "Date unrecorded"
    )
    timeline = (
        f'<section class="delivery-inspect" aria-label="{escape(app_name)} stage details">'
        f'<div class="inspect-head"><strong>{scope}</strong><span>{date_text}</span></div>'
        f'<ol>{"".join(details)}</ol><div class="step-foot">{foot}</div></section>'
    )
    subtitle = scope
    header_steps = steps
    app_checks = check_items(
        item for item in activity if not {"story", "epic", "rollout"} & item.keys()
    )
    app_observations = observation_details(app_checks)
    if app_observations:
        timeline += (
            '<section class="delivery-inspect observation-panel"><h4>Application checks</h4>'
            + app_observations + "</section>"
        )
    timeline += scoped_observations(
        item for item in check_items(activity)
        if "rollout" not in item and (epic := progress_records.epic_for(item)) is not None
        and epic not in roadmap.get("epic_numbers", ())
    )
    timeline += rollouts_view(slug, activity)
    contents = timeline
    if "count" in roadmap:
        timeline_name = "Pilot timeline" if record.get("pilot") else "Delivery timeline"
        header_steps = roadmap["stages"]
        group, status = roadmap_status(header_steps)
        badge = f'<span class="delivery-badge {group}">{status}</span>'
        subtitle = (
            f'<span class="narrow-roadmap-status">{status} · </span>'
            + roadmap["caption"]
        )
        tabs = []
        panels = []
        for view, label, content in (
            ("epics", f"Epics ({roadmap['count']})", roadmap["rows"]),
            ("timeline", timeline_name, timeline),
        ):
            tab = f"app-{slug}-tab-{view}"
            panel = f"app-{slug}-panel-{view}"
            selected = view == "epics"
            tabs.append(
                f'<button type="button" role="tab" id="{tab}" data-app-view="{view}" aria-controls="{panel}" '
                f'aria-selected="{str(selected).lower()}" tabindex="{0 if selected else -1}">{label}</button>'
            )
            hidden = "" if selected else " hidden"
            panels.append(
                f'<div id="{panel}" role="tabpanel" aria-labelledby="{tab}"{hidden}>{content}</div>'
            )
        contents = (
            f'<div class="app-inspector"><div role="tablist" aria-label="{escape(app_name)} views">'
            + "".join(tabs)
            + "</div>"
            + "".join(panels)
            + "</div>"
        )
    elif roadmap.get("stages") or roadmap.get("issue"):
        header_steps = roadmap["stages"]
        group, status = roadmap_status(header_steps)
        badge = f'<span class="delivery-badge {group}">{status}</span>'
        subtitle = "Application milestones"
        if roadmap.get("issue"):
            contents += f'<p class="milestone-note">{escape(roadmap["issue"])}</p>'
    elif app_observations and not steps:
        header_steps = {
            "testing": {"state": "partial", "summary": "Individual checks recorded"}
        } if any(item["stage"] == "testing" for item in app_checks) else {}
        group, status = roadmap_status(header_steps)
        badge = f'<span class="delivery-badge {group}">{status}</span>'
        subtitle = "Application checks"
    elif record.get("epic"):
        # The source can identify a limited delivery even in a partial checkout.
        header_steps = {}
        group = "unknown"
        badge = '<span class="delivery-badge unknown">Unreported</span>'
        subtitle = "Roadmap unavailable"
    return (
        f'<details class="delivery-app" id="app-{slug}" data-group="{group}" data-name="{escape(app_name.lower())}">'
        f'<summary class="delivery-line"><span class="app-identity"><i class="disclosure"></i>'
        f'<i class="monogram app-{slug}">{escape(initials)}</i><span><strong>{escape(app_name)}</strong><small>{subtitle}</small></span></span>'
        f"{stage_track('app-' + slug, header_steps)}{badge}</summary>{contents}</details>"
    )


def render(
    root, sources, read, receipt, existing_file, link, epic_summary, roadmap_for
):
    apps = root / "apps"
    if not apps.is_dir():
        return '<p class="empty-deliveries">No application directories in this checkout.</p>'
    slugs = {
        p.name
        for p in apps.iterdir()
        if p.is_dir()
        and not p.is_symlink()
        and progress_records.APP.fullmatch(p.name)
    }
    rows = []

    def source(key):
        return read(root, sources[key])

    def document(key):
        return receipt(root, sources[key])

    def private_receipt(proof, name):
        return evidence.bound_pts_receipt(root, proof, name, existing_file)

    for slug in sorted(
        slugs,
        key=lambda s: (APP_ORDER.index(s) if s in APP_ORDER else len(APP_ORDER), s),
    ):
        path = existing_file(root, f"apps/{slug}/studio-delivery.json")
        try:
            snapshot = progress_records.read_snapshot(path) if path else {}
        except (OSError, ValueError, KeyError, TypeError):
            snapshot = {}
        if path and not (snapshot.get("observations_only") is True and not snapshot["stages"]):
            record = owner_snapshot(path, sources)
        else:
            try:
                record = evidence.historical(slug, source, document, private_receipt)
            except (AttributeError, KeyError, ValueError, TypeError, OSError):
                record = evidence.snapshot(
                    "Unreadable evidence", "", "Inspect the owner delivery record.", {}
                )
        activity = progress_records.load(root, slug)
        rows.append(
            app_view(slug, record, link, epic_summary, roadmap_for(slug, record, activity), activity)
        )
    return (
        "".join(rows)
        or '<p class="empty-deliveries">No applications in this checkout.</p>'
    )
