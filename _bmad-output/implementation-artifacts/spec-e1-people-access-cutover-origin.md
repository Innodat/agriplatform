---
title: 'People startup with the Leave cutover Access origin'
type: 'bugfix'
created: '2026-11-27'
status: 'done'
route: 'oneshot'
review_loop_iteration: 2
context:
  - '{project-root}/platform/deployment/LEAVE_PILOT.md'
---

<frozen-after-approval reason="human-owned intent">

## Intent

Allow the People API to start and use the configured Access peer
`http://access:8000` on the existing private deployment bridge.
Keep People’s owner key, end-user Bearer, HTTPS and loopback
behavior, and all current authorization and redirect checks. Keep
other plaintext destinations refused. Repair the owning builder
renderer and regenerate the maintained People output. Verify the
application startup and outbound destination, then qualify a local
replacement runtime image within the existing build-only authority
where the selected toolchain is available.

</frozen-after-approval>

## Implementation Notes

The published source copy in
`.local/e1-d5-packaged-20261125.fGVFUA/people-build-source/`
matches the maintained People validator and rejects the sealed
candidate origin. The earlier packaged HTTP proof used a fixture
loopback relay. The change belongs in
`platform/builder-cli/src/service-renderer.ts`, with regenerated
`services/people/outbound_http.py` and its managed-file receipt.
Focused coverage uses `services/people/tests/test_people_api.py` and
`services/people/tests/test_access_client.py`. The existing builder
public-service regression covers preservation of other owners.

The first packaged probe exposed the adjacent hosted startup input:
both the generated runtime guard and the maintained repository refused
the deployment's required TLS query options. The fix generates a shared
People validator in `runtime_database.py` and calls it from
`repository.py`. The same startup acceptance proves this correction
while the host keeps project, role and explicit TLS binding authority.
The private build-only wrapper and isolated HTTP probe live under
`.local/e1-d5-hosted-precutover-20261125.3xpBkToV/people-access-cutover-origin-20261127/`.

The exact staged startup origin failed with `people_configuration_invalid`.
After fixing the origin, the first packaged probe stopped because its
fixture omitted `PEOPLE_DATABASE_URL`. The follow-up hosted-shaped input
failed in both existing validators. The final validator accepts the
restricted login and the bounded deployment TLS parameters, and the
People repository and launcher share it. The existing migration
sources and Docker inputs match the previous package.

The owner suite passed 137 tests, the public-service generator suite
passed, and the independent focused check passed 32 tests. The first
sandboxed FastAPI run stalled and was stopped. The complete suite later
passed in the native environment. Regeneration in an isolated source
tree preserved the unrelated preexisting migration files and applied
only the two generated transport files and their receipt.

The guarded build completed the final People image
`sha256:3e6c483de9c6c812ea46bb39d6d782a66812d48c5f5b8520ec24319641b9ad54`.
The exact default process accepted the TLS-shaped synthetic URL, served
health 200, and reached the exact bridge peer. The isolated responder
witnessed the expected organization, user Bearer and scoped service key.
People mapped its response to the expected private 403. Independent
readback verified shutdown, disposal and source-to-image custody.
[Build and probe evidence](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/people-access-cutover-origin-20261127/people-runtime-startup-verified.json).

Run the full People suite with the qualified People Python and
`-B -m pytest -p no:cacheprovider -q services/people/tests`.
Use Node 26.11.1 and
`--test platform/builder-cli/tests/service-public-generation.test.mjs`
for the generic generator regression.

The integrated workload now binds the corrected local People image
and the separate Content/PtS migration commands from the cached
`pts-owned` image. The default historical command would try to migrate
Access from an older history. Use only the two owner-specific commands
on the fresh isolated fixture. The complete launcher and exact
execution envelope still need verification.
[Integrated owner inputs](../../.local/e1-d5-hosted-precutover-20261125.3xpBkToV/people-access-cutover-origin-20261127/integrated-owner-workload.json).

## Review Triage Log

- Medium, accepted empty-query plaintext syntax misrouted HTTPX calls.
  The exact configured bridge origin is the sole new accepted spelling.
- Medium, the probe omitted a required startup input. The corrected
  packet supplies the synthetic hosted TLS query shape.
- Medium, imported gateway helper could diverge from the file binding.
  The probe checks the exact loaded bytes against its manifest.
- False as a transport bypass, SQLAlchemy normalizes away blank
  query values before libpq receives the URL. The separate target
  projection rejects blank unsupported or duplicate raw query fields.

The builder scaffold and runtime handoff are updated. The other
generated service profiles match their prior output. Shared UI, agent
context, owner migration and architecture decisions keep their
existing contracts.
