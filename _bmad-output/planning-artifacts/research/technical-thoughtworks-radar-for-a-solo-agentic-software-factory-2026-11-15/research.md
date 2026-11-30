---
title: Thoughtworks Radar for a solo agentic software factory
type: technical
topic: Thoughtworks Radar for a solo agentic software factory
decision: Prioritize cost, automation, understanding and quality improvements; retain or reconsider BMAD
source: Current Thoughtworks Radar and primary sources; separate repository applicability inspection
status: complete
verified_claims: 6
unverified_claims: 8
preset: standard
validation: normal
created: 2026-11-15
updated: 2026-11-15
---

**Actively compare BMAD with OpenSpec. Trial mise early, strengthen executable feedback, and evaluate cheaper models and OpenCode separately. For observability, compare a small VictoriaMetrics/VictoriaLogs stack with SigNoz; Grafana and Prometheus are options, not automatic defaults. Introduce ODCS at the first real dataset exchange.**

This assessment uses Thoughtworks Technology Radar **Volume 35, November 2026**, current primary product documentation, and a separate inspection of Agriplatform's working tree. Thoughtworks' rings represent its experience; our priorities below are local engineering judgments. There is no measured savings estimate or controlled BMAD-versus-alternative result for this repository. [1]

The most relevant warning is unusually direct: Thoughtworks names BMAD and Spec-kit in **AI-driven documentation sprawl**, rated Caution. The warning concerns excessive, stale and contradictory generated documentation. Although it is a technique rating rather than a standalone BMAD entry, it is sufficient reason to evaluate alternatives now. [2]

This expanded assessment changes the initial retain-BMAD and Grafana/Prometheus defaults. Your startup serves SMBs, currently has one developer, and expects a small team. Weight founder time, customer delivery, diagnosis/recovery, predictable cash cost and onboarding most heavily. Thoughtworks' experience is a strong basis for candidate selection; its FAQ describes a sample of global client experience, not a comprehensive comparison. Apply its lessons at your scale. Existing code and contracts mean brownfield lessons still matter here. [28]

Use the ordered [decision list](adoption-decisions.md) to work through the proposals one at a time. No product, workflow policy or infrastructure has been changed by this assessment.

Your existing strengths are substantial: acceptance-first delivery, owner boundaries, controlled migrations, deterministic generation, local usage accounting and focused CI. Preserve these. The main opportunities are to reduce repeated discovery, shorten the path to a verified release, and keep each batch within your ability to understand it.

**Supporting Radar practices.** The linked decision list defines the experiment order. These practices support that sequence; each is a recommendation, not an amendment to current policy.

| Timing | Radar item and current ring | Application to this factory | Evidence that it helped |
| --- | --- | --- | --- |
| Now | Path-to-production mapping — Adopt [15] | Map intent → planning → implementation → checks → review/repairs → release. Record queue/wait time separately from active work. Fix the slowest recurring stage before adding agents. | Less elapsed time and human handling per accepted change. |
| Now | Progressive context disclosure — Adopt [3]; instruction bloat — Caution [14] | Keep mandatory global boundaries visible; load owner-specific detail when needed. Link current specs and superseding ADRs through concise indexes. Test routing before moving instructions. | Less repeated reading without missed owner, access or release rules. |
| Now | Context profiling — Assess [4]; blanket frontier model usage — Caution [5] | Complete the existing model and TokenEconomizer observations. Prefer deterministic commands for mechanical work; use bounded models only within existing eligibility rules. | Total usage, repairs and human effort per accepted change improve. |
| Now | Mutation testing — Adopt [6] | Start with one small, consequential decision module. Confirm tests detect wrong authorization, lifecycle or recovery decisions; run mutations in disposable copies. | Tests fail for plausible incorrect behavior; execution cost remains bounded. |
| Now | Risk-tiered human oversight — Trial [7] | Use current oneshot routing for eligible work; keep deep review for access, migration, concurrency and cross-owner changes. Any broader reduction in reviewers is a measured BMAD customization. | Fewer routine interruptions, with stable defect and repair outcomes. |
| Now | Interactive visual plans — Trial [9] | Use a small flow/state diagram before a complex change, then a source-linked walkthrough of actual behavior. Show a browser preview when relevant. | You can explain the changed invariant, failure path and recovery. |
| Next | Harness quality evaluation — Assess [10] | Retain a small set of representative factory tasks with independent acceptance checks. Re-run affected cases after skill, model or template changes. | Harness changes improve held-out outcomes rather than just their own examples. |
| Next | Unattended overnight builds — Trial [11] | Trial one already-authorized, bounded task in an isolated checkout, with execution/spend limits and a reviewable result. Keep release/migration authority explicit. | Useful accepted output with manageable morning review and cleanup. |

