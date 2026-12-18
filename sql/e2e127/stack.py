"""Library 1.2.7 end-to-end stand-in for Supabase staging (no Supabase involved).
Real PostgreSQL 16 (throw-away database tl_e2e) + a real PostgREST server + a small local stand-in for Supabase Auth that
signs HS256 tokens the way Supabase does (sub, role=authenticated, exp). The apps run unmodified in Chromium; every request
they make to https://clcgjcjitukirxtwhpay.supabase.co is answered locally: /auth/v1/* by the stand-in, /rest/v1/* forwarded
byte-for-byte to the local PostgREST. Nothing ever reaches the internet or a Supabase project.
Env: PGHOST PGPORT PGUSER (superuser on a scratch server), PGRST_BIN (postgrest binary)."""
import os,sys,json,time,uuid,hmac,hashlib,base64,subprocess,threading,urllib.request,urllib.error,functools,http.server,socket
from urllib.parse import urlparse,parse_qs
HERE=os.path.dirname(os.path.abspath(__file__));SQL=os.path.normpath(os.path.join(HERE,'..'))
PG=dict(host=os.environ.get('PGHOST','127.0.0.1'),port=os.environ.get('PGPORT','54326'),user=os.environ.get('PGUSER','postgres'))
DB='tl_e2e';API_PORT=int(os.environ.get('PGRST_PORT','54330'));SECRET='e2e-only-'+uuid.uuid4().hex+uuid.uuid4().hex
SUPA='https://clcgjcjitukirxtwhpay.supabase.co'
OWNER='supa_postgres'   # stands in for Supabase's "postgres" role: owns the schema, bypasses RLS, NOT a superuser
def psql(sql=None,f=None,db=DB,check=True,user=None):
    a=['psql','-h',PG['host'],'-p',str(PG['port']),'-U',user or PG['user'],'-qAt','-v','ON_ERROR_STOP=1','-d',db]+(['-c',sql] if sql else ['-f',f])
    r=subprocess.run(a,capture_output=True,text=True)
    if check and r.returncode:raise RuntimeError('SQL failed (%s): %s'%(f or sql[:80],r.stderr.strip()))
    return r
def q(sql):return psql(sql).stdout.strip()
def qj(sql):
    o=q("select coalesce(json_agg(t),'[]') from (%s) t"%sql);return json.loads(o or '[]')
def build_126():
    """Fresh database at the LIVE 1.2.6 level: Supabase stand-ins, the original phase 0-6 files, the 1.2.6 migration."""
    psql('drop database if exists %s with (force)'%DB,db='postgres')
    psql("do $$ begin if not exists (select 1 from pg_roles where rolname='%s') then create role %s login createrole bypassrls nosuperuser; end if; end $$"%(OWNER,OWNER),db='postgres')
    psql('create database %s owner %s'%(DB,OWNER),db='postgres')
    for f in ['sandbox/00_supabase_stubs.sql','e2e127/01_supabase_api_standin.sql']:psql(f=os.path.join(SQL,f))
    for f in ['sandbox/original/phase0_client_app.sql',
              'sandbox/original/phase2_publish.sql','sandbox/original/phase3_logs.sql','sandbox/original/phase4_solo.sql',
              'sandbox/original/phase5_autosync.sql','sandbox/original/phase6_hardening.sql','e2e127/02_tl_docs_standin.sql',
              'migrations/lib126_mark_log_imported_revision_safe.sql']:
        psql(f=os.path.join(SQL,f),user=OWNER)   # every Trainer Log file runs as the non-superuser owner, like Supabase's SQL editor
    reload_api()
def run_sql_file(rel):psql(f=os.path.join(SQL,rel),user=OWNER);reload_api()
def reload_api():
    """What Supabase does after SQL editor changes: PostgREST re-reads the schema (NOTIFY pgrst)."""
    psql("notify pgrst, 'reload schema'");time.sleep(1.2)
# ---------------- accounts ----------------
USERS={}   # email -> {'id','pw'}
def add_user(email,pw,role=None):
    uid=str(uuid.uuid4());USERS[email]={'id':uid,'pw':pw}
    q("insert into auth.users(id,email) values('%s','%s')"%(uid,email))
    if role:q("insert into public.profiles(user_id,role) values('%s','%s')"%(uid,role))
    return uid
def b64u(b):return base64.urlsafe_b64encode(b).decode().rstrip('=')
def jwt(claims):
    h=b64u(json.dumps({'alg':'HS256','typ':'JWT'}).encode());p=b64u(json.dumps(claims).encode())
    s=b64u(hmac.new(SECRET.encode(),(h+'.'+p).encode(),hashlib.sha256).digest());return h+'.'+p+'.'+s
def session(email,ttl=3600):
    u=USERS[email];now=int(time.time())
    at=jwt({'sub':u['id'],'email':email,'role':'authenticated','aud':'authenticated','iat':now,'exp':now+ttl})
    return {'access_token':at,'token_type':'bearer','expires_in':ttl,'refresh_token':'rt.'+u['id'],'user':{'id':u['id'],'email':email}}
