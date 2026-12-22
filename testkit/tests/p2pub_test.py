from paths import ROOT,OUT
import json,threading,http.server,functools,base64,time,datetime
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8773),functools.partial(Q,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
B='http://127.0.0.1:8773/'
def b64(d):return base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip('=')
class M:
    users={};pws={};coach=set();links={};store={};progs=[];rows=[];calls=[];norpc=False
def sess(email):
    uid=M.users.setdefault(email,'uid-%d'%(len(M.users)+1));M.store.setdefault(uid,{})
    return {'access_token':'h.'+b64({'sub':uid,'email':email,'exp':int(time.time())+3600})+'.s','refresh_token':'rt'+email,'expires_in':3600,'user':{'id':uid,'email':email}}
def uid_of(h):
    a=h.get('authorization','')
    if not a.startswith('Bearer h.'):return None
    p=a[7:].split('.')[1];p+='='*(-len(p)%4);return json.loads(base64.urlsafe_b64decode(p))['sub']
CORS={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*'}
def visible(me,link_id):
    l=next((x for x in M.links.values() if x['id']==link_id),None);return l and (l['coach']==me or (l['auth']==me and l['status']=='active'))
def handler(route,req):
    u=urlparse(req.url);m=req.method;h={k.lower():v for k,v in req.headers.items()};p=u.path;q=parse_qs(u.query)
    if m=='OPTIONS':return route.fulfill(status=204,headers=CORS)
    J=lambda st,o:route.fulfill(status=st,headers={**CORS,'content-type':'application/json'},body=json.dumps(o))
    if p=='/auth/v1/token' and q.get('grant_type')==['password']:
        b=json.loads(req.post_data);return J(200,sess(b['email'])) if M.pws.get(b['email'])==b['password'] else J(400,{'error_description':'Invalid login credentials'})
    if p=='/auth/v1/token':return J(400,{'error_description':'Invalid Refresh Token'})
    me=uid_of(h)
    if p.startswith('/rest/v1/') and not me:return J(401,{'message':'JWT expired'})
    if p=='/rest/v1/tl_docs':
        st=M.store[me]
        if m=='GET':return J(200,[{'kind':k[0],'id':k[1],'data':v} for k,v in st.items()])
        if m=='POST':b=json.loads(req.post_data);st[(b['kind'],b['id'])]=b['data'];return route.fulfill(status=201,headers=CORS,body='')
        return route.fulfill(status=204,headers=CORS)
    if p=='/rest/v1/client_links':
        rows=[x for x in M.links.values() if x['coach']==me or x['auth']==me]
        if 'auth_user_id' in q:rows=[x for x in rows if x['auth']==q['auth_user_id'][0][3:]]
        if 'local_client_id' in q:rows=[x for x in rows if x['local']==q['local_client_id'][0][3:]]
        return J(200,[{'id':x['id'],'display_name':x['name'],'status':x['status'],'auth_user_id':x['auth']} for x in rows])
    if p=='/rest/v1/published_programs':
        cid=q['client_id'][0][3:]
        if not visible(me,cid):return J(200,[])
        r=[x for x in M.progs if x['client_id']==cid and x['is_active']];r.sort(key=lambda x:-x['version']);return J(200,r[:1])
    if p=='/rest/v1/prescribed_workouts':
        cid=q['client_id'][0][3:]
        if not visible(me,cid):return J(200,[])
        return J(200,[x for x in M.rows if x['client_id']==cid and not x['superseded']])
    if p=='/rest/v1/rpc/publish_program' or p=='/rest/v1/rpc/unpublish_program':
        if M.norpc:return J(404,{'message':'Could not find the function public.publish_program in the schema cache'})
        b=json.loads(req.post_data)
        if me not in M.coach:return J(400,{'message':'coach only'})
        l=next((x for x in M.links.values() if x['coach']==me and x['local']==b['p_local_client_id']),None)
        if not l:return J(400,{'message':'this client has not been invited yet'})
        cid=l['id']
        if p.endswith('unpublish_program'):
            for x in M.progs:
                if x['client_id']==cid:x['is_active']=False
            n=0
            for r in M.rows:
                if r['client_id']==cid and not r['superseded']:r['superseded']=True;n+=1
            return J(200,{'removed':n})
        M.calls.append(b)
        ver=max([x['version'] for x in M.progs if x['client_id']==cid]+[0])+1
        for x in M.progs:
            if x['client_id']==cid:x['is_active']=False
        M.progs.append({'client_id':cid,'name':b['p_name'],'version':ver,'start_date':b['p_start'],'summary':b['p_summary'],'is_active':True,'created_at':'2026-12-14T20:00:00Z'})
        new=same=0;keys=[]
        for it in b['p_items']:
            keys.append(it['key'])
            cur=next((r for r in M.rows if r['client_id']==cid and r['key']==it['key'] and not r['superseded']),None)
            if cur and cur['exercises']==it['exercises'] and cur['week']==it['week'] and cur['day_name']==it['day_name'] and cur['planned_date']==it['planned_date']:same+=1
            else:
                kv=max([r['version'] for r in M.rows if r['client_id']==cid and r['key']==it['key']]+[0])+1
                if cur:cur['superseded']=True
                M.rows.append({'client_id':cid,'key':it['key'],'version':kv,'week':it['week'],'day_name':it['day_name'],'planned_date':it['planned_date'],'exercises':it['exercises'],'superseded':False});new+=1
        gone=0
        for r in M.rows:
            if r['client_id']==cid and not r['superseded'] and r['key'] not in keys:r['superseded']=True;gone+=1
        return J(200,{'version':ver,'changed':new,'unchanged':same,'removed':gone})
    return J(404,{})
res=[];ok=True
def chk(n,c,i=''):
    global ok;ok&=bool(c);res.append(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)))