For fast feedback, extend existing affected-package checks before adopting another orchestration product. A small command dispatcher can select the owner's existing type checks, tests, contract checks and generation checks, then provide a concise failure summary. It must not report an incomplete suite as a repository-wide pass. Architecture checks should enforce a few important boundaries, such as forbidden runtime imports between owners and generated-file drift, rather than inventing a large new rules framework.

**BMAD should earn retention through an active comparison with OpenSpec.**

The installed Build workflow already distinguishes small, reversible, clear work (`oneshot`) from larger work (`dispatch`). Its ordinary full review has three configured lenses; Auto has four; oneshot has one. Your overrides remove artificial blind-review finding quotas and allow zero supported findings. Those improvements are already present. BMAD's current documentation also permits small fixes to go directly to building without a full planning sequence. [13]

Use those routes deliberately:

- Keep acceptance examples, relevant decisions, implementation, focused proof and review tied to one owner/change record. Use planning agents when a product or architectural question needs resolution.
- Avoid regenerating PRDs, architectures and full story hierarchies for routine changes. Preserve accepted ADRs; maintain current indexes and supersession links rather than editing their history.
- Measure each review layer's unique supported findings, missed issues and cost before changing it. Agreement between several agents is not independent behavioral proof.
- Use the existing `bmad-walkthrough` when you need to understand consequential changes. A useful delivery packet contains changed behavior, linked code, acceptance evidence, limitations and recovery implications. It should fit your review capacity. The Radar warns that approval without realistic understanding becomes human-in-the-loop theater. [8]

OpenSpec is the first challenger to test: the current Radar rates it Trial and reports positive experience with persistent specs and change deltas. [12] Compare a few representative tasks with BMAD's smallest appropriate route, holding the harness, model, starting state and acceptance criteria as constant as possible. Count documentation upkeep, repairs and human comprehension alongside tokens and time. Small samples give an operational signal, not a statistically established productivity effect.

OpenSpec is not automatically lighter. Its default flow also creates proposal, specification, design and task artifacts; reducing that set requires schema customization, and its verification workflow is not installed by default. The first feasibility check is whether it can work with the existing owner specifications and ADRs without duplicating product truth. If that requires maintaining another custom framework, its advantage may disappear. [29] Preserve independent acceptance checks and meaningful review through any replacement. The current BMAD-only policy remains in effect until deliberately superseded; the proposed comparison is a decision item, not a silent policy change.

Switching is justified when the lighter workflow repeatedly produces equally trustworthy results with materially less total effort. Staying is justified when BMAD catches consequential omissions at an acceptable cost. Existing architecture/readiness and release rules remain binding during either experiment.

**Choose the observability experience and storage together; Grafana is optional.**

For a fresh metrics/logs setup, **single-node VictoriaMetrics plus VictoriaLogs is my lead modular candidate**. Grafana is a mature possible interface, not a required choice. For diagnosing customer requests across services, **SigNoz is the first integrated alternative to evaluate**. Neither has demonstrated lower total cost here. Compare the smallest useful deployment and a hosted option before choosing. Prometheus remains credible when native PromQL/rule behavior, existing working configuration or demonstrated simplicity favors it; there is no need to install it first to justify VictoriaMetrics later.

