"""Library 1.2.1 corrective patch. baseline12/index.html (Library 1.2 as delivered) -> app/index.html.
Every anchor must match exactly the expected number of times or nothing is written.
Rerun: cp baseline12/index.html app/index.html && python3 tools/lib121_patch.py && python3 tests/build_client_app.py"""
import sys,re
from pathlib import Path
R=Path(__file__).resolve().parent.parent
P=R/'app'/'index.html';s=P.read_text()
if 'Library 1.2.1' in s:sys.exit('already patched')
def rep(old,new,n=1):
    global s
    c=s.count(old)
    if c==0:
        rx=re.compile(re.escape(old).replace('\\ ','[ \\n]'));c=len(rx.findall(s));assert c==n,'anchor matched %d times (expected %d): %s'%(c,n,old[:100]);s=rx.sub(lambda m:new,s);return
    assert c==n,'anchor matched %d times (expected %d): %s'%(c,n,old[:100]);s=s.replace(old,new)
def between(a,b,new):
    global s
    i=s.find(a);assert i>=0 and s.count(a)==1,'start anchor: '+a[:60];j=s.find(b,i);assert j>=0,'end anchor: '+b[:60];s=s[:i]+new+s[j:]
# 1. published exercises carry the variation
rep("put('note',e.note);put('gp',e.gp);return o}","put('note',e.note);put('gp',e.gp);put('v',e.v);return o}")
# 2. published summary carries custom definitions and variation labels the program uses
rep("return{prg:p,items,sum,pend:pgPend(p)","pubExtra(c,items,sum);return{prg:p,items,sum,pend:pgPend(p)")
rep("pubHash(JSON.stringify([B.items,B.sum.phases,B.sum.days]))","pubSig(B)",2)
# 3. coach import: definitions/labels first, and the old (v1) log format keeps v / pv
rep("const c=clgCl(r);if(!c)return false;const s=clgConv(r,c)","const c=clgCl(r);if(!c)return false;clgIngest(r,c);const s=clgConv(r,c)")
rep("if(e.gp)o.gp=e.gp;const p=e.p;","if(e.gp)o.gp=e.gp;if(e.v)o.v=String(e.v).slice(0,40);if(e.pv)o.pv=String(e.pv).slice(0,40);const p=e.p;")
# 4. labels a client created are shown by the trainer's UI (kept per client, not shared with other clients)
rep("vCust=n=>((pref.vx||{})[vKeyOf(n)]||[]);","vCust=n=>{const k=vKeyOf(n),o=[...((pref.vx||{})[k]||[])];db.clients.forEach(c=>((c.vxd||{})[k]||[]).forEach(y=>{if(!o.some(z=>z.id===y.id))o.push(y)}));return o};")
# 5. a target is read only from the prescription for the prescribed variation; never from another variation
between("function pfTgt(c,s,e){","/* one exercise for one client:",
"""function pfTgt(c,s,e){let q=e.pt;const pv=e.pv!==undefined?(e.pv||''):null,av=e.v||'';
if(!(q&&(q.s||q.r||q.w))){const p=pfProg(c,s),d=p&&(p.days||[]).find(y=>y.id==s.pdi);let x=null;if(d){const L=d.ex.filter(y=>pfKey(y.n)==pfKey(e.n));x=L.find(y=>(y.v||'')==(pv!==null?pv:av))||null}
 if(!x)return null;const z=p.blk&&s.pwk?pgPlan(p.blk,s.pwk,x):x;q={s:z.s,r:z.r,w:z.w,src:'program'}}
const r=pfRng(q.r);if(!r)return null;return{s:+q.s||0,lo:r.lo,hi:r.hi,w:+q.w||0,src:q.src||'set',...(pv!==null?{pv,diff:pv!==av}:{})}}
""")
# 6. no target-based verdicts when the variation performed differs from the one prescribed
rep("const pfMet=x=>{const t=x.tgt;if(!t||!t.hi)return null;","const pfMet=x=>{const t=x.tgt;if(!t||!t.hi||t.diff)return null;")
rep("const pfLow=x=>{const t=x.tgt;if(!t||!t.lo)return null;","const pfLow=x=>{const t=x.tgt;if(!t||!t.lo||t.diff)return null;")
rep("ex=x=>x.tgt&&x.tgt.hi&&x.sets.filter(","ex=x=>x.tgt&&x.tgt.hi&&!x.tgt.diff&&x.sets.filter(")
rep("${t?`<span><b>Target</b>${t.s?t.s+' × ':''}${t.lo==t.hi?t.hi:t.lo+'-'+t.hi}${t.w?' @ '+t.w:''}</span>`:''}","${t?`<span><b>Target</b>${t.diff?'('+esc(vLab(e.n,t.pv)||'no variation')+') ':''}${t.s?t.s+' × ':''}${t.lo==t.hi?t.hi:t.lo+'-'+t.hi}${t.w&&!t.diff?' @ '+t.w:''}</span>`:''}")
rep("without set details not used':''}</span></div> <div class=\"pqg\">","without set details not used':''}</span></div>${pfCmp(X,L,n)}\n<div class=\"pqg\">")
# 7. history tagging entry in the library tools
rep("onclick=\"shClose();cxList()\">Custom exercises</button></div>","onclick=\"shClose();cxList()\">Custom exercises</button><button style=\"flex:1\" onclick=\"shClose();vtOpen()\">Tag history</button></div>")
# 8. engine
rep("sbBoot();applyAlias();","/* Library 1.2.1 */\n"+(R/'tools'/'engine121.js').read_text().strip()+"\nsbBoot();applyAlias();")
P.write_text(s);print('patched',len(s))
