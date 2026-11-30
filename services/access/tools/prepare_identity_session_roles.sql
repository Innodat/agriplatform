-- Controlled administrator prerequisite; existing names refuse, never repair/reset.
BEGIN;
DO $admin$ BEGIN
 IF NOT (SELECT rolsuper FROM pg_roles WHERE rolname=current_user) THEN
  RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='identity_session_preparation_admin_required';
 END IF;
END $admin$;
CREATE ROLE identity_current_session_owner NOLOGIN NOINHERIT NOSUPERUSER NOCREATEDB
 NOCREATEROLE NOREPLICATION NOBYPASSRLS;
CREATE ROLE identity_current_session_runtime LOGIN NOINHERIT NOSUPERUSER NOCREATEDB
 NOCREATEROLE NOREPLICATION NOBYPASSRLS;
GRANT identity_current_session_owner TO identity_migrator WITH ADMIN FALSE, INHERIT FALSE, SET TRUE;
COMMIT;
