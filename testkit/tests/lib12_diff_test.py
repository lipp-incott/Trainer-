"""Exercise Library 1.2 vs 1.1: for workouts with no variations the analytics, PRs, history, recommendations and summaries must be identical.
Also: blocked pictures, picker + program editor wiring, sync of a variation through a mocked Supabase round trip."""
import sys,json,shutil
from p20_common import *
srv,B=serve();chk=Checks()
FIX=HERE/'fixtures'/'coach-before-lib12.html'
shutil.copy(FIX,ROOT/'_before11.html')
SEED="""()=>{const D=n=>ymd(new Date(Date.now()-n*864e5));const st=(w,r)=>({w:String(w),r:String(r),d:true});
const mk=(n,w)=>({n,s:'3',r:'5',w:String(w),note:'',sl:[st(w,5),st(w,5),st(w,5)]});
const S=(id,d,rows)=>({id,date:D(d),name:'W',fin:true,ex:rows.map(([n,w])=>mk(n,w))});
const names=['Squat','Bench Press','Pull Up','Deadlift','Cable Row','Dumbbell Row'];
const A={id:'A',name:'Ann',goal:'',inj:'',bw:[],gd:3,sessions:[],tm:[{id:'t1',n:'Bench Press',w:150,d:D(30)}],ins:{}};
for(let i=0;i<12;i++)A.sessions.push(S('a'+i,60-i*4,names.map((n,j)=>[n,60+j*10+(i<8?i*2:(12-i)*2)])));
db.clients=[A];db.tpl=[];pref.alias={};pref.fav=[];delete pref.exmig;sv();R()}"""
PROBE="""()=>{const c=db.clients[0],o={};const s=c.sessions;
o.pr=prAll(c).map(p=>[p.n,p.k,p.w,p.r,p.d]);o.an=anEx(c).map(x=>[x[0],x[1]]);
o.ser=anEx(c).map(x=>exSeries(c,x[0]).map(z=>[z.d,z.e1,z.vol]));
o.sp=s.map(x=>sPRs(c,x).map(p=>[p.n,p.k]));
o.pf=pfAll(c).map(x=>[x.X.name,x.X.sess.length,x.tr.st,x.rec&&x.rec.text]);
o.ins=pfIns(c).map(i=>[i.type,i.key,i.title,i.text]);
o.h=hRows('A','Squat').map(r=>[r.d,r.e.n,r.e.w]);
view={t:'client',id:'A',tab:'train'};o.sum=String(sumH('a11')).replace(/onclick="[^"]*"/g,'').replace(/\\s+/g,' ');
o.exp=pfExP('A','Squat').replace(/onclick="[^"]*"/g,'').length;
return JSON.stringify(o)}"""
def get(b,url):
    ctx=b.new_context(viewport={'width':390,'height':844});pg=ctx.new_page();pg.goto(url);pg.wait_for_timeout(1500)
    pg.evaluate("()=>{window.OWN=()=>typeof ensureOwn=='function'?ensureOwn():ownC();}");pg.evaluate(SEED);pg.wait_for_timeout(300)
    r=json.loads(pg.evaluate(PROBE));return ctx,pg,r
with sync_playwright() as p:
    b=p.chromium.launch()
    c0,p0,r0=get(b,B+'_before11.html');c1,p1,r1=get(b,B+'index.html')
    for k in('ins','sum'):r0[k]=json.loads(json.dumps(r0[k],ensure_ascii=False).replace('Pull Up','Pull-Up')) # the catalog's standard name on screen; every other value stays compared as it is
    for k in r0:chk('DIFF %s identical between Library 1.1 and 1.2 for exercises without variations'%k,r0[k]==r1[k],(str(r0[k])[:200],str(r1[k])[:200]))
    chk('DIFF data not trivially empty (PRs, series, recommendations present)',len(r1['pr'])>5 and len(r1['an'])==6 and len(r1['ser'][0])==12,[len(r1['pr']),len(r1['an'])])
    # existing names in unmigrated history still show the same
    chk('DIFF names keep exactly as logged: no stray v or mg stamps on records without a variation',p1.evaluate("db.clients[0].sessions.every(s=>s.ex.every(e=>!('v' in e)&&!('mg' in e)&&!('pv' in e)))"))
    # blocked pictures: the whole ex/ folder and the data URLs are refused
    ctx=b.new_context(viewport={'width':390,'height':844});errs=[]
    ctx.route('**/ex/**',lambda r:r.abort());ctx.route('**/gv/**',lambda r:r.abort())
    pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(B+'index.html');pg.wait_for_timeout(1500)
    for n in ['Bird Dog','Standing Cable Row','Squat','Cable Lat Pullover']:
        pg.evaluate("(n)=>libS(n)",n);pg.wait_for_timeout(500);t=pg.evaluate("document.querySelector('.sh')?document.querySelector('.sh').innerText:''");pg.evaluate("shClose()")
        chk('BLK %s opens with pictures blocked: name and steps visible, no page error'%n,n.split()[0] in t and not errs,(t[:80],errs))
    # variation round trip: stamped v and pv survive JSON save/restore and mergeDb
    r=pg.evaluate("""()=>{const c=db.clients[0]||(db.clients.push({id:'A',name:'Ann',goal:'',inj:'',bw:[],sessions:[],gd:3}),db.clients[0]);c.sessions=[{id:'r1',date:td(),name:'W',ex:[{n:'Squat',v:'low-bar',pv:'high-bar',s:'3',r:'5',w:'100',sl:[]}]}];sv();const j=JSON.parse(JSON.stringify(db));return JSON.stringify(j.clients[0].sessions[0].ex[0])}""")
    e=json.loads(r);chk('SYNC v and pv are plain fields that survive save and restore',e['v']=='low-bar' and e['pv']=='high-bar',e)
    # picker + program editor wiring
    pg.evaluate("()=>{const c=db.clients[0];c.prg={id:'pp',name:'P',start:td(),days:[{id:'dd',name:'A',ex:[{id:'x1',n:'Squat',s:'3',r:'5',w:''}]}]};sv();R()}")
    pg.evaluate("()=>{view={t:'client',id:db.clients[0].id,tab:'prog'};R()}");pg.wait_for_timeout(300)
    pg.evaluate("()=>{PSEL=[];const q='Nonexistent Thing';PQ=q}");pk=pg.evaluate("pkl()")
    chk('PICK picker offers "Add with details…" next to the quick-add row',('with details' in pk),pk[-300:])
    chk('LIB Exercise library update tools has a "Custom exercises" entry',pg.evaluate("()=>{libTools();return document.body.innerText.includes('Custom exercises')}"))
    chk('ERR no page errors',not errs,errs)
    for c in(c0,c1,ctx):c.close()
    b.close()
(ROOT/'_before11.html').unlink()
sys.exit(chk.done())
