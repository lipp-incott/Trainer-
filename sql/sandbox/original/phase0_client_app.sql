-- Trainer Log Client App — Phase 0: shared tables + security policies
-- ADDITIVE ONLY. Does not touch public.tl_docs (your existing Trainer Log sync).
-- Safe to run more than once.

-- ---------- identity ----------
create table if not exists public.profiles(
  user_id uuid primary key references auth.users(id) on delete cascade,
  role text not null check (role in ('coach','client')),
  created_at timestamptz not null default now());

create table if not exists public.client_links(
  id uuid primary key default gen_random_uuid(),
  coach_id uuid not null references auth.users(id) on delete cascade,
  local_client_id text not null,
  display_name text not null check (char_length(display_name) between 1 and 120),
  auth_user_id uuid unique references auth.users(id) on delete set null,
  status text not null default 'invited' check (status in ('invited','active','revoked')),
  created_at timestamptz not null default now(),
  unique(coach_id, local_client_id));

-- invite secrets live apart: no policies, no grants => reachable only through the functions below
create table if not exists public.client_invites(
  link_id uuid primary key references public.client_links(id) on delete cascade,
  token_hash bytea not null,
  expires_at timestamptz not null);

-- ---------- helper functions (used by policies) ----------
create or replace function public.is_coach() returns boolean
language sql stable security definer set search_path=public as
$$ select exists(select 1 from public.profiles where user_id=auth.uid() and role='coach') $$;

create or replace function public.is_coach_of(cid uuid) returns boolean
language sql stable security definer set search_path=public as
$$ select public.is_coach() and exists(select 1 from public.client_links where id=cid and coach_id=auth.uid()) $$;

create or replace function public.is_client_of(cid uuid) returns boolean
language sql stable security definer set search_path=public as
$$ select exists(select 1 from public.client_links where id=cid and auth_user_id=auth.uid() and status='active') $$;

-- ---------- invites ----------
create or replace function public.create_invite(p_local_client_id text, p_display_name text)
returns text language plpgsql security definer set search_path=public as $$
declare v_link uuid; v_token text;
begin
  if auth.uid() is null or not public.is_coach() then raise exception 'coach only'; end if;
  insert into public.client_links(coach_id,local_client_id,display_name)
    values(auth.uid(),p_local_client_id,p_display_name)
    on conflict(coach_id,local_client_id) do update set display_name=excluded.display_name
    returning id into v_link;
  if exists(select 1 from public.client_links where id=v_link and auth_user_id is not null and status='active') then
    raise exception 'this client already has an active account';
  end if;
  update public.client_links set status='invited' where id=v_link and status='revoked';
  v_token:=replace(gen_random_uuid()::text||gen_random_uuid()::text,'-','');
  insert into public.client_invites(link_id,token_hash,expires_at)
    values(v_link,sha256(convert_to(v_token,'utf8')),now()+interval '7 days')
    on conflict(link_id) do update set token_hash=excluded.token_hash, expires_at=excluded.expires_at;
  return v_token;
end $$;

create or replace function public.redeem_invite(p_token text)
returns uuid language plpgsql security definer set search_path=public as $$
declare v_link uuid;
begin
  if auth.uid() is null then raise exception 'sign in first'; end if;
  if exists(select 1 from public.profiles where user_id=auth.uid() and role='coach') then
    raise exception 'coach accounts cannot be clients'; end if;
  select i.link_id into v_link from public.client_invites i
    join public.client_links l on l.id=i.link_id
    where i.token_hash=sha256(convert_to(coalesce(p_token,''),'utf8'))
      and i.expires_at>now() and l.status='invited' and l.auth_user_id is null;
  if v_link is null then raise exception 'invalid or expired invite'; end if;
  if exists(select 1 from public.client_links where auth_user_id=auth.uid()) then
    raise exception 'this account is already linked'; end if;
  update public.client_links set auth_user_id=auth.uid(), status='active' where id=v_link;
  delete from public.client_invites where link_id=v_link;
  insert into public.profiles(user_id,role) values(auth.uid(),'client') on conflict(user_id) do nothing;
  return v_link;
end $$;

-- ---------- published plan (coach writes, client reads) ----------
create table if not exists public.published_programs(
  id uuid primary key default gen_random_uuid(),
  client_id uuid not null references public.client_links(id) on delete cascade,
  local_program_id text not null,
  version int not null default 1,
  name text not null check (char_length(name)<=200),
  start_date date,
  summary jsonb not null default '{}' check (pg_column_size(summary)<200000),
  is_active boolean not null default true,
  created_at timestamptz not null default now());

create table if not exists public.prescribed_workouts(
  id uuid primary key default gen_random_uuid(),
  client_id uuid not null references public.client_links(id) on delete cascade,
  program_id uuid references public.published_programs(id) on delete cascade,
  key text not null,                -- stable id of the prescription, e.g. week|day
  version int not null default 1,
  week int,
  day_name text,
  planned_date date,
  exercises jsonb not null check (pg_column_size(exercises)<500000),
  superseded boolean not null default false,
  published_at timestamptz not null default now(),
  unique(client_id,key,version));

