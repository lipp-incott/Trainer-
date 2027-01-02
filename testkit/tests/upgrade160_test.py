"""1.6.0: matches chosen by hand survive the update from 1.5.1. The data is made by the real 1.5.1 apps (fixtures/app-1.5.1-*.html.gz = main d9c4df0) in the same browser, then opened with 1.6.0:
own exercises sat behind the 926 built-in ones, and 1.6.0 has 956. Upgrade, repeat, interruption, rollback, doubt, deleting, backups, cloud sync, client app. Mocked Supabase only."""
import json,sys,gzip,tempfile,functools
from pathlib import Path
sys.argv=sys.argv[:1]
from p20_common import *
from urllib.parse import urlparse,parse_qs
import itertools
chk=Checks()
OLD=Path(tempfile.mkdtemp());(OLD/'client').mkdir()
for a,z in(('index.html','coach'),('client/app.html','client')):(OLD/a).write_bytes(gzip.decompress((FIX/f'app-1.5.1-{z}.html.gz').read_bytes()))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
    def translate_path(self,path):
        p=path.split('?')[0].lstrip('/');return str(OLD/p[6:]) if p in('__old/index.html','__old/client/app.html') else str(ROOT/(p[6:] if p.startswith('__old/') else p))
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q);threading.Thread(target=srv.serve_forever,daemon=True).start();B='http://127.0.0.1:%d/'%srv.server_address[1]
SUP='https://clcgjcjitukirxtwhpay.supabase.co/**'
class M:store={};n=itertools.count(1)
def sess(em):
    u='uid-'+em.split('@')[0];M.store.setdefault(u,{});return{'access_token':'h.'+b64({'sub':u,'email':em,'exp':int(time.time())+3600})+'.s','refresh_token':'rt','user':{'id':u,'email':em}}
def handler(route,req):  # tl_docs with a revision per row (updated_at), one store per account; everything else is empty
    u=urlparse(req.url);q=parse_qs(u.query);J=lambda st,o:route.fulfill(status=st,headers={**CORS,'content-type':'application/json'},body=json.dumps(o))
    if req.method=='OPTIONS':return route.fulfill(status=204,headers=CORS)
    a=req.headers.get('authorization','')
    if u.path!='/rest/v1/tl_docs' or not a.startswith('Bearer h.'):return J(200,[])
    p=a[7:].split('.')[1];st=M.store[json.loads(base64.urlsafe_b64decode(p+'='*(-len(p)%4)))['sub']]
    if req.method=='GET':return J(200,[{'kind':k[0],'id':k[1],**v} for k,v in st.items()])
    b=json.loads(req.post_data) if req.post_data else {};t='r%d'%next(M.n)
    if req.method=='POST':
        k=(b['kind'],b['id'])
        if k in st:return J(200,[])
        st[k]={'data':b['data'],'updated_at':t};return J(201,[{'updated_at':t}])
    k=(q['kind'][0][3:],q['id'][0][3:]);old=st.get(k)
    if not old or ('updated_at' in q and q['updated_at'][0][3:]!=old['updated_at']):return J(200,[])
    if req.method=='DELETE':del st[k]
    else:st[k]={'data':b['data'],'updated_at':t}
    return J(200,[{'updated_at':t}])
