"""Before (Phase 21.2, fixtures/coach-before-lib11.html) and after (Library 1.1) screenshots, phone and desktop, plus an
overflow check on every new or changed screen. Output: out/lib11/"""
import sys
from p20_common import *
srv,B=serve();chk=Checks();D=OUT/'lib11';D.mkdir(exist_ok=True)
SEED=open(HERE/'lib11_test.py',encoding='utf-8').read().split('SEED="""')[1].split('"""')[0]
OVF="()=>{const w=document.documentElement.clientWidth;return [...document.querySelectorAll('.sh *, #app *')].filter(e=>{const r=e.getBoundingClientRect();let p=e.parentNode,sc=false;while(p&&p.nodeType==1){const o=getComputedStyle(p).overflowX;if(o=='auto'||o=='scroll'){sc=true;break}p=p.parentNode}return r.width>0&&r.right>w+1&&!sc}).length}"
def shot(pg,name):pg.evaluate("()=>document.querySelectorAll('.toast').forEach(e=>e.remove())");pg.wait_for_timeout(200);pg.screenshot(path=str(D/name))
def run(b,ver,url,w,h,tag):
    ctx=b.new_context(viewport={'width':w,'height':h});pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(B+url);pg.wait_for_timeout(1500);pg.evaluate(SEED);pg.wait_for_timeout(300);ev=pg.evaluate;K=f'{ver} {tag}: '
    ev("go('lib')");pg.wait_for_timeout(500);shot(pg,f'{ver}_{tag}_1_library.png');chk(K+'library: no overflow',ev(OVF)==0,ev(OVF))
    ev("()=>{const c=db.clients[0];c.sessions.push({id:'now',date:td(),name:'Today',ex:[]});view={t:'client',id:c.id,tab:'train',open:'now'};sv();R();pickS('now','',null);PQ='nordic';g('pq').value='nordic';pkf()}");pg.wait_for_timeout(400)
    shot(pg,f'{ver}_{tag}_2_picker_search_nordic.png');chk(K+'picker: no overflow',ev(OVF)==0,ev(OVF));ev("shClose()")
    ev("libS('Dead Hang')");pg.wait_for_timeout(700);shot(pg,f'{ver}_{tag}_3_dead_hang_detail.png');chk(K+'new-exercise detail: no overflow',ev(OVF)==0,ev(OVF));ev("shClose()")
    ev("libS('Squat')");pg.wait_for_timeout(1200);shot(pg,f'{ver}_{tag}_4_squat_detail_existing_media.png');ev("shClose()")
    if ver=='after':
        ev("exMigOpen()");pg.wait_for_timeout(500);shot(pg,f'{ver}_{tag}_5_update_preview.png');chk(K+'update preview: no overflow',ev(OVF)==0,ev(OVF))
        ev("exMigApply(EXSEL);shR()");pg.wait_for_timeout(400);ev("document.querySelector('.sh .sb')&&(document.querySelector('.sh .sb').scrollTop=0)");shot(pg,f'{ver}_{tag}_6_update_applied_rollback.png');chk(K+'applied state: no overflow',ev(OVF)==0,ev(OVF));ev("shClose()")
        ev("libTools()");pg.wait_for_timeout(300);shot(pg,f'{ver}_{tag}_7_library_tools_entry.png');ev("shClose()")
    chk(K+'no page errors',not errs,errs);ctx.close()
def client(b,w,h,tag):
    ctx,pg,errs=open_app(b,B,'client',w,h);ev=pg.evaluate
    ev("()=>{const c=ensureOwn();c.sessions=[{id:'now',date:td(),name:'Today',ex:[]}];view={t:'client',id:c.id,tab:'train',open:'now'};sv();R();pickS('now','',null);PQ='copenhagen';g('pq').value='copenhagen';pkf()}");pg.wait_for_timeout(400)
    shot(pg,f'after_{tag}_8_client_app_picker.png');chk(f'client {tag}: picker no overflow',ev(OVF)==0);ev("shClose()");chk(f'client {tag}: no errors',not errs,errs);ctx.close()
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h,tag in [(390,844,'mobile'),(1280,860,'desktop')]:
        run(b,'before','__fixtures__/coach-before-lib11.html',w,h,tag);run(b,'after','index.html',w,h,tag);client(b,w,h,tag)
    b.close()
sys.exit(chk.done())
