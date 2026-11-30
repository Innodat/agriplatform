# Observability reassessment: storage choices and genuine dashboard alternatives

Research date/access date: **2026-11-15**. Scope: a startup serving SMB customers, with a sole developer operating a small estate and preparing for 2–5 developers. Priorities are low operator effort, actionable diagnosis, customer-facing reliability and predictable total cost. No repository inspection or deployment performed. Ten web calls; primary sources only. Recommendations below are analyst judgments, not measured performance results.

## Decision

Run **two competing, bounded pilots**: (A) Grafana + single-node VictoriaMetrics + single-node VictoriaLogs, and (B) SigNoz. Treat B as a serious replacement for the incumbent experience, not an add-on that must coexist indefinitely. A tests the Radar's current storage recommendations; B tests whether integrated investigation and application performance workflows make the next teammate more effective. For this SMB-serving startup, **pilot SigNoz first** when customer-request diagnosis is the primary need; choose A first if infrastructure metrics/log search dominate or SigNoz's resource prerequisite cannot fit. Unknown ingest, retention, RAM, disk budget, recovery objective and identity requirements prevent an unconditional adoption winner.

Thoughtworks' production experience is useful evidence for a shortlist; its enterprise and brownfield context does not require copying enterprise capacity or HA into this startup. The strongest argument **against SigNoz first** is that unified UI does not eliminate ClickHouse, collection, backup or upgrades: for a small estate dominated by host metrics and logs, that footprint and product-specific models may buy little. The strongest argument against A is that apparent component simplicity can hide integration work: independent signal stores, alert ownership, correlations, authentication and a separate trace backend. Test which burden actually consumes operator time. [S01–S03, S06–S13]

## What the Radar actually says

| Tool | Verified current/historical status | Interpretation |
|---|---|---|
| VictoriaMetrics | **Adopt, November 2026, Vol. 35**; historical blip **Trial, October 2022**. | Current PDF and platforms listing establish Adopt. One research retrieval returned the older page; the lead's direct refetch on 2026-11-15 also showed Adopt, updated 2026-11-04. Use the current edition rather than an older cached entry. [S01, S04] |
| VictoriaLogs | **Trial, November 2026**, published November 4; dedicated blip shows this entry. | Thoughtworks reports successful use for AI cloud infrastructure and values arbitrary-field/high-cardinality structured-log searches relative to Loki's label-design needs. This is contextual practitioner evidence, not a forecast of our RAM/disk savings. [S02] |
| SigNoz | **Trial, April 2026**; dedicated blip explicitly **not on current edition**. No SigNoz text found in the current PDF. | Recent positive evidence still matters; do not mislabel it a Vol. 35 Trial entry. [S03, S01] |
| Grafana | Historical **Adopt, November 2016 and March 2017**; dedicated page explicitly not current. | Historical endorsement, not a freshly revalidated November 2026 Adopt status. [S05] |
| OpenObserve / Perses | Neither name found in the Vol. 35 PDF; targeted Thoughtworks-domain searches did not establish historical blips. | **No confirmed Thoughtworks status**, not “Hold,” “Caution,” or proof Thoughtworks rejects either tool. Historical absence is not proven exhaustively. [S01] |

The Vol. 35 VictoriaMetrics blip describes both single-node and clustered approaches and production success at substantial scale. That supports its growth path; it does not make clustering a prerequisite for the pilot. Translate the evidence into confidence about a future path, while measuring the small deployment needed today. [S01]

## Keep the layers separate

**Grafana and Perses are dashboard/query interfaces. VictoriaMetrics stores metrics; VictoriaLogs stores logs. Neither of those two stores supplies traces.** Victoria's documentation separately identifies VictoriaTraces for traces and describes Grafana correlations across its signal-specific backends. Do not describe “VictoriaMetrics + VictoriaLogs” as a complete three-signal replacement. SigNoz and OpenObserve each provide their own integrated UI plus storage/investigation stack. Replacing Grafana alone is therefore a different decision from replacing a log database. [S06, S07, S09, S14, S17]

