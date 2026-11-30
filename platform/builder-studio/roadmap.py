"""Present Leave's ordered delivery map with its separately maintained sprint states."""

import re
from collections import defaultdict
from dataclasses import dataclass
from html import escape

import lifecycle
from progress_records import epic_for
from sprint_tracker import tracker_states

STATES = {
    "blocked": "blocked",
    "in-progress": "in progress",
    "review": "in review",
    "ready-for-dev": "ready for development",
    "backlog": "in backlog",
    "done": "done",
    "unknown": "status unknown",
}


@dataclass
class Epic:
    number: int
    title: str
    state: str
    groups: dict

    @property
    def summary(self):
        return " · ".join(
            f"{len(self.groups[key])} {label}"
            for key, label in STATES.items()
            if self.groups.get(key)
        )


def collect(source_map, tracker, projection):
    names = {
        int(n): name.strip()
        for n, name in re.findall(r"^## Epic (\d+): (.+)$", projection, re.MULTILINE)
    }
    states = tracker_states(tracker)
    groups = defaultdict(lambda: defaultdict(list))
    mapped_keys = set()
    rows = source_map.get("rows")
    for row in rows if isinstance(rows, list) else []:
        if not isinstance(row, dict) or not all(
            isinstance(row.get(k), str) and row[k]
            for k in ("tracking_position", "sprint_key", "delivery_id", "title")
        ):
            continue
        if (
            not re.fullmatch(r"[0-9]+\.[0-9]+", row["tracking_position"])
            or row["sprint_key"] in mapped_keys
        ):
            continue
        deps = row.get("dependencies", [])
        if not isinstance(deps, list) or any(not isinstance(d, str) for d in deps):
            continue
        number = int(row["tracking_position"].split(".")[0])
        state = states.get(row["sprint_key"])
        groups[number][state if state in STATES else "unknown"].append(
            {**row, "dependencies": deps}
        )
        mapped_keys.add(row["sprint_key"])
    for key in sorted(states.keys() - mapped_keys):
        m = re.fullmatch(r"(\d+)-(\d+[a-z]?)-.+", key)
        if m:
            state = states[key] if states[key] in STATES else "unknown"
            groups[int(m[1])][state].append(
                {
                    "sprint_key": key,
                    "delivery_id": key,
                    "title": key.split("-", 2)[2].replace("-", " ").capitalize(),
                    "dependencies": [],
                }
            )
    tracked_epics = {
        int(match[1]) for key in states if (match := re.fullmatch(r"epic-(\d+)", key))
    }
    return [
        Epic(
            n,
            names.get(n, "Epic title unavailable"),
            states.get(f"epic-{n}", "unknown"),
            dict(groups[n]),
        )
        for n in sorted(names.keys() | groups.keys() | tracked_epics)
    ]


def render(epics):
    cards = []
    panels = []
    summaries = {}
    ids = {
        row["delivery_id"]
        for epic in epics
        for stories in epic.groups.values()
        for row in stories
    }
    for epic in epics:
        n = epic.number
        title = escape(epic.title)
        by_state = epic.groups
        summaries[n] = epic.summary
        epic_state = STATES.get(epic.state, "status unknown")
        total = sum(map(len, by_state.values()))
        count = f"{total} stories" if total else "Story list unavailable"
        cards.append(
            f'<a href="#epic-{n}" data-epic-link="epic-{n}"><small>E{n} · {epic_state}</small><strong>{title}</strong><span>{count}</span></a>'
        )
        sections = []
        for state, label in STATES.items():
            if not by_state.get(state):
                continue
            stories = []
            for row in by_state[state]:
                story = escape(row["delivery_id"])
                title_text = row["title"].removeprefix(row["delivery_id"] + " — ")
                deps = [
                    f'<a href="#story-{escape(dep)}">{escape(dep)}</a>'
                    if dep in ids
                    else escape(dep)
                    for dep in row["dependencies"]
                ]
                stories.append(
                    f'<li id="story-{story}"><strong>{story}</strong> {escape(title_text)}'
                    + (f"<small>Depends on {' · '.join(deps)}</small>" if deps else "")
                    + "</li>"
                )
            opened = (
                " open"
                if (
                    state in {"in-progress", "ready-for-dev"}
                    or (n == 1 and state == "backlog")
                )
                else ""
            )
            sections.append(
                f'<details{opened}><summary>{len(stories)} {label}</summary><ul class="story-list">{"".join(stories)}</ul></details>'
            )
        panels.append(
            f'<section id="epic-{n}" data-epic-detail hidden><h2>E{n} · {title}</h2>'
            + ("".join(sections) or "<p>Story list unavailable.</p>")
            + "</section>"
        )
    return {
        "epic_cards": "".join(cards)
        or "<p>Leave roadmap unavailable in this checkout.</p>",
        "epic_panels": "".join(panels),
        "e1_summary": summaries.get(1) or "Story states unavailable",
    }


