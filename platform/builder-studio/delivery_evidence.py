"""Project selected observations from existing delivery records into Studio stages."""

import hashlib
import json
import re

SOURCES = {
    "kdg-handoff": "apps/kdg-capture/docs/next-session.md",
    "leave-return": "apps/leave/docs/testing/e1-d5-evidence.md",
    "pts-candidate": "apps/pts/docs/READER_RELEASE_CANDIDATE.md",
    "pts-publication": "apps/pts/docs/evidence/reader-cache-publication-20261105.json",
    "reader-candidate": "apps/scribeswell/docs/evidence/ui-release-candidate-20261104.json",
    "reader-publication": "apps/scribeswell/docs/evidence/ui-release-publication-20261104.json",
    "reader-plan": "_bmad-output/implementation-artifacts/spec-scribeswell-ui-release-candidate.md",
    "reference-proof": "apps/leave/docs/testing/evidence/e1-ref-20261029.json",
    "field-journal": "apps/wsa-finance/docs/features.md",
}

NAMES = {"pts": "PtS", "kdg-capture": "KDG Capture", "wsa-finance": "WSA Finance"}


def stage(state, summary, technique="", source="", signal="", **timing):
    return dict(
        state=state,
        summary=summary,
        technique=technique,
        source=source,
        signal=signal,
        **timing,
    )


def snapshot(scope, date, action, stages):
    return {"scope": scope, "as_of": date, "next_action": action, "stages": stages}


def handoff_update(record, text, heading):
    """Flag a newer owner entry without deriving delivery state from its title."""
    latest = next(
        (line[3:] for line in text.splitlines() if line.startswith("## ")), ""
    )
    if latest and not latest.startswith(heading):
        record["update"] = latest
        body = text.partition("## " + latest)[2].strip().split("\n\n", 1)[0]
        record["latest_note"] = (
            " ".join(body.split()) if body and not body.startswith(("#", "[")) else ""
        )
        record["next_action"] = ""
    return record


def leave_pilot(source):
    steps = {}
    handoff = source("handoff")
    local = " ".join(source("leave-return").split())
    if "accepted 2026-10-05 saved-draft return contract" in local:
        steps["planning"] = stage(
            "done",
            "Scoped organization entry and recovery of saved drafts after sign-in.",
            "Acceptance mapping",
            "leave-return",
        )
    if "The first maintained Chromium repair passed the same journey" in local:
        steps["development"] = stage(
            "done",
            "Implemented same-account draft recovery and verified the lost-response case.",
            "Acceptance-first development",
            "leave-return",
        )
    if "The full run passed 228 tests" in local:
        steps["testing"] = stage(
            "done",
            "45 focused API tests and 228 full-suite tests passed for draft return.",
            "API regression · Chromium",
            "leave-return",
            "First full run stopped at three socket-dependent fixtures. The rerun passed.",
        )
    if "## Production backend cutover completed" in handoff:
        steps["release"] = (
            stage(
                "done",
                "Activated the backend, published the Worker and enabled the restricted pilot.",
                "Journaled cutover",
                "handoff",
                "Cutover timed out during serving checks. Resume repeated those checks only.",
            )
            if "## Leave Worker and custom domain verified" in handoff
            and "## Sagelift admission enabled" in handoff
            else stage(
                "active",
                "Backend cutover completed. Pilot publication is unconfirmed.",
                "Journaled cutover",
                "handoff",
            )
        )
    if "The restricted production pilot rollout is complete." in " ".join(
        handoff.split()
    ):
        steps["production"] = stage(
            "done",
            "Hosted Microsoft sign-in returned the approved organization and Directory listed Leave.",
            "Signed-in browser readback",
            "handoff",
        )
    rehearsal = re.search(
        r"The approved gateway-first rehearsal completed in ([0-9.]+) seconds",
        handoff,
    )
    if rehearsal and "release" in steps:
        steps["release"].update(
            seconds=float(rehearsal[1]), timing_label="Local rehearsal"
        )
    record = snapshot(
        "Sagelift restricted pilot",
        "2026-11-29" if "production" in steps else "",
        "Follow up on physical devices, assistive checks and hosted draft re-authentication."
        if "production" in steps
        else "",
        steps,
    )
    record["epic"] = 1
    record["pilot"] = True
    return handoff_update(
        record, handoff, "Sagelift hosted sign-in and Directory listing verified"
    )


