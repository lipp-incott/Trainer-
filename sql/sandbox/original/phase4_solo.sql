-- Phase 4: Solo mode (people who use the app for themselves, optionally with a coach later)
-- Safe to run more than once. Run in the Supabase SQL Editor (new query, paste, Run).

-- A solo account is a client_links row with no coach.
alter table public.client_links alter column coach_id drop not null;
alter table public.client_links alter column local_client_id drop not null;

-- The person's own saved workouts
create table if not exists public.my_workouts(
  client_id uuid not null references public.client_links(id) on delete cascade,
  id text not null,
  data jsonb not null check (pg_column_size(data)<200000),
  deleted boolean not null default false,
  updated_at timestamptz not null default now(),
  primary key(client_id,id));
alter table public.my_workouts enable row level security;
revoke all on public.my_workouts from anon, authenticated, public;
grant select,insert,update on public.my_workouts to authenticated;
drop policy if exists p_mw_client_sel on public.my_workouts;
drop policy if exists p_mw_client_ins on public.my_workouts;
drop policy if exists p_mw_client_upd on public.my_workouts;
drop policy if exists p_mw_coach_sel on public.my_workouts;
create policy p_mw_client_sel on public.my_workouts for select to authenticated using (public.is_client_of(client_id));
create policy p_mw_client_ins on public.my_workouts for insert to authenticated with check (public.is_client_of(client_id));
create policy p_mw_client_upd on public.my_workouts for update to authenticated using (public.is_client_of(client_id)) with check (public.is_client_of(client_id));
create policy p_mw_coach_sel on public.my_workouts for select to authenticated using (public.is_coach_of(client_id));
create or replace function public.guard_mw() returns trigger language plpgsql security definer set search_path=public as $$
begin new.updated_at:=now(); return new; end $$;
drop trigger if exists t_guard_mw on public.my_workouts;
create trigger t_guard_mw before insert or update on public.my_workouts for each row execute function public.guard_mw();

-- Coach creates an invite for someone who will use the app on their own (no client profile, no coach link)
create or replace function public.create_solo_invite(p_label text)
returns text language plpgsql security definer set search_path=public as $$
declare v_link uuid; v_token text;
begin
  if auth.uid() is null or not public.is_coach() then raise exception 'coach only'; end if;
  insert into public.client_links(coach_id,local_client_id,display_name,status)
    values(null,null,coalesce(nullif(left(btrim(coalesce(p_label,'')),120),''),'there'),'invited') returning id into v_link;
  v_token:=replace(gen_random_uuid()::text||gen_random_uuid()::text,'-','');
  insert into public.client_invites(link_id,token_hash,expires_at)
    values(v_link,sha256(convert_to(v_token,'utf8')),now()+interval '7 days');
  return v_token;
end $$;
revoke all on function public.create_solo_invite(text) from public, anon;
grant execute on function public.create_solo_invite(text) to authenticated;

-- Let the move below bypass the field guards (only redeem_invite sets this, inside its own transaction)
create or replace function public.guard_logs() returns trigger language plpgsql security definer set search_path=public as $$
begin
  if current_setting('app.moving',true)='1' then return new; end if;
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

-- Redeem: a solo account that opens a coach's invite is moved under that coach, history and all.
create or replace function public.redeem_invite(p_token text)
returns uuid language plpgsql security definer set search_path=public as $$
declare v_link uuid; v_coach uuid; v_solo uuid;
begin
  if auth.uid() is null then raise exception 'sign in first'; end if;
  if exists(select 1 from public.profiles where user_id=auth.uid() and role='coach') then
    raise exception 'coach accounts cannot be clients'; end if;
  select i.link_id, l.coach_id into v_link, v_coach from public.client_invites i
    join public.client_links l on l.id=i.link_id
    where i.token_hash=sha256(convert_to(coalesce(p_token,''),'utf8'))
      and i.expires_at>now() and l.status='invited' and l.auth_user_id is null;
  if v_link is null then raise exception 'invalid or expired invite'; end if;
  select id into v_solo from public.client_links where auth_user_id=auth.uid();
  if v_solo is not null then
    if v_solo=v_link then raise exception 'this account is already linked'; end if;
    if v_coach is null or not exists(select 1 from public.client_links where id=v_solo and coach_id is null and status='active') then
      raise exception 'this account is already linked'; end if;
    -- move the solo history under the coach-created link
    update public.client_links set auth_user_id=null where id=v_solo;
    update public.client_links set auth_user_id=auth.uid(), status='active' where id=v_link;
    perform set_config('app.moving','1',true);
    update public.workout_logs set client_id=v_link where client_id=v_solo;
    perform set_config('app.moving','',true);
    update public.my_workouts set client_id=v_link where client_id=v_solo;
    delete from public.client_links where id=v_solo;
    delete from public.client_invites where link_id=v_link;
    return v_link;
  end if;
  update public.client_links set auth_user_id=auth.uid(), status='active' where id=v_link;
  delete from public.client_invites where link_id=v_link;
  insert into public.profiles(user_id,role) values(auth.uid(),'client') on conflict(user_id) do nothing;
  return v_link;
end $$;
