---
type: technical
topic: Factory readiness and model economics
decision: Where to use cheaper models while preserving architecture and verification
source: Current working tree inspection, independent code reviews, focused tests, official OpenAI documentation
status: complete
verified_claims: 5
unverified_claims: 0
created: 2026-10-29
updated: 2026-10-29
scope: Assessment only; no implementation, workflow-policy or deployment changes
---

# Factory readiness and model economics

Your scaffolding strategy is sound for reducing repeated engineering work. Its strongest parts are explicit ownership, preservation during regeneration, generated API contracts and executable proofs. Those mechanisms can reduce the judgment required from downstream models. They do not yet justify handing a complete new business application to a cheap autonomous worker.

Start using cheaper models now for bounded tasks inside established patterns. Keep Sol High for new foundations, authorization, migrations, concurrency, service contracts and release/recovery. This is already the repository's model-selection trial; expand it through evidence rather than adding another orchestration system. [4]

Gemini's assessment prompt describes an older or different implementation: there is no active Typer/Jinja builder, and Reference is not a completed shadcn design system. Do not rewrite the builder into Python to match that premise. Current authenticated generation deliberately supports only Reference. Epic 1 remains in progress, including important Leave and hosted verification work. [1][2][3]

This assessment covers the current working tree, including substantial uncommitted and untracked work. It is not a claim about a clean, released commit. Repository findings below use source evidence; external model claims use current official documentation. Recommendations are engineering judgment, not measured savings.

## Model routing and the economics of agent overhead

The existing [model trial](/home/ck/repos/innodat/agriplatform/platform/docs/development/bmad-codex-usage.md:13) and [_bmad/custom override](/home/ck/repos/innodat/agriplatform/_bmad/custom/bmad-build.toml:3) already permit Terra Medium only for small bounded implementation with clear verification, and retain Sol High for consequential or uncertain work. Reviews retain the coordinator's capability. Existing rendered workflow snapshots do not hot-reload new overrides. [4]

| Work | Recommended routing now | Evidence needed before broader delegation |
| --- | --- | --- |
| Generate/check files, export clients, install locked dependencies, run checks | Ordinary deterministic tools; no extra agent per command | Reproducible commands and explicit inputs |
| Evidence summaries, small presentation fixes, a known local pattern with clear tests | Terra Medium trial under existing rules | Independent acceptance and no new owner/security/lifecycle decisions |
| New foundational pattern, auth/admission, migrations, concurrency, draft lifecycle, cross-service contract, release/recovery | Sol High | First consumer and actual integration/native evidence |
| A later app using proven mechanisms | Terra for bounded feature slices; Sol for design and consequential integration | Renamed-owner generation, environment and domain acceptance proven |

Use task uncertainty, not the Epic number, to decide. Some bounded work qualifies now. Finishing Epic 1 will not make later approval, balance or concurrency design routine. Conversely, a well-specified component need not wait for the whole epic.

Official documentation describes Sol as a complex-coding model and Terra as fast/efficient, especially for visual reasoning, computer use and writing. That does not establish Terra's success rate on this repository. Treat it as a candidate to evaluate, preserving the exact requested model. Compare representative tasks and include review/repair time, as OpenAI recommends. [5][6][7]

Current Standard short-context API rates are Sol **$2 input / $10 output** and Terra **$1 / $5 per million tokens**. At identical token counts Terra halves that model call's price. These are API rates, not a prediction of your subscription bill. Codex's Standard credit table likewise lists Terra at half Sol's token rates, but says included subscription usage is not determined by credit rates alone. Your actual plan, billing surface and usage are unverified. [5][6][8]

The useful unit is **total cost per accepted change**, including planning, workers, reviews, repairs and environment waits. If implementation accounts for fraction `f` of current model spend, halving only implementation saves at most `0.5 × f` before extra retries. For example, if it is 20%, the saving is 10%, not 50%. This is arithmetic, not a measured breakdown. When each failed Terra attempt costs half one Sol attempt, two failed attempts plus a Sol rescue cost twice a successful Sol-only attempt, before review.

Parallel agents can shorten elapsed time while increasing token consumption. The current full BMAD route can involve coordinator, implementation and three independent reviewers. Reviews have found real issues in recent Reference/launcher delivery, so removing them during foundation work is not justified by a claim that all overhead is waste. [3][4] Their marginal value still needs measurement. Do not add an orchestrator, telemetry service or another delivery lifecycle to measure it.