def kdg_rollout(source):
    steps = {}
    handoff = source("kdg-handoff")
    if "## First public KDG cutover packet prepared" in handoff:
        steps["planning"] = stage(
            "done",
            "Prepared the public gateway cutover and recovery sequence.",
            "Release rehearsal",
            "kdg-handoff",
        )
    if "## Immutable KDG web and API packages verified locally" in handoff:
        steps["development"] = stage(
            "done",
            "Packaged immutable web and API images for the pilot.",
            "Isolated image build",
            "kdg-handoff",
        )
    if "## Guarded gateway drain runner qualified in isolation" in handoff:
        steps["testing"] = stage(
            "active",
            "The isolated drain preserved a 37-second response and refused fresh connections. Integrated restoration still needs verification.",
            "Fault injection · gateway drain",
            "kdg-handoff",
        )
    if "## KDG upstreams staged privately in production" in handoff:
        steps["release"] = stage(
            "active",
            "API and web staged privately. Public gateway activation is outstanding.",
            "Private staging",
            "kdg-handoff",
        )
        steps["production"] = stage(
            "todo",
            "Check the public route and pilot journey after cutover.",
            source="kdg-handoff",
        )
    heading = "Guarded gateway drain runner qualified in isolation"
    action = (
        "Verify the full activation and restoration sequence against the current shared gateway."
        if "testing" in steps
        else ""
    )
    integrated = "Integrated gateway rehearsal and shared release gap"
    if "## " + integrated in handoff:
        heading = integrated
        steps["testing"] = stage(
            "done",
            "Three isolated restorations recovered the prior release and removed the ingress fence.",
            "Fault injection · gateway recovery",
            "kdg-handoff",
        )
        steps["release"] = stage(
            "blocked",
            "The ordinary release profile omits People from the running service set.",
            "Predecessor compatibility",
            "kdg-handoff",
        )
        action = "Bind the public gateway cutover to the exact running services and verify compatibility."
        if "For an earlier gateway-only KDG launch" in handoff:
            action = "Verify the gateway-only host guard and current release compatibility. Platform Deployment owns the shared release repair."
    record = snapshot(
        "First public gateway rollout",
        "2026-11-30" if "## " + heading in handoff else "",
        action,
        steps,
    )
    return handoff_update(record, handoff, heading)


def pts_reader(source, document, private_receipt):
    steps = {}
    evidence = document("pts-publication")
    plan = source("pts-candidate")
    if "## Exact candidate and target" in plan:
        steps["planning"] = stage(
            "done",
            "Bound the reader cache change to a frontend, an API image and a recovery target.",
            "Scoped release plan",
            "pts-candidate",
        )
    if "pts_runtime_verified" in plan:
        steps["development"] = stage(
            "done",
            "Built the reader layout and packaged the conditional-cache API.",
            "Immutable image",
            "pts-candidate",
        )
    checks = evidence.get("verification", {}).get("isolated_candidate_tests", {})
    if checks:
        steps["testing"] = stage(
            "done",
            f"{checks['browser']} browser tests, {checks['api_cache_and_runtime_inventory']} API/runtime checks and {checks['cache_helper']} helper checks.",
            "Compiled browser · API probes",
            "pts-publication",
        )
    if evidence.get("status") == "deployed-and-public-boundaries-verified":
        steps["release"] = stage(
            "done",
            "Published the API and reader frontend and updated the gateway.",
            "Staged activation",
            "pts-publication",
        )
        steps["production"] = stage(
            "done",
            "Desktop and mobile public checks passed. Live signed-in cache timing remains unmeasured.",
            "Hosted browser checks",
            "pts-publication",
        )
    record = snapshot(
        "Reader cache and layout", evidence.get("observed_at", "")[:10], "", steps
    )
    if "testing" in steps:
        browser = private_receipt(evidence, "candidate-tests.json").get("browser", {})
        if browser.get("exit_code") == 0:
            steps["testing"].update(
                seconds=browser.get("seconds"), timing_label="Browser suite"
            )
    image = private_receipt(evidence, "image-publication.json")
    if (
        "release" in steps
        and image.get("status") == "published-and-immutable-config-verified"
    ):
        steps["release"].update(
            started_at=image.get("started_at"),
            finished_at=image.get("finished_at"),
            timing_label="Image publication",
        )
        record["span"] = [image.get("started_at"), evidence.get("observed_at")]
    return record


