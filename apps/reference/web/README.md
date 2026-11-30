# Setup and run

1. Add this web package to the repository root workspace and update its shared root lock, then run npm ci from the repository root. Never create a nested web lock.
2. From this owner's api directory run uv lock --python 3.15.0, uv sync --frozen --group test, then uv run --frozen python export_openapi.py. Keep the API's independent uv.lock.
3. From the repository root run npm run api:generate --workspace @scaffold/reference-web, then npm run api:check --workspace @scaffold/reference-web.
4. Run npm run test:client --workspace @scaffold/reference-web, npm run type-check --workspace @scaffold/reference-web and npm run build --workspace @scaffold/reference-web.
5. Start the API from its directory with uv run --frozen python start.py, then from the repository root run npm run dev --workspace @scaffold/reference-web. Both read the explicit local.json configuration.

The generated web Build and Test commands record their execution in the app’s Builder Studio files when run in this checkout. Declare `application` and the exact `story_key` in the BMAD spec. When a check belongs to that story, set `STUDIO_PROGRESS_STORY` to the same key. See platform/builder-studio/README.md for the scope and release conventions.

Optional web.app-launcher.v1 already uses the current admitted referenceSession through its owner adapter. The shared launcher rechecks Directory discovery; each destination API independently rechecks current authority. Owner session and organization transitions mask superseded results.

Authenticated Reference profile: ordinary Supabase password sign-in uses explicit public VITE_REFERENCE_AUTH_URL and VITE_REFERENCE_AUTH_ANON_KEY, with reference.auth.v1 session storage. Optional VITE_REFERENCE_DIRECTORY_ORIGIN selects a validated Directory origin; publish only the actual available target and allow its explicit frontend CORS origin. Configure the synthetic local provider only for native fixtures. Missing/invalid settings fail visibly; never supply server keys to web configuration. All business requests go through Reference API. GET /v1/me/organizations forwards current bearer plus server-only Reference key to fixed Access discovery; every create/read/lookup independently rechecks authority.

Create example is an explicit initial create, not a draft or Submit. Unknown outcomes retain one exact label and operation UUID in memory. Check result/Retry reuse that operation; unresolved never means rollback. Session/token/account/organization transitions clear visible input/results and cancel superseded work. No reload or unsent-input survival promise. Native REF proves synthetic password sign-in. Hosted Reference delivery remains E1-VERIFY; the actual Leave Entra callback/device journey belongs to E1-A1.

Run web test:reference and test:auth, API pytest, OpenAPI export then api:generate/api:check, type-check/build. Run platform/builder-cli/scripts/prove-reference.mjs with protected fixture references for maintained and fresh generated browser/Auth/API/Access/DB proof. Unit mocks are not native authorization evidence.

Impacts: bounded Reference scaffold composition; shared Auth/launcher reuse with owner-local form/picker; generated owner guidance; setup/proof documentation; existing accepted ADRs suffice. API controlled migrations/package rules above remain binding.

Reference test:browser executes the actual Reference browser journey. It requires a protected current fixture from scripts/reference_native_fixture.py and its running synthetic local Auth, Access, Directory and Reference services. Set REFERENCE_BROWSER_FIXTURE to that private browser configuration path (or pass the path as an argument); never place fixture credentials in source or ordinary environment files. The guarded native runner invokes this generated script for both targets. Running without the fixture fails; health-shell assertions and fabricated Auth are not used.
