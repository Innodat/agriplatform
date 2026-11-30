---
type: bounded-semantic-citation-check
report: research.md
checked: 2026-11-15
status: complete
supported_findings: 0
---

No supported mismatch or missing material caveat was found in the four selected load-bearing claims. This is a documentary spot-check, not independent experimental validation or a full source-register audit.

| Selected claim | Primary-source check | Result |
| --- | --- | --- |
| BMAD documentation-sprawl warning versus its current small-change route | Thoughtworks rates the documentation-sprawl technique Caution, explicitly naming BMAD and Spec-kit. The BMAD homepage expressly permits small fixes to proceed directly to building without planning. The report accurately distinguishes the technique rating from a standalone BMAD rating and recognizes the documented small route. | Supported. [Thoughtworks warning](https://www.thoughtworks.com/radar/techniques/ai-driven-documentation-sprawl); [BMAD documentation](https://docs.bmad-method.org/). |
| VictoriaMetrics current rating and single-node shape | The Radar page records Adopt in November 2026. Its large-scale experience is not evidence of this repository's savings. Product documentation supports a single executable with built-in scraping, storage and query APIs, optional vmagent, one community retention period per instance, and no application-level replication. The report preserves those distinctions. | Supported. [Radar rating](https://www.thoughtworks.com/radar/platforms/victoriametrics); [single-node documentation](https://docs.victoriametrics.com/victoriametrics/single-server-victoriametrics/). |
| MetricsQL versus PromQL semantics | The documentation describes intentional differences, including the pre-window sample and lack of extrapolation for rate/increase, sparse-sample behavior, and NaN handling. The report warns about semantic differences and proposes validation of dashboards/rules rather than asserting exact equivalence or claiming a completed comparison. | Supported. [MetricsQL documentation](https://docs.victoriametrics.com/victoriametrics/metricsql/). |
| Prometheus retention | The storage documentation makes time and size retention configurable; 15 days applies when neither is set. It also documents the possibility of years of local retention with appropriate architecture and the lack of local replication. The report's retention and recovery wording is consistent. | Supported. [Prometheus storage documentation](https://prometheus.io/docs/prometheus/latest/storage/). |

The report labels its priorities and default backend choice as recommendations, product features as documented capabilities, and future trial checks as proposed measurements. It explicitly disclaims measured repository savings and controlled BMAD comparisons. The dated host observations are not presented as a live capacity measurement. No external performance claim was established from local observations.

Scope: read the named report and retrieved the six primary-source URLs linked above using three web calls. No report edits, skill invocation, code changes, benchmark runs, infrastructure probes or deployments were performed. Local applicability assertions and the remaining citations were outside this bounded check and were not independently reverified.

Final mechanical validation: `python3 .agents/skills/bmad-deep-recon/scripts/recon_kit.py citations <run>/research.md` exited 0, 27 markers/27 source rows, no dangling or orphaned citations. `tally` computed 2 corroborated and 5 uncorroborated tracked claims. `staleness` on dated records exited 0; undated sources require pre-implementation rechecks.

Editorial review: moved the monitoring default recommendation ahead of its comparison table; clarified applicability/return-on-investment wording. Kept existing paragraph labels under the active style instruction. No factual edits requested by the semantic check.
