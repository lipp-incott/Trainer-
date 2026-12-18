-- E2E STAND-IN ONLY. Never run this in Supabase. It adds what a plain PostgreSQL server lacks for a real PostgREST API
-- to behave like Supabase's: the "authenticator" login role PostgREST connects as, and Supabase's default grants
-- (every new table/function in public is granted to anon and authenticated unless the SQL revokes it). Run right after
-- ../sandbox/00_supabase_stubs.sql and BEFORE the Trainer Log SQL files, so their own revokes are tested for real.
do $$ begin
  if not exists (select 1 from pg_roles where rolname='authenticator') then create role authenticator login noinherit; end if;
end $$;
grant anon, authenticated, service_role to authenticator;
-- supa_postgres plays Supabase's "postgres" role: owns the database and schema public, bypasses RLS, is NOT a superuser.
grant anon, authenticated, service_role to supa_postgres;
grant usage on schema auth to supa_postgres;
grant select, insert, update, delete, references on auth.users to supa_postgres;   -- as Supabase's postgres role can
alter default privileges for role supa_postgres in schema public grant all on tables to anon, authenticated, service_role;
alter default privileges for role supa_postgres in schema public grant all on functions to anon, authenticated, service_role;
alter default privileges for role supa_postgres in schema public grant all on sequences to anon, authenticated, service_role;
