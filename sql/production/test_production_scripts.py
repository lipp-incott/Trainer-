"""Runs the two read-only production scripts around the 1.2.7 migration and its rollback on the local stand-in database (tl_e2e),
as the non-superuser owner and inside read-only transactions (so any write would fail). Never Supabase."""
import sys,os,subprocess,json;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(H,'..','e2e127'));import stack as S
R=H+'/'
S.build_126()
co=S.add_user('c@e2e.test','x','coach');cl=S.add_user('q@e2e.test','y')
lid=S.q("insert into client_links(coach_id,local_client_id,display_name,auth_user_id,status) values('%s','c1','Q','%s','active') returning id"%(co,cl))
for i in range(6):
  S.q("insert into workout_logs(client_id,id,log_date,status,data) values('%s','w%d',current_date,'finished','{\"n\":%d}')"%(lid,i,i))
for i in range(3):
  S.psql("set role authenticated; select set_config('request.jwt.claims','{\"sub\":\"%s\",\"role\":\"authenticated\"}',false); select public.mark_log_imported('%s','w%d',(select updated_at from workout_logs where id='w%d'))"%(co,lid,i,i),user=S.PG['user'])
print('acked via the 1.2.6 function:',S.q("select count(*) from workout_logs where imported_at is not null"))
def ro(f):
  env=dict(os.environ,PGOPTIONS='-c default_transaction_read_only=on')
  r=subprocess.run(['psql','-h','127.0.0.1','-p','54326','-U','supa_postgres','-d','tl_e2e','-v','ON_ERROR_STOP=1','-f',R+f],capture_output=True,text=True,env=env)
  print(r.stdout,r.stderr);return r.stdout
pre=ro('lib127_preflight_readonly.sql')
S.psql(f=H+'/../migrations/lib127_revision_guard.sql',user=S.OWNER)
post=ro('lib127_postflight_readonly.sql')
fp=lambda t:[l.split('|')[1].strip() for l in t.splitlines() if 'fingerprint' in l][0]
print('FINGERPRINT SAME:',fp(pre)==fp(post))
print('ALL OK:',all(l.rstrip().endswith('| t') or l.rstrip().endswith('|') for l in post.splitlines() if '|' in l and 'item' not in l))
S.psql(f=H+'/../migrations/lib127_rollback.sql',user=S.OWNER);pre2=ro('lib127_preflight_readonly.sql');print('FINGERPRINT SAME AFTER ROLLBACK:',fp(pre2)==fp(pre))
