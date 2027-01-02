"""Combined-release integration checks: the demonstration of the exercise page together with the logging sheet and the gestures,
in the real coach app (mocked Supabase, local files only). [1.6.0] The demonstration is the 3D figure in place; until 1.5.1 it was a clip player.
  - Exercise page opened from the logging sheet, swipes ON: touches on the figure change nothing else.
  - Phone Back with the figure running: closes only the top sheet and gives the graphics memory back.
  - Repeated open/play/leave rounds: one figure at a time, nothing left over; swipes still work afterwards.
  - Accessibility of the combined screen: the figure and its buttons have names, the sheet is a dialog.
  - Existing workout records and settings: watching, swiping and Back change nothing stored; a 1.2.7-shaped store boots unchanged."""
import sys,json
import datetime as _dt
sys.argv=sys.argv[:1]
from p121_backend import *
import p121_backend as H
def chk(n,c,i=''):
    H.ok&=bool(c);H.res.append(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:600]));print(H.res[-1],flush=True)
T=_dt.date.today().isoformat()
EXN=['Bodyweight Squat','Barbell Squat','Dumbbell Bench Press']
# 1.2.9: planned weight "0" is kept when the logging sheet opens (lib129_fixes_test F1), so the stored data must stay identical.
def seed():
    return {'clients':[{'id':'c1','name':'Ana Ruiz','goal':'','inj':'','nt':'','bw':[],'gd':3,'prg':None,'sessions':[
     {'id':'h1','date':'2026-11-02','name':'Old','fin':True,'ex':[{'n':'Barbell Squat','s':'2','r':'5','w':'135','sl':[{'r':'5','w':'135','d':True,'rpe':2},{'r':'5','w':'135','d':True}]}]},
     {'id':'s1','date':T,'name':'Legs','fin':False,'ex':[{'n':n,'s':'2','r':'8','w':'0','sl':[{'r':'8','w':'0','d':False} for _ in range(2)]} for n in EXN]}]}],'tpl':[]}
INIT="(()=>{window.__gl=[];const o=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...a){const x=o.call(this,t,...a);if(x&&/webgl/.test(t)&&this.closest&&!window.__gl.includes(x))window.__gl.push(x);return x}})()"
ACTIVE="()=>document.querySelectorAll('.d3[data-st=on] canvas').length"
LIVE="()=>window.__gl.filter(x=>!x.isContextLost()).length"
SWJS="""([sel,dx])=>{const el=document.querySelector(sel);if(!el)return 'missing';const r=el.getBoundingClientRect();
  const X0=r.left+r.width/2,Y0=r.top+Math.min(r.height/2,20);const mk=(x,y)=>new Touch({identifier:1,target:el,clientX:x,clientY:y});
  el.dispatchEvent(new TouchEvent('touchstart',{bubbles:true,cancelable:true,touches:[mk(X0,Y0)],changedTouches:[mk(X0,Y0)]}));
  el.dispatchEvent(new TouchEvent('touchmove',{bubbles:true,cancelable:true,touches:[mk(X0+dx/2,Y0)],changedTouches:[mk(X0+dx/2,Y0)]}));
  el.dispatchEvent(new TouchEvent('touchend',{bubbles:true,cancelable:true,touches:[],changedTouches:[mk(X0+dx,Y0)]}));return 'ok'}"""
