-- Controlled administrator prerequisite. Passwords and protected principal/authority
-- bindings come from target-specific operator storage; this file grants no authority.
BEGIN;
CREATE ROLE people_migrator LOGIN NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
CREATE ROLE people_runtime LOGIN NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
CREATE ROLE people_operator LOGIN NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
CREATE ROLE people_command_owner NOLOGIN NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
GRANT people_command_owner TO people_migrator WITH ADMIN FALSE, INHERIT FALSE, SET TRUE;
CREATE SCHEMA people AUTHORIZATION people_migrator;
-- btree_gist is administrator-controlled and needed before the owned migration.
CREATE EXTENSION btree_gist WITH SCHEMA public;
GRANT USAGE ON SCHEMA public TO people_migrator;
COMMIT;