Grafana queries and presents data and can evaluate alerts. Prometheus and VictoriaMetrics provide metrics collection/storage/query functions. Logs and traces require their own storage choices; adding Grafana does not automatically provide those. [18]

VictoriaMetrics is **Adopt in November 2026**. The Radar's Prometheus page last records Trial in 2017 and Grafana's last records Adopt in 2017; both explicitly say they are absent from the current edition. Those old rings are not a current ranking against VictoriaMetrics. [17][24][25]

VictoriaLogs is **Trial in November 2026**. Its structured-log search supports investigation across arbitrary fields, which can suit tracing an operation through agent and application activity. Use safe operation/trace references; sensitive payloads remain excluded under ADR-0023. VictoriaMetrics stores metrics and VictoriaLogs stores logs; together they do not store traces. Both have native UIs, so a logs-first proof need not introduce Grafana immediately. [30]

| Alternative | Why it deserves consideration | Startup tradeoff |
| --- | --- | --- |
| SigNoz | Integrated logs, metrics, traces, investigation and alerts; Thoughtworks rated it Trial in April 2026, absent from the current edition. [31] | Strongest alternative for customer-request diagnosis. Self-hosting still requires operating ClickHouse, telemetry collection and backups; the current Docker guide requires at least 4 GB. Compare hosted cost with your time. [32] |
| Perses | A focused Grafana dashboard replacement, with an open dashboard specification and dashboards as code. [33] | Keeps separate telemetry backends and alerting. Grafana dashboard migration is best effort and excludes alerts/users. No confirmed Radar rating in this research. |
| OpenObserve | Integrated SQL-oriented logs, metrics, traces and alerts, with a simple single-node entry point. [34] | Current edition matrix gives OSS users/service accounts full access; SSO/RBAC requires Enterprise and HA mode. Check the operating shape needed for future teammates, not just the solo demo. [35] |

Pilot only the two strongest shapes: the modular Victoria stack and SigNoz. If infrastructure metrics/log search are the immediate need, start with Victoria; if customer-request diagnosis is the pain, start with SigNoz. Feed the same sanitized workload and compare time to diagnose a seeded fault, resource use, retention cost, alert delivery, backup/restore and a read-only teammate's access. If tracing is required, count the modular stack's extra trace backend in its costs. OTLP helps future ingestion portability; it does not migrate stored history, dashboards or alerts automatically. See [the detailed observability comparison](digests/observability-r2.md).

Do not begin with clustering merely for future growth. The checked-in initial host record describes 2GB RAM; its latest publication entry records six services. These dated observations are not a live capacity measurement. Establish headroom before co-locating monitoring. Include compute, storage, backups, upgrades and interruptions to customer delivery when comparing self-hosted and managed options. Keep an external availability signal so host loss is observable.

**Metrics backend details.**

| Consideration | Grafana + Prometheus | Grafana + single-node VictoriaMetrics |
| --- | --- | --- |
| Initial shape | Prometheus scrapes, stores, queries and evaluates rules; Grafana presents results. [27] | VictoriaMetrics can scrape, store and query in one process; Grafana presents results. `vmagent` is optional. [19][20] |
| History | Retention is configurable; 15 days is only the default when no time/size retention is set. Longer history is possible. [19] | A candidate when history or resource pressure matters; community single-node has one retention period per instance. [20] |
| Queries | Native PromQL behavior. | MetricsQL supports PromQL-style queries but has deliberate semantic differences. Validate dashboards and rules. [21] |
| Alerts | Native rules can feed Alertmanager; Grafana-managed alerts are another option. [18][27] | Choose Grafana-managed alerts or `vmalert` plus Alertmanager. The latter adds a rule-evaluation component. [22] |
| Recovery | Local storage is not a replicated cluster. Plan snapshots and restore. [19] | Single-node also lacks application-level replication. Snapshot and backup/restore tooling does not itself provide high availability. [20] |
| Economics | Measure resources and operator effort on the intended workload. | Evaluate the same workload and retention; vendor efficiency claims do not establish your savings. |

