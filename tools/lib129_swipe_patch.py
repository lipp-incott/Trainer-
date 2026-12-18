#!/usr/bin/env python3
"""Library 1.2.9 candidate: make the (opt-in) swipe gestures consistent. Applies to the released 1.2.8 index.html.

Why swipes felt inconsistent in 1.2.8 (causes found in the code):
 1. A swipe was only judged when the finger lifted. Android Chrome sends touchcancel as soon as it starts any
    scroll, and the swipe was then thrown away: a swipe with a little vertical drift did nothing.
 2. Any touch that started on an icon or picture (every <svg>) was excluded, so swipes over buttons, avatars and
    cards with icons did nothing.
 3. Swipes slower than 0.8 s were ignored.
 4. On a live Workout tab only a thin header strip counted; the rest of the page (outside the exercise rows) did not.
 5. Exercise swipes only counted on the exercise title row, not on the rest of the area above the sets.
 6. While a set field had the keyboard open, every swipe was ignored.
What changes: the swipe is decided during the move (as soon as it is clearly horizontal: 50 px, at least 1.7x more
horizontal than vertical), icons no longer block it, no time limit, the whole client page counts except exercise
rows, calendars, charts and other controls with their own gestures; in the logging sheet everything above the set
rows counts; an open keyboard is closed first. Unchanged: off by default, the 24 px left edge (phone back gesture),
never from set fields, the rest timer, wheels, the exercise chip strip, video/[data-gesture="own"], dialogs, drags.
Usage: python3 tools/lib129_swipe_patch.py index.html   (then rebuild client/app.html)"""
import sys
P=sys.argv[1] if len(sys.argv)>1 else 'index.html'
s=open(P,encoding='utf-8').read()
i=s.find('let SW=null;const SWEDGE=24,SWMIN=60;');j=s.find('function swGo(',i)
if i<0 or j<0 or s.count('let SW=null;const SWEDGE=24,SWMIN=60;')!=1: sys.exit('1.2.8 swipe block not found')
NEW=r"""let SW=null;const SWEDGE=24,SWEDGER=12,SWMIN=50,SWRATIO=1.7;
const SWNO='input,textarea,select,video,audio,[contenteditable],[data-noswipe],[data-gesture="own"],#rb,.rbm,.wh,.exs,.dlgb,#cxo,.toast,nav';
function swZone(t){if(!pref.swipeOn)return null;if(document.querySelector('.dlgb')||g('cxo')||(typeof DG!='undefined'&&DG&&DG.on))return null;if(t.closest(SWNO))return null;
 const top=SH.at(-1);if(top){if(!top.contains(t))return null;if(XS&&top.querySelector('.sh.full .fxft')&&t.closest('.fxtop,.fxb')&&!t.closest('.fsets,.fsh,.fadr,.fxft'))return 'ex';return null}
 const app=g('app');if(!app||!app.contains(t))return null;if(['hub','home','cal'].includes(view.t)&&!window.PMODE)return t.closest('.cal,.chart,[draggable],.xr')?null:'top';if(view.t!='client'||!C())return null;
 if(t.closest('.xr,.addx,.cal,.chart,[draggable]'))return null;return 'tab'}
function swEval(p,end){const w=SW;if(!w)return;const dx=p.clientX-w.x,dy=p.clientY-w.y;if(Math.abs(dx)>=SWMIN&&Math.abs(dx)>=SWRATIO*Math.abs(dy)){SW=null;const a=document.activeElement;if(a&&/INPUT|TEXTAREA|SELECT/.test(a.tagName))a.blur();if(w.z=='top')swTop(dx<0?1:-1);else swGo(w.z,dx<0?1:-1);return}
 if(Math.abs(dy)>30&&Math.abs(dy)>Math.abs(dx))SW=null;else if(end)SW=null}
document.addEventListener('touchstart',e=>{SW=null;if(!pref.swipeOn||e.touches.length!==1)return;const p=e.touches[0];if(p.clientX<=SWEDGE||p.clientX>=innerWidth-SWEDGER)return;const z=swZone(e.target);if(z)SW={z,x:p.clientX,y:p.clientY,lx:p.clientX,ly:p.clientY}},{passive:true});
document.addEventListener('touchmove',e=>{if(!SW)return;if(e.touches.length!==1){SW=null;return}const p=e.touches[0];SW.lx=p.clientX;SW.ly=p.clientY;swEval(p,0)},{passive:true});
document.addEventListener('touchcancel',()=>{if(SW)swEval({clientX:SW.lx,clientY:SW.ly},1)},{passive:true});
document.addEventListener('touchend',e=>{if(!SW||!pref.swipeOn){SW=null;return}swEval(e.changedTouches[0],1)},{passive:true});
"""
NEW+=r"""const SWT=['hub','home','cal'];function swTop(d){const i=SWT.indexOf(view.t),n=i+d;if(i<0||n<0||n>=SWT.length)return;go(SWT[n]);const a=g('app');if(a){a.classList.remove('swl','swr');void a.offsetWidth;a.classList.add(d>0?'swl':'swr')}}
/* swipe down to close the top sheet or pop-up (same Settings switch) */
let SD=null;const SDNO='input,textarea,select,video,audio,[contenteditable],[data-noswipe],[data-gesture="own"],.wh,.exs,#rb,.fsets,.fadr,.dlgb,#cxo';
function sdTop(t,sh){for(let e=t;e&&e!==sh.parentNode;e=e.parentElement){if(e.scrollTop>0&&e.scrollHeight>e.clientHeight+1)return false}return true}
document.addEventListener('touchstart',e=>{SD=null;if(!pref.swipeOn||e.touches.length!==1||!SH.length||document.querySelector('.dlgb')||g('cxo'))return;const b=SH.at(-1),sh=b.querySelector('.sh'),t=e.target;if(!sh||!sh.contains(t)||t.closest(SDNO)||!sdTop(t,sh))return;const p=e.touches[0];SD={b,sh,x:p.clientX,y:p.clientY,ly:p.clientY,t:Date.now(),on:0}},{passive:true});
document.addEventListener('touchmove',e=>{const d=SD;if(!d)return;if(e.touches.length!==1){sdEnd(0);return}const p=e.touches[0],dy=p.clientY-d.y,dx=p.clientX-d.x;d.ly=p.clientY;if(!d.on){if(dy>10&&dy>1.5*Math.abs(dx)){d.on=1;SW=null;d.sh.style.transition='none'}else if(Math.abs(dx)>12||dy<-10){SD=null;return}}if(d.on)d.sh.style.transform='translateY('+Math.max(0,dy)+'px)'},{passive:true});
function sdEnd(ok){const d=SD;SD=null;if(!d||!d.on)return;const dy=d.ly-d.y,v=dy/Math.max(1,Date.now()-d.t);d.sh.style.transition='';d.sh.style.transform='';if(ok&&(dy>90||(dy>40&&v>.5))&&SH.at(-1)===d.b){const a=document.activeElement;if(a&&/INPUT|TEXTAREA|SELECT/.test(a.tagName))a.blur();shClose()}}
document.addEventListener('touchend',()=>sdEnd(1),{passive:true});document.addEventListener('touchcancel',()=>sdEnd(1),{passive:true});
"""
CSS='.bd,.sh,.sh .sb{overscroll-behavior:contain}.sh .hd2{touch-action:none}'
assert s.count('</style></head><body>')==1
s=s.replace('</style></head><body>',CSS+'</style></head><body>')
i=s.find('let SW=null;const SWEDGE=24,SWMIN=60;');j=s.find('function swGo(',i)
s=s[:i]+NEW+s[j:]
open(P,'w',encoding='utf-8').write(s);print('patched',P)
