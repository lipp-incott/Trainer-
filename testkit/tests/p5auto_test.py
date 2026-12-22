from paths import ROOT,OUT
import json,threading,http.server,functools,base64,time,datetime
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8777),functools.partial(Q,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
B='http://127.0.0.1:8777/'
def b64(d):return base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip('=')
class M:
    users={};pws={};coach=set();links={};store={};progs=[];rows=[];calls=[];norpc=False;logs={};marks=[];lock=set();nolog=False;mw={};toks={};n=0;solo_calls=0;cs={}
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
        return J(200,[{'coach_id':x['coach'],'id':x['id'],'local_client_id':x['local'],'display_name':x['name'],'status':x['status'],'auth_user_id':x['auth']} for x in rows])
    if p=='/rest/v1/published_programs':
        cid=q['client_id'][0][3:]
        if not visible(me,cid):return J(200,[])
        r=[x for x in M.progs if x['client_id']==cid and x['is_active']];r.sort(key=lambda x:-x['version']);return J(200,r[:1])
    if p=='/rest/v1/prescribed_workouts':
        cid=q['client_id'][0][3:]
        if not visible(me,cid):return J(200,[])
        return J(200,[x for x in M.rows if x['client_id']==cid and not x['superseded']])
    if p=='/rest/v1/workout_logs':
        if m=='GET':
            cid=q.get('client_id',[None])[0];cid=cid[3:] if cid else None
            out=[]
            for (c,i),r in M.logs.items():
                if cid and c!=cid:continue
                if not visible(me,c):continue
                if 'status' in q and r['status']!=q['status'][0][3:]:continue
                out.append(r)
            return J(200,out)
        if m=='POST':
            if M.nolog:return route.abort('connectionfailed')
            bb=json.loads(req.post_data);bb=bb if isinstance(bb,list) else [bb]
            for b in bb:
                l=next((x for x in M.links.values() if x['id']==b['client_id']),None)
                if not l or l['auth']!=me or l['status']!='active' or (b['client_id'],b['id']) in M.lock:return J(403,{'message':'new row violates row-level security policy'})
            for b in bb:
                k=(b['client_id'],b['id']);old=M.logs.get(k);now=datetime.datetime.now(datetime.UTC).isoformat().replace('+00:00','Z')
                r=dict(b);r['updated_at']=now;r['finished_at']=(old or {}).get('finished_at') or (now if b['status']=='finished' else None);r['imported_at']=(old or {}).get('imported_at')
                M.logs[k]=r
            return route.fulfill(status=201,headers=CORS,body='')
    if p=='/rest/v1/rpc/mark_log_imported':
        b=json.loads(req.post_data);k=(b['p_client_id'],b['p_log_id']);M.marks.append(k)
        if k in M.logs:M.logs[k]['imported_at']=datetime.datetime.now(datetime.UTC).isoformat().replace('+00:00','Z')
        return J(200,None)
    if p=='/rest/v1/my_workouts':
        if m=='GET':
            cid=q['client_id'][0][3:]
            return J(200,[{'id':r['id'],'data':r['data']} for (c,i),r in M.mw.items() if c==cid and visible(me,c) and not r['deleted']])
        if m=='POST':
            b=json.loads(req.post_data);l=next((x for x in M.links.values() if x['id']==b['client_id']),None)
            if not l or l['auth']!=me or l['status']!='active':return J(403,{'message':'new row violates row-level security policy'})
            M.mw[(b['client_id'],b['id'])]=b;return route.fulfill(status=201,headers=CORS,body='')
    if p=='/rest/v1/rpc/create_solo_invite':
        if me not in M.coach:return J(400,{'message':'coach only'})
        M.solo_calls+=1;M.n+=1;lid_='S%d'%M.n;M.links['s'+lid_]={'id':lid_,'coach':None,'local':None,'name':json.loads(req.post_data)['p_label'] or 'there','auth':None,'status':'invited'};t='tok%d'%M.n;M.toks[t]=lid_;return J(200,t)
    if p=='/rest/v1/rpc/redeem_invite':
        t=json.loads(req.post_data)['p_token'];lk=M.toks.get(t)
        if not lk:return J(400,{'message':'invalid or expired invite'})
        tl=next(x for x in M.links.values() if x['id']==lk);mine=next((x for x in M.links.values() if x['auth']==me),None)
        if mine:
            if mine['coach'] is None and tl['coach'] is not None and mine['id']!=tl['id']:
                for k in [k for k in M.logs if k[0]==mine['id']]:
                    r=M.logs.pop(k);r['client_id']=tl['id'];M.logs[(tl['id'],k[1])]=r
                for k in [k for k in M.mw if k[0]==mine['id']]:
                    r=M.mw.pop(k);r['client_id']=tl['id'];M.mw[(tl['id'],k[1])]=r
                for kk in [kk for kk,v in M.links.items() if v is mine]:del M.links[kk]
                tl['auth']=me;tl['status']='active';del M.toks[t];return J(200,tl['id'])
            return J(400,{'message':'this account is already linked'})
        tl['auth']=me;tl['status']='active';del M.toks[t];return J(200,tl['id'])
    if p=='/rest/v1/client_state':
        if m=='GET':
            return J(200,[{'client_id':k,'data':v['data'],'updated_at':v['updated_at']} for k,v in M.cs.items() if visible(me,k)])
        if m=='POST':
            b=json.loads(req.post_data);l=next((x for x in M.links.values() if x['id']==b['client_id']),None)
            if not l or l['auth']!=me or l['status']!='active':return J(403,{'message':'new row violates row-level security policy'})
            M.cs[b['client_id']]={'data':b['data'],'updated_at':datetime.datetime.now(datetime.UTC).isoformat().replace('+00:00','Z')};return route.fulfill(status=201,headers=CORS,body='')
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
    b=p.chromium.launch();errs=[];dl=[]
    def newpage(url,init=None,args=None):
        ctx=b.new_context(viewport={'width':390,'height':800});ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler);pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:(dl.append(d.message),d.accept()));pg.goto(url)
        if init:pg.evaluate(init,args);pg.reload()
        pg.wait_for_timeout(900);return pg
    T=lambda pg:pg.evaluate("document.body.innerText")
    M.pws['coach@x.com']='coachpass1';M.pws['qian@x.com']='qianpass12';M.pws['eddy@x.com']='eddypass12'
    sc=sess('coach@x.com');M.coach.add('uid-1');sq=sess('qian@x.com');se=sess('eddy@x.com')
    M.links['k']={'id':'L1','coach':'uid-1','local':'c1','name':'Qian Li','auth':'uid-2','status':'active'}
    M.links['e']={'id':'L2','coach':'uid-1','local':'c9','name':'Eddy','auth':'uid-3','status':'active'}
    M.progs.append({'client_id':'L1','name':'Strength Block','version':1,'start_date':start,'summary':{'v':1,'weeks':4,'wo':0,'start':start,'days':[{'id':'d1','name':'Push'},{'id':'d2','name':'Pull'}],'phases':[],'sessions':[]},'is_active':True,'created_at':'2026-12-14T20:00:00Z'})
    def prx(i,n,s,r,w,rest=None,gp=None,note=None):
        e={'id':i,'n':n,'s':s,'r':r,'w':w}
        if rest:e['rest']=rest
        if gp:e['gp']=gp
        if note:e['note']=note
        return e
    for wk in range(1,5):
        M.rows.append({'client_id':'L1','key':'pg1|w%d|d1'%wk,'version':1,'week':wk,'day_name':'Push','planned_date':today.isoformat(),'exercises':[prx('e1','Bench Press','3','8','100',90,None,'Pause on chest'),prx('e2','Row','3','8-10','80',None,'gA'),prx('e3','Curl','3','12','20',None,'gA')],'superseded':False})
        M.rows.append({'client_id':'L1','key':'pg1|w%d|d2'%wk,'version':1,'week':wk,'day_name':'Pull','planned_date':today.isoformat(),'exercises':[prx('e4','Squat','4','5','135')],'superseded':False})
    M.pws['sam@x.com']='sampass123';sess('sam@x.com')
    def coach_page():
        init='([d,s])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify({s:"name",v:"list",mig1:1}));localStorage.setItem("tl_sb",JSON.stringify({at:s.access_token,rt:s.refresh_token,exp:Date.now()+3600000,uid:"uid-1",email:"coach@x.com"}))}'
        return newpage(B+'index.html',init,[DB,sc])
    A=coach_page()
    # client opens a coach invite through the gate
    M.links['k']={'id':'L1','coach':'uid-1','local':'c1','name':'Qian Li','auth':None,'status':'invited'};M.toks['ct']='L1'
    C=newpage(B+'client/index.html');C.evaluate("localStorage.setItem('tlc_inv','ct')");C.reload();C.wait_for_timeout(600)
    C.fill('#em','qian@x.com');C.fill('#pw','qianpass12');C.click('button.pr');C.wait_for_timeout(3500)
    chk('gate redirects to the app',C.url.endswith('/client/app.html'),C.url)
    chk('link saved as coached',C.evaluate("JSON.parse(localStorage.getItem('tlc_link')).coach")==True)
    C.evaluate("setTab('train')");C.wait_for_timeout(400);t=T(C);C.evaluate("setTab('home')");C.wait_for_timeout(300);tq=T(C);C.evaluate("setTab('train')");C.wait_for_timeout(300);chk('personal app shows Qian and trainer program',('Qian' in tq) and 'From your trainer' in t and 'Strength Block' in t,t[:500])
    chk('joined notice shown once',C.evaluate("localStorage.getItem('tlc_joined')")is None)
    chk('current week highlighted',('Week 2 of ' in t and 'Current week' in t),t[:600])
    C.screenshot(path=str(OUT/'p5_client_home.png'))
    # start Push from the trainer's plan
    C.click("button.stc:has-text('Push')");C.wait_for_timeout(800)
    t=T(C);chk('workout opens with trainer prescription',('Bench Press' in t) and 'Row' in t,t[:400])
    C.screenshot(path=str(OUT/'p5_client_workout.png'))
    s0=C.evaluate("db.clients[0].sessions.at(-1)")
    chk('session linked to prescription',s0['prx']['k']=='pg1|w2|d1' and s0['prx']['v']==1 and s0['ex'][0]['sl'][0]['w']=='100',s0)
    # do the sets with wiggle room: log everything via engine API, then finish
    C.evaluate("""()=>{const c=db.clients[0],s=c.sessions.at(-1);s.ex.forEach((e,i)=>{e.sl.forEach((x,k)=>{if(!x.wu){x.d=true;if(i==0&&k==0){x.w='90';x.r='10'}}});sy(e)});s.fin=true;sv()}""")
    C.wait_for_timeout(3500)
    lg=list(M.logs.values());chk('finished workout uploaded automatically',len(lg)==1 and lg[0]['status']=='finished' and lg[0]['prescription_key']=='pg1|w2|d1' and lg[0]['data']['v']==2,lg and {k:lg[0][k] for k in ['status','prescription_key','source']})
    chk('actual values travel',lg and lg[0]['data']['s']['ex'][0]['sl'][0]['w']=='90')
    # body weight + goal
    C.evaluate("()=>{const c=db.clients[0];c.bw.push({d:'%s',w:'181.5'});c.gd=4;c.goal='Get stronger';sv()}"%today.isoformat());C.wait_for_timeout(3500)
    chk('shared state uploaded',('L1' in M.cs) and M.cs['L1']['data']['bw'][-1]['w']=='181.5' and M.cs['L1']['data']['gd']==4,M.cs)
    chk('private fields not uploaded',all(k in ('bw','gd','tg','goal','op') for k in M.cs['L1']['data']) )
    # coach sees it automatically
    A.evaluate("clgFetch()");A.wait_for_timeout(2500)
    ss=A.evaluate("db.clients[0].sessions");s=next((x for x in ss if x['id']=='cl_'+lg[0]['id']),None)
    chk('coach has the workout without clicking anything',s is not None and s['fin'] and s['pwk']==2 and s['pid']=='pg1' and s['ex'][0]['sl'][0]['w']=='90',s and (s.get('pid'),s.get('pwk')))
    chk('marked imported',M.marks and M.logs[('L1',lg[0]['id'])]['imported_at'])
    c0=A.evaluate("db.clients[0]");chk('body weight merged on coach side',any(b['d']==today.isoformat() and b['w']=='181.5' for b in c0['bw']) and c0['gd']==4 and c0['goal']=='Get stronger',c0['bw'])
    chk('coach private data untouched',c0['inj']=='knee pain private' and c0['nt']=='PRIVATE NOTE')
    chk('no review banner',('to review' not in T(A)))
    n0=len(ss);A.evaluate("clgFetch()");A.wait_for_timeout(1500);chk('no duplicate on next poll',len(A.evaluate("db.clients[0].sessions"))==n0)
    # client edits later, coach updates by itself
    C.evaluate("()=>{const s=db.clients[0].sessions.find(x=>x.prx);s.ex[0].sl[1].w='95';sv()}");C.wait_for_timeout(3500)
    A.evaluate("clgFetch()");A.wait_for_timeout(2500)
    s=next(x for x in A.evaluate("db.clients[0].sessions") if x['id']=='cl_'+lg[0]['id']);chk('edit reaches coach, still one copy',s['ex'][0]['sl'][1]['w']=='95' and len([x for x in A.evaluate("db.clients[0].sessions") if x['id']=='cl_'+lg[0]['id']])==1)
    A.screenshot(path=str(OUT/'p5_coach.png'))
    # solo person with history joins a coach
    M.pws['sam@x.com']='sampass123';M.links['x']={'id':'S9','coach':None,'local':None,'name':'Sam','auth':'uid-4','status':'active'}
    E=newpage(B+'client/index.html');E.evaluate("([t])=>{localStorage.setItem('tlc_sb',JSON.stringify({at:t,rt:'rt',exp:Date.now()+3600000,uid:'uid-4',email:'sam@x.com'}));localStorage.setItem('tlc_link',JSON.stringify({id:'S9',coach:false,name:'Sam'}))}",[sess('sam@x.com')['access_token']])
    E.goto(B+'client/app.html');E.wait_for_timeout(2500)
    chk('solo app has no trainer section',('From your trainer' not in T(E)) and (E.evaluate("setTab('overview')") or 1) and (E.wait_for_timeout(300) or 1) and 'Sam' in T(E))
    E.evaluate("()=>{const c=db.clients[0];c.sessions.push({id:'old1',date:'2026-11-01',name:'Old push',ex:[{n:'Bench',s:'3',r:'8',w:'50',rpe:'',note:'',sl:[{r:'8',w:'50',d:true}]}],fin:true});c.bw.push({d:'2026-11-01',w:'175'});sv()}");E.wait_for_timeout(2500)
    chk('solo sessions are not uploaded',len(M.logs)==1)
    M.links['n']={'id':'L3','coach':'uid-1','local':'c3','name':'Sam Smith','auth':None,'status':'invited'};M.toks['ct3']='L3'
    DB['clients'].append({'id':'c3','name':'Sam Smith','goal':'','inj':'','nt':'','bw':[],'sessions':[],'ap':[]})
    E.evaluate("localStorage.setItem('tlc_inv','ct3')");E.goto(B+'client/index.html');E.wait_for_timeout(3500)
    chk('joined and sent to app',E.url.endswith('app.html'),E.url)
    E.wait_for_timeout(3500)
    chk('whole history reached the new link',('L3','old1') in M.logs and M.cs.get('L3',{}).get('data',{}).get('bw',[{}])[0].get('d')=='2026-11-01',list(M.logs))
    A2=coach_page();A2.evaluate("db.clients.push({id:'c3',name:'Sam Smith',goal:'',inj:'',nt:'',bw:[],sessions:[],ap:[]});sv()");A2.evaluate("clgFetch()");A2.wait_for_timeout(2500)
    chk('coach receives the old workouts automatically',any(x['id']=='cl_old1' for x in A2.evaluate("db.clients.find(c=>c.id=='c3').sessions")))
    # privacy: client cannot reach another client's data
    M.links['o']={'id':'L2','coach':'uid-1','local':'c9','name':'Eddy','auth':'uid-3','status':'active'}
    chk('other client link cannot see Qian logs',all(not (lambda c:visible('uid-3',c))(k[0]) for k in M.logs if k[0]=='L1'))
    chk('no page errors',not errs,errs[:3])
    b.close()
srv.shutdown();print('\n'.join(res));print('ALL PASS' if ok else 'SOME FAIL')
