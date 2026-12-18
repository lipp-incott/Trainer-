#!/usr/bin/env python3
"""Phase 22 Track A (Library 1.2.8) patch for the coach app index.html.

Applies to the released Library 1.2.7 index.html (sha256 1c684d70...07ec) and
is checked: every replaced text must occur exactly once, or nothing is written.
The client app is then regenerated with tests/build_client_app.py.

What it changes (see prototype/phase22/IMPLEMENTATION-PLAN.md, slice P22-1/2):
  A1  the rest bar docks inside the logging sheet, above Log Set, with a
      mini timer in the sheet's top bar and a "fit" scroll after logging
  A2  Finish workout asks first when exercises or sets are not done
  A3  the per-set question says RIR and loses its off button (still in
      More, and now also in Settings); pref.rpeOff keeps its name
  A4  the Workout tab shows "x of y exercises · a of b sets"
  A5  keep the screen on while the live workout is on screen (pref.wakeOff)
  fix 3  background redraws wait while a set field has focus, unless the
      open workout itself changed (sync code is not touched)

Not changed: sync (clg*/im*/sb*), stored data shapes, localStorage keys,
backup/restore, workout calculations, the 1.2.7 rest wheels.

Usage: python3 tools/phase22a_patch.py path/to/index.html
"""
import sys, hashlib

P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
orig = s


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit('patch target found %d times (expected %d): %r' % (n, count, old[:120]))
    s = s.replace(old, new)


# ---------------------------------------------------------------- A1 dock
rep("function rtEl(){let b=g('rb');if(!b){b=document.createElement('div');b.id='rb';document.body.appendChild(b)}return b}",
    "let RBE=null;function rtEl(){if(!RBE){RBE=g('rb')||document.createElement('div');RBE.id='rb'}rbDock();return RBE}")
rep("function posRb(){const b=g('rb');if(!b)return;",
    "function posRb(){const b=g('rb');if(!b||b.classList.contains('dk'))return;")
# rbR: empty bar also clears the mini timer
rep("b.innerHTML=h;b.classList.toggle('sm',!RT);if(!h){b.classList.remove('on');return}posRb()}",
    "b.innerHTML=h;b.classList.toggle('sm',!RT);rbMini();if(!h){b.classList.remove('on');return}posRb();if(b.classList.contains('on'))requestAnimationFrame(()=>rbFit())}")
rep("function rtShow(){rbR();const b=rtEl();if(b.innerHTML)requestAnimationFrame(()=>b.classList.add('on'))}",
    "function rtShow(){rbR();const b=rtEl();if(b.innerHTML)requestAnimationFrame(()=>{b.classList.add('on');requestAnimationFrame(rbFit)})}")
rep("function rtHide(){const b=g('rb');if(b)b.classList.remove('on');RT=null;RP=null;clearInterval(ti)}",
    "function rtHide(){const b=g('rb');if(b)b.classList.remove('on');RT=null;RP=null;clearInterval(ti);rbMini()}")
# tk keeps the mini timer in step
rep("g('rbn').textContent=Math.floor(s/60)+':'+String(s%60).padStart(2,'0');",
    "g('rbn').textContent=Math.floor(s/60)+':'+String(s%60).padStart(2,'0');rbMiniT(Math.floor(s/60)+':'+String(s%60).padStart(2,'0'));")
rep("g('rbn').textContent='Go! 💪';", "g('rbn').textContent='Go! 💪';rbMiniT('0:00');")
# sheets re-dock the bar after they redraw
rep("function shR(){const b=SH.at(-1);if(b)b.querySelector('.sb').innerHTML=b.fn()}",
    "function shR(){if(p22Defer())return;const b=SH.at(-1);if(b)b.querySelector('.sb').innerHTML=b.fn();p22After()}")
rep("document.body.appendChild(b);vvFix();document.body.classList.add('shw');SH.push(b);setTimeout(()=>b.classList.add('on'),15)}",
    "document.body.appendChild(b);vvFix();document.body.classList.add('shw');SH.push(b);p22After();setTimeout(()=>b.classList.add('on'),15)}")
rep("function shClose(){const b=SH.pop();if(!b)return;b.classList.remove('on');setTimeout(()=>b.remove(),260);if(SH.length)shR();else{document.body.classList.remove('shw');lockB(0)}R()}",
    "function shClose(){const b=SH.pop();if(!b)return;b.classList.remove('on');setTimeout(()=>b.remove(),260);if(SH.length)shR();else{document.body.classList.remove('shw');lockB(0)}R();p22After()}")
# R(): deferral check first, hooks last
rep("function R(){const q=g('q').value.trim().toLowerCase();",
    "function R(){if(p22Defer())return;const q=g('q').value.trim().toLowerCase();")
