"""Install the deny-by-default initial publication command after the hosted predecessor."""
from alembic import op


revision = '0004_kdg_questionnaire_setup'
down_revision = '0003_kdg_provision_eligibility'
branch_labels = None
depends_on = None


_WRAPPER = r'''
CREATE FUNCTION kdg_capture.bootstrap_initial_questionnaire(canonical_input text) RETURNS jsonb
LANGUAGE plpgsql VOLATILE SECURITY DEFINER
SET search_path = pg_catalog, pg_temp
SET lock_timeout = '1s'
AS $bootstrap$
DECLARE
    binding kdg_capture.questionnaire_operator_binding%ROWTYPE;
    receipt kdg_capture.questionnaire_setup_receipt%ROWTYPE;
    document jsonb;
    organization uuid;
    questionnaire uuid;
    target_version uuid;
    operation uuid;
    question_ids uuid[];
    reason text;
    evidence text;
    definition_text text;
    expected text;
    input_digest bytea;
    lock_key bigint;
    original_login name := session_user;
    original_oid oid := session_user::regrole::oid;
BEGIN
    SELECT * INTO binding FROM kdg_capture.questionnaire_operator_binding AS allowed
    WHERE allowed.login_role = original_login AND allowed.login_oid = original_oid AND allowed.enabled;
    IF NOT FOUND THEN
        RAISE EXCEPTION USING ERRCODE = '42501', MESSAGE = 'access_denied';
    END IF;
    IF canonical_input IS NULL OR octet_length(canonical_input) > 65536
        OR current_setting('transaction_isolation') <> 'read committed' THEN
        RAISE EXCEPTION USING ERRCODE = '22023', MESSAGE = 'command_invalid';
    END IF;

    BEGIN
        document := canonical_input::jsonb;
        organization := (document #>> '{scope,org_id}')::uuid;
        questionnaire := (document #>> '{payload,questionnaire_id}')::uuid;
        target_version := (document #>> '{payload,version_id}')::uuid;
        operation := (document ->> 'operation_id')::uuid;
        SELECT array_agg((question->>'id')::uuid ORDER BY position) INTO question_ids
        FROM jsonb_array_elements(document #> '{payload,definition,questions}')
            WITH ORDINALITY AS items(question, position);
        reason := document ->> 'reason_code';
        evidence := document ->> 'evidence_ref';
    EXCEPTION WHEN data_exception THEN
        RAISE EXCEPTION USING ERRCODE = '22023', MESSAGE = 'command_invalid';
    END;

    IF (organization, questionnaire, target_version) IS DISTINCT FROM
        (binding.org_id, binding.questionnaire_id, binding.version_id) THEN
        RAISE EXCEPTION USING ERRCODE = '42501', MESSAGE = 'access_denied';
    END IF;
    IF operation IS NULL OR operation = '00000000-0000-0000-0000-000000000000'::uuid
        OR cardinality(question_ids) IS DISTINCT FROM 4
        OR (SELECT count(DISTINCT id) FROM unnest(question_ids) AS ids(id)
            WHERE id <> '00000000-0000-0000-0000-000000000000'::uuid) <> 4
        OR reason IS NULL OR reason NOT IN
            ('initial_setup', 'synthetic_fixture', 'identity_adoption', 'access_change', 'setup_correction')
        OR (evidence IS NOT NULL AND (evidence !~ '^[A-Za-z0-9][A-Za-z0-9_.:/-]{0,255}$'
            OR evidence ~ '[^A-Za-z0-9_.:/-]' OR strpos(evidence, '://') > 0)) THEN
        RAISE EXCEPTION USING ERRCODE = '22023', MESSAGE = 'command_invalid';
    END IF;

    -- Reconstruct this closed JCS schema. Byte equality enforces all keys,
    -- types, Unicode/number spelling, labels, ordering and exact question shape.
    definition_text := format(
        '{"questions":[' ||
        '{"id":"%s","label":"Hoe was haar algehele houding vandag?","maximum":5,"maximum_label":"Nie goed nie","minimum":1,"minimum_label":"Goed","required":true,"type":"rating"},' ||
        '{"default":false,"details_enabled":true,"details_label":"Besonderhede","id":"%s","label":"Het sy enige uitbarstings/gedragsprobleme gehad?","required":true,"type":"boolean"},' ||
        '{"default":false,"details_enabled":true,"details_label":"Besonderhede","id":"%s","label":"Het sy sonder toestemming uit die klas geloop vandag?","required":true,"type":"boolean"},' ||
        '{"default":false,"details_enabled":true,"details_label":"Besonderhede","id":"%s","label":"Het sy probeer huis toe hardloop?","required":true,"type":"boolean"}],"schema_version":1}',
        question_ids[1], question_ids[2], question_ids[3], question_ids[4]);
    expected := format(
        '{"command":"questionnaire.bootstrap_initial","evidence_ref":%s,"operation_id":"%s",' ||
        '"payload":{"definition":%s,"expected_absent":true,"questionnaire_id":"%s","version_id":"%s"},' ||
        '"reason_code":"%s","schema_version":1,"scope":{"kind":"organization","org_id":"%s"}}',
        coalesce(to_json(evidence)::text, 'null'), operation, definition_text,
        questionnaire, target_version, reason, organization);
    IF convert_to(expected, 'UTF8') <> convert_to(canonical_input, 'UTF8') THEN
        RAISE EXCEPTION USING ERRCODE = '22023', MESSAGE = 'command_invalid';
    END IF;
    input_digest := sha256(convert_to(expected, 'UTF8'));

    lock_key := ('x' || left(encode(sha256(convert_to(format(
        '{"caller_id":"%s","caller_kind":"actor","command_type":"questionnaire.bootstrap_initial",' ||
        '"lock_version":1,"operation_id":"%s","owner_schema":"kdg_capture",' ||
        '"scope_id":"%s","scope_kind":"organization"}', binding.actor_id, operation, organization),
        'UTF8')), 'hex'), 16))::bit(64)::bigint;
    BEGIN
        PERFORM pg_advisory_xact_lock(lock_key);
    EXCEPTION WHEN lock_not_available THEN
        RAISE EXCEPTION USING ERRCODE = 'KD001', MESSAGE = 'operation_busy';
    END;
    -- Read again after waiting, including the original actor. A revoked or
    -- replaced binding cannot authorize a receipt already committed by that actor.
    PERFORM 1 FROM kdg_capture.questionnaire_operator_binding AS allowed
    WHERE allowed.login_role = original_login AND allowed.login_oid = original_oid AND allowed.enabled
        AND (allowed.org_id, allowed.questionnaire_id, allowed.version_id, allowed.actor_id) =
            (organization, questionnaire, target_version, binding.actor_id);
    IF NOT FOUND THEN
        RAISE EXCEPTION USING ERRCODE = '42501', MESSAGE = 'access_denied';
    END IF;

    SELECT * INTO receipt FROM kdg_capture.questionnaire_setup_receipt AS saved
    WHERE saved.org_id = organization AND saved.executor_actor_id = binding.actor_id
        AND saved.operation_id = operation;
    IF FOUND THEN
        IF (receipt.executor_login, receipt.executor_login_oid, receipt.executor_actor_id) IS DISTINCT FROM
            (original_login, original_oid, binding.actor_id) THEN
            RAISE EXCEPTION USING ERRCODE = '42501', MESSAGE = 'access_denied';
        END IF;
        IF receipt.input_digest <> input_digest THEN
            RAISE EXCEPTION USING ERRCODE = 'P0003', MESSAGE = 'operation_payload_mismatch';
        END IF;
    ELSE
        BEGIN
            receipt.committed_at := clock_timestamp();
            receipt.event_id := gen_random_uuid();
            INSERT INTO kdg_capture.questionnaire (id, org_id, created_by, created_at)
            VALUES (questionnaire, organization, binding.actor_id, receipt.committed_at);
            INSERT INTO kdg_capture.questionnaire_version
                (id, org_id, questionnaire_id, display_version, definition, definition_hash, published_by, published_at)
            VALUES (target_version, organization, questionnaire, 1, definition_text::jsonb,
                encode(sha256(convert_to(definition_text, 'UTF8')), 'hex'), binding.actor_id, receipt.committed_at);
            INSERT INTO kdg_capture.questionnaire_setup_receipt
                (org_id, operation_id, questionnaire_id, version_id, event_id, executor_login,
                 executor_login_oid, executor_actor_id, input_digest, reason_code, evidence_ref, committed_at)
            VALUES (organization, operation, questionnaire, target_version, receipt.event_id, original_login,
                original_oid, binding.actor_id, input_digest, reason, evidence, receipt.committed_at);
        EXCEPTION WHEN unique_violation THEN
            RAISE EXCEPTION USING ERRCODE = 'P0002', MESSAGE = 'operation_conflict';
        END;
    END IF;

    RETURN jsonb_build_object('operation_id', operation, 'status', 'committed',
        'command_version', 1, 'result_version', 1, 'committed_at',
        to_char(receipt.committed_at AT TIME ZONE 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS.US"Z"'),
        'result', jsonb_build_object('command', 'questionnaire.bootstrap_initial',
            'target', jsonb_build_object('org_id', organization, 'questionnaire_id', questionnaire,
                'version_id', target_version), 'disposition', 'created', 'revision', '1',
            'event_id', receipt.event_id));
END
$bootstrap$
'''