NAMES=['Ring Thing','Half Old','Board Work','Mystery Move','Side Thing','Hidden One']
TO={'Ring Thing':'Sled Drag Special','Half Old':'Band Ladder Own','Board Work':'Jumping Lunge','Mystery Move':'Cable Crunch','Side Thing':'Cossack Squat','Hidden One':None}
SEED="""(N)=>{const D=n=>ymd(new Date(Date.now()-n*864e5)),c={id:'A',name:'Ann',goal:'g',inj:'left knee',nt:'private',bw:[{d:D(9),w:'60'}],gd:3,sessions:[],prg:{id:'p1',src:'',name:'Block',start:D(7),days:[{id:'d1',name:'Day',ex:N.map((n,i)=>({id:'e'+i,n,s:'3',r:'8',w:'20'}))}]}};
 [3,10].forEach((d,k)=>c.sessions.push({id:'s'+k,date:D(d),name:'W',fin:true,ex:[...N,'Jumping Lunge'].map((n,i)=>({n,s:'2',r:'8',w:'20',note:'note '+i,sl:[{w:String(20+i),r:'8',d:true},{w:'25',r:'6',d:true}]}))}));
 if(!window.PMODE){db.clients=[c];db.tpl=[{id:'t1',name:'T',ex:N.map(n=>({n,s:'3',r:'5',w:''}))}]}else{const o=ensureOwn();o.sessions=c.sessions;o.prg=c.prg;o.cxd={}}
 pref.mig1=1;pref.alias={'Ring Thingy':'Ring Thing'};pref.mus={'Half Old':{abs:1}};pref.rest={'Board Work':90};setP('fav',['Ring Thing'])}"""
MAKE="""async L=>{for(const [name,pri] of L){cxOpen(name);CXF.pri=[pri];CXF.aliasT=name+' alias';CXF.stepT='Own step of '+name;cxSave();await new Promise(r=>setTimeout(r,30))}return Object.keys(pref.cx)}"""
def match(pg,n,to):  # the way a person does it: open the list, search, tap
    pg.evaluate("n=>lxPick(n)",n);pg.wait_for_timeout(120)
    if to is None:pg.click("button:has-text('No match / hide info')")
    else:
        pg.fill('#lxq',to);pg.wait_for_timeout(80);pg.evaluate("t=>{const b=[...document.querySelectorAll('#lxl .lxs')].find(b=>b.firstChild.textContent.trim()===exN(t));if(!b)throw Error('no '+t);b.click()}",to)
    pg.wait_for_timeout(330)
RES="N=>Object.fromEntries(N.map(n=>{const i=lxFind(n);return[n,i==null||!LX[i]?null:LX[i][0]]}))"
MUS="N=>JSON.stringify(N.map(n=>mus(n)))"
LS="()=>({...Object.fromEntries(Object.keys(localStorage).map(k=>[k,localStorage.getItem(k)])),...(window.PMODE?{trainerlog1:localStorage.getItem(K),tlp:JSON.stringify(pref)}:{})})"
SETLS="o=>{localStorage.clear();Object.entries(o).forEach(([k,v])=>localStorage.setItem(k,v))}"
PRF="()=>JSON.parse(localStorage.getItem('tlp'))"
def new(b,init=None,sup=False):
    c=b.new_context(viewport={'width':390,'height':844})
    if sup:c.route(SUP,handler)
    else:c.route(SUP,lambda r:r.abort())
    if init:c.add_init_script(init)
    g=c.new_page();g.errs=[];g.on('pageerror',lambda e:g.errs.append(str(e)));g.on('dialog',lambda d:d.accept());return g
def go(g,u,ms=900):g.goto(B+u);g.wait_for_timeout(ms);return g
def leave(g):g.goto(B+'docs/none.txt')  # same storage, no app running
def state(g,ls,u='index.html'):leave(g);g.evaluate(SETLS,ls);return go(g,u)
def same_data(a,b):  # everything but the two match tables
    x,y=json.loads(a['trainerlog1']),json.loads(b['trainerlog1']);p,q=({k:v for k,v in json.loads(z['tlp']).items() if k not in('exmap','exmid')} for z in(a,b));return x['clients']==y['clients'] and x['tpl']==y['tpl'] and all(q.get(k)==v for k,v in p.items())
