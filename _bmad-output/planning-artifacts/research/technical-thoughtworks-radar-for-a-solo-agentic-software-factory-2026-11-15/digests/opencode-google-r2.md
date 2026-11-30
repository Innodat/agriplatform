# OpenCode and Google Gemini: bounded cost-routing candidates

Research date/access date: 2026-11-15. Eight web calls; ten cited primary sources. No installation, paid inference, account inspection, project-file inspection or performance benchmark. Prices are Google's published list prices, with no independent invoice validation. Confidence describes documentation claims separately from suitability for this user's work.

## Decision contribution

Trial OpenCode as an additional coding harness and Gemini Flash-Lite for narrow, objectively checked work. Keep the methodology decision separate: BMAD/OpenSpec organize delivery; OpenCode runs coding-agent interactions and tools; Gemini supplies model inference. A harness change does not require adopting another specification lifecycle, and cheap inference does not prove cheaper accepted changes. This is an analytical distinction and recommendation, not a claim that the three products have identical integrations.

Thoughtworks' latest OpenCode position is **Adopt**, updated **November 4, 2026**, in the November Radar edition. The page retains the April 2026 **Assess** entry; citing only that older entry would misrepresent its current recommendation. Thoughtworks reports increased adoption, customizability, and headless/server operation as strengths for organization-built harnesses. It also reports weaker session sharing/collaboration than competing harnesses, and advises considering emerging alternatives such as Pi. This is valuable practitioner evidence, not a controlled comparison establishing lower cost or superior results for this repository. [Thoughtworks, OpenCode](https://www.thoughtworks.com/radar/tools/opencode)

## Harness capabilities and boundaries

