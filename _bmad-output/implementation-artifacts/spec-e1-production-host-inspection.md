---
title: 'Inspect the staged Leave release on the production host'
type: 'chore'
created: '2026-11-29'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
context: ['AGENTS.md']
baseline_commit: '023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem.** The guarded Leave coordinator was qualified with synthetic effects. Prior production dry runs proved selection and retained running state. The dispatch still needs to observe the exact runtime and staged configurations before claiming the operation.

**Approach.** Build and qualify the read-only Docker and file observation used by the production adapter. Read the exact host, approved artifacts, loaded service definitions and running process lifetimes using fixed commands. Return only bounded observations for the coordinator and evidence custody.

## Boundaries & Constraints

**Always.** Use the original release lock in shared mode for standalone preflight, exact protected inputs, one local Docker socket and the full Compose project inventory, including stopped containers. Keep raw resolved environment, Config, gateway keys and command error text on the host. The receipt distinguishes container readiness from signed-in HTTP and accepted-work settlement.

**Never.** Deploy, run Compose lifecycle commands, write production files, create production memberships or claims, probe credentials, or imply a live cutover can proceed from this receipt alone. Full inspect still needs fresh owner and discovery evidence. Serving, mutation and settlement need the signed-in baseline, pilot scope and a defensible drain mechanism.

## I/O & Edge-Case Matrix

| Input | Expected behavior |
| --- | --- |
| Exact packet and host with bound retained six and staged eight | Return safe definition and lifetime observations, same snapshot across the readback and evidence digest. |
| Drifted Compose, environment, gateway input, pending marker or live image/configuration | Refuse and return a fixed reason. |
| Wrong socket/project, missing, duplicate, stopped or unexpectedly changed retained container | Refuse. |
| Unavailable observation, ambiguous loaded state or exhausted deadline | Refuse with no leaked command output. |

</frozen-after-approval>

## Code Map

- Implementation files live in `.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/`.
- `guarded-backend-cutover.py` defines topology fields, image and definition matching, retained trio, plans and `HostAdapter.inspect` protocol. This read-only component supplies its Docker and file evidence, without manufacturing authorization or protected serving inputs.
- `verify-cutover-selectors.py` fixes SSH alias `boabab`, Docker binary, Unix socket, exact project and Compose environment. It establishes project selection, not runtime configuration. Use an isolated env, a shared lock without creation, strict bounded input and actual immutable `.Image` identity from pinned Docker image metadata plus requested `.Config.Image`.
- Use retained pointer readback, staging receipt, its hash-verified proposal, topology readback and the effective TLS layout receipt to construct approved input hashes before SSH. The installer `stage-protected-candidate.py:106` gives protected path reading rules. Use `prepare-effective-cutover-layout.py` for modes, groups, exact staged/effective paths and adjacent gateway sources. Candidate runtime env references staged files. Retained runtime env hashes and active gateway route hash are available in the exact original proposal/topology readback. Candidate trio reuses retained definitions and environment.
- Compare host Compose 2.39.4 normalized `config --format json` and `config --hash='*'` through the fixed environment to `com.docker.compose.config-hash`, actual image ID and actual resolved container environment with image defaults. Keep raw data in protected memory. Validate APISIX bind source, destination, read-only status and exact current file fingerprints. Preserve original container Compose provenance where TLS renewal may have updated the active path. If stored Compose hash differs, return a bounded diagnostic and establish equivalence before accepting it.
- `apps/kdg-capture/deployment/activate_gateway.py:197–238` shows exact runtime identity and gateway mount checks. Source gateway is APISIX, which lacks a Compose healthcheck here. Running means process ready for a separate serving probe. Other six/retained apps require their actual healthy state where configured.

## Tasks & Acceptance

- [x] `inspect-production-cutover-host.py` — qualified reusable observation and fixed-host read-only launcher with sanitized receipt output. Host verification compares two snapshots under the original shared lock. Bind exact raw pointer and every observed protected input. Include candidate definitions and retained topology in safe result. Keep the raw Docker/Compose output within the host process.
- [x] `test_inspect_production_cutover_host.py` — reproduce the missing observer with a focused failing test first and cover matrix drift, data redaction and topology ambiguity through the host observation entry point.
- Given the approved packet with production available, when the observation launcher runs, then the result either independently confirms the bounded view or reports the concrete missing or differing input. A read-only pass grants no release state change.