rep("[view.t]||hubV)();arrange();navH();syncNv()}",
    "[view.t]||hubV)();arrange();navH();syncNv();p22After()}")

# ---------------------------------------------------------------- A3 RIR wording
rep("<b>${RT?'':'Nice set! '}How many more reps could they have done?</b>",
    "<b>${RT?'':'Nice set! '}RIR: how many more reps could they have done?</b>")
rep("""<div style="text-align:center;margin-top:8px"><button id="rpeoff" onclick="rpeSet(1)" style="padding:8px 14px;font-size:13px">Turn off RPE</button></div>""",
    "")
rep("<b>Effort rating (RPE)</b><div class=\"m\">${pref.rpeOff?'Off. The “how many more reps” question is not asked.':'On. Asked after each logged set.'} Applies to every exercise and client; ratings already logged are kept.</div>",
    "<b>Effort question (RIR)</b><div class=\"m\">${pref.rpeOff?'Off. The “how many more reps” (RIR, reps in reserve) question is not asked.':'On. Asked after each logged set: how many more reps (RIR, reps in reserve).'} Applies to every exercise and client; ratings already logged are kept.</div>")
rep("${pref.rpeOff?'Turn on RPE':'Turn off RPE'}", "${pref.rpeOff?'Turn on RIR':'Turn off RIR'}")
rep("toast(off?'RPE is off. Ratings already logged are kept. Turn it back on in More.':'RPE is on again. You will be asked after each logged set.','info')",
    "toast(off?'RIR question is off. Ratings already logged are kept. Turn it back on in More or Settings.':'RIR question is on again. You will be asked after each logged set.','info')")

# ---------------------------------------------------------------- A2 finish check
rep("""onclick="finS('${s.id}')">Finish workout</button>`}""",
    """onclick="finQ('${s.id}')">Finish workout</button>`}""")

# ---------------------------------------------------------------- A4 progress line
rep("""<div class="m" style="margin:-6px 0 12px">${s.ex.length} exercise${s.ex.length==1?'':'s'} · """,
    """<div class="m" style="margin:-6px 0 12px">${p22Prog(s)} · """)

# ---------------------------------------------------------------- Settings: Workout group
rep("""<div class="sg"><div class="sgt">Exercises</div>""",
    """${p22SetG(row)}<div class="sg"><div class="sgt">Exercises</div>""")

# ---------------------------------------------------------------- CSS
CSS = r"""
/* Phase 22A (Library 1.2.8) */
#rb.dk{position:relative;left:auto;right:auto;bottom:auto!important;z-index:auto;max-width:none;margin:2px 0 14px;box-shadow:none;transform:none;transition:none;display:none;scroll-margin-bottom:120px}
#rb.dk.on{display:block}
#rb.dk .rbq{margin-bottom:8px}
#rb.dk.sm .rbq{margin-bottom:0}
.rbm{position:absolute;left:62px;top:calc(14px + env(safe-area-inset-top,0px));z-index:7;display:none;align-items:center;gap:5px;height:40px;padding:0 12px;border-radius:999px;border:1px solid rgba(236,95,107,.45);background:rgba(208,64,78,.18);color:#ffd5d9;font-weight:800;font-size:15px;font-style:normal;font-variant-numeric:tabular-nums;backdrop-filter:blur(6px)}
.sh.rbon .rbm{display:flex}
.sh.rbon .exs{left:150px}
@media (max-height:700px){#rb.dk{padding:8px 10px;border-radius:18px}#rb.dk .rbh{font-size:13px}#rb.dk .rbx{min-height:28px;padding:2px 6px}#rb.dk .rir{margin-top:4px;gap:6px}#rb.dk .rir button{height:40px;font-size:17px}#rb.dk .rbf p{margin:4px 2px;font-size:13px;line-height:1.3}#rb.dk .rbq{margin-bottom:4px}#rb.dk .rbt b{font-size:24px}#rb.dk .rbt span{font-size:13px}#rb.dk .rbp{margin:4px 0 6px}#rb.dk .rbb button{min-height:40px;padding:6px 0}}
@media (max-height:500px) and (min-width:600px){.fxb:has(>#rb.dk.on){display:grid;grid-template-columns:minmax(0,1fr) minmax(0,.9fr);column-gap:14px;align-items:start}.fxb:has(>#rb.dk.on)>*{grid-column:1}.fxb>#rb.dk.on{grid-column:2;grid-row:1 / span 60;position:sticky;top:70px;margin:0}#rb.dk .rbf p{margin:2px;font-size:12.5px;line-height:1.25}.fxft{padding-top:6px;padding-bottom:calc(6px + env(safe-area-inset-bottom))}.fxft .fxr1 button,.fxft .fxr1 .nav{height:44px}}
.p22f p{margin:0 2px 12px;line-height:1.45}
.p22f .mlist button{display:flex;flex-direction:column;align-items:flex-start;gap:2px;padding:12px 14px}
.p22f .mlist button small{font-weight:500;color:var(--m);font-size:13px}
.p22f .mlist button.p small{color:inherit;opacity:.85}
.p22f .mlist button[disabled]{opacity:.5}
"""
rep("</style></head><body>", CSS + "</style></head><body>")

