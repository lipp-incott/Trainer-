from paths import ROOT,OUT
import json,threading,http.server,functools,base64,time,re,copy
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8797),functools.partial(Q,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
U='http://127.0.0.1:8797/index.html'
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
    def names(pg):return sorted(ev(pg,"db.clients.map(c=>c.name)"))
    def cloudnames(email):
        u=M.users[email];return sorted(json.loads(v['s'])['name'] for k,v in M.store[u].items() if k[0]=='client')
    def kp(pg,t='Keep them separate'):pg.click("text="+t);pg.wait_for_timeout(2300)
    # A device with its own unlinked data (Qian, Eddy) and its own recovery copy
    D=dev(DB);ev(D,"localStorage.removeItem('tl_owner');localStorage.removeItem('tl_sbuid')");D.reload();D.wait_for_timeout(500)
    ev(D,"snap('DEVICE-MARK')")
    local=names(D)
    # ---- account A signs in: asks first, keep separate
    login(D,'a@x.com',claim=False)
    chk('C1 account A first sign-in asks and uploads nothing',first(D) and M.store[M.users['a@x.com']]=={})
    kp(D)
    chk('C2 account A starts empty, with no device recovery copies',names(D)==[] and snapwhy(D)==[],(names(D),snapwhy(D)))
    ev(D,"addC()");D.wait_for_timeout(200);D.fill('#mi','A Client');D.click('#mo');D.wait_for_timeout(800);ev(D,"snap('A-MARK')");D.wait_for_timeout(2500)
    chk('C3 account A’s cloud holds only A’s client',cloudnames('a@x.com')==['A Client'],cloudnames('a@x.com'))
    # ---- sign out: device data returns together with its own recovery copies
    ev(D,"sbOut()");D.wait_for_timeout(700)
    chk('C4 after sign out the device data and its copies are back, A’s are hidden',names(D)==local and 'DEVICE-MARK' in snapwhy(D) and 'A-MARK' not in snapwhy(D),(names(D),snapwhy(D)))
    # ---- account B on the same device
    login(D,'b@x.com',claim=False);kp(D)
    chk('C5 account B sees nothing of A or the device (data and recovery copies)',names(D)==[] and snapwhy(D)==[],(names(D),snapwhy(D)))
    ev(D,"addC()");D.wait_for_timeout(200);D.fill('#mi','B Client');D.click('#mo');D.wait_for_timeout(800);ev(D,"snap('B-MARK')");D.wait_for_timeout(2500)
    chk('C6 cloud rows stay separate: A has A only, B has B only',cloudnames('a@x.com')==['A Client'] and cloudnames('b@x.com')==['B Client'],(cloudnames('a@x.com'),cloudnames('b@x.com')))
    ev(D,"sbOut()");D.wait_for_timeout(700)
    chk('C7 sign out again returns the device data, no B copies',names(D)==local and snapwhy(D).count('DEVICE-MARK')==1 and 'B-MARK' not in snapwhy(D),(names(D),snapwhy(D)))
    # ---- back to A
    login(D,'a@x.com',claim=False);kp(D)
    chk('C8 account A returns with its own client and own copies only',names(D)==['A Client'] and 'A-MARK' in snapwhy(D) and not ({'B-MARK','DEVICE-MARK'}&set(snapwhy(D))),(names(D),snapwhy(D)))
    # ---- direct switch A -> B with no sign-out step in between (e.g. the session expired)
    ev(D,"sbOut(true)");D.wait_for_timeout(500)
    chk('C9 an expired session does not swap data under you',names(D)==['A Client'])
    login(D,'b@x.com');D.wait_for_timeout(500)
    chk('C10 signing in as B over A’s data shows the Different account prompt (not the first-time one)',ev(D,"!!document.querySelector('.sh')&&/Different account/.test(document.body.innerText)") and M.store[M.users['b@x.com']] is not None and cloudnames('b@x.com')==['B Client'],cloudnames('b@x.com'))
    kp(D)
    chk('C11 B gets its own data back and A’s copies are hidden',names(D)==['B Client'] and 'B-MARK' in snapwhy(D) and 'A-MARK' not in snapwhy(D),(names(D),snapwhy(D)))
    chk('C12 A’s cloud copy is untouched by all the switching',cloudnames('a@x.com')==['A Client'])
    # ---- cancelling at the prompt (Sign out) never changes anything
    snapst=lambda:json.dumps({u:{'|'.join(k):v for k,v in d.items()} for u,d in M.store.items()},sort_keys=True,default=str)
    before=snapst()
    ev(D,"sbOut(true)");D.wait_for_timeout(300);login(D,'a@x.com');D.click("text=Sign out >> nth=-1");D.wait_for_timeout(800)
    chk('C13 choosing Sign out at the prompt uploads nothing and keeps B’s data local',snapst()==before and names(D)==['B Client'])
    # ---- recovery restore can only reach the active account's own list
    ev(D,"recvS()");D.wait_for_timeout(300);t=ev(D,"document.body.innerText")
    chk('C14 recovery screen lists only the active account’s copies',('B-MARK' in t or 'Recovery' in t) and 'A-MARK' not in t and 'DEVICE-MARK' not in t,t[:200])
    # ---- regression: the copy kept aside is used once, never restored later over newer data
    E=dev(DB);ev(E,"localStorage.removeItem('tl_owner');localStorage.removeItem('tl_sbuid')");E.reload();E.wait_for_timeout(500)
    login(E,'e@x.com',claim=False);kp(E);ev(E,"sbOut()");E.wait_for_timeout(600)
    chk('D1 the kept-aside copy is removed once it has been restored',ev(E,"localStorage.getItem('tl_stash_device')") is None and names(E)==local,names(E))
    login(E,'e@x.com',claim=False);E.click("text=Add this data to the account");E.wait_for_timeout(400);E.click('#mo');E.wait_for_timeout(2300)
    ev(E,"addC()");E.wait_for_timeout(200);E.fill('#mi','Extra');E.click('#mo');E.wait_for_timeout(800)
    ev(E,"sbOut()");E.wait_for_timeout(600)
    chk('D2 signing out after adding data does not bring back an old device copy',names(E)==sorted(local+['Extra']),names(E))
    chk('no page errors',not errs,errs)
    b.close()
for r in res:print(r)
print('ALL PASS' if ok else 'SOME FAIL')