def token_for(email,role='authenticated'):
    if role=='anon':now=int(time.time());return jwt({'role':'anon','iat':now,'exp':now+3600})
    return session(email)['access_token']
# ---------------- PostgREST ----------------
API=None
def start_api():
    global API
    conf='/tmp/tl_e2e_pgrst.conf'
    open(conf,'w').write('\n'.join(['db-uri = "postgres://authenticator@%s:%s/%s"'%(PG['host'],PG['port'],DB),'db-schemas = "public"',
      'db-anon-role = "anon"','db-max-rows = 1000','db-pool = 6','db-channel-enabled = true','server-host = "127.0.0.1"',
      'server-port = %d'%API_PORT,'jwt-secret = "%s"'%SECRET,'log-level = "error"'])+'\n')
    API=subprocess.Popen([os.environ.get('PGRST_BIN','postgrest'),conf],stdout=open('/tmp/tl_e2e_pgrst.log','w'),stderr=subprocess.STDOUT)
    for _ in range(60):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/'%API_PORT,timeout=1):return
        except urllib.error.HTTPError:return
        except Exception:time.sleep(0.25)
    raise RuntimeError('PostgREST did not start; see /tmp/tl_e2e_pgrst.log')
def stop_api():
    if API:API.terminate();API.wait(5)
def api(method,path,token=None,body=None,headers=None):
    """Direct API call as a given account (what a hand-made request with that person's token could do)."""
    h={'Content-Type':'application/json',**(headers or {})}
    if token:h['Authorization']='Bearer '+token
    r=urllib.request.Request('http://127.0.0.1:%d/%s'%(API_PORT,path),method=method,headers=h,data=None if body is None else json.dumps(body).encode())
    try:
        with urllib.request.urlopen(r,timeout=15) as x:t=x.read().decode();return x.status,(json.loads(t) if t else None)
    except urllib.error.HTTPError as e:
        t=e.read().decode()
        try:return e.code,json.loads(t)
        except Exception:return e.code,t
# ---------------- browser routing ----------------
CORS={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*','access-control-expose-headers':'*'}
LOG=[];UNKNOWN=[];HOLD={};HELD=[]   # HOLD: path names whose NEXT request is parked in HELD (not answered) until release() - used to stage a race
def handler(route,req):
    u=urlparse(req.url);p=u.path;m=req.method;qs=parse_qs(u.query)
    if m=='OPTIONS':return route.fulfill(status=204,headers=CORS)
    J=lambda st,o:route.fulfill(status=st,headers={**CORS,'content-type':'application/json'},body=json.dumps(o))
    if p.startswith('/auth/v1/'):
        b={}
        try:b=json.loads(req.post_data or '{}')
        except Exception:pass
        if p=='/auth/v1/token' and qs.get('grant_type')==['password']:
            u_=USERS.get((b.get('email') or '').lower())
            return J(200,session(b['email'].lower())) if u_ and u_['pw']==b.get('password') else J(400,{'error':'invalid_grant','error_description':'Invalid login credentials'})
        if p=='/auth/v1/token' and qs.get('grant_type')==['refresh_token']:
            rt=b.get('refresh_token','');em=next((e for e,v in USERS.items() if 'rt.'+v['id']==rt),None)
            return J(200,session(em)) if em else J(400,{'error_description':'Invalid Refresh Token'})
        if p=='/auth/v1/signup':return J(422,{'msg':'Signups not allowed for this instance'})   # invite-only, as in the live project
        UNKNOWN.append(m+' '+p);return J(404,{'msg':'not in the E2E auth stand-in'})
    if p.startswith('/rest/v1/'):
        fn=p[len('/rest/v1/'):]
        if HOLD.pop(fn,None):HELD.append((route,req));return
        return forward(route,req)
    UNKNOWN.append(m+' '+req.url);return J(404,{})
def release():
    while HELD:forward(*HELD.pop(0))
def forward(route,req):
        u=urlparse(req.url);p=u.path;m=req.method
        path=p[len('/rest/v1/'):]+('?'+u.query if u.query else '');fn=path.split('?')[0]
        hd={k:v for k,v in req.headers.items() if k.lower() in ('authorization','content-type','prefer','accept','range','accept-profile','content-profile')}
        r=urllib.request.Request('http://127.0.0.1:%d/%s'%(API_PORT,path),method=m,headers=hd,data=(req.post_data_buffer if m in ('POST','PATCH','PUT','DELETE') and req.post_data_buffer else None))
        try:
            with urllib.request.urlopen(r,timeout=20) as x:st,body,rh=x.status,x.read(),dict(x.headers)
        except urllib.error.HTTPError as e:st,body,rh=e.code,e.read(),dict(e.headers)
        LOG.append((m,fn,st,body[:300].decode('utf-8','replace'),(req.post_data or '')[:300]))
        keep={k:v for k,v in rh.items() if k.lower() in ('content-type','content-range','preference-applied','location')}
        return route.fulfill(status=st,headers={**CORS,**keep},body=body)
# ---------------- static app server ----------------
def serve(root):
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*a):pass
    s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close()
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',port),functools.partial(Q,directory=root));threading.Thread(target=srv.serve_forever,daemon=True).start()
    return 'http://127.0.0.1:%d/'%port
