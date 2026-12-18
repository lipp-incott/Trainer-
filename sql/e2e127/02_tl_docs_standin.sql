-- E2E STAND-IN ONLY. The coach's own synced documents (clients, templates, prefs). The real table predates the repository's
-- SQL files; this copy has the columns and the conflict key the app uses (kind,id,data,updated_at; on_conflict=user_id,kind,id)
-- and owner-only row level security. Never run this in Supabase.
create table if not exists public.tl_docs(
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  kind text not null, id text not null, data jsonb not null, updated_at timestamptz not null default now(),
  primary key(user_id,kind,id));
alter table public.tl_docs enable row level security;
revoke all on public.tl_docs from anon, authenticated, public;
grant select,insert,update,delete on public.tl_docs to authenticated;
drop policy if exists p_tl_docs_own on public.tl_docs;
create policy p_tl_docs_own on public.tl_docs for all to authenticated using (user_id=auth.uid()) with check (user_id=auth.uid());
