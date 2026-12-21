"""UX check of the training-block screens on phone and desktop widths, trainer and client app. Screenshots in out/."""
import sys
from p20_common import *
srv,B=serve();chk=Checks()
OVER="""()=>{const out=[];const sh=document.querySelector('.sh');const root=sh||document.body;const R=root.getBoundingClientRect();
const inScroll=e=>{for(let a=e.parentElement;a&&a!==root.parentElement;a=a.parentElement){const o=getComputedStyle(a).overflowX;if(o=='auto'||o=='scroll')return true}return false};
root.querySelectorAll('*').forEach(e=>{const r=e.getBoundingClientRect();if(r.width&&r.right>R.right+2&&!inScroll(e)&&getComputedStyle(e).position!='fixed')out.push((e.className||e.tagName)+':'+Math.round(r.right-R.right))});
return {page:document.documentElement.scrollWidth-window.innerWidth,els:out.slice(0,4)}}"""
NAV="()=>[...document.querySelectorAll('#nv button, #nv a, #nv [role=tab]')].map(e=>e.innerText.trim().toLowerCase()).filter(Boolean).join(',')"
def run(b,kind,w,h):
    ctx,pg,errs=open_app(b,B,kind,w,h);K='%s %dpx: '%(kind,w)
    pg.evaluate(SEED);pg.evaluate("()=>{const b=OWN().prg.blk;b.wn={'3':'Heavy triples'};b.goal='Build strength';OWN().sessions[2].pph='hyp';sv();R()}");pg.wait_for_timeout(600)
    chk(K+'navigation: Home, Training, Progress, History, and Profile in the client app (1.2.9)',pg.evaluate(NAV)=='home,training,progress,history'+('' if kind=='coach' else ',profile'),pg.evaluate(NAV))
    t=pg.evaluate("document.body.innerText")
    chk(K+'profile card shows phase, week, goal, weeks left and the timeline button',all(x in t for x in ['Week 3 of 8','Block 1','Build strength','weeks left','Timeline & weeks']),t[:300])
    shot=lambda n:pg.screenshot(path=str(OUT/('p201_%s_%d_%s.png'%(kind,w,n))))
    ov=lambda n:(lambda r:chk(K+n+': nothing clipped or overflowing',r['page']<=1 and not r['els'],r))(pg.evaluate(OVER))
    shot('card');ov('profile card')
    # reachable from the existing profile card buttons
    pg.evaluate("[...document.querySelectorAll('button')].find(b=>/Timeline & weeks/.test(b.innerText)).click()");pg.wait_for_timeout(500)
    chk(K+'timeline opens from the profile card',('Week 3 of 8' in pg.evaluate(SHT_JS)));shot('timeline');ov('timeline')
    pg.evaluate("shClose()")
    pg.evaluate("pgWeek(OWN().id,2)");pg.wait_for_timeout(500);chk(K+'week details open',('Bench' in pg.evaluate(SHT_JS)));shot('week');ov('week details');pg.evaluate("shClose()")
    pg.evaluate("[...document.querySelectorAll('button')].find(b=>b.innerText.trim()=='More').click()");pg.wait_for_timeout(500)
    chk(K+'program options (More) lists the block actions',all(x in pg.evaluate(SHT_JS) for x in ['Start next block','Archive block','Duplicate block to library']));shot('options');ov('program options')
    pg.evaluate("shClose();[...document.querySelectorAll('button')].find(b=>/^\\s*Edit for/.test(b.innerText)).click()");pg.wait_for_timeout(500)
    pg.evaluate("PE_.tab='b';shR()");pg.wait_for_timeout(400);chk(K+'editor has Block & phases with goal and new phase types',all(x.lower() in pg.evaluate(SHT_JS).lower() for x in ['Block goal','Accumulation','Peak','Maintenance']));shot('editor');ov('block editor')
    pg.evaluate("pgPh(0,'t','str')");pg.wait_for_timeout(300);shot('confirm');
    chk(K+'history confirmation dialog fits the screen',pg.evaluate("(()=>{const d=document.querySelector('.dlg');if(!d)return false;const r=d.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight})()"))
    pg.evaluate("document.querySelector('#mx').click();shClose()")
    pg.evaluate("pgNextBlk(OWN().id)");pg.wait_for_timeout(500);chk(K+'next-block sheet opens with preview',('Progression carried through week 3 of 8' in pg.evaluate(SHT_JS)));shot('nextblock');ov('next block')
    pg.evaluate("shClose();pgHist(OWN().id)");pg.wait_for_timeout(400);shot('history0')
    pg.evaluate("shClose();pgNextBlk(OWN().id)");pg.evaluate("pgNbGo()");pg.wait_for_timeout(600)
    pg.evaluate("pgHist(OWN().id)");pg.wait_for_timeout(500);chk(K+'program history lists the archived block',('Strength Block' in pg.evaluate(SHT_JS)));shot('history');ov('program history')
    chk(K+'no page errors',not errs,errs)
    ctx.close()
with sync_playwright() as p:
    b=p.chromium.launch()
    for kind in ['coach','client']:
        for w,h in [(390,844),(1280,800)]:run(b,kind,w,h)
    b.close()
sys.exit(chk.done())