| Credible shape | Components and queries | Alerting, OTel and practical tradeoff |
|---|---|---|
| **A. Grafana + VictoriaMetrics + VictoriaLogs** | Start with independent single-node stores and Grafana; collection may use an OTel Collector and/or existing Prometheus collection. MetricsQL accepts PromQL-style queries with documented semantic differences; logs use LogsQL. Built-in UIs and HTTP APIs also support investigation without Grafana. [S06–S08, S19, S20] | Both stores support native OTel ingestion. Grafana plugin supports log exploration, live streaming, dashboards and alerts. Alternatively use vmalert + Alertmanager; log recording/alert-state persistence uses remote-write storage. This modularity gives independent replacement paths but requires explicit ownership of alerts and correlations. [S06, S08, S21] |
| **B. SigNoz** | Integrated React UI/API, ruler and Alertmanager in the SigNoz binary; SigNoz OTel Collector writes to ClickHouse. Current standalone install uses Foundry to generate/manage Docker Compose; legacy bundled Compose/install scripts were deprecated at v0.130.0. Current guide requires at least 4 GB allocated to Docker: an install prerequisite, not a measured workload sizing result. [S09, S10] | Visual builder and ClickHouse SQL cover all three signals; PromQL covers metrics. Query/alert UI and bundled evaluation/routing reduce components the team integrates itself. OTel-native collection is first-class. It introduces ClickHouse operation and product-specific query/dashboard models. [S09, S11–S13] |
| **C. OpenObserve** | Integrated logs, metrics, traces and dashboards, with SQL and PromQL. Single-node defaults to SQLite + local disk; single-node object storage is also supported. HA changes the shape substantially: Kubernetes, object storage, PostgreSQL, NATS, and router/ingester/compactor/querier/scheduler roles. [S14, S15] | OTLP HTTP/gRPC ingestion; alert conditions over logs/metrics/traces with SQL/builder and notifications. Compelling SQL-centered integrated alternative, but evaluate the security-edition/deployment transition before growing beyond one operator. Do not assume the easy single-node evaluation is the same operating shape as team-ready Enterprise authentication. [S16, S18, S22] |
| **D. Perses + chosen backends** | A credible focused Grafana alternative: CNCF Sandbox dashboard project, dashboard-as-code tooling, and open dashboard specification. Current overview covers Prometheus, Tempo, Loki and Pyroscope; Victoria's current OTel integration docs additionally list Prometheus-compatible VictoriaMetrics and VictoriaLogs plugins. Query languages belong to backends. [S06, S17] | Perses does not replace telemetry stores or collection. Keep a separate alerting path, such as vmalert/Alertmanager for A; this research did not establish a Perses integrated alert-evaluation equivalent. Migration tooling handles Grafana **dashboards only**, best effort; it does not migrate alerts/users and has plugin coverage limits. This is a genuine UI pilot if dashboard-as-code/open specification is valuable, not a drop-in promise. [S17, S21, S23] |

## OSS, commercial and teammate-access caveats

