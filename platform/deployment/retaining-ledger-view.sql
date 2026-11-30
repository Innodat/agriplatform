-- Run as the existing managed PostgreSQL administrator in the same transaction
-- that provisions shared_release_ledger_reader. Existing objects cause refusal.
CREATE SCHEMA release_verification;
REVOKE ALL ON SCHEMA release_verification FROM PUBLIC;

CREATE VIEW release_verification.ledger_versions (owner_name, version_num)
WITH (security_barrier = true) AS
    SELECT 'access'::text, version_num::text FROM access.alembic_version
    UNION ALL SELECT 'content'::text, version_num::text FROM content.alembic_version
    UNION ALL SELECT 'identity'::text, version_num::text FROM identity.alembic_version
    UNION ALL SELECT 'leave'::text, version_num::text FROM leave.alembic_version
    UNION ALL SELECT 'people'::text, version_num::text FROM people.alembic_version
    UNION ALL SELECT 'pts'::text, version_num::text FROM pts.alembic_version
    UNION ALL SELECT 'scribeswell_studies'::text, version_num::text FROM scribeswell_studies.alembic_version;

REVOKE ALL ON release_verification.ledger_versions FROM PUBLIC;
GRANT USAGE ON SCHEMA release_verification TO shared_release_ledger_reader;
GRANT SELECT (owner_name, version_num) ON release_verification.ledger_versions TO shared_release_ledger_reader;