def coach(b):
    g=go(new(b),'__old/index.html');chk('U0 the fixture app is 1.5.1 with 926 built-in places',g.evaluate("AXV")=='1.5.1' and g.evaluate("LX.length")==926,g.evaluate("[AXV,LX.length]"))
    g.evaluate(SEED,NAMES);ids=g.evaluate(MAKE,[['Sled Drag Special','quads'],['Band Ladder Own','calves'],['Jumping Lunge','chest']])
    for n in NAMES:match(g,n,TO[n])
    g.reload();g.wait_for_timeout(900);old=g.evaluate(RES,NAMES);om=g.evaluate(MUS,NAMES);raw=g.evaluate("pref.exmap");bk=g.evaluate("JSON.stringify(bkD())");ls=g.evaluate(LS)
    chk('U1 1.5.1 itself keeps these matches as numbers, 926 to 928 for the own exercises',old==TO and [raw[n] for n in NAMES[:3]]==[926,927,928] and raw['Hidden One']==-1 and 'exmid' not in json.loads(ls['tlp']),raw)
    go(g,'index.html');new_=g.evaluate(RES,NAMES);at=g.evaluate("[926,927,928].map(i=>LX[i][0])");l1=g.evaluate(LS);e=g.evaluate("pref.exmid")
    chk('U2 the same numbers are other, built-in exercises in 1.6.0, and every match still leads to the exercise that was chosen',at[0]=='Half Squat Step Down' and new_==TO and g.evaluate(MUS,NAMES)==om,[at,new_])
    want={'Ring Thing':ids[0],'Half Old':ids[1],'Board Work':ids[2],'Mystery Move':'fedb:cable-crunch','Side Thing':'tl:cossack-squat','Hidden One':''}
    chk('U3 the matches are stored by permanent id, in the settings on this device too; the old numbers stay for an older version',{n:x[0] for n,x in e.items()}==want and json.loads(l1['tlp'])['exmid']==e and g.evaluate("pref.exmap")==raw,e)
    chk('U4 clients, workouts, weights, reps, notes, programs, templates, own exercises, aliases, muscle overrides, rest times and favourites are unchanged',same_data(ls,l1))
    go(g,'index.html');go(g,'index.html');l2=g.evaluate(LS);chk('U5 opening it again changes nothing',l2['tlp']==l1['tlp'] and l2['trainerlog1']==l1['trainerlog1'])
    # interruption
    h=new(b,"{const s=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(window.CUT&&window.CUT.includes(k))throw new DOMException('cut','QuotaExceededError');return s.call(this,k,v)};window.CUT=sessionStorage.getItem('cut')||''}")
    go(h,'docs/none.txt');h.evaluate(SETLS,ls);h.evaluate("sessionStorage.setItem('cut','tlp')");go(h,'index.html');a=h.evaluate(RES,NAMES);x=h.evaluate(LS)
    leave(h);h.evaluate("sessionStorage.removeItem('cut')");go(h,'index.html');y=h.evaluate(LS)
    chk('U6 interrupted before the settings could be written: the old settings are still whole, the matches are right meanwhile, and the next start finishes with the same result',a==TO and x['tlp']==ls['tlp'] and h.evaluate(RES,NAMES)==TO and json.loads(y['tlp'])['exmid']==e,x['tlp'][:200])
    # rollback
    state(g,l1,'__old/index.html');r=g.evaluate(RES,NAMES);chk('U7 back to 1.5.1: it finds the same exercises and the same data',r==TO and g.evaluate(MUS,NAMES)==om and same_data(ls,g.evaluate(LS)) and not g.errs,[r,g.errs])
    match(g,'Ring Thing','Band Ladder Own');match(g,'Mystery Move','Sled Drag Special');g.wait_for_timeout(200);go(g,'index.html');w={**TO,'Ring Thing':'Band Ladder Own','Mystery Move':'Sled Drag Special'}
    chk('U8 a match changed there is taken over by 1.6.0, the others stay',g.evaluate(RES,NAMES)==w,g.evaluate("pref.exmid"))
    match(g,'Side Thing','Half Squat Step Down');n16=g.evaluate(RES,['Side Thing']);go(g,'__old/index.html');r=g.evaluate(RES,NAMES)
    chk('U9 a match to an exercise that is new in 1.6.0: 1.5.1 shows no match, never a wrong one and no error; 1.6.0 still has it',n16=={'Side Thing':'Half Squat Step Down'} and r=={**w,'Side Thing':None} and go(g,'index.html').evaluate(RES,['Side Thing'])==n16 and not g.errs,[r,g.errs])
    # doubt
    def odd(f,snap=None):
        q=json.loads(ls['tlp']);f(q);d={**ls,'tlp':json.dumps(q,separators=(',',':'))}
        for k in list(d):
            if k.startswith('tl_snap') and k!='tl_snapmig':del d[k]
        state(g,d,'docs/none.txt')
        if snap is not None:g.evaluate("([k,s])=>localStorage.setItem(k,s)",[g.sk,json.dumps([{'t':1,'why':'x','k':'ev','h':'','c':1,'s':1,'d':json.dumps({'pref':{'cx':snap}})}])])
        go(g,'index.html');return g.evaluate(RES,NAMES),g.evaluate("pref.exmid")
    g.sk=g.evaluate("snapKey()");cx=json.loads(ls['tlp'])['cx']
    r,x=odd(lambda q:q['exmap'].update({'Lost One':940}))
    chk('U10 a number behind the end of the list means an own exercise is gone: no own exercise is guessed, built-in matches stay, the numbers are kept',r=={**TO,'Ring Thing':None,'Half Old':None,'Board Work':None} and x['Ring Thing']==['?',926] and x['Lost One']==['?',940] and g.evaluate("pref.exmap['Ring Thing']")==926,[r,x])
    g.evaluate("n=>libTap(n)",'Ring Thing');g.wait_for_timeout(400);t=g.evaluate("(document.querySelector('.exmq')||{}).textContent||''");g.evaluate("shClose()");match(g,'Ring Thing','Sled Drag Special');go(g,'index.html')
    chk('U11 the exercise page says so and asks to choose again; the new choice stays','could not be carried over' in t and g.evaluate(RES,['Ring Thing'])=={'Ring Thing':'Sled Drag Special'},t)
    other={'cx:gone1':{**cx[ids[1]],'id':'cx:gone1','name':'Gone'}};r,x=odd(lambda q:None,{ids[0]:cx[ids[0]],**other,ids[1]:cx[ids[1]],ids[2]:cx[ids[2]]})
    chk('U12 a recovery copy shows an own exercise that was deleted: places from there on are not trusted, the one before it is',r=={**TO,'Half Old':None,'Board Work':None},[r,x])
    r,x=odd(lambda q:None,{k:cx[k] for k in ids[:2]});chk('U13 a recovery copy from before the last own exercise was made is no reason to doubt',r==TO,[r,x])
    r,x=odd(lambda q:q['exmap'].update({'Band Ladder Own':927,'Lost One':940,'Bad':'7','Worse':None}));chk('U14 damaged values lead nowhere and break nothing',x['Bad'][0]=='?' and x['Worse'][0]=='?' and x['Band Ladder Own'][0]==ids[1] and not g.errs,[x,g.errs])
    # deleting / renaming the own exercise that stands in for a new built-in one
    Z="n=>({id:exId(n),s:(LX[lxFind(n)]||[])[8]||'',m:mus(n),own:!!cxOwn(exKey(n)),rows:lxLive().filter(x=>exKey(x[0])===exKey(n)).length,cat:CATA.filter(x=>exKey(x.name)===exKey(n)).length})"
    clean=go(new(b),'index.html').evaluate(Z,'Jumping Lunge')
    state(g,l1);own=g.evaluate(Z,'Jumping Lunge');g.evaluate("id=>cxDel(id)",ids[2]);g.wait_for_timeout(250);g.click(".sheet button:has-text('Delete'),button:text-is('Delete')");g.wait_for_timeout(400)
    d1=g.evaluate(Z,'Jumping Lunge');r1=g.evaluate(RES,NAMES);l3=g.evaluate(LS);g.reload();g.wait_for_timeout(900);d2=g.evaluate(Z,'Jumping Lunge');r2=g.evaluate(RES,NAMES);nobw={**TO,'Board Work':None}
    chk('U15 deleting the own "Jumping Lunge" brings the library\'s one back at once, the same as in a new account and after a restart',own['id']==ids[2] and own['own'] and d1==clean and d2==clean and clean['id']=='tl:jumping-lunge',[own,d1,d2,clean])
    chk('U16 the name matched to the deleted one leads nowhere (not to the library\'s one), the others stay, workouts are untouched',r1==nobw and r2==nobw and [[c[k] for k in('sessions','prg','bw','nt')] for c in json.loads(l3['trainerlog1'])['clients']]==[[c[k] for k in('sessions','prg','bw','nt')] for c in json.loads(l1['trainerlog1'])['clients']],[r1,r2])
    go(g,'__old/index.html');r=g.evaluate(RES,NAMES);chk('U17 1.5.1 agrees after that deletion',r==nobw and not g.errs,[r,g.errs])
    state(g,l1);g.evaluate("id=>cxDel(id)",ids[0]);g.wait_for_timeout(250);g.click("button:text-is('Delete')");g.wait_for_timeout(400);go(g,'index.html');r=g.evaluate(RES,NAMES);go(g,'__old/index.html');q=g.evaluate(RES,NAMES);w={**TO,'Ring Thing':None}
    chk('U18 deleting the first own exercise does not move the matches of the others, in 1.6.0 or in 1.5.1 after it',r==w and q==w,[r,q])
    state(g,l1);g.evaluate("id=>{cxOpen('',id);CXF.name='Jump Lunge Mine';cxSave()}",ids[2]);a=[g.evaluate(Z,'Jumping Lunge'),g.evaluate(RES,NAMES)];g.reload();g.wait_for_timeout(900);c=[g.evaluate(Z,'Jumping Lunge'),g.evaluate(RES,NAMES)]
    chk('U19 renaming it: the library\'s one is back, the match follows the renamed own exercise',a==c==[clean,{**TO,'Board Work':'Jump Lunge Mine'}],[a,c])
    # merge + undo
    state(g,l1);r=g.evaluate("""()=>{const p=emPlan('Ring Thing','Ring Work','','',{}),r=exMigApply(null,{a:'Ring Thing',b:'Ring Work',v:'',label:'',plan:p}),a=[r.ok,LX[lxFind('Ring Work')]?.[0]];const u=exMigUndo();return[a,u.ok,pref.exmid['Ring Work']||null,pref.exmap['Ring Work']??null,LX[lxFind('Ring Thing')][0]]}""")
    chk('U20 merging a matched name carries the match by id, undo takes it back',r==[[True,'Sled Drag Special'],True,None,None,'Sled Drag Special'],r)
    # backups of 1.5.1
    f=go(new(b),'index.html');IMPG="([t,m])=>{const r=impParse(t);if(r.err)throw Error(r.err);IMP=r;impGo(m)}";f.evaluate("t=>{IMP=impParse(t);impGo('r')}",bk);f.wait_for_timeout(300)
    if f.locator("button:text-is('Replace')").count():f.click("button:text-is('Replace')");f.wait_for_timeout(500)
    r=f.evaluate(RES,NAMES);fd=f.evaluate(LS);chk('U21 a 1.5.1 backup restored into 1.6.0: same matches, same data',r==TO and same_data(ls,fd),[r])
    f=go(new(b),'index.html');f.evaluate("()=>{db.clients=[{id:'Z',name:'Zed',goal:'',inj:'',bw:[],gd:3,sessions:[]}];pref.mig1=1;sv()}");f.evaluate(MAKE,[['Zed Move','chest']]);match(f,'Zed Thing','Zed Move');match(f,'Half Old','Half Squat Step Down');f.evaluate("t=>{IMP=impParse(t);impGo('m')}",bk);f.wait_for_timeout(600)
    r=f.evaluate(RES,NAMES+['Zed Thing']);f.reload();f.wait_for_timeout(900);q=f.evaluate(RES,NAMES+['Zed Thing']);w={**TO,'Zed Thing':'Zed Move','Half Old':'Half Squat Step Down'};chk('U22 the same backup merged into an account with an own exercise: both keep their matches, the one already here wins',r==w and q==w,[r,q])
    go(f,'__old/index.html');r=f.evaluate(RES,NAMES+['Zed Thing']);chk('U23 1.5.1 reads that merged account without a wrong match',r=={**w,'Half Old':None},r)
    nb=go(g,'index.html') and state(g,l1).evaluate("JSON.stringify(bkD())");f=go(new(b),'__old/index.html');f.evaluate("t=>{IMP=impParse(t);impGo('r')}",nb);f.wait_for_timeout(300)
    if f.locator("button:text-is('Replace')").count():f.click("button:text-is('Replace')");f.wait_for_timeout(500)
    f.reload();f.wait_for_timeout(900);r=f.evaluate(RES,NAMES);chk('U24 a 1.6.0 backup can be restored in 1.5.1',r==TO and not f.errs,[r,f.errs])
    chk('U25 no script errors',not g.errs,g.errs);return ls,ids,e
