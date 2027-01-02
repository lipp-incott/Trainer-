from paths import ROOT,OUT
import json,threading,http.server,functools,base64,time,re,copy
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8793),functools.partial(Q,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
U='http://127.0.0.1:8793/index.html'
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
    import io
    from PIL import Image
    def png():
        b=io.BytesIO();Image.new('RGB',(300,200),(200,40,40)).save(b,'PNG');return b.getvalue()
    pg=dev(DB)
    ev(pg,"go('client','c1');cEdit()");pg.wait_for_timeout(600)
    inp=pg.locator("input[type=file][onchange*=cPhoto]").first
    toast=lambda:ev(pg,"(document.querySelector('.toast')||{}).innerText||''")
    inp.set_input_files({'name':'a.txt','mimeType':'text/plain','buffer':b'hello'});pg.wait_for_timeout(500)
    chk('R1 a non-picture is refused with a clear message',"not a picture" in toast(),toast())
    inp=pg.locator("input[type=file][onchange*=cPhoto]").first
    inp.set_input_files({'name':'bad.jpg','mimeType':'image/jpeg','buffer':b'this is not really an image'});pg.wait_for_timeout(800)
    chk('R2 a damaged picture gets a specific message',"format can" in toast() or "can’t be read" in toast(),toast())
    chk('R2b nothing was saved for the bad picture',ev(pg,"db.clients[0].av")is None)
    inp=pg.locator("input[type=file][onchange*=cPhoto]").first
    inp.set_input_files({'name':'ok.png','mimeType':'image/png','buffer':png()});pg.wait_for_timeout(900)
    chk('R3 a good picture is saved',ev(pg,"!!db.clients[0].av")and 'Photo updated' in toast(),toast())
    chk('R3b it reached local storage',"data:image/jpeg" in ev(pg,"JSON.parse(localStorage.getItem('trainerlog1')).clients[0].av"))
    old=ev(pg,"db.clients[0].av")
    ev(pg,"window._set=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k=='trainerlog1')throw new DOMException('quota','QuotaExceededError');return window._set.call(this,k,v)};0")
    ev(pg,"cEdit()");pg.wait_for_timeout(500)
    inp=pg.locator("input[type=file][onchange*=cPhoto]").first
    inp.set_input_files({'name':'ok2.png','mimeType':'image/png','buffer':png()});pg.wait_for_timeout(900)
    chk('R4 full storage: the user is told and the old photo is kept',"Not enough storage" in toast() and ev(pg,"db.clients[0].av")==old,toast())
    ev(pg,"Storage.prototype.setItem=window._set;0")
    # picture that fails to load in the exercise library
    ev(pg,"go('lib')");pg.wait_for_timeout(400)
    ev(pg,"libS('Dead Hang')");pg.wait_for_timeout(500);ev(pg,"(()=>{document.querySelector('.sh .d3p').innerHTML=exPic('Dead Hang','');const i=document.querySelector('.sh .d3p img');if(i)i.onerror()})()");pg.wait_for_timeout(100)
    r5=ev(pg,"(()=>{const s=document.querySelector('.sh');return[!!s.querySelector('.d3p .th'),s.querySelectorAll('.d3p img').length,s.querySelector('.fxi').innerText.length>40]})()");chk('R5 a library picture that cannot load: a letter tile takes its place, the instructions stay',r5==[True,0,True],r5)
    # restore with a damaged backup: nothing changes
    before=ev(pg,"localStorage.getItem('trainerlog1')")
    ev(pg,"openSet()");pg.wait_for_timeout(400)
    rin=pg.locator("input[type=file][onchange*='rest(']").first
    rin.set_input_files({'name':'x.json','mimeType':'application/json','buffer':b'{not json'});pg.wait_for_timeout(700)
    chk('R6 damaged backup: clear message and no change',("Nothing was changed" in ev(pg,"document.body.innerText")) and ev(pg,"localStorage.getItem('trainerlog1')")==before,ev(pg,"document.body.innerText")[:150])
    chk('no page errors',not errs,errs)
    b.close()
for r in res:print(r)
print('ALL PASS' if ok else 'SOME FAIL')