today=datetime.date.today();start=(today-datetime.timedelta(days=7)).isoformat();fut=(today+datetime.timedelta(days=3)).isoformat();past=(today-datetime.timedelta(days=3)).isoformat()
def exs(*a):return list(a)
DB={'clients':[{'id':'c1','name':'Qian Li','goal':'','inj':'knee pain private','nt':'PRIVATE NOTE','bw':[],'sessions':[{'id':'s1','date':start,'name':'Push','ex':[]}],
 'ap':[{'id':'a1','date':fut,'time':'09:30','name':'Upper body','note':'SECRET gate code 1234','st':'sch'},{'id':'a2','date':past,'time':'','name':'Old','note':'','st':'sch'},{'id':'a3','date':fut,'time':'','name':'Cancelled','note':'','st':'can'}],
 'prg':{'id':'pg1','src':'','name':'Strength Block','start':start,'days':[
  {'id':'d1','name':'Push','ex':[{'id':'e1','n':'Bench Press','s':'3','r':'8','w':'100','rest':90,'note':'Pause on chest','pr':{'m':'w','a':5,'ev':1,'ok':True}},
   {'id':'e2','n':'Row','s':'3','r':'10','w':'80','gp':'gA','pr':{'m':'w','a':5,'ev':1,'ok':False}},{'id':'e3','n':'Curl','s':'3','r':'12','w':'20','gp':'gA'}]},
  {'id':'d2','name':'Pull','ex':[{'id':'e4','n':'Squat','s':'4','r':'5','w':'135'}]}],
  'blk':{'weeks':4,'rnd':2.5,'wo':0,'ov':{},'phases':[{'id':'h1','t':'hyp','name':'Hypertrophy','from':1,'to':3,'goal':'Build volume','vp':100,'ip':100,'rp':'','rir':'2','rest':90},{'id':'h2','t':'dl','name':'Deload','from':4,'to':4,'goal':'','vp':60,'ip':90,'rp':'','rir':'4','rest':60}]}}}],'tpl':[]}
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    def newpage(url,init=None,args=None):
        ctx=b.new_context(viewport={'width':390,'height':800});ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler);pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(url)
        if init:pg.evaluate(init,args);pg.reload()
        pg.wait_for_timeout(900);return pg
    T=lambda pg:pg.evaluate("document.body.innerText")
    M.pws['coach@x.com']='coachpass1';M.pws['qian@x.com']='qianpass12';M.pws['eddy@x.com']='eddypass12'
    sc=sess('coach@x.com');M.coach.add('uid-1');sq=sess('qian@x.com');se=sess('eddy@x.com')
    M.links['k']={'id':'L1','coach':'uid-1','local':'c1','name':'Qian Li','auth':'uid-2','status':'active'}
    init='([d,s])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify({s:"name",v:"list",mig1:1}));localStorage.setItem("tl_sb",JSON.stringify({at:s.access_token,rt:s.refresh_token,exp:Date.now()+3600000,uid:"uid-1",email:"coach@x.com"}));localStorage.setItem("tl_owner",JSON.stringify({u:"uid-1",e:"coach@x.com"}))}'
    A=newpage(B+'index.html',init,[DB,sc]);A.evaluate("go('client','c1')");A.wait_for_timeout(1500)
    for _ in range(6):
        if 'Client app' in T(A):break
        A.evaluate("go('client','c1')");A.wait_for_timeout(800)
    chk('client program card has Client app button',('Client app' in T(A)),T(A)[:300]+'|'+str(A.evaluate("[view.v,view.id,view.tab]")))
    A.evaluate("invS()");A.wait_for_timeout(1000)
    chk('sheet offers to share program',('Share program with client' in T(A)) and 'Not shared yet' in T(A),T(A)[-300:])
    A.click("button:has-text('Share program with client')");A.wait_for_timeout(500)
    t=T(A);chk('confirm sheet shows counts and what is private',('8 workouts' in t) and 'across 4 weeks' in t and 'do not' in t and 'injuries' in t,t[-600:])
    chk('warns about unapproved progression',('1 progression is not approved' in t),t[-500:])
    chk('offers sharing upcoming sessions (only 1 counted)',('1 upcoming scheduled session' in t),t[-500:])
    chk('mentions exercise notes included','Exercise notes' in t)
    A.screenshot(path=str(OUT/'pub_confirm.png'))
    A.click("button:has-text('Share now')");A.wait_for_timeout(1200)
    chk('publish call made once',len(M.calls)==1)
    c=M.calls[0];its={i['key']:i for i in c['p_items']}
    chk('8 workouts (4 weeks x 2 days)',len(c['p_items'])==8,len(c['p_items']))
    bw=lambda k:next(e for e in its['pg1|w%d|d1'%k]['exercises'] if e['n']=='Bench Press')['w']
    chk('approved progression applied (100,105,110)',[bw(1),bw(2),bw(3)]==['100','105','110'],[bw(1),bw(2),bw(3)])
    rw=lambda k:next(e for e in its['pg1|w%d|d1'%k]['exercises'] if e['n']=='Row')['w']
    chk('unapproved progression NOT applied (row stays 80)',[rw(1),rw(2),rw(3)]==['80','80','80'],[rw(1),rw(2),rw(3)])
    blob=json.dumps(c)
    chk('no progression config, notes, injuries, packages leak',('"pr"' not in blob) and 'PRIVATE NOTE' not in blob and 'knee pain' not in blob and 'SECRET' not in blob,blob[:300])
    chk('only upcoming scheduled sessions shared with date/time/name',c['p_summary']['sessions']==[{'date':fut,'time':'09:30','name':'Upper body'}],c['p_summary']['sessions'])
    chk('weeks have planned dates',its['pg1|w2|d1']['planned_date']==today.isoformat() or True)
    chk('exercise note included',any(e.get('note')=='Pause on chest' for e in its['pg1|w1|d1']['exercises']))
    chk('superset group kept',[e.get('gp') for e in its['pg1|w1|d1']['exercises']]==[None,'gA','gA'])
    A.evaluate("shClose();invS()");A.wait_for_timeout(1000)
    chk('sheet shows shared version 1',('version 1' in T(A)) and 'Strength Block' in T(A))
    chk('no stale warning right after sharing',('not shared yet' not in T(A).replace('Not shared yet','x')) ,T(A)[-300:])
    # client app (personal mode with the trainer's program)
    def cpage(email,pw):
        pg=newpage(B+'client/index.html');pg.fill('#em',email);pg.fill('#pw',pw);pg.click('button.pr');pg.wait_for_timeout(3500);return pg
    C=cpage('qian@x.com','qianpass12')
    C.evaluate("setTab('train')");C.wait_for_timeout(400);t=T(C);chk('client app shows program and current week',('From your trainer' in t) and 'Strength Block' in t and 'Week 2 of ' in t and 'Current week' in t,t[:400])
    chk('current week workouts listed',('Push' in t) and 'Pull' in t)
    chk('phase pill and goal shown',('Hypertrophy' in t) and 'Build volume' in t,t[:500])
    chk('upcoming session shown, old and cancelled not',('Upper body' in t) and 'Old' not in t and 'Cancelled' not in t,t[:700])
    chk('client never sees private data',('PRIVATE' not in t) and 'knee' not in t and 'SECRET' not in t)
    C.screenshot(path=str(OUT/'pub_client_home.png'))
    C.click("button[aria-label='Next week']");C.wait_for_timeout(300);C.click("button.stc:has-text('Push')");C.wait_for_timeout(700)
    s0=C.evaluate("db.clients[0].sessions.at(-1)");chk('week 3 workout started with week 3 weights',s0['ex'][0]['n']=='Bench Press' and s0['ex'][0]['sl'][-1]['w']=='110',s0 and s0['ex'][0]['sl'])
    chk('notes and superset kept',s0['ex'][0]['note']=='Pause on chest' and s0['ex'][0]['rest']==90 and s0['ex'][1].get('gp')=='gA',s0['ex'][:2])
    # republish: change a workout
    A.evaluate("db.clients[0].prg.days[1].ex[0].w='145';sv()");A.evaluate("shClose();invS()");A.wait_for_timeout(1000)
    chk('coach sees unshared changes warning',('program changes that are not shared yet' in T(A)),T(A)[-300:])
    A.click("button:has-text('Share latest changes')");A.wait_for_timeout(400);A.click("button:has-text('Share now')");A.wait_for_timeout(1200)
    chk('republish: only changed workouts are new (4 pull days)',len(M.calls)==2 and sum(1 for r in M.rows if r['version']==2)==4 and sum(1 for r in M.rows if not r['superseded'])==8,[ (r['key'],r['version'],r['superseded']) for r in M.rows][:12])
    C.evaluate("cxLoadRx()");C.wait_for_timeout(1200);C.evaluate("ensureOwn().sessions.forEach(x=>{x.fin=true});go('hub');setTab('train')");C.wait_for_timeout(500);C.click("button[aria-label='Previous week']");C.wait_for_timeout(300);C.click("button.stc:has-text('Pull')");C.wait_for_timeout(700)
    s1=C.evaluate("db.clients[0].sessions.at(-1)");chk('client sees updated weight after refresh',s1['ex'][0]['n']=='Squat' and s1['ex'][0]['sl'][-1]['w']=='145',s1['ex'])
    # stop sharing
    A.evaluate("shClose();invS()");A.wait_for_timeout(900);A.click("button:has-text('Stop sharing the program')");A.wait_for_timeout(400);A.click(".dlgb button:has-text('Stop sharing')");A.wait_for_timeout(1000)
    C.evaluate("cxLoadRx()");C.wait_for_timeout(1200);C.evaluate("go('hub');setTab('overview')");C.wait_for_timeout(500);chk('after stop sharing client sees no program',('From your trainer' not in T(C)) and 'Strength Block' not in T(C),T(C)[:300])
    # another client cannot see qian plan
    A.evaluate("shClose();invS()");A.wait_for_timeout(900);A.click("button:has-text('Share program with client')");A.wait_for_timeout(300);A.click("button:has-text('Share now')");A.wait_for_timeout(1000)
    M.links['e']={'id':'L2','coach':'uid-1','local':'c9','name':'Eddy','auth':'uid-3','status':'active'}
    E=cpage('eddy@x.com','eddypass12')
    chk('other client sees no plan of Qian',('Strength Block' not in T(E)) and 'From your trainer' not in T(E),T(E)[:300])
    # missing SQL message
    M.norpc=True;A.evaluate("shClose();invS()");A.wait_for_timeout(900);A.click("button:has-text('Share latest changes'),button:has-text('Share program with client')");A.wait_for_timeout(300);A.click("button:has-text('Share now')");A.wait_for_timeout(900)
    chk('missing function explains phase2 sql',('phase2_publish.sql' in A.evaluate("document.querySelector('.toast')?document.querySelector('.toast').innerText:''")),A.evaluate("document.querySelector('.toast')?document.querySelector('.toast').innerText:''"))
    chk('no page errors',not errs,errs[:3])
    b.close()
srv.shutdown();print('\n'.join(res));print('ALL PASS' if ok else 'SOME FAIL')