Use one metrics backend initially. Prometheus remote-writing to VictoriaMetrics is a valid incremental path when retaining an existing Prometheus deployment, but adding both to a new small setup increases components. Check the actual dashboard destination when querying historical data. [19][20]

For a backend trial, declare desired history and resource/restore budgets first. Feed representative samples to a disposable instance, measure RAM, disk growth, query latency and operator effort, and prove one backup/restore and one alert/recovery cycle. Specifically compare sparse samples, counter resets, absent series and `rate`/`increase` results: MetricsQL intentionally differs from PromQL. Promote the candidate only when it meets the declared budgets and the rules retain their intended meaning. These are proposed acceptance checks, not benchmark results. [21]

**ODCS, mise, OpenCode and cheaper Google models deserve distinct trials.**

| Candidate | Current evidence | Recommendation for this startup |
| --- | --- | --- |
| mise | Adopt, November 2026; shared tools, environment and task configuration. Locks can record platform-specific tool artifacts/checksums, with backend-specific limits. [36][37] | Early trial for consistent Node/Python/tool setup and a clear command entry point. Preserve qualified artifacts and dependency locks. Retire duplicate bootstrap code once equivalence is proven; avoid two competing pin lists. |
| ODCS | Open Data Contract Standard, Adopt, November 2026; describes dataset structure, meaning, quality, ownership and service expectations. Separate Data Contract CLI can lint and test actual data. [38][39] | Use for a real import/export or data product with a producer and consumer. Start with one dataset and executable quality checks. It does not replace OpenAPI, migrations or runtime authorization, or authorize cross-owner table access. |
| OpenCode | Adopt, November 2026; supports provider/model selection and configurable agents. Its permissions are not an OS sandbox. [40][41] | Trial as a coding harness, separately from BMAD/OpenSpec. Hold the model constant where possible; compare completed work, review effort, isolation and future team handoffs. Avoid building a custom enterprise harness around it. |
| Gemini Flash-Lite | Current stable 3.1 and 3.5 variants have low published token prices; local code quality and savings are unproven. [42][43] | Trial explicit extraction, bounded summaries and mechanical changes with strong checks. Keep consequential design and unexplained failures on the proven route until evidence supports expansion. Include retries and escalation in cost. |

As accessed on 2026-11-15, standard paid Developer API text rates per million tokens are **$0.25 input / $1.50 output** for `gemini-3.1-flash-lite`, and **$0.30 / $2.50** for `gemini-3.5-flash-lite`. Output-token pricing includes thinking tokens; cache storage and tools can add charges. These are list prices, not measured costs or a comparison with existing subscription headroom. Recheck before spending. [42] For source-code trials, verify the paid API route and its data terms rather than assuming a consumer subscription or free tier has the same conditions. [44]

The toolchain and data-contract trials have different adoption triggers. mise can help today's development and the next developer immediately. ODCS becomes valuable at an actual data exchange: a schema-valid file can still contain wrong dates, units, duplicates or stale data. Prove both contract validation and actual-data failures before standardizing it. Additional setup detail and source metadata are in [ODCS/mise](digests/odcs-mise-r2.md) and [OpenCode/Google](digests/opencode-google-r2.md).

Other relevant Radar improvements include **ast-grep** for a few deterministic structural rules and **Promptfoo** for a small repeatable model/tool evaluation corpus, both Trial. **Hunk**, Assess, is an optional human diff-review experiment. [45] Favor those tied to a recurring failure or review difficulty. **CALM** architecture-as-code and **production-aware agents**, both Assess, belong later: the former needs a concrete advantage over existing architecture checks; the latter needs useful, scoped operational evidence first. [46] This is a broad screen with focused deep dives, not an exhaustive tool-by-tool evaluation of every Radar entry.

**Monitor whether the products work and whether the factory works.**

