"""Library 1.2.7 patch: Library 1.2.6 app/index.html (as published) -> 1.2.7. Adds engine127.js and small anchored edits.
Rerun: cp <1.2.6 app/index.html> app/index.html && python3 tools/lib127_patch.py && python3 tests/build_client_app.py"""
import sys,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent.parent
P=R/'app'/'index.html';s=P.read_text(encoding='utf-8')
if 'Library 1.2.7' in s:sys.exit('already patched')
if hashlib.sha256(s.encode('utf-8')).hexdigest()!='be8ca7ec97f3901814647dba7d472be6cbc7f3313b845502206b08e0290c0c87':sys.exit('app/index.html is not the published Library 1.2.6 file')
def rep(old,new,n=1):
    global s
    c=s.count(old);assert c==n,'anchor matched %d times (expected %d): %s'%(c,n,old[:100]);s=s.replace(old,new)
# exact (microsecond) revision comparisons everywhere imTs is used
rep("const imTs=v=>Date.parse(v)||0;","const imTs=v=>imUs(v);")
# imAcc returned a rebuilt millisecond string; it now returns the newer of the two ORIGINAL server strings
rep("return a||b?new Date(Math.max(a,b)).toISOString():''}","return a||b?(a>=b?o.cl.ua:c.imu[sid]):''}")
# imNewer returned a rebuilt millisecond string; it now returns the original server string of the newest revision
rep("function imNewer(c,x){if(!x.ua)return'';let m=0;const s=c.sessions.find(z=>z.id==x.sid);m=imTs(imAcc(c,x.sid,s));(c.imh||[]).forEach(h=>{if(h.sid===x.sid&&h.ua&&imTs(h.ua)>m)m=imTs(h.ua)});return m>imTs(x.ua)?new Date(m).toISOString():''}",
    "function imNewer(c,x){if(!x.ua)return'';const s=c.sessions.find(z=>z.id==x.sid);let ms=imAcc(c,x.sid,s),m=imTs(ms);(c.imh||[]).forEach(h=>{if(h.sid===x.sid&&h.ua&&imTs(h.ua)>m){m=imTs(h.ua);ms=h.ua}});return m>imTs(x.ua)?ms:''}")
rep("if(oua&&ua&&Date.parse(ua)<Date.parse(oua))","if(oua&&ua&&imTs(ua)<imTs(oua))")
rep("if(ua&&(!e.ua||Date.parse(ua)>Date.parse(e.ua)))e.ua=ua;","if(ua&&(!e.ua||imTs(ua)>imTs(e.ua)))e.ua=ua;")
# the coach list: integer revisions when the database has them, otherwise exact timestamps (was a text comparison)
rep("const rows=await(await sbReq('workout_logs?select=client_id,id,prescription_key,prescription_version,log_date,status,data,source,finished_at,updated_at,imported_at&status=eq.finished&order=updated_at.desc&limit=200')).json();","const rows=await clgRows();")
rep("CLG.list=rows.filter(r=>CLG.map[r.client_id]&&(!r.imported_at||r.updated_at>r.imported_at))","CLG.list=rows.filter(r=>CLG.map[r.client_id]&&clgPend(r))")
# rest wheels: remember that the person (not the app) moved the wheel
rep("""<div class="wh" data-k="${k}" data-n="${esc(n)}" onscroll="whS(this)">""","""<div class="wh" data-k="${k}" data-n="${esc(n)}" onscroll="whS(this)" onpointerdown="whU(this,event)" ontouchstart="whU(this,event)" onwheel="whU(this,event)" onkeydown="whU(this,event)" onpointerup="whE(this)" onpointercancel="whE(this)" ontouchend="whE(this)" ontouchcancel="whE(this)" tabindex="0">""",2)
# the 1.2.6 import routine keeps its body; it is renamed so 1.2.7 can run the 1.2.5 "check again" entries before it
rep("async function clgAuto(){const L=CLG.list.filter(r=>clgCl(r));if(!L.length)return;snap('Before importing client workouts','sy');\n const got=[];for(const r of L){const o=clgDo2(r);if(o.k)got.push({r,m:o.m})}if(!got.length)return;\n if(!clgPersist(got.map(g=>g.m))){clgPFail(got.length);return}\n CLG.pf=0;const nm={};let n=0,nc=0,un=0,nf=0;",
    "async function clgAuto126(){const L=CLG.list.filter(r=>clgCl(r));if(!L.length)return;snap('Before importing client workouts','sy');\n const got=[];for(const r of L){const o=clgDo2(r);if(o.k)got.push({r,m:o.m})}if(!got.length)return;\n if(!clgPersist(got.map(g=>g.m))){clgPFail(got.length);return}\n CLG.pf=0;const nm={};let n=0,nc=0,un=0,nf=0;")
rep("sbBoot();applyAlias();","/* Library 1.2.7 */\n"+(R/'tools'/'engine127.js').read_text(encoding='utf-8').strip()+"\nsbBoot();applyAlias();")
P.write_text(s,encoding='utf-8');print('patched',len(s))
