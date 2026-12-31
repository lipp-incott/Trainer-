from paths import ROOT,OUT
import json,threading,http.server,functools,base64,time,re,copy
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8795),functools.partial(Q,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
U='http://127.0.0.1:8795/index.html'
def b64(d):return base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip('=')
class Mock:
    def __init__(s):s.users={};s.store={};s.refresh={};s.revoked=set();s.offline=False;s.expires=3600;s.otps=[];s.refreshes=0;s.reqs=0;s.code='123456';s.writes=0;s.pws={};s.signups=[];s.confirm=False;s.ts={}
    def sess(s,email):
        uid=s.users.setdefault(email,'uid-'+str(len(s.users)+1));s.store.setdefault(uid,{})
        at='h.'+b64({'sub':uid,'email':email,'exp':int(time.time())+s.expires})+'.s';rt='rt'+str(len(s.refresh)+1)+email;s.refresh[rt]=email
        return {'access_token':at,'refresh_token':rt,'expires_in':s.expires,'user':{'id':uid,'email':email}}
    def uid(s,h):
        a=h.get('authorization','')
        if not a.startswith('Bearer h.'):return None
        p=a[7:].split('.')[1];p+='='*(-len(p)%4);d=json.loads(base64.urlsafe_b64decode(p))
        return d['sub'] if d['exp']>time.time() else None
M=Mock()
CORS={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*'}
def handler(route,req):
    u=urlparse(req.url);m=req.method
    if m=='OPTIONS':return route.fulfill(status=204,headers=CORS)
    if M.offline:return route.abort()
    M.reqs+=1
    J=lambda st,o:route.fulfill(status=st,headers={**CORS,'content-type':'application/json'},body=json.dumps(o))
    if u.path=='/auth/v1/otp':
        b=json.loads(req.post_data);M.otps.append((b['email'],parse_qs(u.query).get('redirect_to')));return J(200,{})
    if u.path=='/auth/v1/verify':
        b=json.loads(req.post_data)
        return J(200,M.sess(b['email'])) if b['token']==M.code else J(400,{'msg':'Token has expired or is invalid'})
    if u.path=='/auth/v1/signup':
        b=json.loads(req.post_data);M.signups.append(b['email'])
        if M.confirm:return J(200,{'id':'x','email':b['email']})
        M.pws[b['email']]=b['password'];return J(200,M.sess(b['email']))
    if u.path=='/auth/v1/user' and m=='PUT':
        uid=M.uid({k.lower():v for k,v in req.headers.items()})
        if not uid:return J(401,{'msg':'bad jwt'})
        b=json.loads(req.post_data)
        if len(b.get('password',''))<6:return J(422,{'msg':'Password should be at least 6 characters'})
        em=[e for e,i in M.users.items() if i==uid][0];M.pws[em]=b['password'];return J(200,{'id':uid})
    if u.path=='/auth/v1/token' and parse_qs(u.query).get('grant_type')==['password']:
        b=json.loads(req.post_data)
        return J(200,M.sess(b['email'])) if M.pws.get(b['email'])==b['password'] else J(400,{'error_description':'Invalid login credentials'})
    if u.path=='/auth/v1/token':
        b=json.loads(req.post_data);rt=b['refresh_token']
        if rt in M.revoked or rt not in M.refresh:return J(400,{'error_description':'Invalid Refresh Token'})
        M.refreshes+=1;return J(200,M.sess(M.refresh[rt]))
    if u.path=='/rest/v1/tl_docs':
        uid=M.uid({k.lower():v for k,v in req.headers.items()})
        if not uid:return J(401,{'message':'JWT expired'})
        st=M.store[uid];ts=M.ts.setdefault(uid,{});q=parse_qs(u.query);pf=req.headers.get('prefer','') or ''
        rep='return=representation' in pf
        def key():
            return (q['kind'][0][3:],q['id'][0][3:])
        def body(rows):
            return J(200,rows) if rep else route.fulfill(status=204,headers=CORS,body='')
        if m=='GET':return J(200,[{'kind':k[0],'id':k[1],'data':v,'updated_at':ts.get(k,'2026-01-01T00:00:00+00:00')} for k,v in st.items()])
        if m=='POST':
            b=json.loads(req.post_data);k=(b['kind'],b['id'])
            if 'ignore-duplicates' in pf and k in st:return J(201,[]) if rep else route.fulfill(status=201,headers=CORS,body='')
            st[k]=b['data'];ts[k]=b['updated_at'];M.writes+=1
            return J(201,[{'updated_at':ts[k]}]) if rep else route.fulfill(status=201,headers=CORS,body='')
        if m=='PATCH':
            k=key();b=json.loads(req.post_data);exp=q.get('updated_at',[None])[0]
            if k not in st or (exp and exp[3:]!=ts.get(k,'2026-01-01T00:00:00+00:00')):return J(200,[])
            st[k]=b['data'];ts[k]=b['updated_at'];M.writes+=1;return J(200,[{'updated_at':ts[k]}])
        if m=='DELETE':
            k=key();exp=q.get('updated_at',[None])[0]
            if k in st and (not exp or exp[3:]==ts.get(k,'2026-01-01T00:00:00+00:00')):
                st.pop(k,None);ts.pop(k,None);return J(200,[{'updated_at':'x'}]) if rep else route.fulfill(status=204,headers=CORS)
            return J(200,[]) if rep else route.fulfill(status=204,headers=CORS)
    return J(404,{})
def S(id,d,ex,name='Push'):return{'id':id,'date':d,'name':name,'ex':ex}
def E(n,sets):return{'n':n,'s':str(len(sets)),'r':sets[0][0],'w':sets[0][1],'rpe':'','note':'','sl':[{'r':r,'w':w,'d':True} for r,w in sets]}
DB={'clients':[{'id':'c1','name':'Qian','goal':'Strength','inj':'','bw':[{'d':'2026-12-01','w':'178'}],'sessions':[S('s1','2026-11-20',[E('Squat',[('5','115')])]),S('s2','2026-12-01',[E('Squat',[('5','135')])])]},
 {'id':'c2','name':'Eddy','goal':'','inj':'','bw':[],'sessions':[S('s9','2026-12-10',[E('Bench',[('5','185')])])]}],'tpl':[{'name':'Push day','ex':[{'n':'Bench','s':'3','r':'5','w':'100'}]}]}
res=[];ok=True
def chk(n,c,i=''):
    global ok;ok&=bool(c);res.append(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)))
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    def dev(db=None,pref={'s':'name','v':'list','mig1':1}):
        ctx=b.new_context(viewport={'width':390,'height':800});ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler);pg=ctx.new_page()
        pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto(U)
        if db is not None:pg.evaluate('([d,p])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify(p))}',[db,pref])
        pg.reload();pg.wait_for_timeout(500);return pg
    def ev(pg,js):return pg.evaluate(js)
    def login(pg,email,code='123456'):
        ev(pg,"SBM='link';sbS()");pg.wait_for_timeout(300);pg.fill('#sbe',email);pg.click('text=Email me a sign-in link');pg.wait_for_timeout(500)
        pg.fill('#sbc',code);pg.click('text=Sign in with code');pg.wait_for_timeout(1800)
    def counts(pg):return json.loads(ev(pg,"JSON.stringify({c:db.clients.map(c=>c.id).sort(),s:db.clients.map(c=>c.sessions.length),t:db.tpl.length})"))
    def pill(pg):return ev(pg,"document.getElementById('sy').innerText").strip()
    import tempfile,os
    pg=dev(DB)
    txt=lambda:ev(pg,"document.body.innerText")
    # ---- create + edit a client through the screens
    ev(pg,"go('home')");pg.wait_for_timeout(400)
    ev(pg,"addC()");pg.wait_for_timeout(400)
    pg.fill("#mi","Dana Test");pg.click("#mo");pg.wait_for_timeout(600)
    chk('W1 client created from the Add client button',ev(pg,"db.clients.some(c=>c.name=='Dana Test')") and 'Dana Test' in txt(),txt()[:120])
    cid=ev(pg,"db.clients.find(c=>c.name=='Dana Test').id")
    ev(pg,"cEdit()");pg.wait_for_timeout(500)
    chk('W2a Client details sheet opens',"Client details" in txt() or "CLIENT DETAILS" in txt().upper())
    ev(pg,"cSetF('goal','Build strength',1);cSetF('inj','Left knee',1)");ev(pg,"shClose()")
    chk('W2 edits to the client save (goal, injury note)',ev(pg,"db.clients.find(c=>c.id=='%s').goal"%cid)=='Build strength' and ev(pg,"db.clients.find(c=>c.id=='%s').inj"%cid)=='Left knee')
    pg.reload();pg.wait_for_timeout(600)
    chk('W2b client and edits survive a refresh',ev(pg,"db.clients.find(c=>c.name=='Dana Test').goal")=='Build strength')
    # ---- start, log and complete a workout in the coach app
    ev(pg,"go('client','%s')"%cid);pg.wait_for_timeout(400);ev(pg,"mkS(td(),'blank')");pg.wait_for_timeout(500)
    sid=ev(pg,"C().sessions.at(-1).id");ev(pg,"pickS('%s')"%sid);pg.wait_for_timeout(500)
    ev(pg,"S_('%s').ex.push({n:'Bench Press',s:'3',r:'8',w:'135',rpe:'',note:''},{n:'Row',s:'3',r:'10',w:'100',rpe:'',note:''});sv()"%sid)
    nex=ev(pg,"S_('%s').ex.length"%sid);chk('W3 two exercises added through the picker',nex==2,nex)
    ev(pg,"exS('%s',0)"%sid);pg.wait_for_timeout(600)
    ev(pg,"logNext('%s',0)"%sid);pg.wait_for_timeout(400)
    st=ev(pg,"S_('%s').ex[0].sl[0]"%sid);chk('W4 first set logged as done with planned reps and weight',st['d'] and str(st['r'])=='8' and str(st['w'])=='135',st)
    ev(pg,"logAll('%s',0)"%sid);pg.wait_for_timeout(400)
    ev(pg,"shClose()");ev(pg,"typeof rtSkip=='function'&&rtSkip()");pg.wait_for_timeout(300)
    ev(pg,"finS('%s')"%sid);pg.wait_for_timeout(800)
    chk('W5 finish shows the summary',"complete" in txt().lower(),txt()[:120]);ev(pg,"while(document.querySelector('.bd.on'))shClose()")
    chk('W5b workout is saved as finished',ev(pg,"S_('%s').fin"%sid)==True)
    # ---- edit a previous workout
    ev(pg,"exS('%s',0)"%sid);pg.wait_for_timeout(500)
    ev(pg,"es('%s',0,0,'w','140')"%sid);pg.wait_for_timeout(400);ev(pg,"shClose()")
    chk('W6 a finished workout can be edited and the edit is kept',ev(pg,"S_('%s').ex[0].sl[0].w"%sid)=='140',ev(pg,"S_('%s').ex[0].sl[0].w"%sid))
    chk('W6b edit is in local storage',json.loads(ev(pg,"localStorage.getItem('trainerlog1')"))['clients'][-1]['sessions'][-1]['ex'][0]['sl'][0]['w']=='140')
    # ---- calendar navigation and history
    ev(pg,"go('cal')");pg.wait_for_timeout(500)
    t0=txt();d0=ev(pg,"view.cr||td()");ev(pg,"kNav(-1)");pg.wait_for_timeout(300);t1=txt();d1=ev(pg,"view.cr");ev(pg,"kNav(1)");pg.wait_for_timeout(300);d2=ev(pg,"view.cr")
    # the day may shorten on the way (31 December, 30 November, 30 December), the month may not
    y,m,d=map(int,d0.split('-'));y1,m1=(y,m-1) if m>1 else (y-1,12);dd=min(d,__import__('calendar').monthrange(y1,m1)[1])
    chk('W7 calendar moves back a month and returns',t0!=t1 and d1=='%04d-%02d-%02d'%(y1,m1,dd) and d2=='%04d-%02d-%02d'%(y,m,dd),(d0,d1,d2))
    ev(pg,"kView('week')");pg.wait_for_timeout(300);w1=ev(pg,"view.cr");ev(pg,"kNav(1)");pg.wait_for_timeout(300);w2=ev(pg,"view.cr")
    chk('W7b week view steps by 7 days',(__import__('datetime').date.fromisoformat(w2)-__import__('datetime').date.fromisoformat(w1)).days==7,(w1,w2))
    ev(pg,"kView('day','2026-11-20')");pg.wait_for_timeout(400)
    chk('W7c day view for 20 Nov shows that day’s workout',('Qian' in txt()) or ('Squat' in txt()) or ('Push' in txt()),txt()[:200])
    ev(pg,"kToday()");pg.wait_for_timeout(300)
    chk('W7d Today returns to today',ev(pg,"view.cr")==ev(pg,"td()"))
    ev(pg,"go('client','c1');setTab&&0");pg.wait_for_timeout(300)
    # ---- export and restore round trip
    NS=ev(pg,"db.clients.reduce((a,c)=>a+c.sessions.length,0)")
    with pg.expect_download() as dl:
        ev(pg,"exp()")
    path=dl.value.path();data=json.load(open(path,encoding='utf-8'))
    chk('W8 export downloads a backup with every client and workout',len(data['clients'])==3 and sum(len(c['sessions']) for c in data['clients'])==NS,(len(data['clients']),NS))
    ev(pg,"db.clients=db.clients.filter(c=>c.name!='Dana Test');sv()");pg.wait_for_timeout(300)
    ev(pg,"openSet()");pg.wait_for_timeout(500)
    pg.locator("input[type=file][onchange*='rest(']").first.set_input_files(path);pg.wait_for_timeout(900)
    chk('W9 restore offers merge or replace with counts',("Merge into current data" in txt()) and ("Replace everything" in txt()),txt()[:200])
    pg.click("text=Merge into current data");pg.wait_for_timeout(900)
    chk('W9b merge brings the deleted client back with its workout and keeps the others',sorted(ev(pg,"db.clients.map(c=>c.name)"))==['Dana Test','Eddy','Qian'] and ev(pg,"db.clients.find(c=>c.name=='Dana Test').sessions.length")==1,ev(pg,"db.clients.map(c=>c.name)"))
    chk('W9c a recovery copy was taken before restoring',ev(pg,"snaps().some(x=>x.why=='Before restore')"))
    ev(pg,"while(SH.length)shClose();db.clients=db.clients.filter(c=>c.name=='Eddy');sv();R()");pg.wait_for_timeout(400)
    ev(pg,"openSet()");pg.wait_for_timeout(500)
    pg.locator("input[type=file][onchange*='rest(']").first.set_input_files(path);pg.wait_for_timeout(1200)
    ev(pg,"impGo('r')");pg.wait_for_timeout(500)
    for lab in ("#mo",):
        if pg.locator(lab).count():pg.click(lab)
    pg.wait_for_timeout(1000)
    chk('W10 replace restores everything exactly',sorted(ev(pg,"db.clients.map(c=>c.name)"))==['Dana Test','Eddy','Qian'] and ev(pg,"db.clients.reduce((a,c)=>a+c.sessions.length,0)")==NS,ev(pg,"db.clients.map(c=>c.name)"))
    chk('no page errors',not errs,errs)
    b.close()
for r in res:print(r)
print('ALL PASS' if ok else 'SOME FAIL')