| View | Start with | Keep out of metric labels |
| --- | --- | --- |
| Application operation | Availability, request rate/errors/latency; worker heartbeat and oldest pending work; pool saturation; disk; recovery-point age; failed release/migration. | User, organization or request IDs; full URLs; business payloads. |
| Factory delivery | Accepted-change lead time; human review time; repair count; check failures; attributable input/cache/output usage; cost when billing is known. | Run IDs, commit hashes, prompts, stack traces and arbitrary error text. |
| Human understanding and quality | Source-linked walkthrough and acceptance record; later defects and difficult recovery cases. | Do not turn an agent's self-score into an acceptance or quality fact. |

Use bounded dimensions such as application, environment, workflow, model and result. Detailed per-change evidence belongs in the existing records or a small ledger, with dashboard links to it. Every new label combination creates another time series; high-cardinality investigative detail belongs elsewhere. [23] Both metrics products can accept OpenTelemetry metrics, but that alone does not provide distributed tracing. Add trace instrumentation when it resolves a concrete cross-service diagnostic gap. [20][26]

For factory accounting, the existing usage reader should remain the source for observed model metadata. Do not double-count cached input or reasoning tokens, confuse summed overlapping agent durations with elapsed delivery time, or turn subscription usage into an invented invoice. Repairs, acceptance and human time need their own evidence. Dashboards can reveal correlations; they cannot establish that a model or workflow caused an improvement. Prometheus itself cautions against treating sampled metrics as exact billing records. [27]

**Other benefits and things to reconsider.**

Your sole-developer constraint makes continuity especially important: future you must be able to understand, operate and recover the system after time away. The Radar's historical cognitive-debt warning is relevant here, although its last assessment was April 2026 rather than a new Vol35 blip. [16]

Several less obvious opportunities follow from the combined evidence:

- Measure useful software reaching users. Factory maintenance should be tied to a recurring failure or a first real consumer, preventing platform work from absorbing the benefit of automation.
- Keep one main implementation stream initially, with narrow parallel exploration/review where useful. Increase parallelism only while integration and human review keep up.
- Treat plugins, MCP tools and agent permissions as a software supply chain. Pin what is relied upon, expose only task-needed capabilities, and test sandbox boundaries before unattended work. [11]
- Turn recurring mistakes into a focused test or correction of current guidance. Avoid appending another permanent global paragraph for every incident. [14]
- Preserve portability through owned source, tests, standard metrics and explicit contracts. Self-hosting models, operating GPUs or introducing a routing service should wait for a measured requirement and a total-cost comparison.

Defer an autonomous swarm, a custom enterprise agent platform, speculative generalized scaffolding, and a second task/specification database. Also defer changing languages, runtimes or the silo architecture simply because a Radar item is attractive. Existing contracts and tests are valuable investments. None of these deferrals means the technologies are generally unsuitable; the anticipated solo maintenance cost currently lacks a demonstrated return.

**Work through one ordered decision list.**

The [decision list](adoption-decisions.md) defines the problem, smallest trial, acceptance/stop criteria and downstream owner for each proposal. Start with a light baseline and the BMAD/OpenSpec feasibility comparison, then mise and executable feedback. Follow with model routing, OpenCode, observability and the first applicable ODCS use case. Human walkthroughs accompany consequential changes throughout. Run one main tooling experiment at a time; move an urgent customer diagnosis or reliability problem ahead of this default order.

Record adopt, continue trial, defer or reject, with the evidence and what is retired. A deferred candidate needs a concrete reopening trigger. Use cost per accepted result, human time, escaped defects, diagnostic time and onboarding effort; raw tokens, generated documents and commits are secondary measures. Hold methodology, harness and model changes separate where practical. Do not spend weeks building a benchmark platform before making a small decision.

Until a deliberate workflow replacement is adopted, downstream changes use current BMAD delivery, owner specs and applicable `_bmad/custom/` overrides. A replacement must retire superseded instructions and preserve canonical product truth and safeguards. Monitoring belongs under ADR-0037; privacy under ADR-0023. Scaffold, UI, context, documentation and ADR impacts belong in the consuming delivery. The decision list is an assessment queue, not a second feature tracker or delivery lifecycle.