def upgrade():
    op.execute('''DO $$ BEGIN
        IF NOT EXISTS (SELECT 1 FROM pg_catalog.pg_roles WHERE rolname = 'kdg_capture_questionnaire_owner'
            AND NOT (rolcanlogin OR rolinherit OR rolsuper OR rolcreaterole OR rolcreatedb OR rolreplication OR rolbypassrls))
        OR pg_catalog.pg_has_role('kdg_capture_operator', 'kdg_capture_questionnaire_owner', 'MEMBER')
        OR pg_catalog.pg_has_role('kdg_capture_runtime', 'kdg_capture_questionnaire_owner', 'MEMBER')
        OR pg_catalog.pg_has_role('kdg_capture_operator', 'kdg_capture_migrator', 'MEMBER')
        OR pg_catalog.pg_has_role('kdg_capture_runtime', 'kdg_capture_migrator', 'MEMBER') THEN
            RAISE EXCEPTION USING ERRCODE = '42501', MESSAGE = 'restricted_questionnaire_owner_required';
        END IF;
    END $$''')
    op.execute('''CREATE TABLE kdg_capture.questionnaire_operator_binding (
        login_role name PRIMARY KEY CHECK (login_role = 'kdg_capture_operator'),
        login_oid oid NOT NULL,
        actor_id uuid NOT NULL CHECK (actor_id <> '00000000-0000-0000-0000-000000000000'::uuid),
        org_id uuid NOT NULL CHECK (org_id <> '00000000-0000-0000-0000-000000000000'::uuid),
        questionnaire_id uuid NOT NULL CHECK (questionnaire_id <> '00000000-0000-0000-0000-000000000000'::uuid),
        version_id uuid NOT NULL CHECK (version_id <> '00000000-0000-0000-0000-000000000000'::uuid),
        enabled boolean NOT NULL DEFAULT false
    )''')
    op.execute('''CREATE TABLE kdg_capture.questionnaire_setup_receipt (
        org_id uuid NOT NULL,
        operation_id uuid NOT NULL,
        questionnaire_id uuid NOT NULL,
        version_id uuid NOT NULL,
        event_id uuid NOT NULL UNIQUE,
        executor_login name NOT NULL,
        executor_login_oid oid NOT NULL,
        executor_actor_id uuid NOT NULL,
        fingerprint_version text NOT NULL DEFAULT 'sha256-jcs-v1' CHECK (fingerprint_version = 'sha256-jcs-v1'),
        input_digest bytea NOT NULL CHECK (octet_length(input_digest) = 32),
        reason_code text NOT NULL,
        evidence_ref text,
        committed_at timestamptz NOT NULL,
        PRIMARY KEY (org_id, executor_actor_id, operation_id),
        UNIQUE (org_id, questionnaire_id, version_id),
        FOREIGN KEY (org_id, questionnaire_id, version_id)
            REFERENCES kdg_capture.questionnaire_version (org_id, questionnaire_id, id) ON DELETE RESTRICT
    )''')
    op.execute('''CREATE TRIGGER immutable_record BEFORE UPDATE OR DELETE ON kdg_capture.questionnaire_setup_receipt
        FOR EACH ROW EXECUTE FUNCTION kdg_capture.reject_immutable_change()''')
    op.execute('''CREATE TRIGGER immutable_truncate BEFORE TRUNCATE ON kdg_capture.questionnaire_setup_receipt
        FOR EACH STATEMENT EXECUTE FUNCTION kdg_capture.reject_immutable_change()''')
    op.execute('''REVOKE ALL ON kdg_capture.questionnaire_operator_binding,kdg_capture.questionnaire_setup_receipt
        FROM PUBLIC,kdg_capture_runtime,kdg_capture_operator,kdg_capture_questionnaire_owner''')
    for table in ('questionnaire_operator_binding', 'questionnaire_setup_receipt'):
        op.execute(f'ALTER TABLE kdg_capture.{table} ENABLE ROW LEVEL SECURITY')
        op.execute(f'ALTER TABLE kdg_capture.{table} FORCE ROW LEVEL SECURITY')
    op.execute('''CREATE POLICY manage_questionnaire_binding ON kdg_capture.questionnaire_operator_binding
        TO kdg_capture_migrator USING (true) WITH CHECK (true)''')
    op.execute('''CREATE POLICY read_questionnaire_binding ON kdg_capture.questionnaire_operator_binding
        FOR SELECT TO kdg_capture_questionnaire_owner USING (
            login_role = session_user AND login_oid = session_user::regrole::oid AND enabled)''')
    op.execute('''CREATE POLICY read_questionnaire_evidence ON kdg_capture.questionnaire_setup_receipt
        FOR SELECT TO kdg_capture_migrator USING (true)''')
    receipt_scope = '''SELECT 1 FROM kdg_capture.questionnaire_operator_binding AS allowed
        WHERE (allowed.login_role, allowed.login_oid, allowed.actor_id, allowed.org_id) =
            (questionnaire_setup_receipt.executor_login, questionnaire_setup_receipt.executor_login_oid,
             questionnaire_setup_receipt.executor_actor_id, questionnaire_setup_receipt.org_id)'''
    op.execute(f'''CREATE POLICY read_questionnaire_receipt ON kdg_capture.questionnaire_setup_receipt
        FOR SELECT TO kdg_capture_questionnaire_owner USING (EXISTS ({receipt_scope}))''')
    op.execute(f'''CREATE POLICY write_questionnaire_receipt ON kdg_capture.questionnaire_setup_receipt
        FOR INSERT TO kdg_capture_questionnaire_owner WITH CHECK (EXISTS ({receipt_scope}
            AND (allowed.questionnaire_id, allowed.version_id) =
                (questionnaire_setup_receipt.questionnaire_id, questionnaire_setup_receipt.version_id)))''')
    op.execute('''GRANT SELECT ON kdg_capture.questionnaire_operator_binding TO kdg_capture_questionnaire_owner''')
    op.execute('''GRANT SELECT, INSERT ON kdg_capture.questionnaire_setup_receipt TO kdg_capture_questionnaire_owner''')
    op.execute('''GRANT INSERT ON kdg_capture.questionnaire,kdg_capture.questionnaire_version
        TO kdg_capture_questionnaire_owner''')
    op.execute('''CREATE POLICY initial_questionnaire ON kdg_capture.questionnaire FOR INSERT
        TO kdg_capture_questionnaire_owner WITH CHECK (EXISTS (
            SELECT 1 FROM kdg_capture.questionnaire_operator_binding AS allowed
            WHERE (allowed.org_id, allowed.questionnaire_id, allowed.actor_id) =
                (questionnaire.org_id, questionnaire.id, questionnaire.created_by)))''')
    op.execute('''CREATE POLICY initial_questionnaire_version ON kdg_capture.questionnaire_version FOR INSERT
        TO kdg_capture_questionnaire_owner WITH CHECK (display_version = 1 AND EXISTS (
            SELECT 1 FROM kdg_capture.questionnaire_operator_binding AS allowed
            WHERE (allowed.org_id, allowed.questionnaire_id, allowed.version_id, allowed.actor_id) =
                (questionnaire_version.org_id, questionnaire_version.questionnaire_id,
                 questionnaire_version.id, questionnaire_version.published_by)))''')
    op.execute('''GRANT USAGE, CREATE ON SCHEMA kdg_capture TO kdg_capture_questionnaire_owner''')
    op.get_bind().exec_driver_sql(_WRAPPER, execution_options={'no_parameters': True})
    op.execute('''REVOKE ALL ON FUNCTION kdg_capture.bootstrap_initial_questionnaire(text)
        FROM PUBLIC,kdg_capture_runtime,kdg_capture_operator''')
    op.execute('''GRANT EXECUTE ON FUNCTION kdg_capture.bootstrap_initial_questionnaire(text) TO kdg_capture_operator''')
    op.execute('''ALTER FUNCTION kdg_capture.bootstrap_initial_questionnaire(text)
        OWNER TO kdg_capture_questionnaire_owner''')
    op.execute('''REVOKE CREATE ON SCHEMA kdg_capture FROM kdg_capture_questionnaire_owner''')
    op.execute('''GRANT USAGE ON SCHEMA kdg_capture TO kdg_capture_operator''')


def downgrade():
    raise RuntimeError('kdg_migration_downgrade_prohibited')