-- ---------- client results (client writes) ----------
create table if not exists public.workout_logs(
  client_id uuid not null references public.client_links(id) on delete cascade,
  id text not null,
  prescription_key text,
  prescription_version int,
  log_date date not null,
  status text not null default 'in_progress' check (status in ('in_progress','finished')),
  data jsonb not null check (pg_column_size(data)<1000000),
  source text not null default 'client' check (source in ('client','client_added')),
  updated_at timestamptz not null default now(),
  finished_at timestamptz,
  imported_at timestamptz,
  primary key(client_id,id));

create table if not exists public.checkins(
  id uuid primary key default gen_random_uuid(),
  client_id uuid not null references public.client_links(id) on delete cascade,
  checkin_date date not null default current_date,
  answers jsonb not null check (pg_column_size(answers)<200000),
  created_at timestamptz not null default now(),
  reviewed_at timestamptz);

-- ---------- coach -> client ----------
create table if not exists public.feedback(
  id uuid primary key default gen_random_uuid(),
  client_id uuid not null references public.client_links(id) on delete cascade,
  log_id text,
  body text not null check (char_length(body) between 1 and 4000),
  created_at timestamptz not null default now(),
  read_at timestamptz);

create table if not exists public.goals(
  id uuid primary key default gen_random_uuid(),
  client_id uuid not null references public.client_links(id) on delete cascade,
  title text not null check (char_length(title)<=300),
  target text check (char_length(target)<=300),
  target_date date,
  status text not null default 'active' check (status in ('active','achieved','dropped')),
  created_at timestamptz not null default now());

-- (messages are paused: no table is created for them)

create index if not exists ix_presc_client on public.prescribed_workouts(client_id,planned_date);
create index if not exists ix_logs_client on public.workout_logs(client_id,log_date);

-- ---------- field-level guards (RLS is row-level; triggers make it column-level) ----------
create or replace function public.guard_logs() returns trigger language plpgsql security definer set search_path=public as $$
begin
  if tg_op='INSERT' then
    if new.status='finished' and new.finished_at is null then new.finished_at:=now(); end if;
    new.imported_at:=null; new.updated_at:=now(); return new;
  end if;
  if public.is_coach_of(old.client_id) and not public.is_client_of(old.client_id) then
    -- the coach may only mark a log as imported; the client's submission is never edited here
    if (new.client_id,new.id,new.prescription_key,new.prescription_version,new.log_date,new.status,new.data,new.source,new.finished_at)
       is distinct from (old.client_id,old.id,old.prescription_key,old.prescription_version,old.log_date,old.status,old.data,old.source,old.finished_at)
    then raise exception 'coach may only mark logs as imported'; end if;
    return new;
  end if;
  if (new.client_id,new.id,new.prescription_key,new.prescription_version,new.source) is distinct from
     (old.client_id,old.id,old.prescription_key,old.prescription_version,old.source) then
    raise exception 'prescription link cannot be changed'; end if;
  new.imported_at:=old.imported_at;
  if new.status='finished' and old.status<>'finished' then new.finished_at:=now(); else new.finished_at:=old.finished_at; end if;
  new.updated_at:=now(); return new;
end $$;
drop trigger if exists t_guard_logs on public.workout_logs;
create trigger t_guard_logs before insert or update on public.workout_logs for each row execute function public.guard_logs();

create or replace function public.guard_checkins() returns trigger language plpgsql security definer set search_path=public as $$
begin
  if tg_op='INSERT' then new.reviewed_at:=null; new.created_at:=now(); return new; end if;
  if (new.client_id,new.checkin_date,new.answers,new.created_at,new.id) is distinct from (old.client_id,old.checkin_date,old.answers,old.created_at,old.id)
  then raise exception 'check-ins cannot be edited'; end if;
  return new;
end $$;
drop trigger if exists t_guard_checkins on public.checkins;
create trigger t_guard_checkins before insert or update on public.checkins for each row execute function public.guard_checkins();

create or replace function public.guard_fb() returns trigger language plpgsql security definer set search_path=public as $$
begin
  if tg_op='INSERT' then new.read_at:=null; new.created_at:=now(); return new; end if;
  if (new.id,new.client_id,new.log_id,new.body,new.created_at) is distinct from (old.id,old.client_id,old.log_id,old.body,old.created_at)
     and not public.is_coach_of(old.client_id) then raise exception 'feedback cannot be edited by the client'; end if;
  return new;
end $$;
drop trigger if exists t_guard_msgs on public.feedback;
drop trigger if exists t_guard_fb on public.feedback;
create trigger t_guard_fb before insert or update on public.feedback for each row execute function public.guard_fb();

