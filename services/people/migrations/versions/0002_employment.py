"""Enduring employment, inclusive periods and protected atomic command evidence."""
from alembic import op
revision='0002_employment'
down_revision='0001_baseline'
branch_labels=None
depends_on=None
SQL=r'''
CREATE TABLE people.operator_principal(
 login_name name PRIMARY KEY,executor_actor_id uuid NOT NULL CHECK(executor_actor_id<>'00000000-0000-0000-0000-000000000000'),revoked_at timestamptz);
CREATE TABLE people.operator_authority(
 id uuid PRIMARY KEY,login_name name NOT NULL REFERENCES people.operator_principal(login_name) ON DELETE RESTRICT,
 command text NOT NULL CHECK(command IN ('employment.create','employment.period_add')),org_id uuid NOT NULL,
 person_id uuid,employment_id uuid,revoked_at timestamptz);
CREATE TABLE people.employment(
 id uuid PRIMARY KEY CHECK(id<>'00000000-0000-0000-0000-000000000000'),
 org_id uuid NOT NULL CHECK(org_id<>'00000000-0000-0000-0000-000000000000'),person_id uuid NOT NULL CHECK(person_id<>'00000000-0000-0000-0000-000000000000'),
 revision bigint NOT NULL CHECK(revision>0),created_by uuid NOT NULL,updated_by uuid NOT NULL,
 created_at timestamptz NOT NULL DEFAULT statement_timestamp(),updated_at timestamptz NOT NULL DEFAULT statement_timestamp(),
 UNIQUE(org_id,id),UNIQUE(org_id,person_id));
CREATE TABLE people.employment_period(
 id uuid PRIMARY KEY CHECK(id<>'00000000-0000-0000-0000-000000000000'),org_id uuid NOT NULL,employment_id uuid NOT NULL,
 start_date date NOT NULL CHECK(start_date BETWEEN DATE '0001-01-01' AND DATE '9999-12-31'),
 end_date date CHECK(end_date BETWEEN DATE '0001-01-01' AND DATE '9999-12-31'),
 created_by uuid NOT NULL,updated_by uuid NOT NULL,created_at timestamptz NOT NULL DEFAULT statement_timestamp(),updated_at timestamptz NOT NULL DEFAULT statement_timestamp(),
 CHECK(end_date IS NULL OR end_date>=start_date),
 FOREIGN KEY(org_id,employment_id) REFERENCES people.employment(org_id,id) ON DELETE RESTRICT,
 EXCLUDE USING gist(org_id public.gist_uuid_ops WITH =,employment_id public.gist_uuid_ops WITH =,daterange(start_date,end_date,'[]') WITH &&));
CREATE TABLE people.employment_change(
 id uuid PRIMARY KEY,org_id uuid NOT NULL,employment_id uuid NOT NULL,operation_id uuid NOT NULL,
 revision bigint NOT NULL CHECK(revision>0),actor_id uuid NOT NULL,initiator_actor_id uuid CHECK(initiator_actor_id IS NULL),
 event_type text NOT NULL CHECK(event_type IN ('people.employment_created','people.employment_period_added')),event_version integer NOT NULL CHECK(event_version=1),
 reason_code text NOT NULL CHECK(reason_code IN ('initial_setup','synthetic_fixture','identity_adoption','access_change','setup_correction')),
 evidence_ref text CHECK(evidence_ref COLLATE "C" ~ '^[A-Za-z0-9][A-Za-z0-9_.:/-]{0,255}$' AND position('://' in evidence_ref)=0),
 period_id uuid,start_date date,end_date date,created_at timestamptz NOT NULL DEFAULT statement_timestamp(),
 UNIQUE(org_id,employment_id,revision),UNIQUE(org_id,id),
 FOREIGN KEY(org_id,employment_id) REFERENCES people.employment(org_id,id) ON DELETE RESTRICT,
 CHECK((event_type='people.employment_created' AND revision=1 AND period_id IS NULL AND start_date IS NULL AND end_date IS NULL)
 OR (event_type='people.employment_period_added' AND revision>1 AND period_id IS NOT NULL AND start_date IS NOT NULL AND (end_date IS NULL OR end_date>=start_date))));
CREATE TABLE people.operation_outcome(
 executor_actor_id uuid NOT NULL,operation_id uuid NOT NULL,org_id uuid NOT NULL,employment_id uuid NOT NULL,
 command text NOT NULL CHECK(command IN ('employment.create','employment.period_add')),command_version integer NOT NULL CHECK(command_version=1),
 fingerprint_version integer NOT NULL CHECK(fingerprint_version=1),fingerprint_algorithm text NOT NULL CHECK(fingerprint_algorithm='sha256-jcs-v1'),fingerprint bytea NOT NULL CHECK(octet_length(fingerprint)=32),
 event_id uuid NOT NULL,result_version integer NOT NULL CHECK(result_version=1),result jsonb NOT NULL CHECK(jsonb_typeof(result)='object'),committed_at timestamptz NOT NULL DEFAULT statement_timestamp(),
 PRIMARY KEY(executor_actor_id,operation_id),FOREIGN KEY(org_id,event_id) REFERENCES people.employment_change(org_id,id) ON DELETE RESTRICT,
 FOREIGN KEY(org_id,employment_id) REFERENCES people.employment(org_id,id) ON DELETE RESTRICT);
GRANT USAGE ON SCHEMA people TO people_runtime,people_operator,people_command_owner;
GRANT SELECT ON people.employment,people.employment_period TO people_runtime;
GRANT SELECT ON people.operator_principal,people.operator_authority TO people_command_owner;
GRANT SELECT,INSERT,UPDATE ON people.employment TO people_command_owner;
GRANT SELECT,INSERT ON people.employment_period,people.employment_change,people.operation_outcome TO people_command_owner;
'''
RLS=r'''
ALTER TABLE people.employment ENABLE ROW LEVEL SECURITY;ALTER TABLE people.employment FORCE ROW LEVEL SECURITY;
ALTER TABLE people.employment_period ENABLE ROW LEVEL SECURITY;ALTER TABLE people.employment_period FORCE ROW LEVEL SECURITY;
ALTER TABLE people.employment_change ENABLE ROW LEVEL SECURITY;ALTER TABLE people.employment_change FORCE ROW LEVEL SECURITY;
ALTER TABLE people.operation_outcome ENABLE ROW LEVEL SECURITY;ALTER TABLE people.operation_outcome FORCE ROW LEVEL SECURITY;
CREATE POLICY own_read ON people.employment FOR SELECT TO people_runtime USING(org_id::text=current_setting('app.org_id',true) AND person_id::text=current_setting('app.person_id',true));
CREATE POLICY own_period ON people.employment_period FOR SELECT TO people_runtime USING(org_id::text=current_setting('app.org_id',true) AND EXISTS(SELECT 1 FROM people.employment e WHERE e.org_id=employment_period.org_id AND e.id=employment_period.employment_id));
DO $policies$
DECLARE t text;
BEGIN FOREACH t IN ARRAY ARRAY['employment','employment_period','employment_change','operation_outcome'] LOOP
 EXECUTE format('CREATE POLICY owner_inspection ON people.%I TO people_migrator USING(true) WITH CHECK(true)',t);
 EXECUTE format('CREATE POLICY owner_command ON people.%I TO people_command_owner USING(org_id::text=current_setting(''app.org_id'',true)) WITH CHECK(org_id::text=current_setting(''app.org_id'',true))',t);
END LOOP;END $policies$;
'''
FUNCTIONS=r'''
CREATE FUNCTION people.current_executor(p_command text,p_org uuid,p_employment uuid,p_person uuid) RETURNS uuid
LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $f$
 SELECT p.executor_actor_id FROM people.operator_principal p
 WHERE p.login_name=session_user AND p.revoked_at IS NULL
 AND EXISTS(SELECT 1 FROM people.operator_authority a WHERE a.login_name=p.login_name AND a.command=p_command AND a.org_id=p_org AND a.revoked_at IS NULL
 AND (a.person_id IS NULL OR a.person_id=p_person) AND (a.employment_id IS NULL OR a.employment_id=p_employment))
$f$;
CREATE FUNCTION people.canonical(p jsonb) RETURNS text LANGUAGE plpgsql IMMUTABLE SET search_path=pg_catalog,pg_temp AS $f$
DECLARE result text;
BEGIN
 IF jsonb_typeof(p)='object' THEN
  SELECT '{'||coalesce(string_agg(to_jsonb(key)::text||':'||people.canonical(value),',' ORDER BY key COLLATE "C"),'')||'}' INTO result FROM jsonb_each(p);RETURN result;
 ELSIF jsonb_typeof(p) IN ('string','boolean','null','number') THEN RETURN p::text;
 ELSE RAISE EXCEPTION USING ERRCODE='22023',MESSAGE='command_invalid';END IF;
END $f$;
CREATE FUNCTION people.guard_record() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog,pg_temp AS $f$
DECLARE executor uuid;relationship uuid;
BEGIN
 IF TG_OP IN ('DELETE','TRUNCATE') OR current_user<>'people_command_owner' OR current_setting('app.people_command',true) NOT IN ('employment.create','employment.period_add') THEN
 RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='people_protected_write';END IF;
 IF TG_TABLE_NAME IN ('employment_change','operation_outcome','employment_period') AND TG_OP<>'INSERT' THEN RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='people_history_retained';END IF;
 IF TG_TABLE_NAME='employment' THEN relationship:=NEW.id;ELSE relationship:=NEW.employment_id;END IF;
 executor:=people.current_executor(current_setting('app.people_command',true),NEW.org_id,relationship,nullif(current_setting('app.people_person',true),'')::uuid);
 IF executor IS NULL THEN RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='access_denied';END IF;
 IF TG_TABLE_NAME='employment' THEN
  IF TG_OP='UPDATE' AND (NEW.id<>OLD.id OR NEW.org_id<>OLD.org_id OR NEW.person_id<>OLD.person_id OR NEW.revision<>OLD.revision+1) THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='employment_identity_retained';END IF;
  IF TG_OP='INSERT' THEN NEW.revision:=1;NEW.created_by:=executor;NEW.created_at:=statement_timestamp();ELSE NEW.created_by:=OLD.created_by;NEW.created_at:=OLD.created_at;END IF;
  NEW.updated_by:=executor;NEW.updated_at:=statement_timestamp();
 ELSIF TG_TABLE_NAME='employment_period' THEN NEW.created_by:=executor;NEW.updated_by:=executor;NEW.created_at:=statement_timestamp();NEW.updated_at:=NEW.created_at;
 ELSIF TG_TABLE_NAME='employment_change' THEN NEW.actor_id:=executor;NEW.created_at:=statement_timestamp();
 ELSE NEW.executor_actor_id:=executor;NEW.committed_at:=statement_timestamp();END IF;
 RETURN NEW;
END $f$;
DO $triggers$
DECLARE t text;
BEGIN FOREACH t IN ARRAY ARRAY['employment','employment_period','employment_change','operation_outcome'] LOOP
 EXECUTE format('CREATE TRIGGER protected_row BEFORE INSERT OR UPDATE OR DELETE ON people.%I FOR EACH ROW EXECUTE FUNCTION people.guard_record()',t);
 EXECUTE format('CREATE TRIGGER protected_truncate BEFORE TRUNCATE ON people.%I FOR EACH STATEMENT EXECUTE FUNCTION people.guard_record()',t);
END LOOP;END $triggers$;
CREATE FUNCTION people.employment_reference(p_org uuid,p_employment uuid) RETURNS uuid LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $f$
DECLARE person uuid;
BEGIN
 PERFORM set_config('app.org_id',p_org::text,true);
 SELECT person_id INTO person FROM people.employment WHERE org_id=p_org AND id=p_employment;
 IF people.current_executor('employment.period_add',p_org,p_employment,person) IS NULL THEN RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='access_denied';END IF;
 IF person IS NULL THEN RAISE EXCEPTION USING ERRCODE='P0002',MESSAGE='operation_conflict';END IF;
 RETURN person;
END $f$;
CREATE FUNCTION people.command_reference(p_command text,p_org uuid,p_employment uuid,p_person uuid) RETURNS uuid LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $f$
BEGIN
 IF p_command='employment.period_add' AND p_person IS NULL THEN RETURN people.employment_reference(p_org,p_employment);END IF;
 IF p_command IS DISTINCT FROM 'employment.create' OR p_person IS NULL OR people.current_executor(p_command,p_org,p_employment,p_person) IS NULL THEN RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='access_denied';END IF;
 RETURN p_person;
END $f$;
CREATE FUNCTION people.command_outcome(p_command text,p_org uuid,p_employment uuid,p_person uuid,p_operation uuid) RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $f$
DECLARE executor uuid;stored people.operation_outcome;actual_person uuid;
BEGIN
 PERFORM set_config('app.org_id',p_org::text,true);
 SELECT person_id INTO actual_person FROM people.employment WHERE org_id=p_org AND id=p_employment;
 executor:=people.current_executor(p_command,p_org,p_employment,coalesce(actual_person,p_person));
 IF executor IS NULL THEN RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='access_denied';END IF;
 IF actual_person IS NOT NULL AND p_person IS NOT NULL AND p_person<>actual_person THEN RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='access_denied';END IF;
 SELECT * INTO stored FROM people.operation_outcome WHERE executor_actor_id=executor AND operation_id=p_operation;
 IF NOT FOUND THEN RETURN jsonb_build_object('operation_id',p_operation,'status','unresolved');END IF;
 IF stored.org_id<>p_org OR stored.employment_id<>p_employment OR stored.command<>p_command THEN RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='access_denied';END IF;
 RETURN jsonb_build_object('operation_id',p_operation,'status','committed','result',stored.result,'command_version',stored.command_version,'result_version',stored.result_version,'committed_at',stored.committed_at);
END $f$;
CREATE FUNCTION people.execute_command(p jsonb) RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $f$
DECLARE command text;org uuid;v_employment uuid;person uuid;period uuid;operation uuid;executor uuid;fingerprint bytea;stored people.operation_outcome;current_revision bigint;expected bigint;new_revision bigint;event uuid;start_day date;end_day date;reason text;evidence text;target jsonb;result jsonb;keys text[];
BEGIN
 IF jsonb_typeof(p)<>'object' OR octet_length(p::text)>65536 OR p->'schema_version'<>'1'::jsonb OR (p->'schema_version')::text<>'1'
 OR NOT (p ?& ARRAY['schema_version','operation_id','command','scope','payload','reason_code'])
 OR EXISTS(SELECT 1 FROM jsonb_object_keys(p) k WHERE k NOT IN ('schema_version','operation_id','command','scope','payload','reason_code','evidence_ref')) THEN RAISE EXCEPTION USING ERRCODE='22023',MESSAGE='command_invalid';END IF;
 command:=p->>'command';operation:=(p->>'operation_id')::uuid;org:=(p->'scope'->>'org_id')::uuid;v_employment:=(p->'payload'->>'employment_id')::uuid;
 IF operation IS NULL OR org IS NULL OR v_employment IS NULL OR operation='00000000-0000-0000-0000-000000000000'::uuid OR org='00000000-0000-0000-0000-000000000000'::uuid OR v_employment='00000000-0000-0000-0000-000000000000'::uuid
 OR command IS NULL OR command NOT IN ('employment.create','employment.period_add') OR p->'scope'<>jsonb_build_object('kind','organization','org_id',org::text) OR jsonb_typeof(p->'payload')<>'object' THEN RAISE EXCEPTION USING ERRCODE='22023',MESSAGE='command_invalid';END IF;
 reason:=p->>'reason_code';evidence:=p->>'evidence_ref';
 IF (p ? 'evidence_ref' AND jsonb_typeof(p->'evidence_ref') NOT IN ('string','null')) OR reason IS NULL OR reason NOT IN ('initial_setup','synthetic_fixture','identity_adoption','access_change','setup_correction') OR (evidence IS NOT NULL AND (evidence COLLATE "C" !~ '^[A-Za-z0-9][A-Za-z0-9_.:/-]{0,255}$' OR position('://' in evidence)>0)) THEN RAISE EXCEPTION USING ERRCODE='22023',MESSAGE='command_invalid';END IF;
 PERFORM set_config('app.org_id',org::text,true);PERFORM set_config('app.people_command',command,true);
 SELECT array_agg(k ORDER BY k) INTO keys FROM jsonb_object_keys(p->'payload') k;
 IF command='employment.create' THEN
  IF keys<>ARRAY['employment_id','expected_absent','person_id'] OR p->'payload'->'expected_absent'<>'true'::jsonb THEN RAISE EXCEPTION USING ERRCODE='22023',MESSAGE='command_invalid';END IF;
  person:=(p->'payload'->>'person_id')::uuid;
 ELSE
  IF keys<>ARRAY['employment_id','end_date','expected_revision','period_id','start_date'] OR jsonb_typeof(p->'payload'->'expected_revision')<>'string' OR p->'payload'->>'expected_revision' !~ '^[1-9][0-9]{0,18}$' THEN RAISE EXCEPTION USING ERRCODE='22023',MESSAGE='command_invalid';END IF;
  expected:=(p->'payload'->>'expected_revision')::bigint;period:=(p->'payload'->>'period_id')::uuid;
  IF p->'payload'->>'start_date' !~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$' OR (p->'payload'->>'end_date' IS NOT NULL AND p->'payload'->>'end_date' !~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}$') THEN RAISE EXCEPTION USING ERRCODE='22023',MESSAGE='command_invalid';END IF;
  start_day:=(p->'payload'->>'start_date')::date;end_day:=(p->'payload'->>'end_date')::date;
  IF start_day IS NULL OR start_day<DATE '0001-01-01' OR start_day>DATE '9999-12-31' OR end_day<start_day OR end_day>DATE '9999-12-31' OR period IS NULL OR period='00000000-0000-0000-0000-000000000000'::uuid THEN RAISE EXCEPTION USING ERRCODE='22023',MESSAGE='command_invalid';END IF;
  SELECT person_id INTO person FROM people.employment WHERE org_id=org AND id=v_employment;
 END IF;
 executor:=people.current_executor(command,org,v_employment,person);
 IF executor IS NULL THEN RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='access_denied';END IF;
 IF person IS NULL OR person='00000000-0000-0000-0000-000000000000'::uuid THEN RAISE EXCEPTION USING ERRCODE='P0002',MESSAGE='operation_conflict';END IF;
 PERFORM set_config('app.people_person',person::text,true);
 fingerprint:=sha256(convert_to(people.canonical(p),'UTF8'));
 PERFORM pg_advisory_xact_lock(hashtextextended(executor::text||operation::text,0));
 SELECT * INTO stored FROM people.operation_outcome WHERE executor_actor_id=executor AND operation_id=operation;
 IF FOUND THEN
  IF stored.fingerprint<>fingerprint OR stored.fingerprint_version<>1 OR stored.fingerprint_algorithm<>'sha256-jcs-v1' THEN RAISE EXCEPTION USING ERRCODE='P0003',MESSAGE='operation_payload_mismatch';END IF;
  RETURN people.command_outcome(command,org,v_employment,person,operation);
 END IF;
 IF command='employment.create' THEN
  INSERT INTO people.employment(id,org_id,person_id,revision,created_by,updated_by) VALUES(v_employment,org,person,1,executor,executor);new_revision:=1;
  target:=jsonb_build_object('org_id',org,'employment_id',v_employment,'person_id',person);
 ELSE
  SELECT revision INTO current_revision FROM people.employment WHERE org_id=org AND id=v_employment FOR UPDATE;
  IF current_revision IS NULL OR current_revision<>expected OR current_revision=9223372036854775807 THEN RAISE EXCEPTION USING ERRCODE='P0002',MESSAGE='operation_conflict';END IF;
  INSERT INTO people.employment_period(id,org_id,employment_id,start_date,end_date,created_by,updated_by) VALUES(period,org,v_employment,start_day,end_day,executor,executor);
  new_revision:=current_revision+1;UPDATE people.employment SET revision=new_revision WHERE org_id=org AND id=v_employment;
  target:=jsonb_build_object('org_id',org,'employment_id',v_employment,'period_id',period);
 END IF;
 event:=gen_random_uuid();
 INSERT INTO people.employment_change(id,org_id,employment_id,operation_id,revision,actor_id,event_type,event_version,reason_code,evidence_ref,period_id,start_date,end_date)
 VALUES(event,org,v_employment,operation,new_revision,executor,CASE WHEN command='employment.create' THEN 'people.employment_created' ELSE 'people.employment_period_added' END,1,reason,evidence,period,start_day,end_day);
 result:=jsonb_build_object('command',command,'target',target,'disposition',CASE WHEN command='employment.create' THEN 'created' ELSE 'changed' END,'revision',new_revision::text,'event_id',event);
 INSERT INTO people.operation_outcome(executor_actor_id,operation_id,org_id,employment_id,command,command_version,fingerprint_version,fingerprint_algorithm,fingerprint,event_id,result_version,result)
 VALUES(executor,operation,org,v_employment,command,1,1,'sha256-jcs-v1',fingerprint,event,1,result);
 RETURN people.command_outcome(command,org,v_employment,person,operation);
END $f$;
'''


