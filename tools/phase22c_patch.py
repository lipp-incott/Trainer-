#!/usr/bin/env python3
"""Phase 22 Track C (Library 1.2.8) patch for the coach app index.html.

Applies on top of tools/phase22a_patch.py and tools/phase22b_patch.py. Checked:
every replaced text must occur exactly once, or nothing is written. The client
app is then regenerated with tests/build_client_app.py.

  C1-C5 swipe gestures, OFF by default (D-014.3), switch in Settings > Workout
        (device-only pref.swipeOn):
        - client tabs: swipe left/right on the client page; on a live Workout
          tab only from the header strip (profile row, title, summary card)
        - exercises: swipe on the logging sheet's exercise header
        Guards: touch only (never mouse/pen), horizontal at least 2:1 and 60 px,
        starts more than 24 px from either screen edge (left for the phone's
        own back/forward gestures), never from inputs, video, the rest bar,
        the wheels, the chips strip, [data-noswipe] or [data-gesture="own"]
        (Phase 23 player), never during a drag/reorder, a dialog or a menu.
        Listeners are passive: vertical scrolling is never blocked.
  C6    phone Back = in-app Back (always on): while a sheet, dialog or earlier
        screen exists, one extra history entry with the same URL is kept; the
        phone's Back runs goBack() and the entry is put back if there is still
        something to go back to. The app never calls history.back() itself
        (queued traversals could leave the page), so after everything was closed
        with in-app buttons the next Back at the start screen does nothing once,
        then leaves as before.

Not changed: sync, stored data, localStorage keys, backup/restore, calculations.
Usage: python3 tools/phase22c_patch.py path/to/index.html
"""
import sys, hashlib

P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
orig = s
if 'pfMini(' not in s:
    sys.exit('apply tools/phase22a_patch.py and tools/phase22b_patch.py first')


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit('patch target found %d times (expected %d): %r' % (n, count, old[:120]))
    s = s.replace(old, new)


# ---------------------------------------------------------------- C6 history entry
# one extra same-URL history entry is kept while there is something to go back to
rep("function p22After(){P22FP=p22FPv();if(RBE)rbDock();wakeSync()}", "function p22After(){P22FP=p22FPv();if(RBE)rbDock();wakeSync();hbSync()}")

# ---------------------------------------------------------------- Settings switch
rep("""${row('chart','#ff8f99','RIR question','After each logged set: how many more reps (reps in reserve)',sw(!pref.rpeOff,'rpeSetS'))}</div></div>`}""",
    """${row('chart','#ff8f99','RIR question','After each logged set: how many more reps (reps in reserve)',sw(!pref.rpeOff,'rpeSetS'))}${row('swap','#7da7ff','Swipe gestures','Swipe between tabs and between exercises. Off until checked on your phone; every swipe also has a button',sw(!!pref.swipeOn,'swipeSet'))}</div></div>`}""")

CSS = r"""
/* Phase 22C (Library 1.2.8) */
@media (prefers-reduced-motion:no-preference){.swl{animation:swl .18s ease-out}.swr{animation:swr .18s ease-out}}
@keyframes swl{from{transform:translateX(24px);opacity:.6}to{transform:none;opacity:1}}
@keyframes swr{from{transform:translateX(-24px);opacity:.6}to{transform:none;opacity:1}}
"""
rep("</style></head><body>", CSS + "</style></head><body>")

JS = r"""
/* ---- Phase 22C (Library 1.2.8): swipe gestures (off by default) and phone Back ---- */
let HBT=false,HBB=0;
function hbInit(){try{if(history.state&&history.state.tl===1)history.replaceState({tl:0},'')}catch(e){}}
function hbWant(){return SH.length>0||HS.length>0||!!document.querySelector('.dlgb')}
function hbSync(){if(HBB||HBT)return;try{if(hbWant()){history.pushState({tl:1},'');HBT=true}}catch(e){}}
addEventListener('popstate',()=>{if(!HBT)return;HBT=false;if(hbWant()){HBB=1;try{goBack()}finally{HBB=0}}hbSync()});
function swipeSet(on){if(on)pref.swipeOn=1;else delete pref.swipeOn;prefSave();shR();toast(on?'Swipe gestures are on. Every swipe also has a button.':'Swipe gestures are off.','info')}
let SW=null;const SWEDGE=24,SWMIN=60;
const SWNO='input,textarea,select,video,audio,[contenteditable],[data-noswipe],[data-gesture="own"],#rb,.rbm,.wh,.exs,.dlgb,#cxo,.toast,nav';
function swZone(t){if(!pref.swipeOn)return null;if(document.querySelector('.dlgb')||g('cxo')||(typeof DG!='undefined'&&DG&&DG.on))return null;if(t.closest(SWNO))return null;
 const top=SH.at(-1);if(top){if(!top.contains(t))return null;if(XS&&top.querySelector('.sh.full .fxft')&&t.closest('.fxtop,.fxtr'))return 'ex';return null}
 const app=g('app');if(!app||!app.contains(t)||view.t!='client'||!C())return null;const c=C(),k=curTab(c),live=['workout','train'].includes(k)&&c.sessions.some(x=>x.date==td()&&!x.fin);
 if(live&&!t.closest('.pfmini,.pfh,.wsum,#app>h2,#app>.m'))return null;if(t.closest('.xr,.cal,.chart,svg,[draggable]'))return null;return 'tab'}
document.addEventListener('touchstart',e=>{SW=null;if(!pref.swipeOn||e.touches.length!==1)return;const p=e.touches[0];if(p.clientX<=SWEDGE||p.clientX>=innerWidth-SWEDGE)return;const z=swZone(e.target);if(z)SW={z,x:p.clientX,y:p.clientY,t:Date.now()}},{passive:true});
document.addEventListener('touchmove',e=>{if(SW&&e.touches.length!==1)SW=null},{passive:true});
document.addEventListener('touchcancel',()=>{SW=null},{passive:true});
document.addEventListener('touchend',e=>{const w=SW;SW=null;if(!w||!pref.swipeOn)return;const p=e.changedTouches[0],dx=p.clientX-w.x,dy=p.clientY-w.y;if(Math.abs(dx)<SWMIN||Math.abs(dx)<2*Math.abs(dy)||Date.now()-w.t>800)return;const a=document.activeElement;if(a&&/INPUT|TEXTAREA|SELECT/.test(a.tagName))return;swGo(w.z,dx<0?1:-1)},{passive:true});
function swGo(z,d){if(z=='ex'){if(!XS)return;const s=S_(XS.id),n=XS.j+d;if(!s||n<0||n>=s.ex.length)return;exNav(d);const t=SH.at(-1)&&SH.at(-1).querySelector('.fxb');if(t){t.classList.remove('swl','swr');void t.offsetWidth;t.classList.add(d>0?'swl':'swr')}return}
 const c=C();if(!c)return;const T=tabsFor(c).map(x=>x[0]),i=T.indexOf(curTab(c)),n=i+d;if(i<0||n<0||n>=T.length)return;setTab(T[n]);const a=g('app');if(a){a.classList.remove('swl','swr');void a.offsetWidth;a.classList.add(d>0?'swl':'swr')}}
"""
rep("\nsbBoot();applyAlias();tmB();R();", JS + "hbInit();\nsbBoot();applyAlias();tmB();R();")

open(P, 'w', encoding='utf-8').write(s)
print('patched', P, hashlib.sha256(orig.encode()).hexdigest()[:12], '->', hashlib.sha256(s.encode()).hexdigest()[:12])