**Evidence and limits.**

The local applicability record is [digests/applicability-r1.md](digests/applicability-r1.md). Key inspected sources are [BMAD usage policy](/home/ck/repos/innodat/agriplatform/platform/docs/development/bmad-codex-usage.md), [TokenEconomizer pilot](/home/ck/repos/innodat/agriplatform/platform/docs/development/tokeneconomizer-trial.md), [factory CI](/home/ck/repos/innodat/agriplatform/.github/workflows/factory-checks.yml), [current builder guidance](/home/ck/repos/innodat/agriplatform/platform/builder-cli/README.md), and [ADR-0037](/home/ck/repos/innodat/agriplatform/platform/docs/architecture/decisions/0037-operational-alerts-and-incident-grouping.md).

Factory checks now exist, and Leave entry generation has advanced since the October research. No current claim here depends on that older report. No application tests, live infrastructure probes, performance benchmarks, paid product trials or deployment actions were run for this documentary assessment. Existing unrelated working-tree changes were preserved.

External evidence is primarily practitioner experience and product documentation. Product facts are distinguished from judgments about applicability and return on investment. Open questions include actual human time and billing per accepted change, completed pilot results, monitoring outside this repository, ingest/history/headroom, notification requirements and future teammate permissions. The follow-up digests cover [startup selection](digests/selection-r2.md), [ODCS/mise](digests/odcs-mise-r2.md), [OpenCode/Google](digests/opencode-google-r2.md) and [observability](digests/observability-r2.md). Resolve local unknowns through bounded measurements before committing to a replacement.

**Source register.** All accessed 2026-11-15. “Medium” denotes a credible primary source without independent outcome validation for this factory; historical ratings are historical facts only. Product documentation is undated unless indicated.

