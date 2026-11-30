"""Durable cleanup-only ownership of exact previously verified file credentials."""
from alembic import op

revision = 'identity_0030'
down_revision = 'identity_0029'
branch_labels = None
depends_on = None

SQL = r'''
CREATE TABLE identity.file_cleanup_receipts (
 credential_sha256 text PRIMARY KEY CHECK(credential_sha256 ~ '^[a-f0-9]{64}$'),
 account_id uuid NOT NULL CHECK(account_id<>'00000000-0000-0000-0000-000000000000'::uuid),
 session_id uuid NOT NULL CHECK(session_id<>'00000000-0000-0000-0000-000000000000'::uuid),
 credential_expires_at timestamptz NOT NULL,
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 created_by uuid NOT NULL REFERENCES identity.actor(id),
 executor_role text NOT NULL DEFAULT session_user);
REVOKE ALL ON identity.file_cleanup_receipts FROM PUBLIC,anon,authenticated,service_role,
 supabase_auth_admin,access_runtime,identity_current_session_runtime;
ALTER TABLE identity.file_cleanup_receipts ENABLE ROW LEVEL SECURITY;
ALTER TABLE identity.file_cleanup_receipts FORCE ROW LEVEL SECURITY;
CREATE POLICY file_cleanup_owner ON identity.file_cleanup_receipts TO identity_current_session_owner
 USING(true) WITH CHECK(true);
GRANT SELECT,INSERT ON identity.file_cleanup_receipts TO identity_current_session_owner;
GRANT SELECT(account_id,actor_id,actor_kind) ON identity.account_actor TO identity_current_session_owner;
CREATE POLICY file_cleanup_account_actor ON identity.account_actor FOR SELECT TO identity_current_session_owner USING(true);
GRANT CREATE ON SCHEMA identity TO identity_current_session_owner;
CREATE FUNCTION identity.prepare_file_cleanup(selected_account uuid,selected_session uuid,credential_digest text,credential_expiry bigint)
RETURNS boolean LANGUAGE plpgsql VOLATILE SECURITY DEFINER
SET search_path = pg_catalog, pg_temp AS $function$
DECLARE selected_actor uuid;
BEGIN
 IF credential_digest IS NULL OR credential_digest !~ '^[a-f0-9]{64}$'
  OR credential_expiry IS NULL OR credential_expiry<=extract(epoch FROM statement_timestamp())
  OR credential_expiry>253402300799 OR NOT identity.current_session(selected_account,selected_session) THEN
  RETURN false;
 END IF;
 SELECT m.actor_id INTO selected_actor FROM identity.account_actor m
 WHERE m.account_id=selected_account AND m.actor_kind='account';
 IF selected_actor IS NULL THEN RETURN false; END IF;
 INSERT INTO identity.file_cleanup_receipts(credential_sha256,account_id,session_id,credential_expires_at,created_by)
 VALUES(credential_digest,selected_account,selected_session,to_timestamp(credential_expiry),selected_actor)
 ON CONFLICT(credential_sha256) DO NOTHING;
 RETURN EXISTS(SELECT 1 FROM identity.file_cleanup_receipts r WHERE r.credential_sha256=credential_digest
  AND r.account_id=selected_account AND r.session_id=selected_session
  AND r.credential_expires_at=to_timestamp(credential_expiry));
END;
$function$;
CREATE FUNCTION identity.file_cleanup_proof(credential_digest text)
RETURNS TABLE(account_id uuid,session_id uuid,provider_session_present boolean)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $function$
 SELECT r.account_id,r.session_id,EXISTS(SELECT 1 FROM auth.sessions s WHERE s.id=r.session_id AND s.user_id=r.account_id)
 FROM identity.file_cleanup_receipts r WHERE r.credential_sha256=credential_digest
$function$;
REVOKE ALL ON FUNCTION identity.prepare_file_cleanup(uuid,uuid,text,bigint),identity.file_cleanup_proof(text) FROM PUBLIC;
ALTER FUNCTION identity.prepare_file_cleanup(uuid,uuid,text,bigint) OWNER TO identity_current_session_owner;
ALTER FUNCTION identity.file_cleanup_proof(text) OWNER TO identity_current_session_owner;
SET LOCAL ROLE identity_current_session_owner;
GRANT EXECUTE ON FUNCTION identity.prepare_file_cleanup(uuid,uuid,text,bigint),identity.file_cleanup_proof(text) TO identity_current_session_runtime;
RESET ROLE;
REVOKE CREATE ON SCHEMA identity FROM identity_current_session_owner;
'''


def upgrade():
    from identity_baseline import verify_catalog
    verify_catalog(op.get_bind(), 'current_session')
    op.get_bind().exec_driver_sql(SQL, execution_options={'no_parameters': True})
    from identity_cleanup_catalog import verify_cleanup_roles
    verify_cleanup_roles(op.get_bind())


def downgrade():
    raise RuntimeError('Destructive rollback is not supported; use the recovery runbook')
