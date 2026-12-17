-- Trainer Log Client App — Phase 2: publishing a program to a client
-- Run AFTER phase0_client_app.sql. Additive and safe to run more than once.
-- Publishing is one all-or-nothing step: if anything fails, nothing changes.

create or replace function public.publish_program(
  p_local_client_id text, p_local_program_id text, p_name text, p_start date,
  p_summary jsonb, p_items jsonb)
returns jsonb language plpgsql security definer set search_path=public as $$
declare v_link uuid; v_prog uuid; v_ver int; it jsonb; cur record; v_keyver int;
        v_new int:=0; v_same int:=0; v_gone int:=0; v_keys text[]:=array[]::text[];
begin
  if auth.uid() is null or not public.is_coach() then raise exception 'coach only'; end if;
  select id into v_link from public.client_links
    where coach_id=auth.uid() and local_client_id=p_local_client_id;
  if v_link is null then raise exception 'this client has not been invited yet'; end if;
  if p_items is null or jsonb_typeof(p_items)<>'array' then raise exception 'nothing to publish'; end if;
  if jsonb_array_length(p_items)>400 then raise exception 'too many workouts in one program (max 400)'; end if;
  if coalesce(char_length(p_name),0) not between 1 and 200 then raise exception 'program name is required'; end if;

  select coalesce(max(version),0)+1 into v_ver from public.published_programs where client_id=v_link;
  update public.published_programs set is_active=false where client_id=v_link and is_active;
  insert into public.published_programs(client_id,local_program_id,version,name,start_date,summary)
    values(v_link,p_local_program_id,v_ver,p_name,p_start,coalesce(p_summary,'{}'::jsonb)) returning id into v_prog;

  for it in select * from jsonb_array_elements(p_items) loop
    if coalesce(it->>'key','')='' or jsonb_typeof(it->'exercises')<>'array' then raise exception 'bad workout in list'; end if;
    v_keys:=v_keys||(it->>'key');
    select * into cur from public.prescribed_workouts
      where client_id=v_link and key=it->>'key' and not superseded order by version desc limit 1;
    if found
       and cur.exercises=it->'exercises'
       and cur.week is not distinct from nullif(it->>'week','')::int
       and cur.day_name is not distinct from (it->>'day_name')
       and cur.planned_date is not distinct from nullif(it->>'planned_date','')::date then
      update public.prescribed_workouts set program_id=v_prog where id=cur.id;
      v_same:=v_same+1;
    else
      update public.prescribed_workouts set superseded=true where client_id=v_link and key=it->>'key' and not superseded;
      select coalesce(max(version),0)+1 into v_keyver from public.prescribed_workouts where client_id=v_link and key=it->>'key';
      insert into public.prescribed_workouts(client_id,program_id,key,version,week,day_name,planned_date,exercises)
        values(v_link,v_prog,it->>'key',v_keyver,nullif(it->>'week','')::int,it->>'day_name',nullif(it->>'planned_date','')::date,it->'exercises');
      v_new:=v_new+1;
    end if;
  end loop;

  update public.prescribed_workouts set superseded=true
    where client_id=v_link and not superseded and not (key=any(v_keys));
  get diagnostics v_gone = row_count;
  return jsonb_build_object('version',v_ver,'changed',v_new,'unchanged',v_same,'removed',v_gone);
end $$;

create or replace function public.unpublish_program(p_local_client_id text)
returns jsonb language plpgsql security definer set search_path=public as $$
declare v_link uuid; n int;
begin
  if auth.uid() is null or not public.is_coach() then raise exception 'coach only'; end if;
  select id into v_link from public.client_links where coach_id=auth.uid() and local_client_id=p_local_client_id;
  if v_link is null then raise exception 'this client has not been invited yet'; end if;
  update public.published_programs set is_active=false where client_id=v_link and is_active;
  update public.prescribed_workouts set superseded=true where client_id=v_link and not superseded;
  get diagnostics n = row_count;
  return jsonb_build_object('removed',n);
end $$;

revoke all on function public.publish_program(text,text,text,date,jsonb,jsonb) from public, anon;
revoke all on function public.unpublish_program(text) from public, anon;
grant execute on function public.publish_program(text,text,text,date,jsonb,jsonb) to authenticated;
grant execute on function public.unpublish_program(text) to authenticated;
