"""Exact current Auth session evidence under a dedicated restricted owner."""
from alembic import op

revision = 'identity_0029'
down_revision = 'identity_0028'
branch_labels = None
depends_on = None

SQL = r'''
GRANT USAGE ON SCHEMA identity TO identity_current_session_runtime,identity_current_session_owner;
-- Ownership transfer requires temporary CREATE; remove it before activation.
GRANT CREATE ON SCHEMA identity TO identity_current_session_owner;
GRANT SELECT(id,deleted_at,is_system,actor_key) ON identity.users TO identity_current_session_owner;
CREATE POLICY identity_current_session_account ON identity.users FOR SELECT TO identity_current_session_owner USING(true);
CREATE FUNCTION identity.current_session(selected_account uuid,selected_session uuid)
RETURNS boolean LANGUAGE plpgsql STABLE SECURITY DEFINER
SET search_path = pg_catalog, pg_temp AS $function$
BEGIN
 IF selected_account IS NULL OR selected_session IS NULL
    OR selected_account='00000000-0000-0000-0000-000000000000'::uuid
    OR selected_session='00000000-0000-0000-0000-000000000000'::uuid THEN
  RETURN false;
 END IF;
 RETURN EXISTS(SELECT 1 FROM auth.sessions s JOIN auth.users u ON u.id=s.user_id JOIN identity.users p ON p.id=u.id
  WHERE s.id=selected_session AND s.user_id=selected_account
   AND (s.not_after IS NULL OR s.not_after>statement_timestamp())
   AND p.deleted_at IS NULL AND coalesce(p.is_system,false)=false AND p.actor_key IS NULL
   AND u.deleted_at IS NULL AND coalesce(u.is_anonymous,false)=false
   AND (u.banned_until IS NULL OR u.banned_until<=statement_timestamp())
   AND u.email IS NOT NULL AND btrim(u.email)<>''
   AND u.email_confirmed_at IS NOT NULL AND u.email_confirmed_at<=statement_timestamp());
END;
$function$;
REVOKE ALL ON FUNCTION identity.current_session(uuid,uuid) FROM PUBLIC;
ALTER FUNCTION identity.current_session(uuid,uuid) OWNER TO identity_current_session_owner;
SET LOCAL ROLE identity_current_session_owner;
GRANT EXECUTE ON FUNCTION identity.current_session(uuid,uuid) TO identity_current_session_runtime;
RESET ROLE;
REVOKE CREATE ON SCHEMA identity FROM identity_current_session_owner;
'''


def upgrade():
    from identity_baseline import verify_catalog
    from identity_session_catalog import verify_session_roles
    connection = op.get_bind()
    verify_catalog(connection, 'actor_display')
    verify_session_roles(connection, staged=True)
    connection.exec_driver_sql(SQL, execution_options={'no_parameters': True})
    verify_session_roles(connection)


def downgrade():
    raise RuntimeError('Destructive rollback is not supported; use the recovery runbook')
