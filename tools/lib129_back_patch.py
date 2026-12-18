"""Library 1.2.9 candidate: one-thumb Back swipes (applies after lib129_swipe_patch.py).

Both live behind the same Settings > Workout gestures switch (off by default):
1. Coach app: swiping right on a client's first tab goes Back (to the client list
   or wherever the client was opened from). Only when there is somewhere to go back to.
2. iPhone home-screen app (navigator.standalone, which has no system Back gesture):
   a swipe right that starts at the left screen edge acts as Back (closes the top
   sheet/pop-up first, like the phone Back button). Browsers and Android keep their
   own edge/Back gestures, so this is not enabled there (no double Back).
Usage: python tools/lib129_back_patch.py index.html
"""
import sys
p=sys.argv[1];s=open(p,encoding='utf-8').read()
def R(a,b):
    global s
    assert s.count(a)==1,('not exactly once',a[:60]);s=s.replace(a,b)
R("if(p.clientX<=SWEDGE||p.clientX>=innerWidth-SWEDGER)return;const z=swZone(e.target);",
  "if(p.clientX<=SWEDGE&&swEdgeBack()&&!g('cxo')&&!(typeof DG!='undefined'&&DG&&DG.on)&&hbWant()){SW={z:'back',x:p.clientX,y:p.clientY,lx:p.clientX,ly:p.clientY};return}if(p.clientX<=SWEDGE||p.clientX>=innerWidth-SWEDGER)return;const z=swZone(e.target);")
R("if(w.z=='top')swTop(dx<0?1:-1);else swGo(w.z,dx<0?1:-1);return}",
  "if(w.z=='back'){if(dx>0)goBack();return}if(w.z=='top')swTop(dx<0?1:-1);else swGo(w.z,dx<0?1:-1);return}")
R("const c=C();if(!c)return;const T=tabsFor(c).map(x=>x[0]),i=T.indexOf(curTab(c)),n=i+d;if(i<0||n<0||n>=T.length)return;",
  "const c=C();if(!c)return;const T=tabsFor(c).map(x=>x[0]),i=T.indexOf(curTab(c)),n=i+d;if(i==0&&n<0&&!window.PMODE&&HS.length){goBack();return}if(i<0||n<0||n>=T.length)return;")
R("const SWT=['hub','home','cal'];",
  "function swEdgeBack(){return navigator.standalone===true}\nconst SWT=['hub','home','cal'];")
open(p,'w',encoding='utf-8').write(s);print('lib129 back patch applied')