For routine proven work, first reduce repeated context, broad rediscovery, full-log ingestion and handoffs for tiny tasks. Use existing inline/oneshot handling where applicable. Any future change to review depth/model rules should be an explicit BMAD customization backed by measured outcomes; current same-capability review requirements remain binding. OpenAI likewise recommends reducing requests and tokens alongside choosing smaller models. [9]

## 1. Repository grounding

| Item | Actual location and state |
| --- | --- |
| Public generation command | [src/generate.ts](/home/ck/repos/innodat/agriplatform/platform/builder-cli/src/generate.ts:13); TypeScript executed by selected Node 26.11.1 |
| Recipe validator CLI | [src/cli.ts](/home/ck/repos/innodat/agriplatform/platform/builder-cli/src/cli.ts:10); separate from generation |
| Recipe and catalogue | `platform/builder-cli/src/recipe.ts`, `schema/scaffold-v1.json`, `schema/patterns-v1.json` |
| Active rendering | `src/shell-renderer.ts`, `service-renderer.ts`, `owned-write-renderer.ts`, `reference-renderer.ts` |
| Active templates | `platform/builder-cli/templates/application/`, `templates/shell/`, `templates/service/`, `templates/public-service/` |
| Internal earlier application candidate | `src/application-renderer.ts`; do not confuse this with public dispatch |
| Maintained verification app | `apps/reference/web/`, `apps/reference/api/`, `apps/reference/deployment/` |
| Maintained recipe | `apps/reference.scaffold.json` |
| Shared UI | `platform/ui-business/` has the launcher; `platform/ui-core/` is still a placeholder |
| Retired frontend | `platform/builder-cli/templates/web/`; explicitly retired by its README |

The source scan found no Typer/Jinja implementation or Jinja template files in the application/platform areas. Active renderers load text files and perform literal replacements, sometimes serializing structured JSON. The `.template` filename and `{{...}}` markers in older files do not establish a Jinja pipeline. [1]

Templates do not import the maintained Reference app as their generation source. The normal direction is templates → renderer → installed files, with create-once owner seeds and managed neutral code. That is a useful decoupling. However, renderer-to-renderer composition uses unchecked string surgery: [reference-renderer.ts:15](/home/ck/repos/innodat/agriplatform/platform/builder-cli/src/reference-renderer.ts:15) inserts the entry router by replacing a literal line, while [owned-write-renderer.ts:21](/home/ck/repos/innodat/agriplatform/platform/builder-cli/src/owned-write-renderer.ts:21) rewrites service paths and later replacements modify error and packaging code. A source-format change can silently stop a replacement. Add checked insertion points or replacement-count assertions when these areas next change; the runtime proofs remain necessary.

## 2. Frontend compilation: the active pipeline is CSS, not Jinja/Tailwind

The active path is:

`template/owner React source + imported CSS → Vite React build → static JS/CSS assets`

[main.tsx:5](/home/ck/repos/innodat/agriplatform/platform/builder-cli/templates/application/web/src/main.tsx:5) imports `styles.css`; [Reference Vite configuration:17](/home/ck/repos/innodat/agriplatform/apps/reference/web/vite.config.ts:17) uses the React plugin and explicit local API proxy. Reference has ordinary CSS. The shared launcher imports its own namespaced stylesheet at [app-launcher.tsx:7](/home/ck/repos/innodat/agriplatform/platform/ui-business/src/components/app-launcher/app-launcher.tsx:7). There is no active Tailwind class scanning step here. [2]

The Tailwind plugin appears in [retired vite.config.ts.template:3](/home/ck/repos/innodat/agriplatform/platform/builder-cli/templates/web/vite.config.ts.template:3). Its hardcoded relative alias and old dependencies should not be treated as the approved blueprint. Likewise, root `npm run build` routes through [tools/ts/run-tailwind.ts:37](/home/ck/repos/innodat/agriplatform/tools/ts/run-tailwind.ts:37), which targets missing `apps/receipts-web`. Use the owner's package commands. These legacy paths are worker traps, not failures of Reference's active CSS compilation.

