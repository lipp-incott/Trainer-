"""Library 1.2.2 data-safety patch. baseline121/index.html (Library 1.2.1 as delivered) -> app/index.html.
Every anchor must match exactly the expected number of times or nothing is written.
Rerun: cp baseline121/index.html app/index.html && python3 tools/lib122_patch.py && python3 tests/build_client_app.py"""
import sys,re
from pathlib import Path
R=Path(__file__).resolve().parent.parent
P=R/'app'/'index.html';s=P.read_text(encoding='utf-8')
if 'Library 1.2.2' in s:sys.exit('already patched')
def rep(old,new,n=1):
    global s
    c=s.count(old);assert c==n,'anchor matched %d times (expected %d): %s'%(c,n,old[:100]);s=s.replace(old,new)
def between(a,b,new):
    global s
    i=s.find(a);assert i>=0 and s.count(a)==1,'start anchor: '+a[:60];j=s.find(b,i);assert j>=0,'end anchor: '+b[:60];s=s[:i]+new+s[j:]
# 1. a workout started from a program or template always records what was prescribed: pv:'' means "prescribed with no variation"
rep("if(e.v){o.v=e.v;o.pv=e.v}if(e.gp)o.gp=e.gp;","o.pv=e.v||'';if(e.v)o.v=e.v;if(e.gp)o.gp=e.gp;")
# 2. targets: explicit pv (including '') vs old workouts with no prescription record; a stamp is not compared when the prescribed variation is unknown
between("function pfTgt(c,s,e){","/* one exercise for one client:",
"""function pfTgt(c,s,e){let q=e.pt,fp=false;const pv=e.pv!==undefined&&e.pv!==null?String(e.pv):null,av=e.v||'';
if(!(q&&(q.s||q.r||q.w))){const p=pfProg(c,s),d=p&&(p.days||[]).find(y=>y.id==s.pdi);let x=null;if(d){const L=d.ex.filter(y=>pfKey(y.n)==pfKey(e.n));x=L.find(y=>(y.v||'')==(pv!==null?pv:av))||null}
 if(!x)return null;const z=p.blk&&s.pwk?pgPlan(p.blk,s.pwk,x):x;q={s:z.s,r:z.r,w:z.w,src:'program'};fp=true}
const r=pfRng(q.r);if(!r)return null;const o={s:+q.s||0,lo:r.lo,hi:r.hi,w:+q.w||0,src:q.src||'set'};
if(pv!==null){o.pv=pv;o.diff=pv!==av}else if(av&&!fp){o.unk=true;o.diff=true}return o}
""")
rep("${t.diff?'('+esc(vLab(e.n,t.pv)||'no variation')+') ':''}","${t.diff?'('+esc(t.unk?'variation not recorded':(t.pv?(vLab(e.n,t.pv)||t.pv):'no variation'))+') ':''}")
# 3. v1 log import keeps an explicit empty prescription
rep("if(e.pv)o.pv=String(e.pv).slice(0,40);","if(e.pv!=null)o.pv=String(e.pv).slice(0,40);")
# 4. custom labels resolve for the trainer and the client being viewed only
rep("vCust=n=>{const k=vKeyOf(n),o=[...((pref.vx||{})[k]||[])];db.clients.forEach(c=>((c.vxd||{})[k]||[]).forEach(y=>{if(!o.some(z=>z.id===y.id))o.push(y)}));return o};",
    "vCust=n=>{const k=vKeyOf(n),o=[...((pref.vx||{})[k]||[])];db.clients.forEach(c=>{if(window.PMODE||(typeof CXS!='undefined'&&c.id===CXS))((c.vxd||{})[k]||[]).forEach(y=>{if(!o.some(z=>z.id===y.id))o.push(y)})});return o};")
# 5. rolling back a library update needs a backup that was saved and read back
rep("snap('Before rolling back exercise library '+L.v+' update');let ok=0,","if(!bkSafe('Before rolling back exercise library '+L.v+' update'))return{ok:false,err:BKERR};let ok=0,")
# 6. engine
rep("sbBoot();applyAlias();","/* Library 1.2.2 */\n"+(R/'tools'/'engine122.js').read_text(encoding='utf-8').strip()+"\nsbBoot();applyAlias();")
P.write_text(s,encoding='utf-8');print('patched',len(s))
