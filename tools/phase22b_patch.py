#!/usr/bin/env python3
"""Phase 22 Track B (Library 1.2.8) patch for the coach app index.html.

Applies on top of tools/phase22a_patch.py (released 1.2.7 + 22A). Checked: every
replaced text must occur the expected number of times, or nothing is written.
The client app is then regenerated with tests/build_client_app.py.

  B1  compact one-line client header on every client tab except Overview
  B3  pinch zoom allowed (no maximum-scale); deeper red for white-text buttons
      (D-014.4: #d0404e -> #c43846); dark text on the RIR "2" button
  B4  no text under 12 px (CSS and inline styles; chart SVG labels unchanged)
  B5  bottom tabs are real buttons with aria-current; set inputs are named
      ("Set 2 reps", "Set 2 weight")
  B6  sheets are modal dialogs: role, aria-modal, name, focus moves in and
      returns to the control that opened it; close buttons are named
  B8  error toasts stay until tapped (they are announced as alerts)

Not changed: sync, stored data, localStorage keys, backup/restore, calculations.
Usage: python3 tools/phase22b_patch.py path/to/index.html
"""
import sys, re, hashlib

P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
orig = s
if 'p22Prog(' not in s:
    sys.exit('apply tools/phase22a_patch.py first')


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit('patch target found %d times (expected %d): %r' % (n, count, old[:120]))
    s = s.replace(old, new)


# ---------------------------------------------------------------- B3 zoom
rep('content="width=device-width,initial-scale=1,maximum-scale=1,viewport-fit=cover"',
    'content="width=device-width,initial-scale=1,viewport-fit=cover"')

# ---------------------------------------------------------------- B4 text floor (CSS + inline px sizes only)
nfs = sum(1 for m in re.finditer(r'font-size:\s*(\d+(?:\.\d+)?)px', s) if float(m.group(1)) < 12)
s, _ = re.subn(r'font-size:(\s*)(\d+(?:\.\d+)?)px', lambda m: 'font-size:%s12px' % m.group(1) if float(m.group(2)) < 12 else m.group(0), s)

# ---------------------------------------------------------------- B1 compact header
rep("return pfHead(c)+({overview:tOver,", "return (curTab(c)=='overview'?pfHead(c):pfMini(c))+({overview:tOver,")

# ---------------------------------------------------------------- B5 bottom tabs as buttons
rep("""`<a class="${curTab()==k?'on':''}" onclick="setTab('${k}')">${ic(i)}<span>${l}</span></a>`""",
    """`<button type="button" class="${curTab()==k?'on':''}" ${curTab()==k?'aria-current="page"':''} onclick="setTab('${k}')">${ic(i)}<span>${l}</span></button>`""")
rep("""`<a class="${view.t=='hub'?'on':''}" onclick="go('hub')">${ic('home')}<span>Home</span></a><a class="${view.t=='home'?'on':''}" onclick="go('home')">${ic('users')}<span>Clients</span></a><a class="${view.t=='cal'?'on':''}" onclick="go('cal')">${ic('cal')}<span>Calendar</span></a><a onclick="openSet()">${ic('gear')}<span>Settings</span></a>`""",
    """`<button type="button" class="${view.t=='hub'?'on':''}" ${view.t=='hub'?'aria-current="page"':''} onclick="go('hub')">${ic('home')}<span>Home</span></button><button type="button" class="${view.t=='home'?'on':''}" ${view.t=='home'?'aria-current="page"':''} onclick="go('home')">${ic('users')}<span>Clients</span></button><button type="button" class="${view.t=='cal'?'on':''}" ${view.t=='cal'?'aria-current="page"':''} onclick="go('cal')">${ic('cal')}<span>Calendar</span></button><button type="button" onclick="openSet()">${ic('gear')}<span>Settings</span></button>`""")
s, nnav = re.subn(r'(?<![\w-])nav a(?=[\s.{:,])', 'nav :is(a,button)', s)

# ---------------------------------------------------------------- B5 set input names
rep("""<input inputmode="decimal" placeholder="${esc((e.sl[k-1]||{}).r||XTL[xtOf(e.n)][1])}" onfocus""",
    """<input inputmode="decimal" aria-label="${x.wu?'Warm-up set':'Set '+lb} ${XTL[xtOf(e.n)][1].toLowerCase()}" placeholder="${esc((e.sl[k-1]||{}).r||XTL[xtOf(e.n)][1])}" onfocus""")
rep("""<input inputmode="decimal" placeholder="${esc((e.sl[k-1]||{}).w||(xtOf(e.n)=='bw'?'BW':XTL[xtOf(e.n)][2]))}" onfocus""",
    """<input inputmode="decimal" aria-label="${x.wu?'Warm-up set':'Set '+lb} ${XTL[xtOf(e.n)][2].replace(/^\\+ /,'added ').toLowerCase()}" placeholder="${esc((e.sl[k-1]||{}).w||(xtOf(e.n)=='bw'?'BW':XTL[xtOf(e.n)][2]))}" onfocus""")

