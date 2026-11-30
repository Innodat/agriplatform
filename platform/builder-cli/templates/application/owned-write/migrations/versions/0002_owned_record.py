"""Owner seed: attributed reference records and private immutable operation outcomes."""
from alembic import op
revision='0002_owned_record'
down_revision='0001_baseline'
branch_labels=None
depends_on=None

def upgrade():
    op.execute('''
    CREATE TABLE reference.record (
      id uuid PRIMARY KEY CHECK (id <> '00000000-0000-0000-0000-000000000000'),
      org_id uuid NOT NULL CHECK (org_id <> '00000000-0000-0000-0000-000000000000'),
      label varchar(80) NOT NULL CHECK (label COLLATE "C" ~ '^[A-Za-z0-9][A-Za-z0-9 ._-]{0,79}$'),
      created_by_actor_id uuid NOT NULL CHECK (created_by_actor_id <> '00000000-0000-0000-0000-000000000000'),
      created_at timestamptz NOT NULL,
      updated_by_actor_id uuid NOT NULL CHECK (updated_by_actor_id <> '00000000-0000-0000-0000-000000000000'),
      updated_at timestamptz NOT NULL,
      UNIQUE(org_id,id)
    );
    CREATE FUNCTION reference.stamp_record() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      NEW.created_by_actor_id := nullif(current_setting('app.actor_id',true),'')::uuid;
      NEW.updated_by_actor_id := NEW.created_by_actor_id;
      NEW.created_at := statement_timestamp(); NEW.updated_at := NEW.created_at;
      RETURN NEW;
    END $$;
    CREATE TRIGGER stamp_record BEFORE INSERT ON reference.record FOR EACH ROW EXECUTE FUNCTION reference.stamp_record();
    CREATE TABLE reference.operation_outcome (
      org_id uuid NOT NULL,
      account_id uuid NOT NULL CHECK (account_id <> '00000000-0000-0000-0000-000000000000'),
      command_type text NOT NULL CHECK(command_type='reference.record.create'),
      operation_id uuid NOT NULL CHECK (operation_id <> '00000000-0000-0000-0000-000000000000'),
      record_id uuid NOT NULL,
      fingerprint_version integer NOT NULL CHECK (fingerprint_version > 0),
      fingerprint_algorithm text NOT NULL CHECK (length(fingerprint_algorithm) BETWEEN 1 AND 64),
      fingerprint_key_id text NOT NULL CHECK (fingerprint_key_id ~ '^[A-Za-z0-9_-]{1,64}$'),
      fingerprint_digest bytea NOT NULL CHECK (octet_length(fingerprint_digest)=32),
      result jsonb NOT NULL CHECK(jsonb_typeof(result)='object'),
      created_by_actor_id uuid NOT NULL CHECK (created_by_actor_id <> '00000000-0000-0000-0000-000000000000'),
      created_at timestamptz NOT NULL,
      PRIMARY KEY(org_id,account_id,command_type,operation_id),
      FOREIGN KEY(org_id,record_id) REFERENCES reference.record(org_id,id)
    );
    CREATE FUNCTION reference.stamp_outcome() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      NEW.created_by_actor_id := nullif(current_setting('app.actor_id',true),'')::uuid;
      SELECT created_at INTO NEW.created_at FROM reference.record WHERE org_id=NEW.org_id AND id=NEW.record_id;
      RETURN NEW;
    END $$;
    CREATE TRIGGER stamp_outcome BEFORE INSERT ON reference.operation_outcome FOR EACH ROW EXECUTE FUNCTION reference.stamp_outcome();
    ALTER TABLE reference.record ENABLE ROW LEVEL SECURITY;
    ALTER TABLE reference.record FORCE ROW LEVEL SECURITY;
    ALTER TABLE reference.operation_outcome ENABLE ROW LEVEL SECURITY;
    ALTER TABLE reference.operation_outcome FORCE ROW LEVEL SECURITY;
    CREATE POLICY record_read ON reference.record FOR SELECT TO reference_runtime
      USING(org_id=nullif(current_setting('app.org_id',true),'')::uuid AND nullif(current_setting('app.account_id',true),'')::uuid IS NOT NULL AND nullif(current_setting('app.actor_id',true),'')::uuid IS NOT NULL AND current_setting('app.mode',true) IN ('all_read','all_write'));
    CREATE POLICY record_insert ON reference.record FOR INSERT TO reference_runtime
      WITH CHECK(org_id=nullif(current_setting('app.org_id',true),'')::uuid AND nullif(current_setting('app.account_id',true),'')::uuid IS NOT NULL AND nullif(current_setting('app.actor_id',true),'')::uuid IS NOT NULL AND current_setting('app.mode',true)='all_write');
    CREATE POLICY outcome_read ON reference.operation_outcome FOR SELECT TO reference_runtime
      USING(org_id=nullif(current_setting('app.org_id',true),'')::uuid AND account_id=nullif(current_setting('app.account_id',true),'')::uuid AND nullif(current_setting('app.account_id',true),'')::uuid IS NOT NULL AND nullif(current_setting('app.actor_id',true),'')::uuid IS NOT NULL AND current_setting('app.mode',true)='all_write');
    CREATE POLICY outcome_insert ON reference.operation_outcome FOR INSERT TO reference_runtime
      WITH CHECK(org_id=nullif(current_setting('app.org_id',true),'')::uuid AND account_id=nullif(current_setting('app.account_id',true),'')::uuid AND nullif(current_setting('app.account_id',true),'')::uuid IS NOT NULL AND nullif(current_setting('app.actor_id',true),'')::uuid IS NOT NULL AND current_setting('app.mode',true)='all_write');
    GRANT SELECT,INSERT ON reference.record,reference.operation_outcome TO reference_runtime;
    ''')

def downgrade():raise RuntimeError('forward_recovery_required')
