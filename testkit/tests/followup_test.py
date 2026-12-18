from paths import ROOT,OUT
import json,threading,http.server,functools,base64,time,re,copy
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8796),functools.partial(Q,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
U='http://127.0.0.1:8796/index.html'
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
    first=lambda pg:ev(pg,"!!document.querySelector('.sh')&&/Data on this device/.test(document.body.innerText)")
    def login(pg,email,code='123456',claim=True):
        ev(pg,"SBM='link';sbS()");pg.wait_for_timeout(300);pg.fill('#sbe',email);pg.click('text=Email me a sign-in link');pg.wait_for_timeout(500)
        pg.fill('#sbc',code);pg.click('text=Sign in with code');pg.wait_for_timeout(1800)
        if claim and first(pg):
            ev(pg,"acctGo('move')");pg.wait_for_timeout(300);pg.click('#mo');pg.wait_for_timeout(1800)
    def counts(pg):return json.loads(ev(pg,"JSON.stringify({c:db.clients.map(c=>c.id).sort(),s:db.clients.map(c=>c.sessions.length),t:db.tpl.length})"))
    def pill(pg):return ev(pg,"document.getElementById('sy').innerText").strip()
    sh=lambda pg:ev(pg,"SH.length")
    dlg=lambda pg:ev(pg,"!!document.querySelector('.sh')&&/Different account/.test(document.body.innerText)")
    def snapwhy(pg):return ev(pg,"snaps().map(x=>x.why)")
    # ======== 1. recovery copies are kept per account ========
    A=dev(DB);login(A,'one@x.com')
    ev(A,"snap('ONE-MARK')")
    chk('S1 account one has its own recovery copy',  'ONE-MARK' in snapwhy(A),snapwhy(A))
    chk('S1b it is stored under account one’s own key',ev(A,"Object.keys(localStorage).includes('tl_snaps_uid-1')"))
    ev(A,"sbOut()");A.wait_for_timeout(300)
    login(A,'two@x.com');A.click("text=Keep them separate");A.wait_for_timeout(2200)
    chk('S2 account two sees none of account one’s recovery copies',not snapwhy(A),snapwhy(A))
    ev(A,"recvS()");A.wait_for_timeout(300)
    chk('S2b the Recovery screen does not list them',"ONE-MARK" not in ev(A,"document.body.innerText"))
    ev(A,"shClose();addC();");A.wait_for_timeout(200);A.fill('#mi','Two Client');A.click('#mo');A.wait_for_timeout(500)
    ev(A,"snap('TWO-MARK')")
    sn=ev(A,"JSON.stringify(snaps())")
    chk('S3 account two’s copy holds only its own data',('Two Client' in sn) and ('ONE-MARK' not in sn) and 'Qian' not in sn and len(json.loads(ev(A,"snaps()[0].d"))['clients'])==1,sn[:80])
    chk('S3b account one’s list untouched by account two',('TWO-MARK' not in ev(A,"localStorage.getItem('tl_snaps_uid-1')")) and 'ONE-MARK' in ev(A,"localStorage.getItem('tl_snaps_uid-1')"))
    ev(A,"sbOut()");A.wait_for_timeout(300)
    login(A,'one@x.com');A.click("text=Keep them separate");A.wait_for_timeout(2200)
    chk('S4 back on account one: its copies return, two’s do not',('ONE-MARK' in snapwhy(A)) and ('TWO-MARK' not in snapwhy(A)),snapwhy(A))
    chk('S4b account one data restored intact',counts(A)['c']==['c1','c2'],counts(A))
    # restoring a copy can only use the active account's list
    ev(A,"recvAsk(0)");A.wait_for_timeout(300);ev(A,"shClose()")
    # ---- existing copies are preserved (migration)
    leg=[{'t':1,'why':'LEGACY','k':'ev','h':'x','c':2,'s':3,'d':json.dumps({'clients':[],'tpl':[]})}]
    L=dev(DB);ev(L,"localStorage.setItem('tl_owner',JSON.stringify({u:'uid-9',e:'nine@x.com'}));localStorage.setItem('tl_snaps',%s);localStorage.removeItem('tl_snapmig')"%json.dumps(json.dumps(leg)));L.reload();L.wait_for_timeout(600)
    chk('S5 existing copies move to the device owner’s list',('LEGACY' in ev(L,"localStorage.getItem('tl_snaps_uid-9')")) and ev(L,"localStorage.getItem('tl_snaps')") is None and 'LEGACY' in snapwhy(L),snapwhy(L))
    N=dev(DB);ev(N,"localStorage.removeItem('tl_owner');localStorage.removeItem('tl_sbuid');localStorage.setItem('tl_snaps',%s);localStorage.removeItem('tl_snapmig')"%json.dumps(json.dumps(leg)));N.reload();N.wait_for_timeout(600)
    chk('S6 device with no account keeps them as device copies',('LEGACY' in snapwhy(N)),snapwhy(N))
    login(N,'ten@x.com',claim=False);N.click("text=Keep them separate");N.wait_for_timeout(2200)
    chk('S7 a new account does not inherit the device’s unlinked copies',('LEGACY' not in snapwhy(N)),snapwhy(N))
    ev(N,"sbOut()");N.wait_for_timeout(500)
    chk('S8 after signing out, the device data and its copies are back',('LEGACY' in snapwhy(N)) and len(json.loads(ev(N,"localStorage.getItem('trainerlog1')"))['clients'])==2,snapwhy(N))
    # ======== 2. first sign-in with existing local data and no account marker ========
    DB2=copy.deepcopy(DB)
    for c in DB2['clients']:c['id']='k'+c['id']
    Uc=dev(DB);login(Uc,'cloudy@x.com')
    cloud0=set(M.store[M.users['cloudy@x.com']].keys())
    K=dev(DB2);login(K,'cloudy@x.com',claim=False)
    uidc=M.users['cloudy@x.com']
    chk('F1 first sign-in with local data asks before anything',first(K) and ev(K,"ready")==False)
    chk('F1b nothing was uploaded or merged',set(M.store[uidc].keys())==cloud0 and counts(K)['c']==['kc1','kc2'],counts(K))
    chk('F1c the prompt offers keep separate, backup, add, sign out',all(t in ev(K,"document.body.innerText") for t in ['Keep them separate','Download a backup first','Add this data to the account','Sign out']))
    with K.expect_download() as dl:K.click("text=Download a backup first")
    bk=json.load(open(dl.value.path(),encoding='utf-8'))
    chk('F2 backup button downloads the device data without choosing',len(bk['clients'])==2 and first(K) and set(M.store[uidc].keys())==cloud0)
    K.click("text=Keep them separate");K.wait_for_timeout(2500)
    chk('F3 keep separate: account shows only its cloud data',counts(K)['c']==['c1','c2'],counts(K))
    chk('F3b the device data was not uploaded',not any(k[1].startswith('kc') for k in M.store[uidc] if k[0]=='client'),list(M.store[uidc].keys()))
    chk('F3c device data is held aside, not lost',len(json.loads(json.loads(ev(K,"localStorage.getItem('tl_stash_device')"))['db'])['clients'])==2)
    ev(K,"sbOut()");K.wait_for_timeout(600)
    chk('F4 signing out brings the device data back',counts(K)['c']==['kc1','kc2'] and ev(K,"localStorage.getItem('tl_owner')") is None,counts(K))
    chk('F4b the account’s own data was kept apart for next time',len(json.loads(json.loads(ev(K,"localStorage.getItem('tl_stash_%s')"%uidc))['db'])['clients'])==2)
    # choose Sign out at the prompt: nothing changes
    X=dev(DB2);login(X,'cloudy@x.com',claim=False);X.click("text=Sign out >> nth=-1");X.wait_for_timeout(600)
    chk('F5 Sign out at the prompt changes nothing and uploads nothing',counts(X)['c']==['kc1','kc2'] and set(M.store[uidc].keys())==cloud0 and not ev(X,"!!sbSes()"),counts(X))
    # intentional transfer
    T=dev(DB2);login(T,'cloudy@x.com',claim=False);T.click("text=Add this data to the account");T.wait_for_timeout(500);T.click('#mo');T.wait_for_timeout(2500)
    chk('F6 intentional transfer: device data and cloud data are merged, nothing lost',sorted(counts(T)['c'])==['c1','c2','kc1','kc2'],counts(T))
    chk('F6b uploaded after approval only',any(k[1]=='kc1' for k in M.store[uidc] if k[0]=='client'))
    chk('F6c a recovery copy of the device data exists under the account',any('Before moving' in w for w in snapwhy(T)),snapwhy(T))
    # empty device: no question
    Em=dev({'clients':[],'tpl':[]});login(Em,'cloudy@x.com',claim=False)
    chk('F7 empty device signs in without a question',not first(Em) and ev(Em,"ready")==True)
    chk('no page errors',not errs,errs)
    b.close()
for r in res:print(r)
print('ALL PASS' if ok else 'SOME FAIL')
