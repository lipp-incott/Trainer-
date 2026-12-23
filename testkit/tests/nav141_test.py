"""1.4.1 navigation hotfix: the bottom bar stays at the bottom of the screen while the page scrolls, bounces, opens sheets and redraws.
Both apps, touch scrolling in Chromium at iPhone size, invented data, no cloud. Not covered here: iOS Safari's own toolbar and keyboard (real iPhone)."""
import re
from p20_common import *
chk=Checks();srv,B=serve()
DATA=re.search(r'DATA="""(.*?)"""',(HERE/'axis140_test.py').read_text(encoding='utf-8'),re.S).group(1)
BAR="(()=>{const r=g('dock').getBoundingClientRect(),h=document.querySelector('header').getBoundingClientRect();return {gap:Math.abs(r.bottom-innerHeight),doc:document.documentElement.scrollTop,y:scrollY,head:h.height?h.top:0}})()"
with sync_playwright() as p:
    exe=os.environ.get('TL_CHROMIUM');b=p.chromium.launch(**({'executable_path':exe} if exe else {}))
    for who in ['coach','client','coached']:
        K=who+' ';ctx,pg,errs=open_app(b,B,who);ev=pg.evaluate;W=pg.wait_for_timeout;ev(DATA);W(300)
        cd=ctx.new_cdp_session(pg);cd.send('Emulation.setTouchEmulationEnabled',{'enabled':True})
        def drag(y0,y1,n=12):
            out=[];T=lambda t,y=None:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if y is None else [{'x':195,'y':y}]})
            T('touchStart',y0)
            for i in range(1,n+1):T('touchMove',y0+(y1-y0)*i/n);W(16);out.append(ev(BAR))
            T('touchEnd');W(250);out.append(ev(BAR));return out
        still=lambda R:all(x['gap']<1 and x['doc']==0 and abs(x['head'])<1 for x in R)
        pages=[('Today',"go('hub')"),('Clients',"go('home')"),('Programs',"go('prg')"),('Library',"go('lib')"),('More',"go('more')"),('client Overview',"go('client','c1');setTab('overview')"),('client Progress',"setTab('body')")] if who=='coach' else [(t,"setTab('%s')"%t) for t in ['home','train','log','body','prof']]
        for n,(name,js) in enumerate(pages):
            ev(js);ev('scrollTo(0,0)');W(200);A=drag(650,150);Z=drag(650,150)+drag(650,150)+drag(650,150);U=drag(200,700)
            room=ev('document.body.scrollHeight-document.body.clientHeight')
            chk(K+name+': the bar stays at the bottom while scrolling and past the end',still(A+Z+U) and (room<60 or A[-1]['y']>50),[room,A[-1],Z[-1],U[-1]])
            if n==0:
                ev('scrollTo(0,0)');U=drag(200,700);chk(K+'pulling down at the top leaves the bar in place',still(U) and U[-1]['y']==0,U[-1])
                ev('scrollTo(0,1e7)');W(100);r=ev("(()=>{const e=[...document.querySelectorAll('#app *')].filter(e=>e.offsetHeight&&getComputedStyle(e).position!='fixed');return [Math.max(...e.map(x=>x.getBoundingClientRect().bottom)),g('dock').getBoundingClientRect().top]})()")
                chk(K+'the end of the page clears the bar',r[0]<=r[1],r)
                ev('scrollTo(0,220)');y=ev('scrollY');ev("sheet('Test',()=>'<input id=zz>')");W(350);ev("g('zz').focus()");s=ev(BAR);ev('shClose()');W(500);e=ev(BAR)
                chk(K+'a sheet with a text field opens and closes without moving the page or the bar',y>0 and still([s,e]) and e['y']==y,[y,s,e])
                ev('R()');chk(K+'a redraw keeps the scroll position',ev('scrollY')==y,ev('scrollY'))
        for w,h in [(320,568),(430,932),(844,390)]:
            pg.set_viewport_size({'width':w,'height':h});W(200);chk(K+'%dx%d: bar at the bottom, no sideways scroll'%(w,h),still([ev(BAR)]) and ev('document.body.scrollWidth<=innerWidth'),ev(BAR))
        chk(K+'no page errors',not errs,errs);ctx.close()
    b.close()
raise SystemExit(chk.done())
