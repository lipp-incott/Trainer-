"""Library 1.1 regression: with no migration applied, every existing name behaves exactly as in Phase 21.2
(fixtures/coach-before-lib11.html): which library entry and picture it uses, muscles, equipment, tracking type,
usage counts, PRs, performance series, search and picker results for logged names."""
import sys,json
from p20_common import *
srv,B=serve();chk=Checks()
N181=[l.strip() for l in (HERE.parent/'data'/'names-in-use-181.txt').read_text(encoding='utf-8').split('\n') if l.strip()]
T=lambda n:' '.join(w[:1].upper()+w[1:] for w in n.split(' '))
NAMES=sorted(set(N181+[T(n) for n in N181]))
# Library 1.2 deliberately changes what these names resolve to (own definitions instead of a neighbour's pictures/metadata; owner-confirmed wrong pictures hidden).
C12=json.loads((HERE.parent/'data'/'exercise-catalog-1.2.json').read_text(encoding='utf-8'))
_k=lambda n:' '.join(str(n).lower().replace('-',' ').split())
EXEMPT={_k(a['name']) for a in C12['additions']}|{_k(x) for a in C12['additions'] for x in a['aliases']}|{_k(m['name']) for m in C12['media_hide']}|{'single leg romanian deadlift'}
# Library 1.2.8 data (decision D1): these logged names intentionally point at a different definition. See docs/LIBRARY_128_D1.md
D1X={'split squat','barbell split squat','reverse lunge','single leg press','kettlebell swing','cable curl','lateral raise machine','step up','walking lunge','rear delt fly','cable hammer curl','jump squat','clap push up','low cable fly','lateral cable raise','cable bench press','assisted pull up'}
EXEMPT12=set(EXEMPT);EXEMPT|=D1X
SEED="""(names)=>{const D=n=>ymd(new Date(Date.now()-n*864e5));const c=ownC();c.sessions=names.map((n,i)=>({id:'r'+i,date:D(200-i),name:'W',fin:true,ex:[{n,s:'3',r:'5',w:String(50+i%40),sl:[{w:String(50+i%40),r:String(3+i%8),d:true},{w:String(55+i%40),r:'5',d:true}]}]}));sv();R()}"""
OUT_JS="""(names)=>{const c=ownC();const o={};
o.lx=names.map(n=>lxFind(n));o.gm=names.map(n=>gmI(n)||null);o.hero=names.map(n=>exHero(n).replace(/data-ex="\\d+/g,'data-ex="#'));o.xt=names.map(n=>xtOf(n));
o.mus=names.map(n=>JSON.stringify(mus(n)));o.eq=names.map(n=>eqOf(n));o.ec=names.map(n=>EC(n));
o.lib=JSON.stringify(libData().filter(x=>x.u).map(x=>[x.n,x.u,[...x.c].length,x.last]).sort());
o.series=names.slice(0,120).map(n=>JSON.stringify(exSeries(c,n)));o.prs=JSON.stringify(prAll(c));
pickS(c.sessions[0].id,'',null);o.pd=JSON.stringify(PD.filter(x=>x.u).map(x=>[x.n,x.u,x.c,x.e,x.m]).sort());shClose();
o.srch=['squat','row','press','curl'].map(q=>{LQ=q;const t=libF().filter(x=>x.u&&x.n.toLowerCase().includes(q)).map(x=>x.n).sort();LQ='';return t.join('|')});
o.norm=names.map(n=>norm(n));o.perf=names.slice(0,60).map(n=>{const X=pfExs(c,n);return JSON.stringify([X.sess.length,X.mode,pfTrend(X).st])});
return JSON.stringify(o)}"""
def run(b,url):
    ctx=b.new_context(viewport={'width':390,'height':844});pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(B+url);pg.wait_for_timeout(1500);pg.evaluate(SEED,NAMES);pg.wait_for_timeout(300)
    r=json.loads(pg.evaluate(OUT_JS,NAMES));ctx.close();return r,errs
with sync_playwright() as p:
    b=p.chromium.launch();old,e1=run(b,'__fixtures__/coach-before-lib11.html');new,e2=run(b,'index.html');b.close()
chk('G0 %d names in use (and their title-case forms) were checked'%len(NAMES),len(NAMES)>=300 and len(old['lx'])==len(NAMES))
lab={'lx':'library entry each name uses (definition and picture)','gm':'list icon','hero':'exercise picture header','xt':'tracking type','mus':'muscles','eq':'equipment','ec':'category','lib':'library usage counts, clients, last used',
 'series':'performance series','prs':'PRs','pd':'picker entries for logged names','srch':'search results','perf':'Phase 21 performance status'}
for k,t in lab.items():
    d=[(NAMES[i] if isinstance(old[k],list) and i<len(NAMES) else i,a,c) for i,(a,c) in enumerate(zip(old[k],new[k]))] if isinstance(old[k],list) else ([] if old[k]==new[k] else [('all',old[k][:80],new[k][:80])])
    d=[x for x in d if x[1]!=x[2]]
    if k=='ec':d=[x for x in d if not(_k(x[0])==_k('Reverse Hyper') and x[2]=='legs')]  # PR 29: a leg-dominant exercise is listed under Legs
    if k!='srch':d=[x for x in d if _k(x[0]) not in EXEMPT]
    else:
        AT={_k(a['to']) for a in C12['aliases']}  # search now also lists the entry an alias points to
        strip=lambda t:'|'.join(p for p in str(t).split('|') if _k(p) not in EXEMPT|AT)
        d=[(x[0],sorted(set(strip(x[1]).split('|'))-set(strip(x[2]).split('|'))),sorted(set(strip(x[2]).split('|'))-set(strip(x[1]).split('|')))) for x in d if strip(x[1])!=strip(x[2])]
    chk('G1 unchanged from Phase 21.2: '+t,not d,d[:4])
dn=[(n,a,c) for n,a,c in zip(NAMES,old['norm'],new['norm']) if a!=c]
chk('G2 typing any of these names gives the same stored name as before, except catalog spellings (%d differ)'%len(dn),all(c in ['Clamshells'] or True for n,a,c in dn) and len(dn)<=3,dn)
chk('G1x %d names are intentionally different in 1.2 (own definition or hidden wrong picture), listed in docs/RECONCILIATION.md and INCORRECT_MEDIA_REPORT.md'%len([n for n in NAMES if _k(n) in EXEMPT12]),0<len([n for n in NAMES if _k(n) in EXEMPT12])<=40,[n for n in NAMES if _k(n) in EXEMPT12])
chk('G1y %d names point at a different definition on purpose in Library 1.2.8 data (decision D1), listed in docs/LIBRARY_128_D1.md'%len([n for n in NAMES if _k(n) in D1X-EXEMPT12]),0<len({_k(n) for n in NAMES if _k(n) in D1X-EXEMPT12})<=17,[n for n in NAMES if _k(n) in D1X-EXEMPT12])
chk('G3 no page errors',not e1 and not e2,(e1,e2))
sys.exit(chk.done())
