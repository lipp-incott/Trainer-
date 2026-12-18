"""Library 1.2.6 patch: baseline125/index.html (Library 1.2.5 as delivered) -> app/index.html. Adds engine126.js and three small anchored edits.
Rerun: cp baseline125/index.html app/index.html && python3 tools/lib126_patch.py && python3 tests/build_client_app.py"""
import sys
from pathlib import Path
R=Path(__file__).resolve().parent.parent
P=R/'app'/'index.html';s=P.read_text(encoding='utf-8')
if 'Library 1.2.6' in s:sys.exit('already patched')
def rep(old,new,n=1):
    global s
    c=s.count(old);assert c==n,'anchor matched %d times (expected %d): %s'%(c,n,old[:100]);s=s.replace(old,new)
# rest timer: when turned off for an exercise nothing starts, but the saved times are untouched (restOf still returns them)
rep("restE=e=>{const r=restOf(e.n);return","restE=e=>{if(rtIsOff(e.n))return{w:0,u:0};const r=restOf(e.n);return")
# the exercise screen builds its own copy of the times for the Rest button label
rep("rs={...restOf(e.n)}","rs=rtIsOff(e.n)?{w:0,u:0}:{...restOf(e.n)}")
rep("if(+e.rest>0)rs.w=+e.rest;","if(+e.rest>0&&!rtIsOff(e.n))rs.w=+e.rest;")
# RPE: no rating prompt while turned off
rep("const rate=!x.wu&&xtOf(e.n)!='tm'&&xtOf(e.n)!='ds';","const rate=!x.wu&&xtOf(e.n)!='tm'&&xtOf(e.n)!='ds'&&!pref.rpeOff;")
rep("${RP.v?fbH(e,x):''}</div>`}","${RP.v?fbH(e,x):''}<div style=\"text-align:center;margin-top:8px\"><button id=\"rpeoff\" onclick=\"rpeSet(1)\" style=\"padding:8px 14px;font-size:13px\">Turn off RPE</button></div></div>`}")
# always-available way to turn RPE back on (and off) in the existing per-exercise More sheet
rep("""<div class="card" style="margin:0 0 10px"><b>Exercise type</b>""","""<div class="card" style="margin:0 0 10px"><b>Effort rating (RPE)</b><div class="m">${pref.rpeOff?'Off. The “how many more reps” question is not asked.':'On. Asked after each logged set.'} Applies to every exercise and client; ratings already logged are kept.</div><div class="xtg"><button id="rpetog" class="${pref.rpeOff?'on':''}" onclick="rpeSet(${pref.rpeOff?0:1},1)">${pref.rpeOff?'Turn on RPE':'Turn off RPE'}</button></div></div><div class="card" style="margin:0 0 10px"><b>Exercise type</b>""")
rep("sbBoot();applyAlias();","/* Library 1.2.6 */\n"+(R/'tools'/'engine126.js').read_text(encoding='utf-8').strip()+"\nsbBoot();applyAlias();")
P.write_text(s,encoding='utf-8');print('patched',len(s))