def public_reader(source, document):
    steps = {}
    candidate = document("reader-candidate")
    published = document("reader-publication")
    if "Verify built desktop/mobile UI" in source("reader-plan"):
        steps["planning"] = stage(
            "done",
            "Scoped the public reader update with PtS asset compatibility.",
            "Compatibility plan",
            "reader-plan",
        )
    build = candidate.get("build_variants", {}).get("primary", {})
    if build.get("verifier_passed") is True:
        steps["development"] = stage(
            "done",
            "Built the primary reader artifact and checked its identity.",
            "Artifact verification",
            "reader-candidate",
            seconds=build.get("seconds"),
            timing_label="Primary build",
        )
    suite = candidate.get("compiled_primary_browser", {})
    if suite.get("unexpected") == 0 and suite.get("passed", 0) > 0:
        steps["testing"] = stage(
            "done",
            f"{suite['passed']} compiled browser checks passed, {suite['skipped']} skipped.",
            "Browser integration",
            "reader-candidate",
            seconds=suite.get("seconds"),
            timing_label="Browser suite",
        )
    if published.get("publication", {}).get("status") == "published":
        steps["release"] = stage(
            "done",
            "Published the reviewed reader frontend to the existing site.",
            "Static publication",
            "reader-publication",
        )
    if published.get("live_verification", {}).get("complete") is True:
        retries = len(published.get("retained_probe_attempts", []))
        steps["production"] = stage(
            "done",
            "Hosted reader routes, assets and public browser behavior verified.",
            "Hosted readback",
            "reader-publication",
            f"{retries} earlier probe attempts retained. Expectations for Hebrew text and layout were corrected."
            if retries == 2
            else "",
        )
    return snapshot(
        "Public reader UI release", published.get("recorded_at", "")[:10], "", steps
    )


def reference_workflow(document):
    steps = {}
    result = document("reference-proof")
    if result.get("delivery") == "E1-REF" and result.get("status") == "done":
        steps["planning"] = stage(
            "done",
            "Bound the internal reference app to sign-in, organization selection, create and read.",
            "Reference profile",
            "owner-reference",
        )
        steps["development"] = stage(
            "done",
            "Verified maintained and freshly generated applications.",
            "Scaffold regeneration",
            "reference-proof",
        )
        native = result["native"]
        steps["testing"] = stage(
            "done",
            f"{native['checks']} native checks. Browser checks per target: "
            + ", ".join(map(str, native["browser_checks_per_target"]))
            + ".",
            "Native integration · recovery",
            "reference-proof",
            "Three independent reviews found seven root causes, all repaired."
            if result.get("review", {}).get("repaired") == 7
            else "",
        )
        steps["release"] = stage(
            "todo",
            "Select and prepare the hosted verification target.",
            source="owner-reference",
        )
        steps["production"] = stage(
            "todo",
            "Exercise authenticated create and read on the hosted target.",
            source="owner-reference",
        )
    return snapshot(
        "Authenticated reference workflow",
        result.get("date", ""),
        "Prepare the hosted target for E1-VERIFY." if steps else "",
        steps,
    )


def historical(slug, source, document, private_receipt):
    steps = {}
    if slug == "leave":
        return leave_pilot(source)
    if slug == "kdg-capture":
        return kdg_rollout(source)
    if slug == "pts":
        return pts_reader(source, document, private_receipt)
    if slug == "scribeswell":
        return public_reader(source, document)
    if slug == "reference":
        return reference_workflow(document)
    if slug == "expense" and "Continue Expense planning" in source("owner-expense"):
        steps["planning"] = stage(
            "active",
            "Characterize existing React Native and web receipt workflows and agree acceptance criteria.",
            "Characterization",
            "owner-expense",
        )
        return snapshot(
            "Receipt app continuation",
            "",
            "Establish owner requirements and acceptance for the next change.",
            steps,
        )
    if slug == "wsa-finance" and "## Pilot acceptance" in source("field-journal"):
        steps["planning"] = stage(
            "active",
            "Define offline monthly journals, batch capture and the Finance workbook export.",
            "Field pilot design",
            "field-journal",
        )
        for key, item in [
            ("development", "Implement the pilot workflow."),
            (
                "testing",
                "Exercise offline entry and validate the RDE workbook with Finance.",
            ),
        ]:
            steps[key] = stage("todo", item, source="field-journal")
        return snapshot(
            "Field Journal pilot",
            "",
            "Confirm field terminology and validate the export against a completed journal and RDE workbook.",
            steps,
        )
    return snapshot("No delivery recorded", "", "", {})


def bound_pts_receipt(root, evidence, name, existing_file):
    path = existing_file(root, ".local/pts-reader-release-evidence-20261105/" + name)
    try:
        if path:
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() == evidence.get(
                "receipt_sha256", {}
            ).get(name):
                data = json.loads(raw)
                if isinstance(data, dict):
                    return data
    except (OSError, ValueError):
        pass
    return {}