def story_inspector(prefix, story, state, node, observations, source_link, activity=""):
    ident = escape(story["delivery_id"])
    title = escape(story["title"].removeprefix(story["delivery_id"] + " — "))
    facts = []
    if isinstance(node.get("owner"), str):
        facts.append(("Owner", node["owner"]))
    if isinstance(node.get("criteria"), list):
        count = len(node["criteria"])
        facts.append(
            (
                "Acceptance",
                f"{count} planned " + ("criterion" if count == 1 else "criteria"),
            )
        )
    if story["dependencies"]:
        facts.append(("Depends on", " · ".join(story["dependencies"])))
    facts.extend(observations)
    cells = "".join(f"<dt>{escape(k)}</dt><dd>{escape(v)}</dd>" for k, v in facts)
    if not observations and not source_link and not activity:
        cells += "<dt>Verification</dt><dd>No execution evidence indexed for this story.</dd>"
    if source_link:
        cells += f"<dt>Source</dt><dd>{source_link}</dd>"
    return (
        f'<details class="inline-story" id="{prefix}-story-{escape(story["sprint_key"])}">'
        f'<summary><span class="inline-code">{ident}</span><span>{title}</span>'
        f'<span class="story-state {state}">{STATES[state]}</span></summary>'
        f'<dl class="story-facts">{cells}</dl>{activity}</details>'
    )


def epic_development(epic):
    stories = set(epic.groups)
    if epic.state == "blocked":
        return "blocked"
    if epic.state == "done" and stories <= {"done"}:
        return "done"
    if epic.state in {"in-progress", "review"} or stories & {
        "in-progress",
        "review",
        "done",
    }:
        return "active"
    if stories and stories <= {"blocked"}:
        return "blocked"
    if epic.state in {"backlog", "ready-for-dev"}:
        return "todo"
    return "unknown"


def combined_development(states):
    if states == {"done"}:
        return "done"
    if "active" in states or {"done", "todo"} <= states:
        return "active"
    if "blocked" in states:
        return "blocked"
    if states == {"todo"}:
        return "todo"
    return "unknown"


