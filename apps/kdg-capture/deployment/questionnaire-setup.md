# Protected initial questionnaire setup

The additive KDG migration `0004_kdg_questionnaire_setup` follows
`0003_kdg_provision_eligibility`. It installs
the command and leaves its authorization binding empty. Prepare the distinct
`kdg_capture_questionnaire_owner` role with `NOLOGIN NOINHERIT NOSUPERUSER
NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS`. Grant the controlled migrator
membership `WITH INHERIT FALSE, SET TRUE` for function ownership. The operator
has no membership in either role. Only the migration temporarily grants
schema `CREATE` to transfer function ownership. The command owner can read
the private binding and read/insert the private receipt. It can only insert
initial rows into questionnaire storage. The `kdg_capture_operator` login
gets schema `USAGE` and `EXECUTE` on `kdg_capture.bootstrap_initial_questionnaire(text)`.

The release custodian verifies the executing service or account actor against
the [Identity owner's durable actor registry](../../../services/access/IDENTITY-MIGRATIONS.md)
using Identity owner authority. Record the verified actor UUID and classification
in controlled release evidence before
the KDG migrator installs the binding. Bind the PostgreSQL `session_user` name
and role OID, the verified actor UUID, exact organization, questionnaire and
version IDs in `kdg_capture.questionnaire_operator_binding`. The table is fixed
to `questionnaire.bootstrap_initial`. Setting `enabled` false revokes fresh
execution and replay. The operator has no table, ledger or Identity access.
The synthetic qualification uses a dedicated fixture actor and disposable login.

From the repository root, use the selected KDG Python runtime with psycopg
and a single owner-readable credential file for that target. Pass the envelope
through stdin. The credential file contains the complete operator PostgreSQL
URL and has mode `0600` or `0400`. The connected login and the exact envelope
target are checked by the database wrapper.

```sh
"$P" -I -B apps/kdg-capture/deployment/questionnaire_setup.py \
  --credential-file "$operator_credential_file" < "$setup_envelope_file"
```

The release credential targets `db.gjbsnxmbhxsvcblzgfts.supabase.co:5432/postgres`
and uses the `kdg_capture_operator` login, an explicit global numeric `hostaddr`,
`sslmode=verify-full`, and an absolute path to the protected provider CA with
SHA-256 `700723581420dd1ac98fd7e9ac529f0ef210eadcaf87fc868a3ad7d114c2f3b7`.
Synthetic-only qualification passes
`--synthetic` with the isolated numeric loopback endpoint and a disposable
`kdg_schema_<32 lowercase hex>` database. Keep credentials outside the API
environment and command payload.

Use the version 1 owner envelope with command `questionnaire.bootstrap_initial`,
`operation_id`, organization `scope`, `reason_code`, optional `evidence_ref`, and
`payload` with `questionnaire_id`, `version_id`, `expected_absent: true` and the
exact four-question `definition`. Use explicit stable UUIDs for the questions.
The closed RFC 8785 subset uses Unicode scalar strings, ASCII keys, small
integers, arrays, booleans and null. The server independently checks canonical
bytes and stores `sha256-jcs-v1` with the immutable receipt and creation evidence.
The returned receipt omits the input and digest. On an uncertain response, use
the same operation ID and original input against the verified target. Reconcile
an unexpected predecessor or state conflict before attempting a different command.

The disposable fixture runs from the repository root with the selected cached
images and retained toolchain. It records PostgreSQL and worker exit status and
source digests under `.local/kdg-questionnaire-story12-20261126/`. Set
`KDG_QUESTIONNAIRE_PROOF_CURRENT_CONTEXT` to a verified current package context
when qualifying with a separately built bundle. The fixture verifies the frozen
predecessor before using its own bundled interpreter and dependencies.

```sh
bash apps/kdg-capture/migrations/tests/qualify_questionnaire_setup.sh
```
