"""1.5.1 set rows, in a real browser with touch input, together with the 1.6.0 thumbnails: the whole row opens the set menu by tap and by hold, reps, weight and Done keep their own action,
and completing sets quickly never replaces the buttons under the finger. Coach and client apps."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p20_common import *
chk=Checks()
SETUP="""()=>{const c=OWN();c.sessions=c.sessions.filter(s=>s.date!=td());delete c.prg;const X=n=>({n,s:'4',r:'5',w:'135',rpe:'',note:'',sl:[0,1,2,3].map(i=>({r:'5',w:'135',d:false}))});
 c.sessions.push({id:'t1',date:td(),name:'Rows',ex:[X('Deadlift'),X('Bench Press'),X('Leg Press')]});pref.rtOff=true;pref.rpeOff=true;sv();AXP.delete('t1');view={t:'client',id:c.id,tab:NT(c)?'train':'workout'};R()}"""
class Touch:
    def __init__(s,b):s.b=b
    def new_context(s,**k):return s.b.new_context(has_touch=True,is_mobile=True,**k)
def app(b,base,kind):
    T=lambda s:('K ' if kind=='coach' else 'C ')+s
    ctx,pg,errs=open_app(Touch(b),base,kind);cdp=ctx.new_cdp_session(pg);ev=pg.evaluate;w=pg.wait_for_timeout;ev(SEED);ev(SETUP);w(300)
    row=lambda j,k:pg.locator('.axw').nth(j).locator('.axs').nth(k);menu=lambda:ev("()=>!!g('cxo')");shut=lambda:(ev("()=>{ctxX();document.activeElement.blur()}"),w(250))
    done=lambda j:ev("j=>S_('t1').ex[j].sl.map(x=>+!!x.d).join('')",j);touch=lambda t,x=0,y=0:cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':x,'y':y}]})
    row(1,1).scroll_into_view_if_needed();mark=pg.locator('.axw .d3i').count()
    for nm,q in(('set number','.axn'),('previous value','.axp')):row(1,1).locator(q).tap();w(150);chk(T('1 a tap on the %s opens the set menu'%nm),menu() and ev("()=>SPX&&SPX.j==1&&SPX.k==1"));shut()
    bx=row(1,2).locator('.axp').bounding_box();x,y=bx['x']+bx['width']/2,bx['y']+bx['height']/2
    touch('touchStart',x,y);w(620);a=menu();touch('touchEnd');w(300);chk(T('2 holding the row opens the menu once, and letting go keeps it'),a and menu() and ev("()=>SPX.k==2&&document.querySelectorAll('#cxo').length==1"));shut()
    touch('touchStart',x,y);w(80);touch('touchMove',x,y-60);w(600);touch('touchEnd');w(200);chk(T('3 scrolling that starts on a row opens nothing'),not menu());row(1,1).scroll_into_view_if_needed()
    row(1,1).locator('input').nth(1).tap();w(200);chk(T('4 reps and weight are still for typing'),not menu() and ev("()=>document.activeElement.dataset.f")=='w');row(1,1).locator('input').nth(1).fill('140');shut()
    row(1,0).scroll_into_view_if_needed();ev("()=>{window._k=[...document.querySelectorAll('.axk')];window._t=document.querySelector('.axw .d3i');window._y=scrollY}")
    for k in(2,0,3,1):row(1,k).locator('.axk').tap()
    w(300);s=ev("()=>[_k.every((x,i)=>x.isConnected&&x===document.querySelectorAll('.axk')[i]),_t.isConnected,Math.abs(scrollY-_y)<2,_k.slice(4,8).map(x=>x.getAttribute('aria-pressed')).join()]")
    chk(T('5 four quick taps in any order: all logged, the buttons and the 3D thumbnail are the same elements, the page does not jump'),done(1)=='1111' and s==[True,True,True,'true,true,true,true'],[done(1),s])
    chk(T('6 the typed weight is stored, card and progress show the finished exercise'),ev("()=>S_('t1').ex[1].sl[1].w")=='140' and ev("()=>document.querySelectorAll('.axw')[1].classList.contains('dn')&&document.querySelector('.axpg b').textContent=='33%'"),ev("()=>document.querySelector('.axpg').textContent"))
    row(1,2).locator('.axk').tap();w(200);chk(T('7 a second tap takes one set back, the others stay'),done(1)=='1101' and ev("()=>_k[6].isConnected&&_k[6].getAttribute('aria-pressed')")=='false',done(1))
    h=ev("()=>{const a=document.querySelectorAll('.axw'),f=()=>[...document.querySelectorAll('.axw')].map(x=>x.outerHTML).join().replace(/ value=\"[^\"]*\"| style=\"[^\"]*\"/g,'');const x=f();R();return x===f()}");chk(T('8 the changed page is what a full redraw would show'),h)
    ev("()=>exS('t1',1)");w(350);r=pg.locator('.bd .fs').nth(0);r.locator('.fsb').tap();w(150);a=menu();shut();chk(T('9 the full logger: a tap on the set number opens the menu too'),a)
    ev("()=>{while(SH.length)shClose()}");w(350);d=pg.locator('.axw').nth(0).locator('.d3i');chk(T('10 the thumbnail of the approved Deadlift still has its own button above the rows'),d.count()==1 and mark>=1)
    chk(T('11 no errors on the page'),not errs,errs);ctx.close()
with sync_playwright() as p:
    s,base=serve();b=p.chromium.launch()
    for kind in('coach','client'):app(b,base,kind)
    b.close()
sys.exit(chk.done())