def inline_roadmap(
    slug, epics, nodes, evidence_for, planned_ids, delivery, milestones_for, activity
):
    if not epics:
        return {}
    prefix = "app-" + slug
    lines = []
    summaries = []
    checks = lifecycle.check_items(item for item in activity if "rollout" not in item)
    for epic in epics:
        segments = []
        details = []
        ids = set()
        epic_checks = [item for item in checks if epic_for(item) == epic.number]
        displayed_stories = {
            row["sprint_key"] for rows in epic.groups.values() for row in rows
        }
        has_checks = any(
            item["stage"] == "testing" and item["result"] not in {"skipped", "unknown"}
            and ("story" not in item or item["story"] in displayed_stories)
            for item in epic_checks
        )
        for state, rows in ((s, epic.groups[s]) for s in STATES if s in epic.groups):
            segments.append(f'<i class="{state}" style="flex-grow:{len(rows)}"></i>')
            for row in rows:
                story_id = row["delivery_id"]
                observations, link = evidence_for(story_id)
                ids.add(story_id)
                has_checks |= any(
                    label in {"Checks", "Run time"} for label, _ in observations
                )
                story_activity = lifecycle.observation_details(
                    item for item in epic_checks if item.get("story") == row["sprint_key"]
                )
                details.append(
                    story_inspector(
                        prefix, row, state, nodes.get(story_id, {}), observations, link, story_activity
                    )
                )
        dev = epic_development(epic)
        steps = {"development": {"state": dev, "summary": "Epic and story tracker"}}
        if ids and ids <= planned_ids:
            steps["planning"] = {
                "state": "done",
                "summary": "Approved planning baseline",
            }
        if has_checks:
            steps["testing"] = {
                "state": "partial",
                "summary": "Executed checks for individual stories",
            }
        elif dev == "todo":
            steps["testing"] = {
                "state": "todo",
                "summary": "Implementation is in the backlog",
            }
        reported, issue = milestones_for(epic.number)
        steps.update(
            {
                key: item
                for key, item in reported.items()
                if key != "development" or dev == "unknown"
            }
        )
        summaries.append(steps)
        pilot_link = ""
        if delivery.get("epic") == epic.number and delivery["stages"]:
            _, result = lifecycle.progress(delivery["stages"])
            pilot_link = (
                f'<button type="button" data-open-timeline="{prefix}-tab-timeline">'
                f"{escape(delivery['scope'])} · {escape(result)} ↗</button>"
            )
        rollout_ids = dict.fromkeys(
            item["rollout"] for item in activity
            if item.get("epic") == epic.number and "rollout" in item
        )
        for rollout in rollout_ids:
            pilot_link += (
                f'<button type="button" data-open-timeline="{prefix}-tab-timeline" '
                f'data-rollout="{prefix}-rollout-{escape(rollout)}">{escape(rollout)} ↗</button>'
            )
        epic_activity = lifecycle.scoped_observations(
            item for item in epic_checks if item.get("story") not in displayed_stories
        )
        warning = (
            f'<small class="milestone-note">{escape(issue)}</small>' if issue else ""
        )
        strip = lifecycle.stage_track(
            f"{prefix}-epic-{epic.number}", steps, inline=True
        )
        lines.append(
            f'<details class="inline-epic" id="{prefix}-epic-{epic.number}">'
            f'<summary><span class="inline-code">E{epic.number}</span>'
            f'<span class="epic-name"><strong>{escape(epic.title)}</strong><small>{STATES.get(epic.state, "status unknown")}</small></span>'
            f'<span class="epic-counts"><span class="epic-strip" aria-hidden="true">{"".join(segments)}</span>'
            f"<small>{epic.summary or 'Story counts unavailable'}</small></span></summary>"
            f'<div class="epic-milestones" aria-label="E{epic.number} lifecycle">{strip}{pilot_link}{warning}</div>'
            f'{epic_activity}<div class="inline-stories">{"".join(details) or "Story list unavailable."}</div></details>'
        )
    active = sum(epic.state == "in-progress" for epic in epics)
    known = all(epic.state in STATES and epic.state != "unknown" for epic in epics)
    count = len(epics)
    noun = "epic" if count == 1 else "epics"
    caption = (
        f"{active} of {count} {noun} in progress" if known else f"{count} {noun}"
    )
    app_steps = {}
    dev_states = {steps["development"]["state"] for steps in summaries}
    app_steps["development"] = {
        "state": combined_development(dev_states),
        "summary": "Across the tracked epics",
    }
    if all(steps.get("planning", {}).get("state") == "done" for steps in summaries):
        app_steps["planning"] = {
            "state": "done",
            "summary": "Planning recorded for every tracked epic",
        }
    if any(
        steps.get("testing", {}).get("state") in {"partial", "active", "done"}
        for steps in summaries
    ) or any(
        epic_for(item) is None and item["stage"] == "testing"
        and item["result"] not in {"skipped", "unknown"} for item in checks
    ):
        app_steps["testing"] = {
            "state": "partial",
            "summary": "Testing recorded within the roadmap",
        }
    elif dev_states == {"todo"}:
        app_steps["testing"] = {"state": "todo"}
    reported, issue = milestones_for(None)
    app_steps.update(
        {
            key: item
            for key, item in reported.items()
            if key != "development" or app_steps[key]["state"] == "unknown"
        }
    )
    if issue:
        lines.insert(0, f'<p class="milestone-note">{escape(issue)}</p>')
    return {
        "count": count,
        "epic_numbers": {epic.number for epic in epics},
        "caption": caption,
        "rows": "".join(lines),
        "stages": app_steps,
    }
