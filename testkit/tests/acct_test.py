from paths import ROOT,OUT
import json,threading,http.server,functools,base64,time,re,copy
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8791),functools.partial(Q,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
U='http://127.0.0.1:8791/index.html'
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
    # ---------- ACCOUNT ISOLATION ----------
    A=dev(DB);login(A,'one@x.com')
    chk('I0 account one signed in and synced',counts(A)['c']==['c1','c2'] and len(M.store['uid-1'])==4,counts(A))
    chk('I0b device records its owner',ev(A,"JSON.parse(localStorage.getItem('tl_owner')).u")=='uid-1')
    ev(A,"sbOut()");A.wait_for_timeout(300)
    login(A,'two@x.com')
    chk('I1 different account: the user is asked, nothing is merged',dlg(A),ev(A,"document.body.innerText.slice(0,200)"))
    chk('I1b nothing was uploaded to the new account',M.store['uid-2']=={},M.store['uid-2'].keys())
    chk('I1c local data is still the first account’s (not transferred, not wiped)',len(json.loads(ev(A,"localStorage.getItem('trainerlog1')"))['clients'])==2)
    chk('I1d sync is held back (not ready)',ev(A,"ready")==False)
    A.click("text=Keep them separate");A.wait_for_timeout(2200)
    chk('I1e a recovery copy was taken before switching, and is kept in the first account’s own list',ev(A,"(JSON.parse(localStorage.getItem('tl_snaps_uid-1')||'[]')).some(x=>x.why=='Before switching account')") and not ev(A,"snaps().some(x=>x.why=='Before switching account')"))
    chk('I2 keep separate: new account starts with its own (empty) data',counts(A)['c']==[],counts(A))
    chk('I2b first account’s data is stashed on the device',len(json.loads(json.loads(ev(A,"localStorage.getItem('tl_stash_uid-1')"))['db'])['clients'])==2)
    chk('I2c nothing from account one reached account two',[k for k in M.store['uid-2'] if k[0]=='client']==[],M.store['uid-2'].keys())
    chk('I2d account one cloud untouched',len(M.store['uid-1'])==4)
    chk('I2e owner is now account two',ev(A,"JSON.parse(localStorage.getItem('tl_owner')).u")=='uid-2')
    ev(A,"db.clients.push({id:'z1',name:'Zed',goal:'',inj:'',bw:[],sessions:[{id:'zs1',date:'2026-12-14',name:'Own',ex:[]}]});sv()");A.wait_for_timeout(1800)
    chk('I3 account two data syncs to account two only',[k for k in M.store['uid-2'] if k[0]=='client']==[('client','z1')] and len([k for k in M.store['uid-1'] if k[0]=='client'])==2,(M.store['uid-2'].keys(),M.store['uid-1'].keys()))
    ev(A,"sbOut()");A.wait_for_timeout(300);login(A,'one@x.com')
    chk('I4 switching back asks again (account two data is on the device)',dlg(A))
    A.click("text=Keep them separate");A.wait_for_timeout(2200)
    chk('I4b account one data is back, exactly as it was',counts(A)=={'c':['c1','c2'],'s':[2,1],'t':1},counts(A))
    chk('I4c account two data is kept separately on the device',len(json.loads(json.loads(ev(A,"localStorage.getItem('tl_stash_uid-2')"))['db'])['clients'])==1)
    chk('I4d account one cloud still has its 2 clients, no Zed',[k for k in M.store['uid-1'] if k[0]=='client']==[('client','c1'),('client','c2')],M.store['uid-1'].keys())
    chk('I4e account two cloud still only Zed',[k for k in M.store['uid-2'] if k[0]=='client']==[('client','z1')])
    ev(A,"sbOut()");A.wait_for_timeout(300);login(A,'two@x.com');A.click("text=Keep them separate");A.wait_for_timeout(2200)
    chk('I5 and back to account two restores Zed',counts(A)['c']==['z1'],counts(A))
    # explicit move
    C=dev(DB);login(C,'one@x.com');ev(C,"sbOut()");C.wait_for_timeout(300);login(C,'three@x.com')
    chk('I6 move scenario: asked first',dlg(C) and M.store['uid-3']=={})
    C.click("text=Move this data into the new account");C.wait_for_timeout(500);C.click(".dlgb button:has-text('Move data')");C.wait_for_timeout(2500)
    chk('I6b explicit move uploads the data to the new account',sorted(k[1] for k in M.store['uid-3'] if k[0]=='client')==['c1','c2'],M.store['uid-3'].keys())
    chk('I6c local data kept after move',counts(C)['c']==['c1','c2'])
    # sign out choice
    D=dev(DB);login(D,'one@x.com');ev(D,"sbOut()");D.wait_for_timeout(300);login(D,'four@x.com')
    D.click(".sh >> text=Sign out");D.wait_for_timeout(600)
    chk('I7 choosing Sign out leaves everything untouched',not ev(D,"!!sbSes()") and M.store['uid-4']=={} and len(json.loads(ev(D,"localStorage.getItem('trainerlog1')"))['clients'])==2)
    # legacy device: only tl_sbuid present
    E_=dev(DB);ev(E_,"localStorage.setItem('tl_sbuid','uid-1');localStorage.removeItem('tl_owner')");E_.reload();E_.wait_for_timeout(500);login(E_,'five@x.com')
    chk('I8 legacy device (old owner marker only) is protected too',dlg(E_) and M.store['uid-5']=={})
    # empty device, different owner: silent
    F=dev({'clients':[],'tpl':[]});ev(F,"localStorage.setItem('tl_owner',JSON.stringify({u:'uid-1',e:'one@x.com'}))");F.reload();F.wait_for_timeout(500);login(F,'six@x.com')
    chk('I9 no local data: no question asked',not dlg(F) and ev(F,"!!sbSes()"))
    # brand new device first sign-in with data and no owner: original behaviour (own data, first sync)
    G=dev(DB);ev(G,"localStorage.removeItem('tl_owner');localStorage.removeItem('tl_sbuid')");G.reload();G.wait_for_timeout(500);login(G,'seven@x.com',claim=False)
    chk('I10 first sign-in on a device with its own data now asks first and uploads nothing',first(G) and M.store['uid-7']=={},M.store['uid-7'].keys())
    ev(G,"acctGo('move')");G.wait_for_timeout(300);G.click('#mo');G.wait_for_timeout(1800)
    chk('I10b after choosing Add, the data is uploaded',len([k for k in M.store['uid-7'] if k[0]=='client'])==2)
    # ---------- CONFLICTS ----------
    P=dev(DB);login(P,'conf@x.com');Q_=dev(None);login(Q_,'conf@x.com')
    uid=M.users['conf@x.com'];cl=lambda:json.loads(M.store[uid][('client','c1')]['s'])
    # disjoint edits made on two devices that were both open: nothing lost, nothing flagged
    ev(Q_,"db.clients[0].sessions.push({id:'q9',date:'2026-12-14',name:'Q new',ex:[]});sv()");Q_.wait_for_timeout(1500)
    ev(P,"db.clients[0].sessions[0].name='P edit';sv()");P.wait_for_timeout(2500)
    ids=sorted(x['id'] for x in cl()['sessions']);nm={x['id']:x['name'] for x in cl()['sessions']}
    chk('C1 stale device saving does not wipe the other device’s new workout',('q9' in ids) and nm['s1']=='P edit',(ids,nm))
    chk('C1b disjoint changes raise no conflict',ev(P,"cfList().length")==0,ev(P,"JSON.stringify(cfList())"))
    # same workout edited on both
    ev(Q_,"sbNow(true)");Q_.wait_for_timeout(1500);ev(P,"sbNow(true)");P.wait_for_timeout(1500)
    ev(Q_,"db.clients[0].sessions.find(x=>x.id=='s2').name='Q version';sv()");Q_.wait_for_timeout(1500)
    ev(P,"db.clients[0].sessions.find(x=>x.id=='s2').name='P version';sv()");P.wait_for_timeout(3000)
    chk('C2 same workout edited on two devices: the stale save is NOT a silent overwrite (conflict recorded)',ev(P,"cfList().length")>=1,ev(P,"JSON.stringify(cfList().map(x=>[x.k,x.w]))"))
    chk('C2b the other device’s version is preserved',ev(P,"cfList().some(x=>x.k=='s'&&x.v.name=='Q version')"),ev(P,"JSON.stringify(cfList())")[:300])
    chk('C2c this device’s version is what the cloud now holds',next(x for x in cl()['sessions'] if x['id']=='s2')['name']=='P version')
    ev(P,"openSet()");P.wait_for_timeout(500);chk('C2e Settings shows a Sync conflicts row',ev(P,"/Sync conflicts/.test(document.body.innerText)"));ev(P,"shClose()")
    ev(P,"cfS()");P.wait_for_timeout(400);chk('C3 conflicts screen lists it',ev(P,"/Use the other version/.test(document.body.innerText)"))
    P.click("text=Use the other version");P.wait_for_timeout(2500)
    chk('C3b using the other version swaps it in and keeps the replaced one',ev(P,"db.clients[0].sessions.find(x=>x.id=='s2').name")=='Q version' and ev(P,"cfList().some(x=>x.v&&x.v.name=='P version')"),ev(P,"JSON.stringify(cfList().map(x=>x.v&&x.v.name))"))
    chk('C3c swap reached the cloud',next(x for x in cl()['sessions'] if x['id']=='s2')['name']=='Q version',[x['name'] for x in cl()['sessions']])
    # offline then online: pending edit is pushed, not lost
    M.offline=True;ev(P,"db.clients[1].goal='Offline goal';sv()");P.wait_for_timeout(1500);M.offline=False
    P.evaluate("window.dispatchEvent(new Event('online'))");P.wait_for_timeout(4000)
    chk('C4 edit made offline reaches the cloud after reconnecting',json.loads(M.store[uid][('client','c2')]['s'])['goal']=='Offline goal',json.loads(M.store[uid][('client','c2')]['s'])['goal'])
    chk('no page errors',not errs,errs)
    b.close()
for r in res:print(r)
print('ALL PASS' if ok else 'SOME FAIL')
