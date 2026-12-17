-- ============================================================================
-- Library 1.2.6: verify the migration in YOUR STAGING Supabase project (SQL editor).
-- Run AFTER lib126_mark_log_imported_revision_safe.sql. It is safe to run: it creates a few throw-away test rows
-- (test users, one coach, one client, test workouts) and ALWAYS ends with an error on purpose, which makes the database
-- undo everything. Nothing is ever saved. READ THE RESULT IN THE ERROR MESSAGE: it lists every check as PASS or FAIL.
-- Do NOT run this against production. Run it in staging only.
-- ============================================================================
do $$
declare
  rep text := ''; npass int := 0; nfail int := 0;
  uc uuid := gen_random_uuid(); uc2 uuid := gen_random_uuid(); ua uuid := gen_random_uuid();
  lk uuid; r boolean; msg text; s0 text; s1 text; ts timestamptz; tsn timestamptz; imp timestamptz;
  ok boolean;
begin
  perform set_config('lib126.dummy','1',true);
  insert into auth.users(id,email) values (uc,'lib126-coach@example.test'),(uc2,'lib126-coach2@example.test'),(ua,'lib126-client@example.test');
  insert into public.profiles(user_id,role) values (uc,'coach'),(uc2,'coach'),(ua,'client');
  insert into public.client_links(coach_id,local_client_id,display_name,auth_user_id,status) values (uc,'c_t','lib126 test',ua,'active') returning id into lk;
  insert into public.workout_logs(client_id,id,log_date,status,data) values (lk,'t1',current_date,'finished','{"v":2,"note":"rev1"}'),(lk,'t2',current_date,'finished','{"v":2,"note":"rev1"}'),(lk,'tp',current_date,'in_progress','{"v":2}');

  -- V1/V9 the functions
  ok := to_regprocedure('public.mark_log_imported(uuid,text,timestamptz)') is not null;
  if not ok then raise exception E'\nRESULT: FAIL. The migration lib126_mark_log_imported_revision_safe.sql has not been run in this project yet. Run it first, then run this check again.'; end if;
  rep := rep || case when ok then 'PASS' else 'FAIL' end || '  V1 the new 3-argument function exists' || E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;
  ok := to_regprocedure('public.mark_log_imported(uuid,text)') is not null;
  rep := rep || case when ok then 'PASS' else 'FAIL' end || '  V2 the old 2-argument function is still there (older app builds keep working)' || E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;
  ok := has_function_privilege('authenticated','public.mark_log_imported(uuid,text,timestamptz)','execute') and not has_function_privilege('anon','public.mark_log_imported(uuid,text,timestamptz)','execute');
  rep := rep || case when ok then 'PASS' else 'FAIL' end || '  V3 signed-in users can call it, anonymous callers cannot' || E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;

  -- the coach "sees" revision 1 of t1 (the text is exactly what the API sends: ISO, microseconds)
  select to_char(updated_at at time zone 'UTC','YYYY-MM-DD"T"HH24:MI:SS.US')||'+00:00', updated_at into s0, ts from public.workout_logs where client_id=lk and id='t1';
  perform set_config('request.jwt.claim.sub',uc::text,true); perform set_config('request.jwt.claims',json_build_object('sub',uc,'role','authenticated')::text,true);
  execute 'set local role authenticated';
  r := public.mark_log_imported(lk,'t1',s0::timestamptz);
  execute 'reset role';
  select imported_at into imp from public.workout_logs where client_id=lk and id='t1';
  ok := r is true and imp is not null and (select data->>'note' from public.workout_logs where client_id=lk and id='t1')='rev1' and (select updated_at from public.workout_logs where client_id=lk and id='t1')=ts;
  rep := rep || case when ok then 'PASS' else 'FAIL' end || '  V4 the revision the coach saw is acknowledged (true); the workout itself is unchanged' || E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;

  -- the race: coach fetched revision 1 of t2; the client then saves revision 2 (simulated by moving updated_at forward, which is what the real client trigger does)
  select to_char(updated_at at time zone 'UTC','YYYY-MM-DD"T"HH24:MI:SS.US')||'+00:00' into s1 from public.workout_logs where client_id=lk and id='t2';
  alter table public.workout_logs disable trigger t_guard_logs;
  update public.workout_logs set data='{"v":2,"note":"rev2"}', updated_at=updated_at+interval '2 seconds' where client_id=lk and id='t2';
  alter table public.workout_logs enable trigger t_guard_logs;
  execute 'set local role authenticated';
  r := public.mark_log_imported(lk,'t2',s1::timestamptz);
  execute 'reset role';
  select imported_at, updated_at into imp, tsn from public.workout_logs where client_id=lk and id='t2';
  ok := r is false and imp is null and (select data->>'note' from public.workout_logs where client_id=lk and id='t2')='rev2';
  rep := rep || case when ok then 'PASS' else 'FAIL' end || '  V5 RACE: a newer client revision is NOT acknowledged by the older call (false); it stays listed' || E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;
  execute 'set local role authenticated';
  r := public.mark_log_imported(lk,'t2',(to_char(tsn at time zone 'UTC','YYYY-MM-DD"T"HH24:MI:SS.US')||'+00:00')::timestamptz);
  execute 'reset role';
  ok := r is true and (select imported_at from public.workout_logs where client_id=lk and id='t2') is not null;
  rep := rep || case when ok then 'PASS' else 'FAIL' end || '  V6 the newer revision is acknowledged on the next attempt (true)' || E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;

  -- authorization and bad input
  perform set_config('request.jwt.claim.sub',uc2::text,true); perform set_config('request.jwt.claims',json_build_object('sub',uc2,'role','authenticated')::text,true);
  begin execute 'set local role authenticated'; r := public.mark_log_imported(lk,'t1',s0::timestamptz); msg := 'no error'; exception when others then msg := sqlerrm; end; execute 'reset role';
  ok := msg='not allowed'; rep := rep || case when ok then 'PASS' else 'FAIL' end || '  V7 another coach is refused (' || msg || ')' || E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;
  perform set_config('request.jwt.claim.sub',ua::text,true); perform set_config('request.jwt.claims',json_build_object('sub',ua,'role','authenticated')::text,true);
  begin execute 'set local role authenticated'; r := public.mark_log_imported(lk,'t1',s0::timestamptz); msg := 'no error'; exception when others then msg := sqlerrm; end; execute 'reset role';
  ok := msg='not allowed'; rep := rep || case when ok then 'PASS' else 'FAIL' end || '  V8 the client cannot acknowledge their own workout (' || msg || ')' || E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;
  perform set_config('request.jwt.claim.sub',uc::text,true); perform set_config('request.jwt.claims',json_build_object('sub',uc,'role','authenticated')::text,true);
  begin execute 'set local role authenticated'; r := public.mark_log_imported(lk,'tp',now()); msg := 'no error'; exception when others then msg := sqlerrm; end; execute 'reset role';
  ok := msg='log not found or not finished'; rep := rep || case when ok then 'PASS' else 'FAIL' end || '  V9 an unfinished workout is never acknowledged (' || msg || ')' || E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;
  begin execute 'set local role authenticated'; r := public.mark_log_imported(lk,'t1',null); msg := 'no error'; exception when others then msg := sqlerrm; end; execute 'reset role';
  ok := msg='seen revision required'; rep := rep || case when ok then 'PASS' else 'FAIL' end || '  V10 a missing revision is refused (' || msg || ')' || E'\n'; if ok then npass:=npass+1; else nfail:=nfail+1; end if;

  raise exception E'\n==== LIB126 STAGING CHECK ====\n%\nRESULT: % passed, % failed. %\n(This script ends with an error ON PURPOSE so that the database undoes all the test rows. Nothing was saved.)\n=============================', rep, npass, nfail, case when nfail=0 then 'ALL CHECKS PASSED' else 'DO NOT PUBLISH: at least one check FAILED' end;
end $$;