def cloud(b,ls,ids,e):
    A=sess('coach@x.com');O=sess('other@x.com');SB="([s,uid,em])=>localStorage.setItem('tl_sb',JSON.stringify({at:s.access_token,rt:s.refresh_token,exp:Date.now()+36e5,uid,email:em}))";uid=A['user']['id'];P=lambda:(lambda d:d and json.loads(d['data']['s']))(M.store[uid].get(('prefs','prefs')))
    g=new(b,sup=True);go(g,'docs/none.txt');g.evaluate(SETLS,{k:ls[k] for k in('tlp','trainerlog1')});g.evaluate(SB,[A,uid,'coach@x.com']);g.evaluate("u=>localStorage.setItem('tl_sbuid',u)",uid);go(g,'__old/index.html',4500);p0=P()
    chk('S1 1.5.1 has stored this account in the (mocked) cloud, without ids',p0 and p0.get('exmap') and 'exmid' not in p0,list(M.store[uid]))
    go(g,'index.html',3500);bh=g.evaluate("[JSON.parse(localStorage.getItem('tl_bh'))._p,hsh(JSON.stringify(pref)),syncPending()]")
    chk('S2 the signed-in device moves to 1.6.0: right matches, and the settings do not count as changed by the user',g.evaluate(RES,NAMES)==TO and bh[0]==bh[1] and not bh[2],bh)
    h=new(b,sup=True);go(h,'docs/none.txt');h.evaluate(SB,[A,uid,'coach@x.com']);go(h,'index.html',4000);chk('S3 a new device with 1.6.0 reads the 1.5.1 settings from the cloud the same way',h.evaluate(RES,NAMES)==TO and {n:x[0] for n,x in h.evaluate("pref.exmid").items()}=={n:x[0] for n,x in e.items()},h.evaluate("pref.exmid"))
    # the other device changes a setting while this one is away and has only an offline workout
    leave(g);h.evaluate("setP('rest',{'Board Work':45})");match(h,'Hidden One','Cable Crunch');h.wait_for_timeout(2500);p1=P()
    chk('S4 1.6.0 stores the ids in the cloud, next to the numbers an older version reads',p1.get('exmid',{}).get('Ring Thing')==[ids[0],926] and p1['exmap']['Ring Thing']==926 and p1['rest']=={'Board Work':45},p1.get('exmid'))
    g.evaluate("()=>{const d=JSON.parse(localStorage.getItem('trainerlog1'));d.clients[0].sessions[0].ex[0].note='offline';localStorage.setItem('trainerlog1',JSON.stringify(d));localStorage.setItem('tl_dirty','1')}");go(g,'index.html',4500)
    r=g.evaluate("()=>[pref.rest,db.clients[0].sessions.some(s=>s.ex[0].note==='offline')?'offline':'']");chk('S5 back online: the newer settings of the other device win, the offline note is kept, the matches are right',r==[{'Board Work':45},'offline'] and g.evaluate(RES,NAMES)=={**TO,'Hidden One':'Cable Crunch'},[r,g.evaluate(RES,NAMES)])
    go(g,'__old/index.html',3500);r=g.evaluate(RES,NAMES);match(g,'Ring Thing','Band Ladder Own');g.wait_for_timeout(2500);go(h,'index.html',4000);q=h.evaluate(RES,NAMES);w={**TO,'Hidden One':'Cable Crunch'}
    chk('S6 one device still on 1.5.1: right matches there, and its change arrives on the 1.6.0 device',r==w and q=={**w,'Ring Thing':'Band Ladder Own'},[r,q])
    o=new(b,sup=True);go(o,'docs/none.txt');o.evaluate(SB,[O,O['user']['id'],'other@x.com']);go(o,'index.html',3500);chk('S7 another account sees none of it',o.evaluate("[pref.exmid??null,pref.exmap??null,Object.keys(pref.cx||{}).length]")==[None,None,0],o.evaluate("pref"))
    chk('S8 what is stored for clients holds no matches (they are the account\'s own settings)','exmid' not in json.dumps({str(k):v for k,v in M.store[uid].items() if 'prefs' not in k}) and not(g.errs+h.errs+o.errs),g.errs+h.errs+o.errs)
