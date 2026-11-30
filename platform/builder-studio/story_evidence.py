"""Named local sources for the story inspector. Sprint status stays with the tracker."""

# Each slug names the corresponding owner-maintained Leave evidence document.
DOCUMENTS = {
    "E1-ENV": "environment",
    "E1-P1": "p1-scaffold",
    "E1-SERVICE": "service-scaffold",
    "E1-ID-A": "identity-baseline",
    "E1-ID-B": "identity-links-preferences",
    "E1-ACCESS-A": "access-configuration",
    "E1-ACCESS-B": "current-access",
    "E1-CONTENT-READ": "content-read",
    "E1-DISCOVERY": "discovery",
    "E1-PEOPLE": "people",
    "E1-WRITE": "write",
    "E1-LAUNCHER": "launcher",
    "E1-REF": "ref",
    "E1-A1": "a1",
    "E1-PTS-ADOPT": "pts-adopt",
    "E1-CONTEXT": "context",
    "E1-CHOICES": "choices",
    "E1-D1": "d1",
    "E1-D2-A": "d2-a",
    "E1-D2-B": "d2-b",
    "E1-D3": "d3",
    "E1-D4": "d4",
    "E1-D5": "d5",
}
SOURCES = {
    "leave-story-" + story.lower(): f"apps/leave/docs/testing/e1-{slug}-evidence.md"
    for story, slug in DOCUMENTS.items()
}

# Display a run observation only while its owner record contains the named witnesses.
# Timings refer to a specific invocation, including its scope in the display string.
OBSERVATIONS = {
    "E1-A1": [
        (
            "Checks",
            "51 native checks across four PostgreSQL/TLS fixtures.",
            "51 final native checks across four fresh PG17/TLS fixtures",
        ),
        (
            "Review",
            "Three independent review layers closed three findings.",
            "Three independent BMAD layers closed all three findings",
        ),
    ],
    "E1-D2-B": [
        (
            "Checks",
            "44 focused tests and 16 browser groups on each of the maintained and freshly generated apps.",
            "each pass 44 focused tests and all 16 real browser correctness groups",
        ),
        (
            "Run time",
            "136.30 s · post-review correctness invocation",
            "136.30 seconds for the complete invocation",
        ),
        (
            "Retry",
            "The November 8 post-review short pair missed the Close target, then passed on the declared repeat.",
            "NONPASS: Close exceeds 3000 ms",
            "PASS short only",
        ),
    ],
    "E1-D3": [
        (
            "Checks",
            "Six Chromium checks on each app, including recovery after a lost save response.",
            "passed six Chromium checks each",
            "Recovery found the same committed operation",
        ),
        (
            "Run time",
            "103.610 s · passing native invocation",
            "launcher exited 0 after 103.610 seconds",
        ),
        (
            "Earlier attempt",
            "A native invocation exited with an error after 72.536 s.",
            "exited 1 after 72.536 seconds",
        ),
    ],
    "E1-D4": [
        (
            "Earlier attempt",
            "A receipt privacy assertion rejected permitted metadata after 33.082 s. The fixture was corrected before the passing run.",
            "invocation stopped after 33.082 seconds",
            "privacy assertion then rejected",
        ),
        (
            "Checks",
            "Five restricted API checks and three Chromium checks on each app. Covered rollback and both Save/discard race orders.",
            "Five restricted API checks passed",
            "each passed three checks",
            "both Save/discard race orders",
        ),
        (
            "Run time",
            "56.140 s · corrected native invocation",
            "corrected invocation exited 0 after 56.140 seconds",
        ),
    ],
    "E1-D5": [
        (
            "Retry",
            "The repaired-source browser invocation was interrupted. A fresh packet reused the same source and resource scope for the passing run.",
            "execution session ended without a terminal receipt",
            "fresh packet reused the exact reviewed source",
        ),
        (
            "Checks",
            "Three native Chromium cases on each app, with independent receipt and revoked-session readback.",
            "passed three native Chromium cases in each arm",
            "four revoked sessions in the clone",
        ),
        (
            "Run time",
            "146.567 s · final native invocation",
            "146.567 seconds and passed three native Chromium cases",
        ),
    ],
}

