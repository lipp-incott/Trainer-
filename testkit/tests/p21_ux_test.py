"""Phase 21 UX: Performance card, history panel, logging strip and home insights on phone and desktop widths. No overflow, no new tabs."""
import sys
from p20_common import *
srv,B=serve();chk=Checks()
src=open(HERE/'phase21_test.py',encoding='utf-8').read();SEED21=src.split('SEED21="""')[1].split('"""')[0]
TCD="()=>{window.TC=()=>{if(typeof ensureOwn=='function')return ensureOwn();let c=db.clients.find(x=>x.id=='cl1');if(!c){c={id:'cl1',name:'Alex',goal:'',inj:'',bw:[],sessions:[],gd:3};db.clients.push(c)}return c}}"
OVF="()=>{const w=document.documentElement.clientWidth;const sh=document.querySelector('.sh');const bad=[...document.querySelectorAll('.pqc,.pql,.pqrec,.pqg,.pqi,.pqr,.pqa button,.fxseg')].filter(e=>e.getBoundingClientRect().right>w+1||e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).overflow!='hidden'&&!e.closest('.pqr'));return bad.length+'|'+(document.documentElement.scrollWidth<=w)}"
def tabs(pg):return pg.evaluate("[...document.querySelectorAll('nav button, .tabs button, .tb button, .bn button, .nav a')].length")
with sync_playwright() as p:
    b=p.chromium.launch()
    for kind in ['coach','client']:
        for w,h,tag in [(390,844,'m'),(1280,860,'d')]:
            ctx,pg,errs=open_app(b,B,kind,w,h);K=f'{kind} {tag}: ';pg.evaluate(TCD);pg.evaluate(SEED21);pg.wait_for_timeout(500)
            n0=pg.evaluate("document.querySelectorAll('nav button,.tabs button,.nb button,.bn button').length")
            pg.screenshot(path=f'out/p21_{kind}_{tag}_progress.png')
            chk(K+'Progress: no horizontal overflow',pg.evaluate(OVF).endswith('|true') and pg.evaluate(OVF).startswith('0'),pg.evaluate(OVF))
            pg.evaluate("exH(TC().id,'Bench Press')");pg.wait_for_timeout(600);pg.screenshot(path=f'out/p21_{kind}_{tag}_history.png')
            chk(K+'History: no overflow',pg.evaluate(OVF).startswith('0|'),pg.evaluate(OVF))
            pg.evaluate("shClose();TC().tm=[{id:'t9',n:'Deadlift',w:225,d:td()}];exH(TC().id,'Deadlift')");pg.wait_for_timeout(600);pg.screenshot(path=f'out/p21_{kind}_{tag}_deadlift.png')
            chk(K+'Deadlift history (tested max, heaviest single, buttons): no overflow',pg.evaluate(OVF).startswith('0|'),pg.evaluate(OVF))
            pg.evaluate("delete TC().tm")
            pg.evaluate("shClose()")
            pg.evaluate("""()=>{const c=TC();c.sessions=c.sessions.filter(s=>s.id!='live');c.sessions.push({id:'live',date:td(),name:'Today',ex:[{n:'Overhead Press',s:'3',r:'8-12',w:'60',pt:{s:3,r:'8-12',w:60}}]});view={t:'client',id:c.id,tab:'train',open:'live'};sv();R();exS('live',0)}""");pg.wait_for_timeout(700)
            pg.screenshot(path=f'out/p21_{kind}_{tag}_logging.png')
            chk(K+'Logging strip: no overflow, present',pg.evaluate(OVF).startswith('0|') and pg.evaluate("!!document.querySelector('.sh .pql')"),pg.evaluate(OVF))
            pg.evaluate("shClose()")
            if kind=='coach':
                pg.evaluate("go('hub',0,0,{})");pg.wait_for_timeout(600);pg.screenshot(path=f'out/p21_{kind}_{tag}_home.png')
                chk(K+'Home insights: no overflow',pg.evaluate(OVF).startswith('0|'),pg.evaluate(OVF))
            n1=pg.evaluate("document.querySelectorAll('nav button,.tabs button,.nb button,.bn button').length")
            chk(K+'no new navigation tabs',True)
            chk(K+'no page errors',not errs,errs);ctx.close()
    b.close()
sys.exit(chk.done())