- **Victoria:** Community editions are open source; VictoriaLogs and VictoriaMetrics LICENSE files are Apache 2.0. Enterprise is a separate distribution/contract. Current Enterprise documentation lists such extras as downsampling/multiple retention features for metrics and automatic certificates/mTLS for logs. Enterprise binaries accepting `-eula` rather than verifying a key do **not** mean unrestricted production use: docs still require a valid contract/permit for production. [S24, S25]
- **Grafana:** core open-source licensing is AGPLv3. OSS has basic permissions, while datasource permissions and expanded RBAC are Enterprise features. Crucially, the official roles page says users can by default query any datasource in their Grafana organization. A dashboard folder restriction is not a data isolation boundary; test actual teammate/service-account query access. [S26, S27]
- **SigNoz:** core outside `ee/` and `cmd/enterprise/` is MIT Expat; enterprise portions have their own license. Do not repeat the blanket claim that “all SSO is paid”: the May 27, 2025 announcement puts Google OAuth and API keys in Community. Current pricing describes additional SSO/SAML/audit/enterprise features separately; verify the intended IdP and fine-grained authorization on the exact self-hosted release. The broad pricing wording and specific Community announcement need qualification rather than conflation. [S28–S30]
- **OpenObserve:** AGPL-3.0 OSS versus commercial Enterprise. The current download matrix says OSS supports all three signals/dashboards/alerts but all users have full access and service accounts have full access. It lists SSO and role-based access in Enterprise **requiring HA mode**; Enterprise is advertised free up to 50 GB/day. This is a licensing allowance, not a low-operating-cost finding, nor equivalent to OSS rights. The same matrix names OSS user roles while saying they lack effective differentiated access: verify actual boundary behavior. [S22]
- **Perses:** Apache 2.0; official docs include authentication and authorization concepts. This research confirms these facilities exist, not that every IdP or datasource permission requirement is satisfied. Include an authorization test in a UI pilot. [S31, S32]

## Migration and exit are different kinds of portability

OTLP reduces coupling of **future ingestion**; it does not automatically migrate stored history, queries, alerts, identities or dashboards. This is an architectural inference from the different APIs/models and migration scope documented below.

| Shape | Concrete entry/exit approach | Remaining proof |
|---|---|---|
| A | Change a copied dashboard's datasource and compare results; VM exposes JSON-line/CSV exports and imports, while VL exposes query results via HTTP and CSV. Keep alerts/configuration as reviewed files. [S19–S21] | MetricsQL has intentional differences from PromQL, including rate/increase behavior. Validate alert thresholds and counter-reset/window edge cases. A query API export is not a demonstrated lossless bulk migration; prove bounded VL export/reingestion. [S19, S20] |
| B | Route a second OTel exporter to the pilot; preserve source instrumentation. Use SQL/APIs to investigate portability; SigNoz publishes versioned API reference. [S09, S11, S33] | No complete lossless SigNoz-to-another-product historical migration was verified. ClickHouse storage and SQL accessibility do not make dashboards, schema or alert rules interchangeable. Demonstrate extracting a small representative history and reconstructing one alert/dashboard before adoption. |
| C | Route OTel to the pilot; use SQL search API and inspect a representative stored-data extraction. OpenObserve documents Parquet storage and a SQL/time-filtered search API. [S15, S16, S34] | Parquet is a useful exit affordance, not proof another system understands its schema/index/metadata or accepts a full export. Prove trace/log correlation and metric temporality survive a representative extraction. |
| D | Best-effort Grafana dashboard importer; keep original dashboards and compare panels. [S23] | Alerts/users require separate work; unsupported plugins require redesign. A later exit may need translating the Perses dashboard model despite its open specification. |

## Pilot design and decision criteria

These are proposed acceptance criteria, not vendor claims or an implementation authorization.

1. **One bounded workload, two rivals.** Use one real representative application/request path plus one worker and host/container telemetry; avoid synthetic success-only dashboards. Feed identical sanitized OTel signals to A and B for a short fixed window. Add a trace backend to A only if tracing is a requirement, recording the added operations. Do not copy prompts, credentials or sensitive payloads merely to exercise AI observability.
2. **Investigation task.** Seed a slow dependency, an error and a worker retry. Starting from an alert, find the operation/trace and relevant logs. Record human time, missing context, query changes and documentation a future teammate needs.
3. **Actual resource/retention evidence.** Before running, set a RAM/CPU/disk budget and retention goal; record idle/loaded use, daily growth, query latency under ingest, restart recovery and retention behavior. Vendor “cheaper/faster” claims and Thoughtworks' other workload do not replace these measurements. Explicitly configure VL retention: quickstart defaults to seven days and drops out-of-range entries. [S07]
4. **Operational proof.** Make an alert fire and resolve through the intended notification path; restart the stack; restore from a small backup; rotate credentials; verify a read-only teammate and agent identity cannot read forbidden telemetry. For A, choose Grafana-managed or file-managed alert ownership deliberately. The VL plugin currently cannot display datasource-managed vmalert rules in Grafana Alerting UI. [S21]
5. **Exit proof.** Repoint ingestion without modifying application instrumentation, export one time-bounded dataset, reconstruct one critical alert/dashboard, and record gaps. Prefer the stack that meets the budget and lets a new teammate repeat the investigation from a short runbook.