Generation deliberately does not install dependencies. [shell-renderer.ts:34](/home/ck/repos/innodat/agriplatform/platform/builder-cli/src/shell-renderer.ts:34) documents adoption into the root npm workspace/lock, an independent API `uv.lock`, API export/client generation and focused verification. A generated directory alone is not a runnable environment.

There is substantial contrary evidence to the claim that this is untested: `scripts/prove-public-application.mjs` extends a copied lock, performs a real locked install, builds the output and runs browser checks. Reference has maintained/fresh installation and native acceptance tooling too. Its retained evidence is [e1-ref-evidence.md](/home/ck/repos/innodat/agriplatform/apps/leave/docs/testing/e1-ref-evidence.md:19). These are bounded proofs, not a universally portable worker bootstrap.

When a consuming story introduces Tailwind/shared shadcn, prove its production CSS in both a generated owner and the maintained consumer. Include shared-package source discovery, literal versus dynamically constructed utility names, CSS delivery and actual rendered states. That is a future acceptance requirement, not a diagnosis of a currently broken Tailwind scanner.

## 3. Silo boundaries and evolution

The inspected Reference path has the intended separation: `web/` requests business data from its own `/api`; the API checks Access over HTTP. See [reference.ts:29](/home/ck/repos/innodat/agriplatform/apps/reference/web/src/api/reference.ts:29) and [access_client.py:54](/home/ck/repos/innodat/agriplatform/apps/reference/api/access_client.py:54). Shared frontend packages are build-time reuse, consistent with the silo policy. Qualification scripts importing service code to assemble fixtures are not evidence of a deployed cross-silo import. This was a focused inspection, not a proof that every application respects every boundary.

There are three important limits to automated reuse:

- **Reference is intentionally not rename-ready.** [recipe.ts:38](/home/ck/repos/innodat/agriplatform/platform/builder-cli/src/recipe.ts:38), [reference-renderer.ts:10](/home/ck/repos/innodat/agriplatform/platform/builder-cli/src/reference-renderer.ts:10) and [owned-write-renderer.ts:9](/home/ck/repos/innodat/agriplatform/platform/builder-cli/src/owned-write-renderer.ts:9) reject other authenticated/database owners. Reference schema, capabilities, environment and deployment names are owner-specific. Tests explicitly prove rejection of another owner. Keep that safeguard while qualifying neutral patterns with the next authorized consumer.
- **Frontend package extension is constrained.** The web manifest is managed output. Editing dependencies/scripts directly creates a regeneration conflict under [scaffold-install.ts:578](/home/ck/repos/innodat/agriplatform/platform/builder-cli/src/scaffold-install.ts:578). Before general business-app use, establish an explicit owner dependency/script extension or ownership mechanism. Backend dependency metadata is already treated differently as an owner seed.
- **Regeneration is narrower than upgrades.** [scaffold-install.ts:555](/home/ck/repos/innodat/agriplatform/platform/builder-cli/src/scaffold-install.ts:555) requires matching generator/template/recipe identities and identical file membership. Updating unchanged managed paths under the same identity is supported; changing recipes, adding patterns/files or moving template versions is not a general upgrade path. Preservation is sound, but its expansion needs an explicit, tested migration strategy.

Do not copy the whole Reference application and globally replace its name. Reuse qualified neutral mechanisms, then supply owner contracts, policy and domain tests.

## 4. Factory readiness and review findings

Reference already demonstrates authentication lifecycle, current organization discovery through its API, typed contracts, bounded errors, explicit create/read, exact-operation recovery, migrations/packaging and session transitions. It is useful evidence. It does not demonstrate Leave's full draft autosave/revision/discard/recovery behavior or a finished living design system. `ui-core` is still a placeholder. [2]

The tracker records E1-ENV/P1/SERVICE and Reference as `review`, identity ID-B as `in-progress`, and Leave entry, hosted verification and draft work items as `backlog`. A passing local Reference proof does not close those gates. The separate Reference app verifies shared capabilities; Leave remains the application proving Leave workflows. [3]

Three independent code lenses returned the findings recorded in [review-findings.json](review-findings.json). The edge-case lens returned no findings. The other lenses overlap on deliberately bounded generation and environment/adoption limits; overlap is corroboration, not additional defects. Further concrete issues are:

- **Stale context costs repeated investigation.** [AGENTS.md:24](/home/ck/repos/innodat/agriplatform/AGENTS.md:24) says the CLI, validation and generation tests do not exist. They do. Refresh this through its owning context workflow; preserve all binding policy. Older historical sections and candidate comments also need a clearer current entry point.
- **Native proof prerequisites are workstation-specific.** [reference_native_fixture.py:30](/home/ck/repos/innodat/agriplatform/platform/builder-cli/scripts/reference_native_fixture.py:30) loads a dated private fixture and asserts a particular database/loopback topology. Later Auth/discovery fixtures are also dated. A clean worker cannot recreate the proof merely from the documented selected-tool variables. Parameterize validated prerequisite references or expose reproducible setup using existing environment tooling, retaining target and credential safeguards.
- **CI does not yet exercise the factory.** The two current workflows do not invoke builder/Reference generation suites. [production.yml:54](/home/ck/repos/innodat/agriplatform/.github/workflows/production.yml:54) verifies deployment contracts; later browser checks cover Scribeswell/PtS. Add affected scaffold checks and a reproducible fresh-consumer proof to CI before trusting unattended downstream generation. Local evidence explicitly does not claim an external CI run.
- **Reference proof misses an npm version guard.** [prove-reference.mjs:23](/home/ck/repos/innodat/agriplatform/platform/builder-cli/scripts/prove-reference.mjs:23) validates Node/Python/uv and hashes npm, but does not assert npm 12.2.0. The public-shell proof does at `prove-public-application.mjs:73`. A hash records identity without qualifying its version.
- **Stable setup errors have misleading presentation.** [App.tsx:7](/home/ck/repos/innodat/agriplatform/apps/reference/web/src/App.tsx:7) maps `actor_setup_required`, while [reference.ts:20](/home/ck/repos/innodat/agriplatform/apps/reference/web/src/api/reference.ts:20) accepts `identity.actor_setup_required` plus other identity setup IDs. These fall back to a service-retry message. Correct the owner/template mappings and exercise rendered setup failures in the owning delivery; the generic error infrastructure itself exists.

These findings do not warrant redesigning the factory. They identify places where workers still need avoidable discovery, environment reconstruction or architectural judgment.

## Recommended next decisions

1. Continue the existing Sol/Terra trial, selecting a few naturally bounded eligible tasks. Record model/effort, first acceptance, retries, review repairs and available usage in their existing delivery records. Do not invent missing billing data.
2. Remove avoidable worker discovery: refresh stale agent context and present one current builder/adoption/proof entry point. Make dependency adoption and validated environment setup executable through existing tools as consuming work authorizes them.
3. With the next authorized Leave consumer, prove neutral extraction, manifest extensibility and any needed scaffold upgrade. Put fresh generated verification in CI once its fixture setup is portable. Do not build a speculative generic runtime application engine.
4. Promote shared UI when the first real workflow proves it. Reference can consume shared mechanisms; Leave must prove Leave autosave and consequential behavior. Do not freeze the entire platform or require a comprehensive component catalogue before business delivery.

The architectural basis is already accepted: [ADR-0007](/home/ck/repos/innodat/agriplatform/platform/docs/architecture/decisions/0007-continuous-scaffold-evolution.md:17) calls for same-delivery promotion of proven neutral mechanisms, and [ADR-0059](/home/ck/repos/innodat/agriplatform/platform/docs/architecture/decisions/0059-schema-validated-scaffold-configuration.md:32) explicitly rejects an upfront hypothetical pattern library. These recommendations fit that direction; they do not amend accepted decisions or authorize bypassing implementation gates. [10]

## Verification and limits

Fresh check from `platform/builder-cli/`, using the selected Node executable:

```sh
/home/ck/repos/innodat/agriplatform/platform/deployment/.local/kdg-toolchains/ad277eef-a10e-4aac-bb82-5743653fb2e0/payload/node/bin/node --test tests/application-public-generation.test.mjs tests/reference-generation.test.mjs tests/schema.test.mjs tests/launcher-generation.test.mjs
```

Result: **17 passed, 0 failed/skipped, 30.774 seconds**. This checks public generation/preservation/rejection, Reference composition and optional launcher behavior, and exported schema/catalogue consistency. It is not a fresh install/build/native/browser/CI or repository-wide pass. Those larger retained proofs were inspected, not rerun. The initial test launch used a repository-relative executable from the package directory and failed path resolution; the absolute command above is the corrected successful run.

