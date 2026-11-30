-- Separate controlled Auth-owner grant. No provider schema alteration or broad reader.
BEGIN;
GRANT USAGE ON SCHEMA auth TO identity_current_session_owner;
GRANT SELECT(id,user_id,not_after) ON auth.sessions TO identity_current_session_owner;
GRANT SELECT(id,deleted_at,banned_until,is_anonymous,email,email_confirmed_at)
 ON auth.users TO identity_current_session_owner;
CREATE POLICY identity_current_session_user ON auth.users FOR SELECT
 TO identity_current_session_owner USING(true);
-- Supabase2.197 sessions has no RLS; this also supports a provider enabling it.
CREATE POLICY identity_current_session_pair ON auth.sessions FOR SELECT
 TO identity_current_session_owner USING(true);
COMMIT;