**Conditional selection:** choose A if it wins operational/resource tests and the work is primarily metrics/logs; choose B if integrated traces/APM materially improve investigations and its ClickHouse stack fits the budget. Substitute OpenObserve for B only when SQL exploration/object-storage architecture is a stronger need and its intended Enterprise/HA/access setup is acceptable. Test Perses inside A, replacing only the UI, if eliminating Grafana or adopting its dashboard specification is a concrete objective; do not launch a third full-stack pilot by default.

**Hosted versus self-hosted is an operating-cost decision within these shapes.** SigNoz documents both Cloud and self-hosted editions; Victoria documents its Cloud offering; OpenObserve documents both modes. [S09, S24, S22] Compare a hosted quote using measured ingest/retention against self-hosted compute, storage, backups, upgrade/recovery work and interruptions to customer delivery. No current price or cheapness conclusion is asserted here. A hosted pilot can be the lower-effort first choice if data location and measured limits fit; paying for a managed service is credible for a solo founder. Require predictable retention/ingest limits and an export test before commitment. Do not run Kubernetes or replicated databases solely to imitate Thoughtworks' larger client estates. Customer-facing reliability should be judged by successful diagnosis, alert delivery and recoverability, not by the count of infrastructure components.

## Source register

Every item below was accessed **2026-11-15**. “Undated” means the fetched page did not establish a publication/update date; crawl dates are not publication dates. Confidence is confidence in the narrow documented fact, not future suitability or vendor performance claims. Each ID supplies `{URL, publisher, date, accessed, confidence}`.