## Implementation Notes

The user previously authorized all staging and production and requested continuation. The current work is limited to read-only evidence qualification. The baseline is the clean scoped checkout used by the candidate; the main workspace contains unrelated work. No application runtime, scaffold, shared UI, ADR or agent-context changes are needed. The implementation stays with the private release scripts and evidence.

The actual gateway is APISIX 3.18.0. Its request log records completed requests and the configured runtime has no independent count of active requests. The bound private PtS route allows a progressing stream longer than the 30-second stop grace. PtS and Scribeswell call Access privately, so a gateway process exit alone cannot attest owner settlement. Docker retains only the last 256 events. A future dispatch needs bounded event custody started before an action and evidence for accepted requests and affected owner work. See the [Docker event reference](https://docs.docker.com/reference/cli/docker/system/events/) and [PtS stream deadline](../../apps/pts/backend/private_stream.py).

The selected implementation model was GPT-6.2 Sol High. The targeted test reproduced the missing observer. The first integrated run from a private-file shell inherited `umask 077`, so the pre-existing public-directory test fixture was created private. A clean invocation passed all 131 cases without changing the test expectation.

## Spec Change Log

## Review Triage Log

| Layer and finding | Verdict and route | Evidence |
| --- | --- | --- |
| Blind, Content policy bytes | High, patch | Content rereads its bound policy each request. The original definition fingerprint covered only Content's env file. |
| Blind, network alias drift | High, patch | The synthetic host kept a valid localhost healthcheck while an unrelated endpoint alias and network ID passed. |
| Edge, process isolation and privilege | High, patch | Namespace modes and supplementary groups could change independently of observed Compose labels and image ID. |
| Edge, Content policy bind drift | High, patch | A replacement inode could leave the running Content policy stale at the same path. Observe visible bytes against the protected source. |
| Edge, child lifecycle on timeout | Medium, patch | Original cleanup killed only the immediate child and reaped it without a bound. |
| Edge, partial remote stdin | Medium, patch | The host deadline started after an unrestricted pipe wait. |
| Edge, inconsistent immutable ID | High, patch | Response schema accepted different valid SHA values for the same pinned reference in candidate and retained observations. |
| Edge, dot directory segment | Medium, patch | The original retained-path regular expression allowed a literal dot before path normalization. |
| Edge, cache read refusal too broad | Medium, patch | Failed batch image inspect returned the same category as arbitrary Docker read errors and withheld which inspection failed. Use a safe cache category without interpreting raw output. |
| Verification, gateway byte reader | High, patch | Mutation testing removed the mounted-byte digest comparison and all initial tests passed. |
| Verification, normalized environment | High, patch | Mutation testing added `--no-env-resolution` and the simulated Compose still returned the protected environment. |
| Verification, SSH command quoting | Medium, patch | Mutation testing removed shell quoting and the mocked transport still passed. The mutated command exited before producing a receipt in a real shell. |

## Verification

Run `python3 -B -m unittest discover -s <private-cutover-directory> -p test_inspect_production_cutover_host.py` and the complete private cutover-directory suite. After local review use the exact approved packet and existing SSH host for the live read-only check. Record safe evidence, qualified scope and any withheld result.

Three independent reviews drove the repairs above. The first live read refused a
historical PtS Compose filename. A separate protected read identified the exact
file label, working-directory label and Compose version. A focused red/green
case bound the exception to PtS and those exact label fingerprints. The final
suite passed 31 focused and 143 total cases. The installed Compose 2.39.4 parser
passed an independent in-memory raw environment and hash round trip.

The production rerun passed with the exact staged input packet, six retained
container lifetimes and eight staged definitions matched across two snapshots.
It bound the current Content policy bytes visible to its running container.
The source SHA-256 is `7571b12698dc0ebb1fc8a161b7fc5c072de91ba73540eded477ba8168aa4a765`.
This verifies the read-only preflight component. Live dispatch, drain settlement,
and fresh pilot owner evidence remain open.
[Production observation](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/production-host-inspection-20261129.QAML45UV.json) ·
[Installed Compose parser check](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/controlled-release-dispatch-20261129/production-compose-parser-20261129.0Iq04PlQ.json).