# Single observations for other delivered stories; the detailed document remains one click away.
for story, label, text, witness in [
    (
        "E1-ENV",
        "Checks",
        "Two smoke runs passed without reseeding the environment.",
        "Both smoke runs passed without reseeding",
    ),
    (
        "E1-P1",
        "Checks",
        "Qualified public output from the normal application generator.",
        "actual public-output qualification passed",
    ),
    (
        "E1-SERVICE",
        "Method",
        "Generated and qualified an independently owned PostgreSQL service.",
        "closes the service foundation dependency after internal review",
    ),
    (
        "E1-ID-A",
        "Checks",
        "Verified 20 original Identity baseline files against historical evidence.",
        "verified 20 original baseline files",
    ),
    (
        "E1-ID-B",
        "Review",
        "17 findings were triaged and corrected.",
        "All17 externally supplied findings were individually triaged and corrected",
    ),
    (
        "E1-ACCESS-A",
        "Review",
        "Three independent reviews completed and 14 findings were corrected.",
        "three independent reviews are complete; all14 findings corrected",
    ),
    (
        "E1-ACCESS-B",
        "Review",
        "13 findings were fixed during independent verification.",
        "All 13 findings were fixed; none deferred",
    ),
    (
        "E1-CONTENT-READ",
        "Repair",
        "Three findings in the second review were repaired and verified.",
        "three loop2 findings were individually graded medium/patch, then repaired and verified",
    ),
    (
        "E1-DISCOVERY",
        "Checks",
        "2,223 affected regression tests passed.",
        "Full affected regression passed **2,223 tests**",
    ),
    (
        "E1-PEOPLE",
        "Checks",
        "113 People tests, 143 Access tests, 41 native checks and 16 HTTP/CLI checks.",
        "People113tests, Access143tests, native41checks, real HTTP/CLI16checks",
    ),
    (
        "E1-WRITE",
        "Review",
        "Independent review and verification completed with all findings fixed.",
        "independently reviewed and verified; all findings fixed",
    ),
    (
        "E1-LAUNCHER",
        "Checks",
        "50 Directory tests passed.",
        "services/app-directory/tests -q` | 50 passed",
    ),
    (
        "E1-REF",
        "Checks",
        "21 native integration checks passed.",
        "21named checks passed",
    ),
    (
        "E1-PTS-ADOPT",
        "Checks",
        "The eighth HTTPS UI attempt passed all 162 tests.",
        "Full HTTPS UI attempt 8 passed 162/162",
    ),
    (
        "E1-CONTEXT",
        "Checks",
        "Verified the maintained and freshly generated app, including the native, browser and packaging checks.",
        "complete maintained/fresh native/browser/package proof passed",
    ),
    (
        "E1-CHOICES",
        "Review",
        "Three reviews and all repairs verified locally.",
        "three reviews and all repairs verified locally",
    ),
    (
        "E1-D1",
        "Checks",
        "154 API, 121 fingerprint, 170 web and 11 generator checks passed after repair.",
        "154 API, 121 neutral fingerprint, 170 web and 11 generator checks passed",
    ),
    (
        "E1-D2-A",
        "Checks",
        "The maintained and fresh owners passed API, client, OpenAPI, type and build checks.",
        "Both maintained/fresh owners passed their API/client/OpenAPI/type/build checks",
    ),
]:
    OBSERVATIONS[story] = [(label, text, witness)]


def fields(story, read_source):
    if story not in DOCUMENTS:
        return [], []
    key = "leave-story-" + story.lower()
    document = " ".join(read_source(key).split())
    facts = [
        (label, text)
        for label, text, *witnesses in OBSERVATIONS.get(story, [])
        if all(w in document for w in witnesses)
    ]
    sources = [(key, "Story evidence")] if document else []
    if story == "E1-D2-B":
        qualification = " ".join(read_source("editor-qualification").split())
        if "`proof-WT1gNk` passed at 500 and 1,000 employees" in qualification:
            facts.append(
                (
                    "Related qualification",
                    "November 25 editor-opening workload passed at 500 and 1,000 employees.",
                )
            )
            sources.append(("editor-qualification", "Opening qualification"))
    return facts, sources