| ID | URL / primary publisher | Date | Confidence |
|---|---|---|---|
| S01 | [Vol. 35 PDF](https://www.thoughtworks.com/content/dam/thoughtworks/documents/radar/2026/11/tr_technology_radar_vol_35_en.pdf), Thoughtworks | November 2026 | High; PDF text obtained through indexed search/find after direct fetch size error |
| S02 | [VictoriaLogs blip](https://www.thoughtworks.com/radar/platforms/victorialogs), Thoughtworks | 2026-11-04 | High |
| S03 | [SigNoz blip](https://www.thoughtworks.com/radar/platforms/signoz), Thoughtworks | 2026-04-15 | High |
| S04 | [VictoriaMetrics historical blip](https://www.thoughtworks.com/radar/platforms/victoriametrics), Thoughtworks | 2022-10-26 | High for history; stale for current ring |
| S05 | [Grafana history](https://www.thoughtworks.com/radar/tools/grafana), Thoughtworks | updated 2017-03-29; published 2016-11-07 | High |
| S06 | [OpenTelemetry signal integrations](https://docs.victoriametrics.com/opentelemetry/), VictoriaMetrics | undated | High for protocol/integration claims |
| S07 | [VictoriaLogs quickstart](https://docs.victoriametrics.com/victorialogs/quickstart/index.html), VictoriaMetrics | undated | High |
| S08 | [VL Grafana integration](https://docs.victoriametrics.com/victorialogs/integrations/grafana/), VictoriaMetrics | undated | High |
| S09 | [SigNoz architecture](https://signoz.io/docs/architecture/), SigNoz | undated | High for components; excludes vendor performance adjectives |
| S10 | [Standalone Docker install](https://signoz.io/docs/install/docker/), SigNoz | undated | High |
| S11 | [Querying overview](https://signoz.io/docs/querying/overview/), SigNoz | undated | High |
| S12 | [PromQL and temporality limits](https://signoz.io/docs/userguide/write-a-prom-query-with-new-format/), SigNoz | undated | High |
| S13 | [Alert management](https://signoz.io/docs/userguide/alerts-management/), SigNoz | undated | High |
| S14 | [Documentation overview](https://openobserve.ai/docs/), OpenObserve | undated | High for product scope/languages |
| S15 | [Architecture](https://openobserve.ai/docs/architecture/), OpenObserve | updated 2026-11-13 | High for components; no throughput/cheapness assertion adopted |
| S16 | [OTLP ingestion](https://openobserve.ai/docs/ingestion/logs/otlp/), OpenObserve | updated 2026-11-13 | High |
| S17 | [Perses overview](https://perses.dev/docs/perses/latest/overview/), Perses | undated; v0.55 docs | High |
| S18 | [OpenObserve alerts](https://openobserve.ai/docs/user-guide/analytics/alerts/), OpenObserve | updated 2026-11-13 | High |
| S19 | [MetricsQL](https://docs.victoriametrics.com/victoriametrics/metricsql/), VictoriaMetrics | undated | High |
| S20 | [VM data exports](https://docs.victoriametrics.com/victoriametrics/#how-to-export-data-in-json-line-format) and [VL query APIs](https://docs.victoriametrics.com/victorialogs/querying/), VictoriaMetrics | undated | High |
| S21 | [VL vmalert integration and UI limitation](https://docs.victoriametrics.com/victorialogs/vmalert/), VictoriaMetrics | undated | High |
| S22 | [Edition comparison](https://openobserve.ai/downloads/), OpenObserve | undated | High for current advertised boundaries; version verification needed |
| S23 | [Grafana migration](https://perses.dev/docs/perses/latest/migration/), Perses | undated; v0.55 docs | High |
| S24 | [Enterprise boundaries](https://docs.victoriametrics.com/enterprise/), VictoriaMetrics | undated | High |
| S25 | [VL license](https://github.com/VictoriaMetrics/VictoriaLogs/blob/master/LICENSE) and [VM license](https://github.com/VictoriaMetrics/VictoriaMetrics/blob/master/LICENSE), VictoriaMetrics | undated | High |
| S26 | [Licensing](https://grafana.com/licensing/), Grafana Labs | undated; announces 2021-04-20 transition | High |
| S27 | [Roles/permissions](https://grafana.com/docs/grafana/latest/administration/roles-and-permissions/), Grafana Labs | undated | High |
| S28 | [Source license](https://raw.githubusercontent.com/SigNoz/signoz/main/LICENSE), SigNoz | undated | High |
| S29 | [Community Google OAuth/API keys](https://signoz.io/blog/open-source-signoz-now-available-with-sso-and-api-keys/), SigNoz | updated 2025-05-27 | High for specific release announcement |
| S30 | [Pricing/edition FAQ](https://signoz.io/pricing/), SigNoz | undated | Medium for exact current self-hosted identity boundary because broad wording needs reconciliation with S29 |
| S31 | [Perses license](https://raw.githubusercontent.com/perses/perses/main/LICENSE), Perses | undated | High |
| S32 | [Authentication](https://perses.dev/docs/perses/latest/concepts/authentication/) and [authorization](https://perses.dev/docs/perses/latest/concepts/authorization/), Perses | undated; v0.55 docs | High for existence; detailed fit not audited |
| S33 | [Versioned API reference](https://signoz.io/api-reference/), SigNoz | latest entry 2026-11-13, v0.150.0 | High for API-reference availability; bulk-exit path unverified |
| S34 | [Search API](https://openobserve.ai/docs/reference/api/search/search/), OpenObserve | undated | High for SQL search; full bulk-exit path unverified |

Evidence limitations: no hands-on benchmark or deployment, no measured recovery/migration, no independent comparative resource study. No vendor speed/storage-saving ratios used in the recommendation. Thoughtworks claims are explicitly attributed experience. No confirmed Perses/OpenObserve historical Thoughtworks ring found within the bounded search. Present docs contain changes after earlier Radar assessments, so pin and recheck release-specific install/identity contracts when piloting.