STORED="()=>{const d=JSON.parse(localStorage.getItem('trainerlog1'));return JSON.stringify(d.clients.map(c=>c.sessions.map(s=>[s.id,s.fin,s.ex.map(e=>[e.n,e.s,e.r,e.w,e.sl])])))}"
with sync_playwright() as p:
    b=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--ignore-gpu-blocklist']);errs=[]
    def page(pref=None,db=None):
        ctx=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler);ctx.add_init_script(INIT)
        pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:d.accept());pg.goto(B+'index.html')
        pg.evaluate('([d,pf])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify(pf))}',[db or seed(),pref or {'mig1':1}]);pg.reload();pg.wait_for_timeout(1400)
        pg.evaluate("go('client','c1');setTab('workout')");pg.wait_for_timeout(300);return pg
    def lib(pg,n):
        pg.evaluate("n=>libS(n)",n);pg.wait_for_timeout(100)
    def play(pg):
        pg.wait_for_function("()=>D3&&(D3.st=='on'||D3.st=='err')",timeout=60000);pg.wait_for_timeout(150)
    sw=lambda pg,sel,dx:pg.evaluate(SWJS,[sel,dx])
    # ---------- swipes ON ----------
    S=page({'mig1':1,'swipeOn':1});before=S.evaluate(STORED)
    S.evaluate("xTap('s1',0)");S.wait_for_timeout(400);n_log=S.evaluate("SH.length");base_gl=S.evaluate(LIVE)
    lib(S,'Bodyweight Squat');x=S.evaluate("()=>{const d=document.querySelector('.d3pg .d3'),i=d&&d.querySelector('.d3p img');return[!!d,d&&d.dataset.st,!!i,SH.length]}")
    chk('I1 the exercise page opened from the logging sheet has the 3D demonstration in place, its picture first',x[0] and x[2] and x[1] in('undefined',None,'','load') and x[3]==n_log+1,[x,n_log])
    play(S);x=S.evaluate("()=>[D3.st,D3.demo.state.playing]");chk('I3 it starts without another tap: one figure, playing',S.evaluate(ACTIVE)==1 and x==['on',True] and S.evaluate(LIVE)==base_gl+1,[x,S.evaluate(LIVE),base_gl])
    x=S.evaluate("()=>{const c=D3.el.querySelector('canvas'),d=c.closest('[role=dialog]');return[c.getAttribute('aria-label'),[...D3.el.querySelectorAll('button')].every(b=>b.textContent.trim()||b.getAttribute('aria-label')),!!d&&d.getAttribute('aria-modal')=='true']}")
    chk('I2 accessibility: the figure names the exercise, every button has a name, the sheet is announced as a dialog',x[0].startswith('3D demonstration: Bodyweight Squat') and x[1:]==[True,True],x)
    sw(S,'.d3v canvas',-140);S.wait_for_timeout(400)
    chk('I5 GESTURE EXCLUSION: a swipe on the figure changes nothing else (same exercise, same sheet, still playing)',S.evaluate("XS.j")==0 and S.evaluate("SH.length")==n_log+1 and S.evaluate(ACTIVE)==1,[S.evaluate("XS.j"),S.evaluate("SH.length"),S.evaluate(ACTIVE)])
    sw(S,'.d3pg .d3v',-140);S.wait_for_timeout(400)
    chk('I6 GESTURE EXCLUSION: a swipe on its frame changes nothing',S.evaluate("XS.j")==0 and S.evaluate("SH.length")==n_log+1 and S.evaluate(ACTIVE)==1)
    # phone Back with a clip playing: closes only the detail sheet
    S.evaluate("history.back()");S.wait_for_timeout(700)
    chk('I7 PHONE BACK with the figure running: closes only the exercise page (logging sheet still open), gives the graphics memory back, stays in the app',S.evaluate("SH.length")==n_log and S.evaluate(ACTIVE)==0 and S.evaluate(LIVE)==base_gl and S.url.startswith(B+'index.html'),[S.evaluate("SH.length"),S.evaluate(ACTIVE),S.evaluate(LIVE),S.url])
    sw(S,'.sh.full .fxtr',-140);S.wait_for_timeout(600)
    chk('I8 after that, swipes in the logging sheet still work (next exercise)',S.evaluate("XS.j")==1,S.evaluate("XS.j"))
    # repeated screen navigation: open detail, play, leave by Back / close button / exercise change, many times
    for k in range(6):
        lib(S,EXN[k%3]);play(S)
        if k%2:S.evaluate("history.back()")
        else:S.evaluate("shClose()")
        S.wait_for_timeout(450)
    chk('I9 six open-play-leave rounds (phone Back and close button): no figure and no graphics memory left',S.evaluate(ACTIVE)==0 and S.evaluate(LIVE)==base_gl and S.evaluate("SH.length")==n_log,[S.evaluate(ACTIVE),S.evaluate(LIVE),S.evaluate("SH.length")])
    lib(S,'Barbell Squat');play(S)
    chk('I10 opened again after that: exactly one figure',S.evaluate(ACTIVE)==1 and S.evaluate(LIVE)==base_gl+1,[S.evaluate(ACTIVE),S.evaluate(LIVE)])
    S.evaluate("while(SH.length)shClose()");S.wait_for_timeout(500)
    chk('I11 closing every sheet leaves no figure',S.evaluate(ACTIVE)==0 and S.evaluate(LIVE)==base_gl,[S.evaluate(ACTIVE),S.evaluate(LIVE)])
    S.evaluate("setTab('overview')");S.wait_for_timeout(200);lib(S,'Bodyweight Squat');play(S);S.evaluate("shClose()");S.wait_for_timeout(400)
    sw(S,'.pfh',-140);S.wait_for_timeout(400)
    chk('I12 client-page tab swipe still works after the player was used and closed',S.evaluate("curTab(C())")=='workout',S.evaluate("curTab(C())"))
    after=S.evaluate(STORED)
    chk('I13 EXISTING RECORDS: watching, swiping and Back changed nothing in the stored workouts (old finished session and the open one)',after==before,[before,after])
    st=S.evaluate("JSON.parse(localStorage.getItem('trainerlog1'))")
    chk('I14 device-only settings (swipe switch) are not written into the stored workout data',not any(k in json.dumps(st) for k in ('swipeOn','d3')))
    # ---------- a 1.2.7-shaped store boots unchanged ----------
    db=seed();E=page({'mig1':1});s127=json.dumps(db['clients'][0]['sessions'],sort_keys=True)
    chk('I15 a 1.2.7 store opens in the combined 1.2.8 app with every session, exercise and set unchanged',json.dumps(E.evaluate("JSON.parse(localStorage.getItem('trainerlog1')).clients[0].sessions"),sort_keys=True)==s127)
    chk('I16 defaults on a 1.2.7 device: swipes on (1.2.9 default), nothing 3D loads before an exercise is opened',E.evaluate("swOn()") and E.evaluate("()=>D3===null&&!window.TLDemo3D"))
    chk('I17 no JavaScript errors in any run',not errs,errs[:5])
    b.close()
print('%d checks: %d failed'%(len(H.res),sum(1 for r in H.res if r.startswith('FAIL'))))
print('ALL PASSED' if H.ok else 'NOT ALL PASSED');sys.exit(0 if H.ok else 1)
