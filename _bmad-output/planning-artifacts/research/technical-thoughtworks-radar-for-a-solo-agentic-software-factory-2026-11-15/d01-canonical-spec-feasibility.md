# D01 canonical-spec feasibility — desk checkpoint, 2026-11-15

**Current decision, 2026-11-16: defer mechanism execution at the declared pre-install
provenance stop; no workflow adoption or savings claim.** See the appended checkpoint.
D00 observation continues. BMAD remains active Leave's sole delivery workflow.
No OpenSpec installation, generated workflow, task execution or owner-spec mutation
occurred. This note records the bounded research checkpoint, not a second product spec.

Question: can OpenSpec consume canonical owner requirements without maintaining a
second authoritative specification? The retained assessment did not demonstrate the
mechanism. Predeclared limits:20minutes,6primary-source reads,zero installs/paid API
calls/task executions. Frame: `.local/e1-access-readiness/20261115T184531Z/`;
`d01-plan.json`, retained `d01-sources/` and `d01-source-manifest.json` hold custody.

## Findings

The default schema creates proposal/specs/design/tasks and directs modified requirements
into spec deltas. It documents `skip_specs: true` only for changes without spec-level
behavior changes. That exception alone does not establish canonical-spec compatibility
for a bounded feature. [Pinned default schema](https://github.com/Fission-AI/OpenSpec/blob/ea635dd255f8686dcf48626bbcbe0e3fd59b6067/schemas/spec-driven/schema.yaml).

Custom schemas can define a smaller artifact graph; context/rules can point agents at
owner documents. The documented archive/sync behavior has no delta input when there is
no `specs` artifact. Prompt rules remain advisory, so an independent acceptance check
must establish that canonical sources were read and no duplicate requirements were
created. [Pinned customization documentation](https://github.com/Fission-AI/OpenSpec/blob/ea635dd255f8686dcf48626bbcbe0e3fd59b6067/docs/customization.md).

The actual type validator accepts arbitrary artifact IDs but rejects absolute or `..`
paths in output/template/tracked-task fields. A schema cannot simply make an external
owner file its generated output. Use canonical documents as read inputs; keep only a
change-local checklist/evidence reference. [Pinned type validator](https://github.com/Fission-AI/OpenSpec/blob/ea635dd255f8686dcf48626bbcbe0e3fd59b6067/src/core/artifact-graph/types.ts).
The parser checks graph dependencies/cycles and apply references; this is artifact
structure validation, not authorization or semantic acceptance.
[Pinned graph parser](https://github.com/Fission-AI/OpenSpec/blob/ea635dd255f8686dcf48626bbcbe0e3fd59b6067/src/core/artifact-graph/schema.ts).

**Inference:** a change-local task/evidence graph referring to canonical documents is
plausible. Actual CLI instructions, validator, status and archive behavior have not
been executed. Feature-level validation without delta copying and end-to-end review
equivalence remain unproven. No matched task, total accepted-result cost or comparative
elapsed time exists. The six-read cap was reached; do not expand this desk check.

## Next bounded checkpoint

At the next isolated tooling boundary, allow at most30minutes,zero paid inference and
one disposable directory with synthetic canonical input, the pinned CLI/version and a
tasks-only custom schema. Establish version/runtime provenance and local availability
before installation; no global hooks/config or active Leave changes. Declare a disk
budget and check host capacity if installing. Validate schema and capture actual
instructions/status/validation/archive dry-run behavior with positive and negative
cases. Stop at the first mandatory requirements copy, unsupported route or time cap;
record defer/reject with that exact reopening condition. Preserve outputs and command
failures. A synthetic mechanism test earns no representative delivery-comparison credit.

Only if that works, prepare an unsolved eligible task pack with identical inputs,
model/harness and independent checks for BMAD versus OpenSpec. Keep candidate output
outside active delivery; include schema/setup/repair/review costs. Keep D3's isolation
and D4/D5 lifecycle/session work out of the first reduced-assurance comparison. Any
workflow replacement requires a deliberate policy decision after actual evidence.

## Isolated pre-install checkpoint — 2026-11-16

Frame `.local/e1-access-a/20261116T044803Z/d01/` retains the plan, upstream package,
registry metadata, raw attestation, decoded statements, runtime provenance and result.
The30minute/zero-paid-inference/one-directory limits included a1GiB disk budget,
100MiB download cap and an explicit stop on unverified package/source correspondence.
Windows free space was about11.16GB; Linux virtual free space about841GB. No payload
installation occurred. `openspec` was absent from PATH and the inspected local npx
package directories. Selected retained Node26.11.1 satisfies the declared engine;
its binary SHA is retained. Shell Node remains a different version.

The pinned upstream package declares2.0.0. Exact-version registry metadata omits
gitHead. Its downloaded SLSA statement identifies source commit
`d12c2817776779e06891d68230773b3bb673b106`, rather than the desk pin
`ea635dd255f8686dcf48626bbcbe0e3fd59b6067`. This is a decoded registry assertion,
not cryptographically verified provenance. Source/CLI equivalence is therefore
unestablished; the checkpoint stopped before install or execution instead of silently
changing the fixed source. [Pinned package](https://github.com/Fission-AI/OpenSpec/blob/ea635dd255f8686dcf48626bbcbe0e3fd59b6067/package.json),
[exact registry metadata](https://registry.npmjs.org/@fission-ai%2fopenspec/2.0.0),
[published attestations](https://registry.npmjs.org/-/npm/v1/attestations/@fission-ai%2fopenspec@2.0.0).

No schema/status/instructions/validation/archive case, task implementation or paid
inference API call ran. This is a setup/provenance limitation, not evidence of mandatory
spec copying, semantic incompatibility or an economic result. No active Leave file,
workflow, model, plugin or toolchain changed for the challenger. Reopen with a separately
declared bounded build from the desk pin, or a verified published source pin followed
by reconciliation of the schema/docs. Do not reuse the mismatched package as though
the mechanism were tested. Select D02 retained-toolchain entry-point feasibility as
the next independent study checkpoint; no mise installation or installer replacement.
