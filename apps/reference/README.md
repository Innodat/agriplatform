# Reference

Maintained internal platform verification application. Sign in through the ordinary
configured provider, choose an organization currently listed by the Reference API,
explicitly create an example and read it with current authorization. The application
owns its UI, entry adapter and records. It contains no Leave workflows or privileged
runner. Hosting remains E1-VERIFY; the actual Leave Entra callback/device journey belongs to E1-A1.

The approved recipe is `../reference.scaffold.json`. Generated files belong to the
builder; edit the owning templates and regenerate. Owner seeds and extensions are
preserved. See `SCAFFOLD.md`, `api/README.md` and `web/README.md` for package and API
commands. Use the repository's selected Node26.11.1/npm12.2.0/Python3.15.0/uv0.13.1.
The web package belongs to the root workspace lock; the API owns `api/uv.lock`.

For local provider configuration, supply public `VITE_REFERENCE_AUTH_URL` and
`VITE_REFERENCE_AUTH_ANON_KEY` explicitly. Optional
`VITE_REFERENCE_DIRECTORY_ORIGIN` selects a validated Directory origin; its publication
must use the actual available application URL and allow that frontend's CORS origin.
Password sign-in uses one bounded 10-second managed Auth execution, including local cleanup. Cancelled provider responses cannot establish a late SDK session. There is no fallback provider. Browser Supabase calls are Auth only. Runtime database,
Reference service and fingerprint keys stay server-only. Controlled migrations run
before API activation through the existing release coordinator, never on startup.

Create preserves exact accepted label text. If a response is lost, Check result or
Retry exact create retains the same operation ID and label. Unresolved does not mean
rollback. Session, token, account or organization changes clear visible input/results;
there is no reload or unsent-input preservation guarantee.

From the repository root, run the selected Node with
`platform/builder-cli/scripts/prove-reference.mjs`, explicitly supplying
`SCAFFOLD_PYTHON`, `SCAFFOLD_UV`, `SCAFFOLD_NPM`, `SCAFFOLD_NPM_CACHE` and
`UV_CACHE_DIR`. It retains a fresh guarded synthetic clone and proof directory,
independently installs a new generated target, and runs real browser/Auth/API/Access/DB
journeys. Never point this fixture runner at production or reset retained environments.
Actual results and requirement traceability belong to
`apps/leave/docs/testing/e1-ref-evidence.md`.

Impacts: the scaffold adds one bounded Reference composition; shared Auth/launcher
components are reused while the picker/form stay owner-local; owner guidance links
existing safeguards; setup and proof documentation accompany the code; existing
accepted ADRs suffice. Saving is explicit initial creation, with no draft or Submit.