# ---------------------------------------------------------------- B6 sheets as dialogs
rep("""b.innerHTML=`<div class="sh ${cls||''}">${/full/.test(cls||'')?'<button class="fxx" aria-label="Close" onclick="shClose()">✕</button>':''}<div class="hd2"><i class="grip"></i><b>${esc(title)}</b><button class="x" onclick="shClose()">✕</button></div>""",
    """b.op=document.activeElement;b.innerHTML=`<div class="sh ${cls||''}" role="dialog" aria-modal="true" aria-label="${esc(title)}" tabindex="-1">${/full/.test(cls||'')?'<button class="fxx" aria-label="Close" onclick="shClose()">✕</button>':''}<div class="hd2"><i class="grip"></i><b>${esc(title)}</b><button class="x" aria-label="Close" onclick="shClose()">✕</button></div>""")
rep("SH.push(b);p22After();setTimeout(()=>b.classList.add('on'),15)}",
    "SH.push(b);p22After();setTimeout(()=>{b.classList.add('on');const h=b.querySelector('.sh');if(h&&!h.contains(document.activeElement))h.focus({preventScroll:true})},15)}")
rep("function shClose(){const b=SH.pop();if(!b)return;",
    "function shClose(){const b=SH.pop();if(!b)return;const op=b.op;setTimeout(()=>{if(op&&op.isConnected&&!SH.length&&document.activeElement&&(document.activeElement===document.body||!document.activeElement.isConnected))try{op.focus({preventScroll:true})}catch(e){}},0);")

# ---------------------------------------------------------------- B8 error toasts stay until tapped
rep("""e.lastChild.textContent=m;document.body.appendChild(e);setTimeout(()=>{e.style.opacity='0';setTimeout(()=>e.remove(),220)},t=='err'?3600:2300)}""",
    """e.lastChild.textContent=m;if(t=='err'){e.setAttribute('role','alert');e.classList.add('stay');const x=document.createElement('button');x.type='button';x.className='tx';x.setAttribute('aria-label','Dismiss message');x.textContent='✕';x.onclick=()=>e.remove();e.appendChild(x)}document.body.appendChild(e);if(t!='err')setTimeout(()=>{e.style.opacity='0';setTimeout(()=>e.remove(),220)},2300)}""")

# ---------------------------------------------------------------- CSS
CSS = r"""
/* Phase 22B (Library 1.2.8) */
nav button{background:transparent;border:0;box-shadow:none;height:auto;min-height:0;font:inherit;font-style:normal;color:var(--m);margin:0}
nav button.on{background:var(--a-soft);color:var(--a-text)}
nav button:focus-visible,.sh:focus-visible{outline:2px solid var(--a-text);outline-offset:2px}
.sh:focus{outline:none}
.pfmini{display:flex;align-items:center;gap:8px;margin:0 0 10px}
.pfmb{flex:1;min-width:0;display:flex;align-items:center;gap:10px;background:var(--s1);border:1px solid var(--line);border-radius:14px;padding:6px 10px;text-align:left;font-style:normal;height:auto;box-shadow:none}
.pfmb .lt{min-width:0;display:flex;flex-direction:column}
.pfmb b{font-size:15px;line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:var(--t)}
.pfmb .m{font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pfmini .arb{margin:0}
button.p{background:linear-gradient(180deg,#d0404e,#c43846)}
.hsets span.b,.meg button.on,.xtg button.on,.cal .td b,.fs.cur .fsb,.fxb .fs.cur .fsb,.pkr.sel .pkc{background:#c93c4a}
.pkr.sel .pkc{border-color:#c93c4a}
.r2,#rb .rir button.r2{color:#14151a}
.toast.stay{pointer-events:none;width:max-content}
.toast.stay .tx{pointer-events:auto;flex:none;width:36px;height:36px;min-height:0;padding:0;margin:-6px -8px -6px 4px;border-radius:50%;background:rgba(255,255,255,.12);border:0;color:inherit;font-size:15px;font-style:normal;box-shadow:none}
"""
rep("</style></head><body>", CSS + "</style></head><body>")

JS = r"""
/* ---- Phase 22B (Library 1.2.8): compact client header ---- */
function pfMini(c){const q=cStats(c);return`<div class="pfmini"><button class="pfmb" onclick="setTab('overview')" aria-label="${esc(c.name)}. Open profile">${cav(c,32,14)}<span class="lt"><b>${esc(c.name)}</b><span class="m">${q.la?'Last session '+rl(q.la):'No sessions yet'}</span></span></button><button class="ib" aria-label="Client options" onclick="cMenu()">${ic('more',20)}</button></div>${c.ar?`<div class="arb">${ic('archive',16)}<span>Archived ${fmt(c.ar)}. History is kept.</span><button onclick="cRestore()">Restore</button></div>`:''}`}
"""
rep("\nsbBoot();applyAlias();tmB();R();", JS + "sbBoot();applyAlias();tmB();R();")

open(P, 'w', encoding='utf-8').write(s)
print('patched', P, hashlib.sha256(orig.encode()).hexdigest()[:12], '->', hashlib.sha256(s.encode()).hexdigest()[:12], '| font sizes raised:', nfs, '| nav selectors:', nnav)
