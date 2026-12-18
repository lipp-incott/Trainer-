"""Runs lib127_grants_check_readonly.sql on the local stand-in database (tl_e2e, never Supabase) inside a read-only
transaction as the non-superuser owner: (1) the 1.2.6 build must report 0 unexpected rights; (2) after adding typical
mistakes (anon on a function, TRUNCATE for signed-in users, PUBLIC on the 1.2.6 acknowledgement) it must report each of them (4 rows: the PUBLIC grant also gives anon the right)."""
import os,sys,subprocess;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(H,'..','e2e127'));import stack as S
def run():
    env=dict(os.environ,PGOPTIONS='-c default_transaction_read_only=on')
    r=subprocess.run(['psql','-h',S.PG['host'],'-p',str(S.PG['port']),'-U',S.OWNER,'-d',S.DB,'-v','ON_ERROR_STOP=1','-f',H+'/lib127_grants_check_readonly.sql'],capture_output=True,text=True,env=env)
    print(r.stdout[:6000],r.stderr);return r.stdout
S.build_126();a=run();ok1='unexpected: 0' in a
S.psql("grant execute on function public.is_coach() to anon; grant truncate on public.workout_logs to authenticated; grant execute on function public.mark_log_imported(uuid,text,timestamptz) to public",user=S.OWNER)
b=run();ok2=('unexpected: 4' in b) and b.count('UNEXPECTED')==4   # the PUBLIC grant also shows as anon's effective right
print('CHECK 1.2.6 build reports 0 unexpected:',ok1);print('CHECK three planted mistakes are all reported:',ok2);sys.exit(0 if ok1 and ok2 else 1)
