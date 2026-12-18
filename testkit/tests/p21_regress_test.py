"""Phase 21 regression: existing PR, strength, records, volume and history calculations are identical to the pre-Phase-21 app (fixtures/coach-before-phase21.html)."""
import sys,json
from p20_common import *
srv,B=serve();chk=Checks()
src=open(HERE/'phase21_test.py',encoding='utf-8').read();SEED21=src.split('SEED21="""')[1].split('"""')[0]
OUT="""()=>{const c=TC();const r=typeof ARG!='undefined'?ARG:null;const names=[...new Set(c.sessions.flatMap(s=>s.ex.map(e=>e.n)))].sort();
const o={sessions:JSON.stringify(c.sessions),series:names.map(n=>JSON.stringify(exSeries(c,n))),prs:JSON.stringify(prAll(c)),sp:JSON.stringify(c.sessions.map(s=>sPRs?sPRs(c,s):0)),
recs:names.map(n=>JSON.stringify(exRec(exSeries(c,n)))),hist:JSON.stringify(typeof hRows=='function'?names.map(n=>hRows(c.id,n).map(x=>({...x,c:0}))):0),
done:c.sessions.map(s=>isDone(c,s)),seti:c.sessions.map(s=>s.ex.map(e=>JSON.stringify(cSets(e)))),e1s:[[100,5],[60,12],[200,1],[45,10]].map(a=>e1(a[0],a[1]))};
for(const f of ['strC','recC','rptC','cnsC','volC']){try{o[f]=window[f]?String(window[f](c,{from:'',to:''})).length:0}catch(e){o[f]='err'}}
return JSON.stringify(o)}"""
def run(b,url):
    ctx=b.new_context(viewport={'width':390,'height':844});pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(B+url);pg.wait_for_timeout(1500);pass
    pg.evaluate("()=>{window.TC=()=>ownC()}")
    pg.evaluate(SEED21);pg.wait_for_timeout(400)
    r=json.loads(pg.evaluate(OUT));ctx.close();return r,errs
with sync_playwright() as p:
    b=p.chromium.launch();old,e1=run(b,'__fixtures__/coach-before-phase21.html');new,e2=run(b,'index.html');b.close()
chk('G1 baseline produced real data',len(old['series'])>=6 and len(old['prs'])>10 and len(old['sessions'])>200,len(old['sessions']))
for k in old:chk('G2 %s identical to the pre-Phase-21 app'%k,old[k]==new[k],(str(old[k])[:120],str(new[k])[:120]))
chk('G3 no page errors',not e1 and not e2,(e1,e2))
sys.exit(chk.done())