# ---------------------------------------------------------------- JS block
JS = r"""
/* ---- Phase 22A (Library 1.2.8): docked rest bar, finish check, progress, keep screen on, input protection ---- */
function rbHost(){for(let i=SH.length-1;i>=0;i--){const f=SH[i].querySelector('.sh.full .fxft');if(f)return SH[i].querySelector('.sh.full .fxb>.fadr')||f}return null}
function rbDock(){const b=RBE;if(!b)return;const f=rbHost();if(f){if(b.parentNode!==f.parentNode||b.nextSibling!==f)f.parentNode.insertBefore(b,f);b.classList.add('dk')}else{if(b.parentNode!==document.body)document.body.appendChild(b);if(b.classList.contains('dk')){b.classList.remove('dk');b.style.bottom=''}posRb()}rbMini()}
function rbMini(){const f=rbHost(),sh=f&&f.closest('.sh');document.querySelectorAll('.rbm').forEach(m=>{if(!sh||!sh.contains(m)){const o=m.closest('.sh');if(o)o.classList.remove('rbon');m.remove()}});if(!sh)return;let m=sh.querySelector(':scope>.rbm');const on=!!(RT&&RBE&&RBE.classList.contains('dk'));if(!m){m=document.createElement('button');m.className='rbm';m.type='button';m.setAttribute('aria-label','Rest timer. Show rest controls');m.innerHTML=ic('timer',16)+'<span></span>';m.onclick=rbTo;sh.appendChild(m)}sh.classList.toggle('rbon',on);if(on&&g('rbn'))m.lastChild.textContent=g('rbn').textContent}
function rbMiniT(t){const m=document.querySelector('.sh.rbon>.rbm span');if(m)m.textContent=t}
function rbTo(){const b=RBE;if(!b||!b.classList.contains('dk'))return;rbFit(1);const k=g('rbpz')&&b.querySelector('.rbb .p');if(k)k.focus({preventScroll:true})}
function rbFit(all){const b=RBE;if(!b||!b.classList.contains('dk')||!b.classList.contains('on'))return;const sb=b.closest('.sb');if(!sb)return;const ft=sb.querySelector('.fxft'),Q=sb.getBoundingClientRect(),top=Q.top+84,bt=(ft?ft.getBoundingClientRect().top:Q.bottom)-8,row=sb.querySelector('.fsets .fs.cur'),R0=row&&row.getBoundingClientRect();if(getComputedStyle(b).position=='sticky'){if(R0&&!all){if(R0.bottom>bt)sb.scrollTop+=R0.bottom-bt;else if(R0.top<top)sb.scrollTop-=top-R0.top}return}const r=b.getBoundingClientRect();let d=Math.max(0,r.bottom-bt);if(R0&&!all)d=Math.min(d,R0.top-top);if(d>0)sb.scrollTop+=d}
function p22Prog(s){let a=0,b=0,x=0;s.ex.forEach(e=>{const W=(e.sl||[]).filter(y=>!y.wu);W.forEach(y=>{b++;if(y.d)a++});if(W.length&&W.every(y=>y.d))x++});return`${x} of ${s.ex.length} exercise${s.ex.length==1?'':'s'} · ${a} of ${b} set${b==1?'':'s'}`}
function finQ(id){const s=S_(id);if(!s)return;const W=e=>(e.sl||[]).filter(y=>!y.wu),dn=e=>W(e).filter(y=>y.d).length,emp=s.ex.filter(e=>e.sl&&!e.sl.some(y=>y.d)),wo=s.ex.filter(e=>e.sl&&W(e).length&&!dn(e)&&e.sl.some(y=>y.d)),part=s.ex.filter(e=>e.sl&&dn(e)&&dn(e)<W(e).length),wuo=s.ex.filter(e=>e.sl&&e.sl.length&&!W(e).length&&!e.sl.every(y=>y.d)&&e.sl.some(y=>y.d));if(!emp.length&&!wo.length&&!part.length&&!wuo.length){finS(id);return}
const msg=[emp.length?`${emp.length} ${emp.length>1?'exercises have':'exercise has'} no completed sets.`:'',...wo.map(e=>`${esc(e.n||'Exercise')} has only warm-up sets done (0 of ${W(e).length} working sets).`),...part.map(e=>`${esc(e.n||'Exercise')} has ${dn(e)} of ${W(e).length} sets done.`),...wuo.map(e=>`${esc(e.n||'Exercise')} has warm-up sets left.`)].filter(Boolean).join(' '),canRm=emp.length&&emp.length<s.ex.length;
sheet('Finish this workout?',()=>`<div class="p22f"><p>${msg}</p><div class="mlist"><button class="p" id="fq-keep" onclick="shClose()">Keep logging<small>Go back to the workout</small></button><button id="fq-rm" onclick="finRm('${id}')" ${canRm?'':'disabled'}>Remove empty exercises<small>${canRm?'Removes '+esc(emp.map(e=>e.n||'Exercise').join(', '))+'. Exercises with any logged set, warm-ups included, are kept. Then finishes.':emp.length?'Every exercise is empty':'No exercises are empty'}</small></button><button id="fq-any" onclick="shClose();finS('${id}')">Finish anyway<small>Saves the workout as it is</small></button></div></div>`);setTimeout(()=>{const k=g('fq-keep');if(k)k.focus()},60)}
function finRm(id){const s=S_(id);if(!s)return;const keep=s.ex.filter(e=>!(e.sl&&!e.sl.some(y=>y.d)));if(!keep.length)return;s.ex=keep;gpClean(s);sv();shClose();finS(id)}
function p22SetG(row){const sw=(on,f)=>`<div class="seg"><button class="${on?'on':''}" onclick="${f}(1)">On</button><button class="${on?'':'on'}" onclick="${f}(0)">Off</button></div>`;return`<div class="sg"><div class="sgt">Workout</div><div class="card lst">${row('clock','#e9b44c','Keep screen on','While a workout is open on screen'+(('wakeLock' in navigator)?'':' (not supported in this browser)'),sw(!pref.wakeOff,'wakeSet'))}${row('chart','#ff8f99','RIR question','After each logged set: how many more reps (reps in reserve)',sw(!pref.rpeOff,'rpeSetS'))}</div></div>`}
function rpeSetS(on){rpeSet(on?0:1,1)}
function wakeSet(on){if(on)delete pref.wakeOff;else pref.wakeOff=1;prefSave();wakeSync();shR()}
let WL=null,WLQ=null;
function wakeWant(){if(pref.wakeOff||document.visibilityState!=='visible')return false;const c=view&&view.t=='client'?C():null;if(c&&['workout','train'].includes(curTab(c))&&c.sessions.some(x=>x.date==td()&&!x.fin))return true;if(XS&&rbHost()){const s=S_(XS.id);return!!(s&&!s.fin)}return false}
function wakeSync(){const W=navigator.wakeLock;if(!W||!W.request)return;if(wakeWant()){if(!WL&&!WLQ){WLQ=W.request('screen').then(l=>{WL=l;l.addEventListener('release',()=>{if(WL===l)WL=null});if(!wakeWant()){WL=null;l.release().catch(()=>{})}}).catch(()=>{WL=null}).finally(()=>{WLQ=null})}}else if(WL){const l=WL;WL=null;l.release().catch(()=>{})}}
document.addEventListener('visibilitychange',wakeSync);
let P22U=0,P22FP='',P22PD=0,P22PT=0;
['pointerdown','pointerup','click','keydown','keyup','input','change','touchstart','touchend'].forEach(t=>addEventListener(t,()=>{P22U++;setTimeout(()=>{P22U--},0)},true));
function p22FPv(){try{return XS?JSON.stringify(S_(XS.id)||null):''}catch(e){return''}}
function p22Typing(){const a=document.activeElement,t=SH.at(-1);return!!(a&&a.tagName=='INPUT'&&t&&t.contains(a)&&a.closest('.fsets'))}
function p22Defer(){if(P22U>0||!p22Typing())return false;if(p22FPv()!==P22FP)return false;if(!P22PD){P22PD=1;clearTimeout(P22PT);P22PT=setTimeout(p22Flush,10000)}return true}
function p22Flush(){clearTimeout(P22PT);if(!P22PD)return;P22U++;try{if(p22Typing()){R();P22PT=setTimeout(p22Flush,10000)}else{P22PD=0;R();shR()}}finally{P22U--}}
document.addEventListener('input',()=>{P22FP=p22FPv()});
document.addEventListener('focusout',()=>setTimeout(()=>{if(P22PD&&!p22Typing())p22Flush()},0));
function p22After(){P22FP=p22FPv();if(RBE)rbDock();wakeSync()}
"""
rep("\nsbBoot();applyAlias();tmB();R();", JS + "sbBoot();applyAlias();tmB();R();")

open(P, 'w', encoding='utf-8').write(s)
print('patched', P, hashlib.sha256(orig.encode()).hexdigest()[:12], '->', hashlib.sha256(s.encode()).hexdigest()[:12])