def client(b,ids,ls):
    """the client app: own exercises and those that came from the trainer with a program"""
    cx=json.loads(ls['tlp'])['cx'];tok=lambda:'h.'+b64({'sub':'uid-c','email':'sam@x.com','exp':int(time.time())+3600})+'.s'
    def start(own):
        g=new(b);go(g,'docs/none.txt');g.evaluate("([t])=>{localStorage.setItem('tlc_sb',JSON.stringify({at:t,rt:'rt',exp:Date.now()+36e5,uid:'uid-c',email:'sam@x.com'}));localStorage.setItem('tlc_link',JSON.stringify({id:'S1',coach:false,name:'Sam'}))}",[tok()]);go(g,'__old/client/app.html',2500)
        g.evaluate(SEED,NAMES);g.evaluate("c=>{cxIngest({cx:c});sv()}",[cx[i] for i in ids]);g.wait_for_timeout(200)
        if own:g.evaluate(MAKE,[['Client Move','abs']])
        g.reload();g.wait_for_timeout(2500)
        for n in NAMES:match(g,n,TO[n])
        if own:match(g,'Mine Too','Client Move')
        g.reload();g.wait_for_timeout(2500);return g
    N=NAMES+['Mine Too']
    g=start(False);r=g.evaluate(RES,NAMES);raw=g.evaluate("pref.exmap");l=g.evaluate(LS);go(g,'client/app.html',2500);q=g.evaluate(RES,NAMES);l1=g.evaluate(LS);e=g.evaluate("pref.exmid")
    chk('C1 client app, exercises from the trainer: matches stay and are kept by the trainer\'s ids',raw['Ring Thing']==926 and r==TO and q==TO and e['Board Work'][0]==ids[2] and same_data(l,l1),[raw,r,q,e])
    go(g,'client/app.html',2200);go(g,'__old/client/app.html',2200);chk('C2 repeat and rollback in the client app',g.evaluate(RES,NAMES)==TO and g.evaluate("pref.exmid")==e and not g.errs,[g.evaluate(RES,NAMES),g.errs])
    g=start(True);r=g.evaluate(RES,N);raw=g.evaluate("pref.exmap");go(g,'client/app.html',2500);q=g.evaluate(RES,N)
    chk('C3 own ones and ones from the trainer together: 1.5.1 moved the trainer\'s places whenever an own one was added, so only the own one is certain and the others are asked again',r['Mine Too']=='Client Move' and raw['Mine Too']==926 and q=={**TO,'Ring Thing':None,'Half Old':None,'Board Work':None,'Mine Too':'Client Move'} and not g.errs,[raw,r,q,g.errs])
with sync_playwright() as p:
    b=p.chromium.launch();ls,ids,e=coach(b);cloud(b,ls,ids,e);client(b,ids,ls);b.close()
sys.exit(chk.done())
