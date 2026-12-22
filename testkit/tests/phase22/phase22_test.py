"""Phase 22 test scaffolding (mobile UX). Runs the REAL app with mocked Supabase and the network guard, like the other suites.

Two kinds of checks:
  INV  invariants that must pass on Library 1.2.7 today AND after every Phase 22 slice
       (no page errors, sync code byte-identical to the pinned 1.2.7 fingerprint, stored data after a scripted workout
        identical to the pinned 1.2.7 result).
  ACC  Phase 22 acceptance checks (prototype/phase22/IMPLEMENTATION-PLAN.md). Before a package is built they are
       reported as PENDING and do not fail the run. Set TL_P22=A,B,C (the tracks that are built) to make them binding.

  python tests/phase22/phase22_test.py                  (TL_ROOT = folder with index.html, client/index.html, client/app.html)
  python tests/phase22/phase22_test.py --pin            re-pin the INV fixtures from the app under test (only on a reviewed 1.2.7/1.2.8 build)
Options: TL_P22_BUILD=coach|client (default coach), TL_CHROMIUM=<path to chromium> if Playwright's own browser is missing."""
import sys,os,json,re,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent));sys.path.insert(0,str(HERE))
PIN='--pin' in sys.argv;sys.argv=sys.argv[:1]
from p121_backend import *          # mocked Supabase (handler), local server (B), sync_playwright, ROOT; imports the network guard
import p121_backend as H
from datetime import date
FIX=HERE/'fixtures';FIX.mkdir(exist_ok=True)
BUILT=set(x.strip().upper() for x in os.environ.get('TL_P22','').split(',') if x.strip())
APP='client/app.html' if os.environ.get('TL_P22_BUILD')=='client' else 'index.html'
res=[];bad=0;pend=0
def chk(kind,track,name,cond,info=''):
    global bad,pend
    binding=kind=='INV' or track in BUILT
    st='PASS' if cond else ('FAIL' if binding else 'PENDING')
    if st=='FAIL':bad+=1
    if st=='PENDING':pend+=1
    line='%s %s%s %s'%(st,kind,('/'+track if track else ''),name)+('' if cond else '  -> '+str(info)[:500])
    res.append(line);print(line,flush=True)
T=date.today().isoformat()
EX=[('Barbell Bench Press - Medium Grip','135'),('Pendlay Row','115'),('Dumbbell Romanian Deadlift','50')]
def seed(nsets=3):
    return {'clients':[{'id':'c1','name':'Maya Chen','goal':'','inj':'','nt':'','bw':[],'gd':3,'prg':None,'sessions':[
     {'id':'s1','date':T,'name':'Push','fin':False,'ex':[{'n':n,'s':str(nsets),'r':'8','w':w,'sl':[{'r':'8','w':w,'d':False} for _ in range(nsets)]} for n,w in EX]}]}],'tpl':[]}
# ---------- sync fingerprint: every clg*/im*/sb* definition, hashed as text ----------
SYNC=re.compile(r'^(?:async\s+)?(?:function\s+((?:clg|im|sb)[A-Za-z0-9_]*)\s*\(|(?:const|let)\s+((?:clg|im|sb|CLG)[A-Za-z0-9_]*)\s*=)',re.M)
def sync_fp(src):
    starts=[m.start() for m in re.finditer(r'^(?:async\s+function|function|const|let|/\*)',src,re.M)]+[len(src)]
    out={}
    for m in SYNC.finditer(src):
        n=m.group(1) or m.group(2);i=m.start();j=next(x for x in starts if x>i)
        out.setdefault(n,[]).append(hashlib.sha256(src[i:j].encode()).hexdigest()[:16])
    return out
# ---------- stored-data normaliser (drops clock values only) ----------
def norm(o):
    if isinstance(o,dict):return {k:('<t>' if (isinstance(v,(int,float)) and v>1e12) or (isinstance(v,str) and re.match(r'^\d{4}-\d\d-\d\dT\d\d:\d\d',v)) else norm(v)) for k,v in o.items()}
    if isinstance(o,list):return [norm(x) for x in o]
    return o
WL_INIT="""(()=>{window.__wl=[];window.__vis='visible';Object.defineProperty(document,'visibilityState',{get:()=>window.__vis,configurable:true});
 const mk=()=>{const l=new EventTarget();l.released=false;l.release=async()=>{if(!l.released){l.released=true;window.__wl.push('release');l.dispatchEvent(new Event('release'))}};return l};
 try{Object.defineProperty(navigator,'wakeLock',{configurable:true,value:{request:async()=>{window.__wl.push('request');const l=mk();window.__cur=l;return l}}})}catch(e){}})()"""