def verify_command_owner(connection):
    flags = connection.exec_driver_sql("""
        SELECT rolcanlogin, rolsuper, rolcreatedb, rolcreaterole, rolreplication,
               rolbypassrls, rolinherit
        FROM pg_catalog.pg_roles WHERE rolname = 'people_command_owner'
    """).one_or_none()
    if flags is None or tuple(flags) != (False,) * 7:
        raise RuntimeError('people_command_role_unsafe')
    edges = {
        tuple(row) for row in connection.exec_driver_sql("""
            SELECT pg_get_userbyid(roleid), pg_get_userbyid(member), pg_get_userbyid(grantor),
                   admin_option, inherit_option, set_option
            FROM pg_catalog.pg_auth_members
            WHERE roleid = to_regrole('people_command_owner')
               OR member = to_regrole('people_command_owner')
        """)
    }
    if len(edges) == 1:
        role, member, _, admin, inherit, can_set = next(iter(edges))
        if (role, member, admin, inherit, can_set) == (
            'people_command_owner', 'people_migrator', False, False, True
        ):
            return
    # Managed PostgreSQL records the automatic creator grant under the bootstrap
    # superuser. It confers ADMIN custody without INHERIT or SET.
    if edges == {
        ('people_command_owner', 'people_migrator', 'postgres', False, False, True),
        ('people_command_owner', 'postgres', 'supabase_admin', True, False, False),
    }:
        administrators = {
            tuple(row) for row in connection.exec_driver_sql("""
                SELECT rolname, rolcanlogin, rolsuper, rolcreatedb, rolcreaterole,
                       rolreplication, rolbypassrls, rolinherit
                FROM pg_catalog.pg_roles WHERE rolname IN ('postgres', 'supabase_admin')
            """)
        }
        if administrators == {
            ('postgres', True, False, True, True, True, True, True),
            ('supabase_admin', True, True, True, True, True, True, True),
        }:
            return
    raise RuntimeError('people_command_role_unsafe')