-- ---------- privileges: nothing for anon; only what is needed for signed-in users ----------
alter table public.profiles enable row level security;
alter table public.client_links enable row level security;
alter table public.client_invites enable row level security;
alter table public.published_programs enable row level security;
alter table public.prescribed_workouts enable row level security;
alter table public.workout_logs enable row level security;
alter table public.checkins enable row level security;
alter table public.feedback enable row level security;
alter table public.goals enable row level security;

revoke all on public.profiles,public.client_links,public.client_invites,public.published_programs,public.prescribed_workouts,
  public.workout_logs,public.checkins,public.feedback,public.goals from anon, authenticated, public;
revoke all on function public.create_invite(text,text), public.redeem_invite(text) from public, anon;
grant execute on function public.create_invite(text,text), public.redeem_invite(text) to authenticated;
grant execute on function public.is_coach(), public.is_coach_of(uuid), public.is_client_of(uuid) to authenticated;

grant select on public.profiles to authenticated;
grant select on public.client_links to authenticated;
grant update(display_name,status) on public.client_links to authenticated;
grant delete on public.client_links to authenticated;
grant select,insert,update,delete on public.published_programs,public.prescribed_workouts,public.goals to authenticated;
grant select,insert,update on public.workout_logs,public.checkins,public.feedback to authenticated;

-- ---------- policies ----------
do $$ declare r record; begin
  for r in select policyname,tablename from pg_policies where schemaname='public' and tablename in
   ('profiles','client_links','published_programs','prescribed_workouts','workout_logs','checkins','feedback','goals') loop
    execute format('drop policy %I on public.%I',r.policyname,r.tablename); end loop; end $$;

create policy p_profiles_own on public.profiles for select to authenticated using (user_id=auth.uid());

create policy p_links_coach_sel on public.client_links for select to authenticated using (coach_id=auth.uid() and public.is_coach());
create policy p_links_client_sel on public.client_links for select to authenticated using (auth_user_id=auth.uid());
create policy p_links_coach_upd on public.client_links for update to authenticated using (coach_id=auth.uid() and public.is_coach()) with check (coach_id=auth.uid() and public.is_coach());
create policy p_links_coach_del on public.client_links for delete to authenticated using (coach_id=auth.uid() and public.is_coach());

-- plan: coach full control of own clients, client read-only
create policy p_prog_coach on public.published_programs for all to authenticated using (public.is_coach_of(client_id)) with check (public.is_coach_of(client_id));
create policy p_prog_client on public.published_programs for select to authenticated using (public.is_client_of(client_id));
create policy p_presc_coach on public.prescribed_workouts for all to authenticated using (public.is_coach_of(client_id)) with check (public.is_coach_of(client_id));
create policy p_presc_client on public.prescribed_workouts for select to authenticated using (public.is_client_of(client_id));
create policy p_goals_coach on public.goals for all to authenticated using (public.is_coach_of(client_id)) with check (public.is_coach_of(client_id));
create policy p_goals_client on public.goals for select to authenticated using (public.is_client_of(client_id));

-- logs: client writes own (editable until 48h after finishing); coach reads and marks imported
create policy p_logs_client_sel on public.workout_logs for select to authenticated using (public.is_client_of(client_id));
create policy p_logs_client_ins on public.workout_logs for insert to authenticated with check (public.is_client_of(client_id));
create policy p_logs_client_upd on public.workout_logs for update to authenticated
  using (public.is_client_of(client_id) and (status='in_progress' or finished_at>now()-interval '48 hours'))
  with check (public.is_client_of(client_id));
create policy p_logs_coach_sel on public.workout_logs for select to authenticated using (public.is_coach_of(client_id));
create policy p_logs_coach_upd on public.workout_logs for update to authenticated using (public.is_coach_of(client_id)) with check (public.is_coach_of(client_id));

-- check-ins: client inserts and reads; coach reads and marks reviewed
create policy p_chk_client_sel on public.checkins for select to authenticated using (public.is_client_of(client_id));
create policy p_chk_client_ins on public.checkins for insert to authenticated with check (public.is_client_of(client_id));
create policy p_chk_coach_sel on public.checkins for select to authenticated using (public.is_coach_of(client_id));
create policy p_chk_coach_upd on public.checkins for update to authenticated using (public.is_coach_of(client_id)) with check (public.is_coach_of(client_id));

-- feedback: coach writes, client reads and marks read
create policy p_fb_coach_ins on public.feedback for insert to authenticated with check (public.is_coach_of(client_id));
create policy p_fb_coach_sel on public.feedback for select to authenticated using (public.is_coach_of(client_id));
create policy p_fb_coach_upd on public.feedback for update to authenticated using (public.is_coach_of(client_id)) with check (public.is_coach_of(client_id));
create policy p_fb_client_sel on public.feedback for select to authenticated using (public.is_client_of(client_id));
create policy p_fb_client_upd on public.feedback for update to authenticated using (public.is_client_of(client_id)) with check (public.is_client_of(client_id));