- OpenCode supports a session model selector, a model override for a command-line run, a configured default, and agent/command model choices. Select actual available catalog entries rather than guessing provider/model IDs. Availability depends on enabled models and connected credentials. Variants are model-specific; a universal `low` reasoning setting cannot be assumed. [OpenCode, Models](https://opencode.ai/docs/models)
- Agent profiles combine instructions, model preferences and permissions; project and global Markdown/JSONC definitions are supported. A subagent uses its configured model or otherwise inherits the parent session model. Changing the primary agent does not itself replace the session's separately selected model. The current documentation uses V2 fields and explicitly marks V1 agent fields deprecated, so implementation should follow the installed version rather than copy older examples. [OpenCode, Agents](https://opencode.ai/docs/agents)
- Tool rules support allow/ask/deny; later matching rules win. **These are not an operating-system sandbox**: shell tools run with the host user's filesystem, process and network authority. Current default policy broadly allows tools and outside-directory access, with prompts for environment-file reads. Custom subagents use their own permissions rather than a subset of the parent's. Thus a restricted parent alone does not establish restricted children. An isolated OS/container boundary and constrained credentials would be separate trial design choices, not protection established by these rules. [OpenCode, Permissions](https://opencode.ai/docs/permissions)
- `/connect` supplies provider credentials, then `/models` selects available models. Google and Google Vertex provider packages are documented; Vertex uses Application Default Credentials plus a project/location. OpenCode also documents a specific ChatGPT Plus/Pro sign-in route that consumes that plan's usage. That route does **not** establish Gemini API entitlement or generic cross-provider subscription funding. Confirm the exact chosen provider, authorization route and terms before trial execution. [OpenCode, Providers](https://opencode.ai/docs/providers)

For a startup serving SMBs with a future small team, model selection makes a small cost-routing experiment feasible. Adopt a maintained harness before considering custom orchestration infrastructure: Thoughtworks' enterprise-harness use case is evidence about extensibility, not a reason for this startup to build one. For a growing team, the collaboration caveat and documented permission behavior justify checking shared configuration, review handoffs and independent isolation before standardizing. These are implications of the evidence, not results from a local trial.

## Current stable Flash choices and published prices

Google's current catalog labels the following text-output families **Stable**: `gemini-3.8-flash`, `gemini-3.6-flash`, `gemini-3.5-flash-lite`, and `gemini-3.1-flash-lite`. The same catalog now also lists Gemini 4 models: Flash is therefore not the whole current Google model portfolio. It warns that `gemini-2.5-flash` is deprecated, with API access limited to existing users and automatic routing to 3.5 Flash-Lite from December 1, 2026. `gemini-2.5-flash-lite` is not deprecated, but availability is restricted to previously active users; Google recommends newer models for new projects. [Google, Models](https://aistudio.google.com/docs/models)

**USD per million tokens, Developer API paid Standard tier, text input/output; output includes thinking.**

| Exact model ID | Input | Output |
| --- | ---: | ---: |
| `gemini-3.1-flash-lite` | $0.25 | $1.50 |
| `gemini-3.5-flash-lite` | $0.30 | $2.50 |
| `gemini-3.6-flash` | $0.75 | $3.75 |
| `gemini-3.8-flash` | $0.75 | $3.75 |

The 3.6/3.8 rates apply through December 31, 2026; published January 1, 2027 rates are $1.50/$7.50. Batch token rates are half Standard; do not assume an interactive harness uses Batch. Cached-input rates are lower but explicit cache storage can add cost; do not assume every reused prompt is a hit. Grounding/tools may add charges. Standard free tiers list free tokens and product-improvement data use; ordinary paid tiers list no such improvement use. Contributor pricing is a distinct exception that permits improvement use. These are published rates, not measured job totals or Vertex prices. [Google, Developer API pricing](https://aistudio.google.com/docs/pricing)

Google specifically describes 3.5 Flash-Lite as intended for low-latency, high-throughput subagent execution, document parsing and simple extraction. Its model page reports stable ID `gemini-3.5-flash-lite`, July 2026 latest update, function calling and context caching support, and 1,048,576 input / 65,536 output token limits. This is first-party positioning/capability documentation; it does not demonstrate accepted code quality on this workspace. [Google, Gemini 3.5 Flash-Lite](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite)

## API access, privacy and budget interpretation

Developer API paid access is tied to a Cloud billing account/project, with current billing documentation describing prepay and eligible postpay routes. Do not assume a Gemini consumer-chat subscription or an unrelated coding subscription funds these calls. Billing documents also warn that agents and batch jobs can overrun a prepay balance during roughly ten minutes of billing latency; prepay is not a precise per-task spending stop. No user's account eligibility, quotas, taxes, currency conversion, discounts or credits were checked. [Google, Billing](https://aistudio.google.com/docs/billing)

The Additional Terms are effective March 23, 2026. They distinguish unpaid and paid services: unpaid inputs/outputs can be used for product/model improvement and reviewed by humans; Google says not to submit confidential, sensitive or personal information there. Paid API service requires an active billing-linked project and excludes prompt/response improvement use, while allowing limited safety/legal logging. Regional exceptions and separate grounding conditions exist. Thus “paid means no retention” would be incorrect. This digest records the documented conditions; account-specific contractual suitability remains unverified. [Google, Gemini API Additional Terms](https://aistudio.google.com/docs/terms)

## Proposed experiment, not an implementation authorization

Start with a small matched-task benchmark, changing one axis at a time:

1. Hold harness and acceptance criteria constant while comparing a Flash-Lite candidate against the current model where supported.
2. Hold the model/provider route constant while comparing the current harness with OpenCode where practical.
3. Only then evaluate the combined candidate. This avoids crediting a harness with a model price change or crediting a model with different task preparation.

Candidate tasks: extracting explicit acceptance criteria, mapping requirements to already identified tests, summarizing bounded diffs, documentation synchronization against supplied facts, and mechanical code changes with a strong oracle. These are hypotheses about good first tasks, not empirical model qualifications. Keep architecture decisions, authorization changes, migration/recovery design and unexplained failures on the established stronger route until evidence supports a change.

Use identical task packs, context limits, tool permissions, completion criteria, held-out verification and human-review standards. Record input/output/thinking and cached tokens, retries, escalations, elapsed time, reviewer time, defects and whether the result was accepted. Calculate **total accepted cost** = all model/harness/tool costs across attempts and escalation plus a stated valuation of human rework, divided by accepted tasks. Include setup and maintenance effort amortized over a realistic small-team volume. Track pass rate separately; never count a cheap failed attempt as a saving. Existing provider rates, subscription headroom and real task costs are unknown, so no percentage saving is defensible yet. A lower unit token price can be outweighed by repeated context transmission, retries or repair.

Confidence: **high** for the cited current ring, documented capability/permission semantics, stable IDs and list prices; **moderate** for documentation freshness because most live docs show no publication timestamp; **low/unproven** for local compatibility, model acceptance quality, team workflow fit and realized savings. No recommendation here concludes from training knowledge alone.

## Source register

All accessed **2026-11-15**. Google's requested `ai.google.dev` documentation URLs redirected to official `aistudio.google.com/docs` pages during retrieval. Dates below distinguish explicit dates from undated live documentation. Ten sources are cited; a separately viewed 3.8 model detail page was only corroborative and is not needed for the claims above.

| ID | Publisher / source | Published or updated date | URL |
| --- | --- | --- | --- |
| S1 | Thoughtworks / OpenCode Radar blip | Published Apr 15, 2026; updated Nov 4, 2026 | https://www.thoughtworks.com/radar/tools/opencode |
| S2 | OpenCode / Models | Undated live documentation | https://opencode.ai/docs/models |
| S3 | OpenCode / Agents | Undated live documentation | https://opencode.ai/docs/agents |
| S4 | OpenCode / Permissions | Undated live documentation | https://opencode.ai/docs/permissions |
| S5 | OpenCode / Providers | Undated live documentation | https://opencode.ai/docs/providers |
| S6 | Google / Models | Undated live catalog | https://aistudio.google.com/docs/models |
| S7 | Google / Developer API pricing | Undated live tariff; includes dated 2026/2027 rate windows | https://aistudio.google.com/docs/pricing |
| S8 | Google / Gemini 3.5 Flash-Lite | Model latest update July 2026; page publication undated | https://aistudio.google.com/docs/models/gemini-3.5-flash-lite |
| S9 | Google / Billing | Undated live documentation | https://aistudio.google.com/docs/billing |
| S10 | Google / Gemini API Additional Terms | Effective Mar 23, 2026 | https://aistudio.google.com/docs/terms |

Exact unresolved questions: which OpenCode version would be selected; whether its Google catalog exposes these exact stable IDs in the intended account/location; whether required tool contracts/reasoning controls work with that provider route; API quota and billing eligibility; actual cache hits and paid output; safe isolation available in the user's environment; accepted-result quality and rework for each task category; current-provider marginal cost including subscription allocation. No repository-specific compatibility conclusion was attempted.