with sync_playwright() as p:
    exe=os.environ.get('TL_CHROMIUM')
    b=p.chromium.launch(**({'executable_path':exe} if exe else {}));errs=[]
    def page(w=390,h=844,db=None,pref=None):
        ctx=b.new_context(viewport={'width':w,'height':h},has_touch=True,is_mobile=True);ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler);ctx.add_init_script(WL_INIT)
        pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:d.accept());pg.goto(B+APP)
        pg.evaluate('([d,pf])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify(pf))}',[db or seed(),pref or {'mig1':1}]);pg.reload();pg.wait_for_timeout(900)
        pg.evaluate("go('client','c1');setTab('workout')");pg.wait_for_timeout(300);return pg
    vis=lambda pg,sel:pg.evaluate("""s=>{const e=document.querySelector(s);if(!e)return false;const a=e.getBoundingClientRect();return a.width>0&&a.top>=0&&a.bottom<=innerHeight}""",sel)
    # ================= INV: scripted workout, stored data, sync fingerprint =================
    A=page()
    src=(ROOT/APP).read_text(encoding='utf-8');fp=sync_fp(src);ff=FIX/'sync_fingerprint.json'
    if PIN:ff.write_text(json.dumps(fp,indent=1,sort_keys=True),encoding='utf-8')
    pinned=json.loads(ff.read_text(encoding='utf-8')) if ff.exists() else None
    diff=None if pinned is None else {k:(pinned.get(k),fp.get(k)) for k in set(pinned)|set(fp) if pinned.get(k)!=fp.get(k)}
    chk('INV','','sync code (%d clg*/im*/sb* definitions) is byte-identical to the pinned reviewed fingerprint (1.2.7 + PR 34 data safety)'%len(fp),pinned is not None and not diff,diff if pinned else 'no fixture; run with --pin on the reviewed release')
    for j in range(3):
        A.evaluate("j=>xTap('s1',j)",j);A.wait_for_timeout(400)
        for k in range(3):
            ins=A.locator('.sh.full .fsets .fs').nth(k).locator('input')
            ins.nth(0).fill(str(8+k));ins.nth(1).fill(str(int(EX[j][1])+5*k))
            A.locator('.sh.full button',has_text=re.compile(r'^Log Set')).first.click();A.wait_for_timeout(250)
            rir=A.locator('#rb .rir button')
            if rir.count():rir.nth(k%5).click();A.wait_for_timeout(150)
        A.evaluate("shClose()");A.wait_for_timeout(250)
    A.evaluate("while(SH.length)shClose();rtHide()");A.wait_for_timeout(300)
    A.locator('button',has_text='Finish workout').first.click();A.wait_for_timeout(500)
    for t in ['Finish anyway']:                       # Phase 22 A2 sheet never appears here: every set is done
        if A.locator('button',has_text=t).count():A.locator('button',has_text=t).first.click()
    A.evaluate("while(SH.length)shClose()");A.wait_for_timeout(300)
    st=norm(A.evaluate("JSON.parse(localStorage.getItem('trainerlog1'))"))
    # the scripted workout is logged today: its calendar date is stored as <today> so the pinned result does not expire
    # (it was pinned on 2026-12-18 and failed on every later day; everything else is compared exactly)
    today=A.evaluate("td()");st=json.loads(json.dumps(st).replace('"date": "%s"'%today,'"date": "<today>"'))
    sf=FIX/'scripted_workout_store.json'
    if PIN:sf.write_text(json.dumps(st,indent=1,sort_keys=True),encoding='utf-8')
    exp=json.loads(sf.read_text(encoding='utf-8')) if sf.exists() else None
    chk('INV','','stored data after the scripted workout (3 exercises x 3 sets, edits, RIR) equals the pinned 1.2.7 result',exp is not None and st==exp,'differs' if exp else 'no fixture; run with --pin')
    s1=st['clients'][0]['sessions'][0]
    chk('INV','','the scripted workout really happened (9 sets done, finished)',s1.get('fin') is True and sum(x.get('d') is True for e in s1['ex'] for x in e['sl'])==9,s1)
    # ================= ACC Track A =================
    P=page()
    P.evaluate("xTap('s1',0)");P.wait_for_timeout(400)
    P.locator('.sh.full button',has_text=re.compile(r'^Log Set')).first.click();P.wait_for_timeout(400)
    rb_in_sheet=P.evaluate("(()=>{const r=document.getElementById('rb');return !!(r&&r.closest('.sh.full')&&getComputedStyle(r).position!=='fixed')})()")
    chk('ACC','A','A1 rest bar is docked inside the logging sheet (not a fixed overlay)',rb_in_sheet)
    nxt=P.locator('.sh.full .fsets .fs').nth(1).locator('input')
    chk('ACC','A','A1 during rest the next set reps+weight are visible and not covered',vis(P,'.sh.full .fsets .fs:nth-child(2) input') and P.evaluate("""(()=>{const i=document.querySelectorAll('.sh.full .fsets .fs')[1].querySelector('input').getBoundingClientRect();const t=document.elementFromPoint(i.left+i.width/2,i.top+i.height/2);return !!(t&&t.tagName==='INPUT')})()"""))
    txt=P.evaluate("(document.getElementById('rb')||{}).innerText||''")
    chk('ACC','A','A3 the per-set prompt says RIR and has no off switch',('RIR' in txt) and not re.search(r'turn off|RPE',txt,re.I),txt[:200])
    nxt.nth(0).fill('7');P.wait_for_timeout(100)
    P.locator('.sh.full .fsets .fs').nth(0).locator('input').nth(0).fill('11');P.wait_for_timeout(100)
    chk('ACC','A','review fix 1: editing a logged set saves it (stored value updated)',P.evaluate("S_('s1').ex[0].sl[0].r")=='11')
    P.locator('.sh.full .fsets .fs').nth(1).locator('input').nth(0).focus()   # focus, not click: on 1.2.7 the rest card covers this row (M1)
    P.evaluate("window.__el=document.activeElement");P.evaluate("toast('Background message','err');R()");P.wait_for_timeout(300)
    chk('ACC','A','review fix 3: a background render does not take focus from the set being typed',P.evaluate("document.activeElement===window.__el"))
    P.evaluate("document.querySelectorAll('.toast').forEach(t=>t.remove())")   # the person dismisses it (from 22B error toasts stay until tapped)
    P.evaluate("while(SH.length)shClose();rtHide()");P.wait_for_timeout(300)
    wt=P.evaluate("(document.getElementById('app')||document.body).innerText")
    chk('ACC','A','A4 workout progress shows exercises and sets separately',bool(re.search(r'\d+ of 3 exercises',wt)),re.findall(r'.{0,30}\d+/\d+.{0,30}',wt)[:3])
    P.locator('button',has_text='Finish workout').first.click();P.wait_for_timeout(500)
    btns=P.evaluate("[...document.querySelectorAll('.sh button')].map(b=>b.innerText.trim())")
    chk('ACC','A','A2 Finish with unfinished exercises offers Keep logging / Remove empty exercises / Finish anyway',all(any(t in x for x in btns) for t in ['Keep logging','Remove empty exercises','Finish anyway']),btns[:8])
    chk('ACC','A','A2 the workout is not finished until a choice is made',P.evaluate("!S_('s1').fin"))
    W=page();W.evaluate("window.__wl=[]");W.evaluate("setTab('workout')");W.wait_for_timeout(400)
    held=lambda pg:pg.evaluate("!!(window.__cur&&!window.__cur.released)")
    chk('ACC','A','A5 keep-screen-on is held on the live Workout tab',held(W),W.evaluate("window.__wl"))
    W.evaluate("setTab('progress')");W.wait_for_timeout(300)
    chk('ACC','A','A5 released on another tab',not held(W) and 'release' in W.evaluate("window.__wl"),W.evaluate("window.__wl"))
    W.evaluate("window.__wl=[];setTab('workout')");W.wait_for_timeout(300)
    W.evaluate("window.__vis='hidden';document.dispatchEvent(new Event('visibilitychange'))");W.wait_for_timeout(200)
    hid=held(W)
    W.evaluate("window.__vis='visible';document.dispatchEvent(new Event('visibilitychange'))");W.wait_for_timeout(300)
    chk('ACC','A','A5 released when the app is hidden and asked for again on return',(not hid) and held(W) and W.evaluate("window.__wl").count('request')==2,W.evaluate("window.__wl"))
    W.evaluate("window.__cur.release()");W.wait_for_timeout(100)   # the system drops the lock (e.g. low battery)
    W.evaluate("R()");W.wait_for_timeout(300)
    chk('ACC','A','A5 a lock dropped by the system is asked for again at the next redraw',held(W))
    W.evaluate("window.__wl=[];for(let i=0;i<5;i++)R()");W.wait_for_timeout(300)
    chk('ACC','A','A5 repeated redraws never ask twice while held',W.evaluate("window.__wl").count('request')==0 and held(W),W.evaluate("window.__wl"))
    W.evaluate("wakeSet(0)");W.wait_for_timeout(200)
    off=(not held(W)) and W.evaluate("pref.wakeOff===1&&JSON.parse(localStorage.getItem('tlp')).wakeOff===1")
    W.evaluate("window.__wl=[];R()");W.wait_for_timeout(200)
    chk('ACC','A','A5 the Settings switch turns it off (saved on the device, nothing requested)',off and W.evaluate("window.__wl").count('request')==0,W.evaluate("window.__wl"))
    W.evaluate("wakeSet(1)");W.wait_for_timeout(200)
    W.evaluate("S_('s1').fin=true;sv();R()");W.wait_for_timeout(300)
    chk('ACC','A','A5 released once the workout is finished',not held(W))
    # A2: each choice does what it says
    for choice in ['fq-keep','fq-rm','fq-any']:
        F=page();F.evaluate("xTap('s1',0)");F.wait_for_timeout(300)
        F.locator('.sh.full button',has_text=re.compile(r'^Log Set')).first.click();F.wait_for_timeout(200)
        F.evaluate("while(SH.length)shClose();rtHide()");F.wait_for_timeout(300)
        F.locator('button',has_text='Finish workout').first.click();F.wait_for_timeout(400)
        F.click('#'+choice);F.wait_for_timeout(500)
        r=F.evaluate("JSON.parse(localStorage.getItem('trainerlog1')).clients[0].sessions[0]")
        names=[e['n'] for e in r['ex']]
        if choice=='fq-keep':chk('ACC','A','A2 Keep logging goes back and changes nothing',not r.get('fin') and len(names)==3 and F.evaluate("SH.length")==0,(r.get('fin'),names))
        if choice=='fq-rm':chk('ACC','A','A2 Remove empty exercises drops only exercises with no logged set, then finishes',r.get('fin') is True and names==[EX[0][0]] and r['ex'][0]['sl'][0].get('d') is True,(r.get('fin'),names))
        if choice=='fq-any':chk('ACC','A','A2 Finish anyway keeps every exercise and finishes',r.get('fin') is True and len(names)==3,(r.get('fin'),names))
    F=page();F.locator('button',has_text='Finish workout').first.click();F.wait_for_timeout(400)
    chk('ACC','A','A2 with every exercise empty, Remove empty is disabled (it would leave an empty workout)',F.evaluate("!!(g('fq-rm')&&g('fq-rm').disabled)"))
    # A2 edge cases (ChatGPT review of 22A): warm-up-only and empty-set exercises
    def wsess(ex):
        d=seed();d['clients'][0]['sessions'][0]['ex']=ex;return d
    WU=lambda d:{'r':'5','w':'45','d':d,'wu':True}
    WK=lambda d:{'r':'8','w':'135','d':d}
    def fin_open(d):
        F=page(db=d);F.locator('button',has_text='Finish workout').first.click();F.wait_for_timeout(400);return F
    def stored(F):return F.evaluate("JSON.parse(localStorage.getItem('trainerlog1')).clients[0].sessions[0]")
    F=fin_open(wsess([{'n':n,'s':'3','r':'8','w':w,'sl':[WU(True),WK(False),WK(False)]} for n,w in EX]))
    txt=F.evaluate("(SH.at(-1)||{innerText:''}).innerText")
    chk('ACC','A','A2 only warm-ups done everywhere: Finish asks first (says warm-ups only) and nothing is finished',F.evaluate("SH.length")==1 and 'warm-up' in txt and not stored(F).get('fin'),txt[:200])
    chk('ACC','A','A2 warm-up-only exercises are not "empty": Remove empty is disabled',F.evaluate("!!(g('fq-rm')&&g('fq-rm').disabled)"))
    F.click('#fq-any');F.wait_for_timeout(500);r=stored(F)
    chk('ACC','A','A2 Finish anyway with warm-ups only keeps every exercise and every warm-up',r.get('fin') is True and len(r['ex'])==3 and all(e['sl'][0].get('d') is True and e['sl'][0].get('wu') is True for e in r['ex']),r['ex'][0]['sl'])
    F=fin_open(wsess([{'n':EX[0][0],'s':'2','r':'8','w':'135','sl':[WU(True),WK(False),WK(False)]},{'n':EX[1][0],'s':'2','r':'8','w':'115','sl':[WU(False),WK(False)]},{'n':EX[2][0],'s':'1','r':'8','w':'50','sl':[WK(True)]}]))
    F.click('#fq-rm');F.wait_for_timeout(500);r=stored(F)
    chk('ACC','A','A2 mixed: Remove empty drops only the exercise with nothing logged; the warm-up-only one and its warm-up are kept',r.get('fin') is True and [e['n'] for e in r['ex']]==[EX[0][0],EX[2][0]] and r['ex'][0]['sl'][0].get('d') is True,[e['n'] for e in r['ex']])
    F=fin_open(wsess([{'n':EX[0][0],'s':'1','r':'8','w':'135','sl':[WK(True)]},{'n':EX[1][0],'s':'0','r':'8','w':'115','sl':[]}]))
    chk('ACC','A','A2 an exercise with no sets at all counts as empty: Finish asks first',F.evaluate("SH.length")==1 and F.evaluate("!g('fq-rm').disabled") and not stored(F).get('fin'))
    F.click('#fq-rm');F.wait_for_timeout(500);r=stored(F)
    chk('ACC','A','A2 Remove empty drops the set-less exercise and keeps the logged one',r.get('fin') is True and [e['n'] for e in r['ex']]==[EX[0][0]],[e['n'] for e in r['ex']])
    F=fin_open(wsess([{'n':n,'s':'1','r':'8','w':w,'sl':[WU(True),WK(True)]} for n,w in EX]))
    chk('ACC','A','A2 everything done (warm-ups too): no question, the workout finishes as in 1.2.7',stored(F).get('fin') is True)
    F=fin_open(wsess([{'n':EX[0][0],'s':'1','r':'8','w':'135','sl':[WK(True)]},{'n':EX[1][0],'s':'0','r':'8','w':'115','sl':[WU(True),WU(False)]}]))
    chk('ACC','A','A2 a warm-up-only exercise with a warm-up left: Finish asks first',F.evaluate("SH.length")==1 and not stored(F).get('fin'))
    # A1 at the plan's screen sizes: after Log Set the next set, the time and Skip are all on screen and uncovered
    COV="""s=>{const e=document.querySelector(s);if(!e)return 'missing';const a=e.getBoundingClientRect();if(!(a.width>0&&a.top>=0&&a.bottom<=innerHeight))return 'offscreen '+Math.round(a.top)+'..'+Math.round(a.bottom);const t=document.elementFromPoint(a.left+a.width/2,a.top+a.height/2);return t&&(t===e||e.contains(t))?'ok':'covered by '+(t&&(t.className||t.tagName))}"""
    for w,h in [(390,844),(375,667),(320,568),(844,390)]:
        V=page(w,h);V.evaluate("xTap('s1',0)");V.wait_for_timeout(400)
        V.locator('.sh.full button',has_text=re.compile(r'^Log Set')).first.click();V.wait_for_timeout(600)
        rv=V.evaluate(COV,'#rb .rir button.r2')
        chk('ACC','A','A1 at %dx%d after Log Set the RIR buttons are on screen and uncovered'%(w,h),rv=='ok',rv)
        V.evaluate("rateSet('2')");V.wait_for_timeout(400)    # not a Playwright click: that would scroll the sheet for us
        out={k:V.evaluate(COV,sel) for k,sel in [('next reps','.sh.full .fsets .fs:nth-child(2) input'),('next weight','.sh.full .fsets .fs:nth-child(2) .fin:nth-child(2) input'),('time','#rbn'),('Skip','#rb .rbb .p'),('Log Set','.sh.full .fxft .fxr1 .p')]}
        chk('ACC','A','A1 at %dx%d after Log Set + RIR: next set, rest time, Skip and Log Set all visible'%(w,h),all(v=='ok' for v in out.values()),out)
        chk('ACC','A','A1 at %dx%d the top-bar mini timer shows the rest time'%(w,h),V.evaluate("(()=>{const m=document.querySelector('.sh.rbon .rbm');return !!(m&&m.offsetWidth&&/\\d:\\d\\d/.test(m.innerText))})()"))
    V=page();V.evaluate("xTap('s1',0)");V.wait_for_timeout(300)
    V.locator('.sh.full button',has_text=re.compile(r'^Log Set')).first.click();V.wait_for_timeout(400)
    V.evaluate("exNav(1)");V.wait_for_timeout(300)
    chk('ACC','A','A1 the rest bar stays docked after moving to the next exercise',V.evaluate("!!(document.getElementById('rb').closest('.sh.full')&&RT)"))
    V.evaluate("shClose()");V.wait_for_timeout(400)
    chk('ACC','A','A1 closing the logging sheet during rest keeps the timer as the 1.2.7 floating bar',V.evaluate("(()=>{const r=document.getElementById('rb');return !!(RT&&r.parentNode===document.body&&getComputedStyle(r).position==='fixed'&&r.classList.contains('on'))})()"))
    # review fix 3: a background redraw of the logging sheet waits while a set field is being typed in
    K=page();K.evaluate("xTap('s1',1)");K.wait_for_timeout(300)
    K.locator('.sh.full .fsets .fs').nth(1).locator('input').nth(0).click();K.wait_for_timeout(200);K.keyboard.type('12');K.wait_for_timeout(100)
    K.evaluate("window.__el=document.activeElement;shR();R()");K.wait_for_timeout(200)
    kept=K.evaluate("document.activeElement===window.__el&&window.__el.isConnected")
    K.keyboard.type('5');K.wait_for_timeout(100)
    chk('ACC','A','review fix 3: a background shR()+R() keeps the field, the keyboard and the typed text',kept and K.evaluate("S_('s1').ex[1].sl[1].r")=='125',K.evaluate("S_('s1').ex[1].sl[1].r"))
    K.evaluate("document.activeElement.blur()");K.wait_for_timeout(200)
    chk('ACC','A','review fix 3: the waiting redraw runs when the field is left',not K.evaluate("P22PD"))
    K.locator('.sh.full .fsets .fs').nth(2).locator('input').nth(0).click();K.wait_for_timeout(100)
    K.evaluate("window.__el=document.activeElement;S_('s1').ex[1].sl[2].w='999';sv();shR()");K.wait_for_timeout(200)
    chk('ACC','A','review fix 3: if the open workout itself changed, the sheet redraws at once (no stale copy)',K.evaluate("[...document.querySelectorAll('.sh.full .fsets .fs')][2].querySelectorAll('input')[1].value")=='999')
    # A3 and A5 controls in Settings and More
    St=page();St.evaluate("openSet()");St.wait_for_timeout(400)
    stx=St.evaluate("document.querySelector('.sh').innerText")
    chk('ACC','A','A3/A5 Settings has a Workout group with Keep screen on and RIR question switches',all(t.lower() in stx.lower() for t in ['Workout','Keep screen on','RIR question']),stx[:300])
    St.evaluate("rpeSetS(0)");St.wait_for_timeout(200)
    chk('ACC','A','A3 the Settings RIR switch uses the existing pref.rpeOff key',St.evaluate("pref.rpeOff===1"))
    St.evaluate("rpeSetS(1)");St.wait_for_timeout(200)
    St.evaluate("while(SH.length)shClose();moreX('s1',0)");St.wait_for_timeout(300)
    mtx=St.evaluate("SH.at(-1).innerText")
    chk('ACC','A','A3 More still has the RIR on/off switch',('Turn off RIR' in mtx) and 'RPE' not in mtx,mtx[:300])
    # ================= ACC Track A on the generated client app (client/app.html) =================
    sc=sess('client@x.com')
    def cpage(w=390,h=844):
        ctx=b.new_context(viewport={'width':w,'height':h},has_touch=True,is_mobile=True);ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler);ctx.add_init_script(WL_INIT)
        pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append('client: '+str(e)));pg.on('dialog',lambda d:d.accept());pg.goto(B+'client/app.html')
        pg.evaluate("([s])=>{localStorage.clear();localStorage.setItem('tlc_sb',JSON.stringify({at:s.access_token,rt:s.refresh_token,exp:Date.now()+3600000,uid:'uid-2',email:'client@x.com'}));localStorage.setItem('tlc_link',JSON.stringify({id:'S1',coach:false,name:'Sam'}))}",[sc])
        pg.goto(B+'client/app.html');pg.wait_for_timeout(2500)
        pg.evaluate("([ss])=>{C().sessions.push(ss);sv();view.tab='train';R()}",[seed()['clients'][0]['sessions'][0]]);pg.wait_for_timeout(300);return pg
    Q=cpage()
    qt=Q.evaluate("document.getElementById('app').innerText")
    chk('ACC','A','client app: A4 progress shows exercises and sets separately',bool(re.search(r'\d+ of 3 exercises',qt)),qt[:200])
    chk('ACC','A','client app: A5 keep-screen-on is held on the live Training tab',held(Q),Q.evaluate("window.__wl"))
    Q.evaluate("xTap('s1',0)");Q.wait_for_timeout(400)
    Q.locator('.sh.full button',has_text=re.compile(r'^Log Set')).first.click();Q.wait_for_timeout(600)
    qtx=Q.evaluate("(document.getElementById('rb')||{}).innerText||''")
    chk('ACC','A','client app: A1 rest bar docked in the logging sheet',Q.evaluate("(()=>{const r=document.getElementById('rb');return !!(r&&r.closest('.sh.full')&&getComputedStyle(r).position!=='fixed')})()"))
    chk('ACC','A','client app: A3 the prompt says RIR and has no off switch',('RIR' in qtx) and not re.search(r'turn off|RPE',qtx,re.I),qtx[:200])
    out={k:Q.evaluate(COV,sel) for k,sel in [('next reps','.sh.full .fsets .fs:nth-child(2) input'),('time','#rbn'),('Skip','#rb .rbb .p')]}
    chk('ACC','A','client app: A1 next set, rest time and Skip visible after Log Set',all(v=='ok' for v in out.values()),out)
    Q.evaluate("while(SH.length)shClose();rtHide()");Q.wait_for_timeout(300)
    Q.locator('button',has_text='Finish workout').first.click();Q.wait_for_timeout(400)
    qb=Q.evaluate("[...document.querySelectorAll('.sh button')].map(b=>b.innerText.trim())")
    chk('ACC','A','client app: A2 Finish asks first and the workout is not finished yet',all(any(t in x for x in qb) for t in ['Keep logging','Remove empty exercises','Finish anyway']) and Q.evaluate("!S_('s1').fin"),qb[:6])
    # ================= ACC Track B =================
    meta=[re.search(r'<meta name="viewport"[^>]*>',(ROOT/f).read_text(encoding='utf-8')).group(0) for f in ['index.html','client/index.html','client/app.html']]
    chk('ACC','B','B3 pinch zoom allowed (no maximum-scale) in all 3 files',not any('maximum-scale' in m for m in meta),meta)
    G=page()
    top=G.evaluate("(()=>{const h=[...document.querySelectorAll('#app h2')][0];return h?h.getBoundingClientRect().top/innerHeight:1})()")
    chk('ACC','B','B1 Workout tab content starts in the top 25%% of the screen at 390x844 (now %.0f%%)'%(top*100),top<=0.25)
    nav=G.evaluate("[...document.querySelectorAll('#nv > *')].map(e=>[e.tagName,e.getAttribute('aria-current')])")
    chk('ACC','B','B5 bottom tabs are buttons and the active one has aria-current',nav and all(t=='BUTTON' for t,_ in nav) and any(a=='page' for _,a in nav),nav)
    G.evaluate("xTap('s1',0)");G.wait_for_timeout(400)
    lab=G.evaluate("[...document.querySelectorAll('.sh.full .fsets input')].slice(0,4).map(i=>i.getAttribute('aria-label')||(i.labels&&i.labels[0]&&i.labels[0].textContent)||'')")
    chk('ACC','B','B5 set inputs are named like "Set 2 reps"',all(re.match(r'Set \d+ (reps|weight)',x or '') for x in lab),lab)
    dlg=G.evaluate("(()=>{const s=document.querySelector('.sh.full');return s&&[s.getAttribute('role'),s.getAttribute('aria-modal'),!!s.contains(document.activeElement)]})()")
    chk('ACC','B','B6 sheets are modal dialogs and take focus',dlg==['dialog','true',True],dlg)
    small=G.evaluate("""[...document.querySelectorAll('body *')].filter(e=>e.offsetParent&&[...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim())&&parseFloat(getComputedStyle(e).fontSize)<12).length""")
    chk('ACC','B','B4 no visible text under 12 px (logging sheet; now %d elements)'%small,small==0)
    G.evaluate("toast('Couldn\\'t sync','err')");G.wait_for_timeout(5000)
    chk('ACC','B','B8 error toasts stay until dismissed (still visible after 5 s)',G.evaluate("!!document.querySelector('.toast.err')"))
    # ================= ACC Track C (gestures ON by default since 1.2.9, owner 2026-12-21) =================
    C=page()
    chk('ACC','C','C0 swipe gestures are on by default (no gesture setting stored)',C.evaluate("swOn()&&!('swipeOn' in pref)&&!('swipeOff' in pref)"))
    C.evaluate("xTap('s1',0)");C.wait_for_timeout(300)
    n0=C.evaluate("SH.length")
    C.evaluate("history.back()");C.wait_for_timeout(600)
    try:n1=C.evaluate("typeof SH==='undefined'?null:SH.length")
    except Exception as e:n1=None
    chk('ACC','C','C6 phone Back closes the top sheet and stays in the app',n1==n0-1 and C.url.startswith(B+APP),[n0,n1,C.url])
    if 'C' in BUILT:
        # C1-C5 swipes (synthetic single-finger touch events; listeners are passive)
        SWJS="""([sel,x0,y0,x1,y1])=>{const el=typeof sel=='string'?document.querySelector(sel):sel;if(!el)return 'missing';const r=el.getBoundingClientRect();
          const X0=x0==null?r.left+r.width/2:x0,Y0=y0==null?r.top+Math.min(r.height/2,20):y0;
          const mk=(x,y)=>new Touch({identifier:1,target:el,clientX:x,clientY:y});
          el.dispatchEvent(new TouchEvent('touchstart',{bubbles:true,cancelable:true,touches:[mk(X0,Y0)],changedTouches:[mk(X0,Y0)]}));
          el.dispatchEvent(new TouchEvent('touchmove',{bubbles:true,cancelable:true,touches:[mk(X0+x1/2,Y0+y1/2)],changedTouches:[mk(X0+x1/2,Y0+y1/2)]}));
          el.dispatchEvent(new TouchEvent('touchend',{bubbles:true,cancelable:true,touches:[],changedTouches:[mk(X0+x1,Y0+y1)]}));return 'ok'}"""
        sw=lambda pg,sel,dx,dy=0,x0=None,y0=None:pg.evaluate(SWJS,[sel,x0,y0,dx,dy])
        S=page();S.evaluate("swipeSet(0);setTab('overview')");S.wait_for_timeout(300)
        sw(S,'.pfh',-120);S.wait_for_timeout(300)
        chk('ACC','C','C0 with gestures off a swipe does nothing',S.evaluate("curTab(C())")=='overview',S.evaluate("curTab(C())"))
        S.evaluate("swipeSet(1)");S.wait_for_timeout(200)
        chk('ACC','C','C0 the Settings switch turns swipes on and is saved on the device',S.evaluate("JSON.parse(localStorage.getItem('tlp')).swipeOn===1"))
        S.evaluate("while(SH.length)shClose();document.querySelectorAll('.toast').forEach(t=>t.remove())");S.wait_for_timeout(200)
        sw(S,'.pfh',-120);S.wait_for_timeout(300)
        chk('ACC','C','C1 swipe left on the client page goes to the next tab',S.evaluate("curTab(C())")=='workout',S.evaluate("curTab(C())"))
        sw(S,'.xr',120);S.wait_for_timeout(300)
        chk('ACC','C','C1 on the live Workout tab a swipe over an exercise row changes tab too (1.2.9; it never opens the exercise)',S.evaluate("curTab(C())")=='overview' and S.evaluate("SH.length")==0)
        S.evaluate("setTab('workout')");S.wait_for_timeout(200);sw(S,'.axpg',120);S.wait_for_timeout(300)
        chk('ACC','C','C1 on the live Workout tab the header strip swipes back to Overview',S.evaluate("curTab(C())")=='overview',S.evaluate("curTab(C())"))
        sw(S,'.pfh',-120,0,10);S.wait_for_timeout(300)
        chk('ACC','C','C2 in a browser a swipe starting in the left 20 px screen edge is left to the browser (no tab change)',S.evaluate("curTab(C())")=='overview')
        sw(S,'.pfh',-60,80);S.wait_for_timeout(300)
        chk('ACC','C','C2 a mostly vertical diagonal move is scrolling, not a swipe',S.evaluate("curTab(C())")=='overview')
        sw(S,'.pfh',-15);S.wait_for_timeout(300)
        chk('ACC','C','C2 a very short move (15 px) is not a swipe',S.evaluate("curTab(C())")=='overview')
        S.evaluate("(()=>{const d=document.createElement('div');d.id='own';d.setAttribute('data-gesture','own');d.style.height='60px';document.querySelector('.pfh').appendChild(d)})()")
        sw(S,'#own',-120);S.wait_for_timeout(300)
        chk('ACC','C','C2 touches inside [data-gesture="own"] (Phase 23 player) are ignored',S.evaluate("curTab(C())")=='overview')
        S.evaluate("setTab('workout')");S.wait_for_timeout(200);S.evaluate("xTap('s1',0)");S.wait_for_timeout(400)
        sw(S,'.sh.full .fsets .fs input',-120);S.wait_for_timeout(300)
        chk('ACC','C','C3 a swipe that starts on a set field changes exercise and does not open the field (1.2.9)',S.evaluate("XS.j")==1 and S.evaluate("document.activeElement.tagName")!='INPUT');S.evaluate("exJump(0)");S.wait_for_timeout(200)
        sw(S,'.sh.full .fxtr',-120);S.wait_for_timeout(400)
        chk('ACC','C','C3 swipe left on the exercise header goes to the next exercise',S.evaluate("XS.j")==1,S.evaluate("XS.j"))
        S.locator('.sh.full button',has_text=re.compile(r'^Log Set')).first.click();S.wait_for_timeout(400)
        sw(S,'#rb',120);S.wait_for_timeout(300)
        chk('ACC','C','C4 a swipe on the rest timer changes exercise and keeps the timer running (1.2.9)',S.evaluate("XS.j")==0 and S.evaluate("!!RT"));S.evaluate("exJump(1)");S.wait_for_timeout(200)
        sw(S,'.sh.full .fxtr',120);S.wait_for_timeout(400)
        chk('ACC','C','C3 swipe right on the exercise header goes back',S.evaluate("XS.j")==0)
        S.evaluate("while(SH.length)shClose();rtHide()");S.wait_for_timeout(300)
        S.evaluate("(()=>{const s=S_('s1').ex[0];window.__ro=JSON.stringify(S_('s1').ex.map(e=>e.n))})()")
        sw(S,'.axpg',-120);S.wait_for_timeout(300)
        chk('ACC','C','C5 swipes change only the screen: the workout data is untouched',S.evaluate("JSON.stringify(S_('s1').ex.map(e=>e.n))==window.__ro"))
        # 1.2.9 consistency fixes (owner found swipes inconsistent on 1.2.8)
        STEP="""([sel,steps,wait,cancel])=>new Promise(res=>{const el=document.querySelector(sel);if(!el)return res('missing');const r=el.getBoundingClientRect(),X=r.left+r.width/2,Y=r.top+Math.min(r.height/2,20);
          const mk=(x,y)=>new Touch({identifier:1,target:el,clientX:x,clientY:y});const ev=(k,x,y,t)=>el.dispatchEvent(new TouchEvent(k,{bubbles:true,cancelable:true,touches:t?[mk(x,y)]:[],changedTouches:[mk(x,y)]}));
          ev('touchstart',X,Y,1);let i=0;const go=()=>{if(i<steps.length){const [dx,dy]=steps[i++];ev('touchmove',X+dx,Y+dy,1);setTimeout(go,wait)}else{const [dx,dy]=steps.at(-1);ev(cancel?'touchcancel':'touchend',X+dx,Y+dy,0);res('ok')}};setTimeout(go,wait)})"""
        Q=page();Q.evaluate("swipeSet(1);while(SH.length)shClose();setTab('overview')");Q.wait_for_timeout(300)
        Q.evaluate(STEP,['.pfh svg',[[-30,0],[-70,0],[-120,0]],30,False]);Q.wait_for_timeout(300)
        chk('ACC','C','C7 a swipe that starts on an icon counts (1.2.8 ignored touches on any icon)',Q.evaluate("curTab(C())")=='workout',Q.evaluate("curTab(C())"))
        Q.evaluate(STEP,['.mwd',[[30,4],[60,8],[110,12]],30,False]);Q.wait_for_timeout(300)
        chk('ACC','C','C7 on a live Workout tab the area outside the exercise rows counts (muscles card)',Q.evaluate("curTab(C())")=='overview',Q.evaluate("curTab(C())"))
        Q.evaluate(STEP,['.pfh',[[-20,0],[-40,0],[-80,0]],450,False]);Q.wait_for_timeout(300)
        chk('ACC','C','C7 a slow swipe (about 1.4 s) still counts',Q.evaluate("curTab(C())")=='workout',Q.evaluate("curTab(C())"))
        Q.evaluate(STEP,['.axpg',[[25,6],[70,14]],30,True]);Q.wait_for_timeout(300)
        chk('ACC','C','C7 a touch the system cancels does nothing (1.2.9: the browser no longer cancels swipes to scroll, see gestures129_test)',Q.evaluate("curTab(C())")=='workout',Q.evaluate("curTab(C())"));Q.evaluate("setTab('overview')");Q.wait_for_timeout(200)
        Q.evaluate(STEP,['.pfh',[[-20,10],[-40,40],[-60,60]],30,False]);Q.wait_for_timeout(300)
        chk('ACC','C','C7 a mostly vertical move is still scrolling, not a swipe',Q.evaluate("curTab(C())")=='overview')
        Q.evaluate("setTab('workout')");Q.wait_for_timeout(200);Q.evaluate(STEP,['.xr',[[-40,0],[-120,0]],30,False]);Q.wait_for_timeout(300)
        chk('ACC','C','C7 exercise rows swipe too (1.2.9)',Q.evaluate("curTab(C())")=='log' and Q.evaluate("SH.length")==0);Q.evaluate("setTab('workout')");Q.wait_for_timeout(200)
        Q.evaluate("xTap('s1',0)");Q.wait_for_timeout(400)
        Q.evaluate(STEP,['.sh.full .xa',[[-40,0],[-120,0]],30,False]);Q.wait_for_timeout(400)
        chk('ACC','C','C7 in the logging sheet the whole area above the sets swipes exercises (tool buttons row)',Q.evaluate("XS.j")==1,Q.evaluate("XS.j"))
        Q.evaluate(STEP,['.sh.full .fsets .fs',[[-40,0],[-120,0]],30,False]);Q.wait_for_timeout(400)
        chk('ACC','C','C7 set rows swipe exercises too (1.2.9)',Q.evaluate("XS.j")==2);Q.evaluate("exJump(1)");Q.wait_for_timeout(200)
        Q.locator('.sh.full .fsets .fs').nth(0).locator('input').nth(0).focus();Q.wait_for_timeout(100)
        Q.evaluate(STEP,['.sh.full .fxtr',[[40,0],[120,0]],30,False]);Q.wait_for_timeout(400)
        chk('ACC','C','C7 with the keyboard open on a set field, a header swipe closes it and changes exercise',Q.evaluate("XS.j")==0 and Q.evaluate("document.activeElement.tagName")!='INPUT',Q.evaluate("[XS.j,document.activeElement.tagName]"))
        # 1.2.9: swipe down closes sheets and pop-ups; swipes between Home, Clients and Calendar
        D=page();D.evaluate("swipeSet(1);while(SH.length)shClose();document.querySelectorAll('.toast').forEach(t=>t.remove())");D.wait_for_timeout(300)
        D.evaluate("sumS('s1')");D.wait_for_timeout(400)
        D.evaluate(STEP,['.sh .hd2',[[0,20],[2,60],[3,140]],30,False]);D.wait_for_timeout(500)
        chk('ACC','C','C8 swipe down on "Workout summary" closes it',D.evaluate("SH.length")==0,D.evaluate("SH.length"))
        D.evaluate("sumS('s1')");D.wait_for_timeout(400)
        D.evaluate(STEP,['.sh .hd2',[[0,10],[1,30]],30,False]);D.wait_for_timeout(400)
        chk('ACC','C','C8 a short pull down springs back and keeps the sheet open',D.evaluate("SH.length")==1 and D.evaluate("SH.at(-1).querySelector('.sh').style.transform")=='')
        D.evaluate("shClose();moreX('s1',0)");D.wait_for_timeout(400)
        D.evaluate(STEP,['.sh .sb',[[0,20],[1,70],[2,150]],30,False]);D.wait_for_timeout(500)
        chk('ACC','C','C8 swipe down on a pop-up body closes it',D.evaluate("SH.length")==0)
        D.evaluate("xTap('s1',0)");D.wait_for_timeout(400)
        D.evaluate(STEP,['.sh.full .fsets .fs',[[0,20],[0,80],[0,160]],30,False]);D.wait_for_timeout(400)
        chk('ACC','C','C8 a pull down on the set rows closes the logging sheet too, and logs nothing (1.2.9)',D.evaluate("SH.length")==0 and D.evaluate("S_('s1').ex[0].sl.every(x=>!x.d)"));D.evaluate("xTap('s1',0)");D.wait_for_timeout(400)
        D.evaluate(STEP,['.sh.full .fxtr',[[0,20],[0,80],[0,160]],30,False]);D.wait_for_timeout(500)
        chk('ACC','C','C8 swipe down on the exercise header closes the logging sheet',D.evaluate("SH.length")==0)
        D.evaluate("swipeSet(0);while(SH.length)shClose();sumS('s1')");D.wait_for_timeout(400)
        D.evaluate(STEP,['.sh .hd2',[[0,20],[2,60],[3,140]],30,False]);D.wait_for_timeout(500)
        chk('ACC','C','C8 with gestures off, swipe down does nothing',D.evaluate("SH.length")==1)
        D.evaluate("swipeSet(1);while(SH.length)shClose();go('hub')");D.wait_for_timeout(400);D.evaluate("document.querySelectorAll('.toast').forEach(t=>t.remove())")
        D.evaluate(STEP,['#app',[[-40,0],[-120,0]],30,False]);D.wait_for_timeout(400)
        chk('ACC','C','C9 swipe left on Home goes to Clients',D.evaluate("view.t")=='home',D.evaluate("view.t"))
        D.evaluate(STEP,['#app',[[-40,0],[-120,0]],30,False]);D.wait_for_timeout(400)
        chk('ACC','C','C9 swipe left on Clients goes to Programs (1.4.0 tabs)',D.evaluate("view.t")=='prg',D.evaluate("view.t"))
        # 1.2.9: one-thumb Back swipes
        EDGE="""([x0,dx,cancel])=>new Promise(res=>{const el=document.elementFromPoint(x0,300)||document.body;const mk=(x,y)=>new Touch({identifier:1,target:el,clientX:x,clientY:y});const ev=(k,x,t)=>el.dispatchEvent(new TouchEvent(k,{bubbles:true,cancelable:true,touches:t?[mk(x,300)]:[],changedTouches:[mk(x,300)]}));
          ev('touchstart',x0,1);let i=1;const st=()=>{if(i<=4){ev('touchmove',x0+dx*i/4,1);i++;setTimeout(st,30)}else{ev(cancel?'touchcancel':'touchend',x0+dx,0);res('ok')}};setTimeout(st,30)})"""
        K=page();K.evaluate("swipeSet(1);while(SH.length)shClose();go('hub');go('client','c1');setTab('overview');document.querySelectorAll('.toast').forEach(t=>t.remove())");K.wait_for_timeout(400)
        K.evaluate(STEP,['.pfh',[[30,0],[70,0],[120,0]],30,False]);K.wait_for_timeout(400)
        chk('ACC','C','C10 swipe right on a client\'s first tab goes back to the client list',K.evaluate("view.t")=='hub',K.evaluate("view.t"))
        K.evaluate("go('client','c1');setTab('overview');HS.length=0");K.wait_for_timeout(400)
        K.evaluate(STEP,['.pfh',[[30,0],[70,0],[120,0]],30,False]);K.wait_for_timeout(400)
        chk('ACC','C','C10 with nowhere to go back to, a right swipe on the first tab does nothing',K.evaluate("view.t")=='client' and K.evaluate("curTab(C())")=='overview',K.evaluate("[view.t,curTab(C())]"))
        K.evaluate("go('hub');go('client','c1');xTap('s1',0)");K.wait_for_timeout(400)
        K.evaluate(EDGE,[10,140,False]);K.wait_for_timeout(400)
        chk('ACC','C','C10 in a browser (not the iPhone home-screen app) a left-edge swipe is left to the browser',K.evaluate("SH.length")==1,K.evaluate("SH.length"))
        K.evaluate("Object.defineProperty(navigator,'standalone',{value:true,configurable:true})")
        K.evaluate("exJump(1)");K.wait_for_timeout(200);K.evaluate(EDGE,[10,140,False]);K.wait_for_timeout(400)
        chk('ACC','C','C10 iPhone home-screen app: a swipe from the left edge means the same as anywhere else (previous exercise, 1.2.9)',K.evaluate("SH.length")==1 and K.evaluate("XS.j")==0,K.evaluate("[SH.length,XS&&XS.j]"))
        K.evaluate("moreX('s1',0)");K.wait_for_timeout(400);K.evaluate(EDGE,[10,140,False]);K.wait_for_timeout(400)
        chk('ACC','C','C10 iPhone home-screen app: a left-edge swipe right closes a pop-up',K.evaluate("SH.length")==1,K.evaluate("SH.length"))
        K.evaluate(EDGE,[K.evaluate("innerWidth")-8,-140,False]);K.wait_for_timeout(400)
        chk('ACC','C','C10 iPhone home-screen app: a swipe left from the right edge is Next, no longer Back (1.2.9: it closed the workout for right-thumb users)',K.evaluate("SH.length")==1 and K.evaluate("XS.j")==1,K.evaluate("[SH.length,XS&&XS.j]"))
        K.evaluate("while(SH.length)shClose();setTab('overview')");K.wait_for_timeout(400);K.evaluate(EDGE,[10,140,True]);K.wait_for_timeout(400)
        chk('ACC','C','C10 an edge touch taken over by the system does nothing',K.evaluate("view.t")=='client',K.evaluate("view.t"))
        K.evaluate("go('client','c1');swipeSet(0)");K.wait_for_timeout(300)
        K.evaluate(EDGE,[10,140,False]);K.wait_for_timeout(400)
        chk('ACC','C','C10 with gestures off, the left-edge swipe does nothing',K.evaluate("view.t")=='client',K.evaluate("view.t"))
        # C6 phone Back
        H=page();H.evaluate("swipeSet(0);document.querySelectorAll('.toast').forEach(t=>t.remove());xTap('s1',0)");H.wait_for_timeout(300);H.evaluate("moreX('s1',0)");H.wait_for_timeout(300)
        H.evaluate("history.back()");H.wait_for_timeout(500)
        a=H.evaluate("SH.length")
        H.evaluate("history.back()");H.wait_for_timeout(500)
        b2=H.evaluate("[SH.length,view.t]")
        H.evaluate("history.back()");H.wait_for_timeout(500)
        c2=H.evaluate("[SH.length,view.t]")
        chk('ACC','C','C6 phone Back steps back one layer at a time: More, then the logging sheet, then the client screen, staying in the app',a==1 and b2==[0,'client'] and c2[0]==0 and c2[1]!='client' and H.url.startswith(B+APP),[a,b2,c2,H.url])
        H.evaluate("go('client','c1');xTap('s1',0)");H.wait_for_timeout(300);H.evaluate("shClose()");H.wait_for_timeout(400)
        H.evaluate("history.back()");H.wait_for_timeout(500)
        chk('ACC','C','C6 after closing a sheet with its own button, one Back press goes back one screen (no dead press)',H.evaluate("view.t")!='client' and H.url.startswith(B+APP),H.evaluate("view.t"))
        chk('ACC','C','C6 phone Back works with gestures off (it is not a swipe setting)',H.evaluate("!swOn()"))
    else:
        chk('ACC','C','C1-C6 swipe and phone Back checks (run with TL_P22 including C)',False,'track C not built')
    chk('INV','','no page errors in any run',not errs,errs[:5])
    b.close()
print('%d checks: %d failed, %d pending (tracks built: %s; app: %s)'%(len(res),bad,pend,','.join(sorted(BUILT)) or 'none',APP))
(HERE/'results.txt').write_text('\n'.join(res)+'\n',encoding='utf-8')
sys.exit(1 if bad else 0)