def upgrade():
    c=op.get_bind()
    verify_command_owner(c)
    c.exec_driver_sql(SQL,execution_options={'no_parameters':True})
    c.exec_driver_sql(RLS,execution_options={'no_parameters':True})
    c.exec_driver_sql(FUNCTIONS,execution_options={'no_parameters':True})
    # Strip every default inherited ACL on owned objects; keep only explicit grants.
    c.exec_driver_sql("GRANT CREATE ON SCHEMA people TO people_command_owner")
    for name,args in [('current_executor','text,uuid,uuid,uuid'),('canonical','jsonb'),('employment_reference','uuid,uuid'),('command_reference','text,uuid,uuid,uuid'),('command_outcome','text,uuid,uuid,uuid,uuid'),('execute_command','jsonb')]:
        signature='people.'+name+'('+args+')'
        c.exec_driver_sql('REVOKE ALL ON FUNCTION '+signature+' FROM PUBLIC')
        grants=c.exec_driver_sql("SELECT DISTINCT pg_get_userbyid(x.grantee) FROM pg_proc p,LATERAL aclexplode(p.proacl) x WHERE p.oid='"+signature+"'::regprocedure AND x.grantee<>p.proowner AND x.grantee<>0").scalars().all()
        for role in grants:c.exec_driver_sql('REVOKE ALL ON FUNCTION '+signature+' FROM '+c.dialect.identifier_preparer.quote(role))
        c.exec_driver_sql('ALTER FUNCTION people.'+name+'('+args+') OWNER TO people_command_owner')
    c.exec_driver_sql('REVOKE CREATE ON SCHEMA people FROM people_command_owner')
    c.exec_driver_sql('REVOKE ALL ON FUNCTION people.guard_record() FROM PUBLIC')
    c.exec_driver_sql('SET LOCAL ROLE people_command_owner')
    c.exec_driver_sql('GRANT EXECUTE ON FUNCTION people.employment_reference(uuid,uuid),people.command_reference(text,uuid,uuid,uuid),people.command_outcome(text,uuid,uuid,uuid,uuid),people.execute_command(jsonb) TO people_operator')
    c.exec_driver_sql('RESET ROLE')
def downgrade():raise RuntimeError('Destructive rollback is not supported; use the recovery runbook')
