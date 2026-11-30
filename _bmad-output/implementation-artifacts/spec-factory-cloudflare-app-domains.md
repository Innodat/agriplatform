---
title: 'Automate Machon application subdomain provisioning'
type: 'feature'
created: '2026-11-30'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
baseline_commit: '023fe5eacbaf200c84d6a506c1a88f9f4ebc5e5c'
context:
  - platform/docs/architecture/decisions/0065-machon-platform-domain.md
  - platform/docs/development/software-delivery-values.md
---

<frozen-after-approval reason="user requested automated subdomain setup across applications">

## Intent

Provide one normal deployment command for registered Machon subdomains.
Use KDG's direct gateway and Leave's Worker Custom Domain as the first
consumers. Resolve the credential by its provider operation so a new app
or session can apply the approved route without selecting a CLI profile or
requesting another token. Support an offline plan, read-only provider check
and explicit apply within the authorized app release. Verify postconditions,
accept matching existing state on a retry and preserve a conflicting hostname.
Put the regression checks in factory CI and wire both controlled launch
runbooks to the shared command.

</frozen-after-approval>

## Implementation Notes

- `platform/deployment/release.py app-domain` owns the entry point. The
  shared `app_domain.py` and `app-domains.json` bind the account, zone,
  app host and selected routing mode. The tests run in factory CI with a fake
  provider and no credentials. `platform/builder-cli/README.md` links the
  launch step. Existing app-specific gateway, certificate, frontend artifact,
  hosted verification and recovery steps remain authoritative.
- The CLI profile used for the previous KDG check has DNS Read. Fresh real
  checks found DNS Read and Write on `.local/credentials/cloudflare-machon.token`.
  Leave used `.local/credentials/cloudflare-machon-release.token` to deploy the
  Worker. That credential returns HTTP 403 for DNS record inventory. Use the
  existing role-specific protected files locally and separate CI secret inputs.
- Gateway DNS has explicit apply. The existing controlled Worker publication
  attaches domains from the prebuilt package. The shared command validates
  that package in plan mode and inspects edge DNS and Worker inventory using
  the two appropriate credentials. The pinned CLI lacks a single-domain
  attachment and binding inventory command. Hosted verification establishes
  the Worker serving identity.
- Scaffold impact is the production handoff. The reusable command is shared
  at deployment. UI, app runtime, migrations, agent context and accepted ADRs
  require no changes. Tests and read-only live checks leave production intact.
- Changed scope includes the deployment README and Leave controlled launch
  instructions, the builder README, and the KDG continuation and readiness
  docs. The factory workflow checks the shared command without credentials.

## Verification

- `python3 -I -B platform/deployment/release.py app-domain kdg-capture plan`
  failed before implementation because the release CLI lacked the command.
- `python3 -I -B platform/deployment/tests/test_app_domain.py` passed ten
  offline regressions, including exact create/readback, retries, conflicts,
  both confirmed and lost-response concurrency, credential selection and
  refusal of separate Worker trigger writes.
- The platform's `test_release.py`, `test_frontend_publication.py` and
  `test_production_workflow.py` passed nine, seven and five tests. Its release
  manifests checked successfully in the default and Leave pilot profiles.
- The native `cf` create and exact-ID withdrawal dry runs generated the
  expected DNS API requests. The reviewed Leave Build Output passed the
  shared plan without credentials.
- Read-only Cloudflare results confirmed the [available KDG hostname and DNS Write](../../.local/factory-app-domains-20261130/kdg-inspect.json)
  and the [Leave edge DNS signal and Worker inventory](../../.local/factory-app-domains-20261130/leave-inspect-verified.json).
  Production publication and compatibility checks continue under the app
  release procedures.

## Review Triage Log

- Verified. `cf` automatically overrides conflicts in unattended Worker
  trigger deployment and uses a full domain-set replacement. Removed that
  standalone generic write. The shared command supports Worker package
  validation and inventory. Retained Worker publication requires checking
  its intended domains and remains covered by the app's hosted verifier.
- Verified. A proxied `100::` record shows only edge DNS. Inspection now
  independently looks up the named Worker and reports edge DNS status.
  Hosted verification still establishes the serving identity.
- Verified and repaired. Two writes can race after empty DNS readback.
  Verified cleanup uses the record's unique operation comment and exact
  fields, including when the response is lost. The fixture proves the
  competing record survives and only the operation's own record is removed.