| Ref | Supports | Publisher and source | Publication/update | Confidence |
| --- | --- | --- | --- | --- |
| [1] | Edition and interpretation | [Thoughtworks Radar](https://www.thoughtworks.com/radar) | Nov 2026 | Medium |
| [2] | BMAD/documentation warning | [Thoughtworks: documentation sprawl](https://www.thoughtworks.com/radar/techniques/ai-driven-documentation-sprawl) | 2026-11-04 | Medium |
| [3] | Selective context | [Thoughtworks: progressive disclosure](https://www.thoughtworks.com/radar/techniques/progressive-context-disclosure) | 2026-11-04 | Medium |
| [4] | Measure context economics | [Thoughtworks: context profiling](https://www.thoughtworks.com/radar/techniques/context-profiling) | 2026-11-04 | Medium |
| [5] | Model routing caveats | [Thoughtworks: frontier model usage](https://www.thoughtworks.com/radar/techniques/blanket-frontier-model-usage) | 2026-11-04 | Medium |
| [6] | Test sensitivity | [Thoughtworks: mutation testing](https://www.thoughtworks.com/radar/techniques/mutation-testing) | 2026-11-04 | Medium |
| [7] | Review by risk | [Thoughtworks: human oversight](https://www.thoughtworks.com/radar/techniques/risk-tiered-human-oversight) | 2026-11-04 | Medium |
| [8] | Meaningful approval | [Thoughtworks: approval theater](https://www.thoughtworks.com/radar/techniques/human-in-the-loop-theater) | 2026-11-04 | Medium |
| [9] | Human understanding | [Thoughtworks: visual plans](https://www.thoughtworks.com/radar/techniques/interactive-visual-plans-with-agents) | Nov 2026 | Medium |
| [10] | Evaluate the factory | [Thoughtworks: harness evaluation](https://www.thoughtworks.com/radar/techniques/harness-quality-evaluation) | 2026-11-04 | Medium |
| [11] | Conditional autonomy | [Thoughtworks: unattended builds](https://www.thoughtworks.com/radar/techniques/unattended-overnight-agentic-builds) | 2026-11-04 | Medium |
| [12] | Alternative workflow | [Thoughtworks: OpenSpec](https://www.thoughtworks.com/radar/tools/openspec) | 2026-11-04 | Medium |
| [13] | BMAD small-change support | [BMad Code: current documentation](https://docs.bmad-method.org/) | Undated | High for documented intent; local route corroborated |
| [14] | Instruction maintenance | [Thoughtworks: instruction bloat](https://www.thoughtworks.com/radar/techniques/agent-instruction-bloat) | 2026-11-04 | Medium |
| [15] | Delivery bottlenecks | [Thoughtworks: delivery mapping](https://www.thoughtworks.com/radar/techniques/path-to-production-mapping) | Nov 2026 | Medium |
| [16] | Historical cognition warning | [Thoughtworks: cognitive debt](https://www.thoughtworks.com/radar/techniques/codebase-cognitive-debt) | 2026-04-15 | Medium |
| [17] | Current VM Adopt | [Thoughtworks: VictoriaMetrics](https://www.thoughtworks.com/radar/platforms/victoriametrics) | 2026-11-04 | Medium for operational transfer |
| [18] | Grafana role | [Grafana Labs: fundamentals](https://grafana.com/docs/grafana/latest/fundamentals/) | Undated | Medium |
| [19] | Retention and storage | [Prometheus: storage](https://prometheus.io/docs/prometheus/latest/storage/) | Undated | Medium |
| [20] | VM collection and recovery | [VictoriaMetrics: single-node](https://docs.victoriametrics.com/victoriametrics/single-server-victoriametrics/) | Undated | Medium |
| [21] | Query differences | [VictoriaMetrics: MetricsQL](https://docs.victoriametrics.com/victoriametrics/metricsql/) | Undated | Medium |
| [22] | Alert topology | [VictoriaMetrics: vmalert](https://docs.victoriametrics.com/victoriametrics/vmalert/) | Undated | Medium |
| [23] | Cardinality and signals | [Prometheus: instrumentation](https://prometheus.io/docs/practices/instrumentation/) | Undated | Medium |
| [24] | Archived Prometheus rating | [Thoughtworks: Prometheus](https://www.thoughtworks.com/radar/tools/prometheus) | 2017-11-30 | Medium; historical |
| [25] | Archived Grafana rating | [Thoughtworks: Grafana](https://www.thoughtworks.com/radar/tools/grafana) | 2017-03-29 | Medium; historical |
| [26] | OTLP metrics scope | [Prometheus: OpenTelemetry](https://prometheus.io/docs/guides/opentelemetry/) | Undated | Medium |
| [27] | Prometheus architecture and billing limits | [Prometheus: overview](https://prometheus.io/docs/introduction/overview/) | Undated | Medium |
| [28] | Experience and sample limits | [Thoughtworks: FAQ](https://www.thoughtworks.com/radar/faq) | Undated | High for stated method |
| [29] | OpenSpec artifact and verification defaults | [OpenSpec README](https://github.com/Fission-AI/OpenSpec/blob/main/README.md), [customization](https://openspec.dev/docs/customize), [setup](https://openspec.dev/docs/setup) | README modified 2026-11-11; docs undated | High for documentation; local fit untested |
| [30] | VictoriaLogs ring and signal scope | [Thoughtworks: VictoriaLogs](https://www.thoughtworks.com/radar/platforms/victorialogs), [Victoria integrations](https://docs.victoriametrics.com/opentelemetry/), [VL quickstart](https://docs.victoriametrics.com/victorialogs/quickstart/index.html) | Radar 2026-11-04; docs undated | High for role/ring; local economics untested |
| [31] | Historical SigNoz Trial | [Thoughtworks: SigNoz](https://www.thoughtworks.com/radar/platforms/signoz) | 2026-04-15 | High; historical |
| [32] | SigNoz components and prerequisite | [SigNoz architecture](https://signoz.io/docs/architecture/), [Docker install](https://signoz.io/docs/install/docker/) | Undated | High for documented shape |
| [33] | Perses scope and migration limits | [Perses overview](https://perses.dev/docs/perses/latest/overview/), [migration](https://perses.dev/docs/perses/latest/migration/) | Undated, v0.55 docs | High for documented scope |
| [34] | OpenObserve scope and architecture | [OpenObserve docs](https://openobserve.ai/docs/), [architecture](https://openobserve.ai/docs/architecture/) | Architecture updated 2026-11-13 | High for documented shape |
| [35] | OpenObserve access/edition boundary | [OpenObserve edition matrix](https://openobserve.ai/downloads/) | Undated | High for advertised boundary; verify selected release |
| [36] | mise current Adopt | [Thoughtworks: mise](https://www.thoughtworks.com/radar/tools/mise) | 2026-11-04 | High for ring |
| [37] | Tool locks and CI | [mise lock](https://mise.jdx.dev/dev-tools/mise-lock.html), [CI](https://mise.jdx.dev/continuous-integration.html) | Undated, v2026.11.8 docs | High for documented capability |
| [38] | ODCS current Adopt | [Thoughtworks: ODCS](https://www.thoughtworks.com/radar/languages-and-frameworks/open-data-contract-standard-odcs) | 2026-11-04 | High for ring |
| [39] | ODCS scope and executable checks | [Bitol standard](https://bitol-io.github.io/open-data-contract-standard/latest/), [Data Contract CLI](https://cli.datacontract.com/) | Undated, standard v3.2.0 | High for documented scope; local checks unproven |
| [40] | OpenCode current Adopt | [Thoughtworks: OpenCode](https://www.thoughtworks.com/radar/tools/opencode) | 2026-11-04 | High for ring |
| [41] | Harness capabilities and isolation limits | [OpenCode models](https://opencode.ai/docs/models), [permissions](https://opencode.ai/docs/permissions) | Undated | High for documented behavior |
| [42] | Gemini list prices | [Google Developer API pricing](https://aistudio.google.com/docs/pricing) | Undated live tariff | High for published rate; not realized savings |
| [43] | Current Gemini stable models | [Google model catalog](https://aistudio.google.com/docs/models) | Undated live catalog | High for documented status |
| [44] | Paid/free data conditions and billing | [Google API terms](https://aistudio.google.com/docs/terms), [billing](https://aistudio.google.com/docs/billing) | Terms effective 2026-03-23; billing undated | High for stated terms; account eligibility unverified |
| [45] | Further quality/review candidates | [Thoughtworks: ast-grep](https://www.thoughtworks.com/radar/tools/ast-grep), [Promptfoo](https://www.thoughtworks.com/radar/languages-and-frameworks/promptfoo), [Hunk](https://www.thoughtworks.com/radar/tools/hunk) | 2026-11-04 | Medium for applicability |
| [46] | Later architecture/runtime candidates | [Thoughtworks: CALM](https://www.thoughtworks.com/radar/languages-and-frameworks/calm), [production-aware agents](https://www.thoughtworks.com/radar/techniques/production-aware-coding-agents) | 2026-11-04 | Medium for applicability |

The computed [staleness map](staleness.json) gives **2027-02-04** as the earliest dated-claim recheck (AI landscape). Technique/architecture records use a two-year maximum, but refresh the Radar with its next edition. Undated compatibility docs were excluded from date arithmetic rather than assigning an invented publication date; recheck them before implementation or upgrades. Recheck live model prices, availability, licensing and access-feature boundaries immediately before a trial or purchase. The fourteen tracked claims have six independent-source corroborations and eight without independent outcome/capability validation; this is a narrow ledger, not a count of all facts or a claim that uncorroborated statements are false. Follow-up facts and limitations are recorded in their cited digests; none of the new local suitability or cost recommendations has experimental validation.

Mechanical citation validation and fresh-context primary-source spot-checks are recorded in [verification.md](verification.md) and [verification-r2.md](verification-r2.md). These validate source attribution, not application correctness or measured savings.