No application, generator, policy, tracker, credentials or deployment changes were made. Assessment artifacts are the only authored repository content. Tests retained their ordinary disposable outputs.

Open questions: actual subscription/API spend; how much comes from each role; Terra's first-pass/review outcomes on representative eligible tasks; the cost of maintaining generalized patterns across a second consumer. Recent delivery records explicitly mark actual model usage/model-only timing unavailable. Until measured, the strategy is plausible and technically supported, but its financial return is unproven.

## Source appendix

Publication dates for live OpenAI pages were not stated; all were fetched 2026-10-29. Local evidence reflects the inspected working tree, not an immutable release. Numbered references identify evidence, not independent external validation of repository claims.

| Ref | Supports | Publisher/source | Publication | Accessed | Confidence |
| --- | --- | --- | --- | --- | --- |
| [1] | Current builder, rendering and preservation | [Repository builder](/home/ck/repos/innodat/agriplatform/platform/builder-cli/README.md:72) and cited source lines | Working tree | 2026-10-29 | High within inspected scope |
| [2] | Active CSS, retired Tailwind, shared UI state | [Reference web](/home/ck/repos/innodat/agriplatform/apps/reference/web/src/styles.css:1), [ui-core](/home/ck/repos/innodat/agriplatform/platform/ui-core/README.md:3), retired template README | Working tree | 2026-10-29 | High |
| [3] | Epic state and retained proof limits/results | [Sprint tracker](/home/ck/repos/innodat/agriplatform/_bmad-output/implementation-artifacts/leave-sprint-status.yaml:38), [REF evidence](/home/ck/repos/innodat/agriplatform/apps/leave/docs/testing/e1-ref-evidence.md:19), [launcher evidence](/home/ck/repos/innodat/agriplatform/_bmad-output/implementation-artifacts/spec-1-12-e1-launcher-current-app-navigation.md:99) | Working tree | 2026-10-29 | High as records; full proofs not rerun |
| [4] | Existing model trial and review rules | [Model trial](/home/ck/repos/innodat/agriplatform/platform/docs/development/bmad-codex-usage.md:13), `_bmad/custom/bmad-build.toml`, `.agents/skills/bmad-build/step-04-review.md` | Working tree | 2026-10-29 | High as configuration; actual execution availability varies |
| [5] | Terra positioning, settings, API rates | [OpenAI: GPT-6.1 Terra](https://developers.openai.com/api/docs/models/gpt-6.1-terra) | Not stated | 2026-10-29 | High; volatile |
| [6] | Sol positioning, settings, API rates | [OpenAI: GPT-6.1 Sol](https://developers.openai.com/api/docs/models/gpt-6.1-sol) | Not stated | 2026-10-29 | High; volatile |
| [7] | Evaluate models on representative tasks including repairs | [OpenAI: Model selection](https://developers.openai.com/api/docs/guides/model-selection) | Not stated | 2026-10-29 | High; local performance unknown |
| [8] | Codex credit rates versus subscription allowance | [OpenAI: Codex/Work pricing](https://learn.chatgpt.com/docs/pricing) | Not stated | 2026-10-29 | High; account billing unknown |
| [9] | Reduce requests/tokens as well as model size | [OpenAI: Cost optimization](https://developers.openai.com/api/docs/guides/cost-optimization) | Not stated | 2026-10-29 | High as general guidance |
| [10] | Existing architectural promotion direction | [ADR-0007](/home/ck/repos/innodat/agriplatform/platform/docs/architecture/decisions/0007-continuous-scaffold-evolution.md:17), [ADR-0059](/home/ck/repos/innodat/agriplatform/platform/docs/architecture/decisions/0059-schema-validated-scaffold-configuration.md:32) | 2026-09-01 / 2026-10-12 | 2026-10-29 | High as accepted repository decisions |

## Freshness

Recheck repository claims whenever affected source or tracker state changes. Model pricing/availability must be checked again before changing billing or model policy. The separate `staleness.json` sets 2026-11-29 as the maximum scheduled review date from observation, **not** an asserted publication date. Actual measured economics and new consumer evidence supersede this assessment immediately.
