# Local applicability and additional external evidence

Accessed 2026-11-15. Local observations describe the current working tree, including existing modifications. They are not evidence of external technology performance or a live production inventory. Recommendations below are engineering judgment.

## Repository observations

- `AGENTS.md`: 345 lines; single BMAD delivery workflow, ATDD/TDD, immutable accepted ADRs, first-consumer promotion, explicit scope/readiness constraints, evidence and resource cleanup requirements. Length identifies a context-profiling candidate, not proof that instructions are wasteful.
- `.agents/skills/bmad-build/step-02-plan.md`: small, reversible, clear changes take a oneshot route; larger/uncertain changes use dispatch. `customize.toml` defines three full-build review layers and one oneshot reviewer. Build Auto defines four layers. `_bmad/custom/bmad-build*.toml` replace the blind review finding quotas with supported findings and permit zero findings. Do not attribute the overridden quota to the effective current workflow.
- `platform/docs/development/bmad-codex-usage.md`: existing stronger/bounded-model routing; `tools/codex_usage.py` per-response usage accounting, spec start markers and completion collection. Cached input is a subset of input; reasoning a subset of output. Billing, human time and acceptance are not inferred from token totals.
- `platform/docs/development/tokeneconomizer-trial.md`: recorded trial has no accepted-change measurements in its table; no measured savings can be claimed from that document. Actual private pilot data was not inspected.
- `.github/workflows/factory-checks.yml`: builder generation/schema/launcher and usage/config tests exist. `.github/workflows/production.yml`: deployment tests, browser acceptance, gateway and container checks exist. Neither establishes comprehensive affected-change PR checks across all owners. Workflow definitions were inspected; no remote run inspected.
- `package.json`: root build still invokes legacy Tailwind dispatcher; no uniform root test/lint/type-check interface. `platform/builder-cli/package.json` contains focused owner/profile test and proof commands. Recommend a small dispatcher of existing commands, not a second lifecycle.
- `platform/builder-cli/README.md`: bounded Leave entry generation is now present. October research's older Reference-only description must not be repeated as current fact. Current generator/template ownership and first-consumer proofs are assets to retain.
- `platform/docs/architecture/decisions/0037-operational-alerts-and-incident-grouping.md`: shared monitoring, owner thresholds, incident grouping and evidence-backed recovery are accepted, vendor-neutral requirements; ADR itself says planning only.
- Case-insensitive word-boundary search for Prometheus, Grafana, VictoriaMetrics, OpenTelemetry, OTel, Loki and Tempo in `platform/deployment`, `services`, `tools`, `.github`, and `platform/docs/development` found no integration references. This bounded negative observation does not establish that no external monitoring exists.
- `platform/deployment/PRODUCTION_STATUS.md:46`: initial September host record 1 shared vCPU, 2GB RAM, 40GB disk. Its November5 current-publication entry records six services and five healthy APIs. Do not repeat early empty-host inventory as current state; no live capacity checked.

## External claims retrieved by lead

All sources below are primary publications, retrieved 2026-11-15. Confidence is medium for transfer to this repository; exact publisher statements/rings can be checked directly. No measured ROI follows from them.

| Claim | Source | Publisher | Publication/update | Class |
| --- | --- | --- | --- | --- |
| Current Radar is Vol35 | https://www.thoughtworks.com/radar | Thoughtworks | November2026 | edition |
| Documentation sprawl Caution explicitly names BMAD and Spec-kit; no standalone BMAD rating | https://www.thoughtworks.com/radar/techniques/ai-driven-documentation-sprawl | Thoughtworks | 2026-11-04 | practitioner recommendation |
| Progressive context disclosure Adopt | https://www.thoughtworks.com/radar/techniques/progressive-context-disclosure | Thoughtworks | 2026-11-04 | practitioner recommendation |
| Mutation testing Adopt; incremental targeting advised | https://www.thoughtworks.com/radar/techniques/mutation-testing | Thoughtworks | 2026-11-04 | practitioner recommendation |
| Context profiling Assess, including caching and noisy outputs | https://www.thoughtworks.com/radar/techniques/context-profiling | Thoughtworks | 2026-11-04 | practitioner recommendation |
| Blanket frontier model usage Caution; stronger models may need fewer tokens | https://www.thoughtworks.com/radar/techniques/blanket-frontier-model-usage | Thoughtworks | 2026-11-04 | practitioner recommendation |
| OpenSpec Trial, focused on persistent specs plus deltas; ongoing maintenance remains necessary | https://www.thoughtworks.com/radar/tools/openspec | Thoughtworks | 2026-11-04 | practitioner recommendation |
| BMAD permits small fixes directly through build without broader planning; planning and building independently usable | https://docs.bmad-method.org/ | BMad Code | undated, current docs | vendor documentation |
| Instruction bloat Caution; deterministic checks and selective context encouraged | https://www.thoughtworks.com/radar/techniques/agent-instruction-bloat | Thoughtworks | 2026-11-04 | practitioner recommendation |
| Visual plans Trial; avoid big upfront designs | https://www.thoughtworks.com/radar/techniques/interactive-visual-plans-with-agents | Thoughtworks | November2026 | practitioner recommendation |
| Delivery mapping Adopt | https://www.thoughtworks.com/radar/techniques/path-to-production-mapping | Thoughtworks | November2026 | practitioner recommendation |

The website search index sometimes returned April/Vol34 text for URLs whose directly opened current pages show November/Vol35. Prefer directly retrieved individual histories; historical entries are explicitly dated. No independent controlled comparison of BMAD, OpenSpec or native-agent delivery on this repository was found. The choice to keep and simplify BMAD is a testable local judgment.

Additional primary source: https://prometheus.io/docs/introduction/overview/ (Prometheus project; undated; accessed 2026-11-15) documents scrape/storage/rule/Alertmanager roles and warns sampled metrics are unsuitable for exact billing. No local billing inference made.
