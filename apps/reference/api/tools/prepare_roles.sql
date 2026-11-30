-- Owner seed. Protected setup only; never run during API startup.
-- Supply LOGIN passwords separately using protected operator custody.
CREATE ROLE reference_owner NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
CREATE ROLE reference_migrator LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
CREATE ROLE reference_runtime LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
CREATE SCHEMA reference AUTHORIZATION reference_owner;
GRANT USAGE,CREATE ON SCHEMA reference TO reference_migrator;
GRANT USAGE ON SCHEMA reference TO reference_runtime;
-- Migrator objects become owned by the nonlogin owner through controlled setup
-- after upgrade; grant that membership only to the migrator, never runtime.
GRANT reference_owner TO reference_migrator;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
