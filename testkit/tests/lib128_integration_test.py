"""Library 1.2.8 combined-release integration checks (Claude 1): the features from separate workstreams working together
in the real coach app (mocked Supabase, local files only).
  - Phase 23 player in the exercise detail sheet opened from the Phase 22A logging sheet, with Phase 22C swipes ON:
    touches on the player or the playing video change nothing.
  - Phase 22C phone Back with a clip playing: closes only the top sheet, stops the clip, frees the object URL.
  - Repeated open/play/leave rounds: one clip at a time, no leaked object URLs; swipes still work afterwards.
  - Accessibility of the combined screen: the player button has a name, the video has controls, the sheet is a dialog.
  - Existing workout records and settings: watching, swiping and Back change nothing stored; a 1.2.7-shaped store
    boots unchanged; device-only settings (swipe, offline cache) are not added to the stored workout data.
Uses ChatGPT's real phase23/media clips with a test-only allowlist (the shipped allowlist is empty)."""
import sys,json,copy,tempfile,shutil
import datetime as _dt
from pathlib import Path
sys.argv=sys.argv[:1]
from p121_backend import *
import p121_backend as H
sys.path.insert(0,str(ROOT/'tools'))
import media_allowlist as MA
def chk(n,c,i=''):
    H.ok&=bool(c);H.res.append(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:600]));print(H.res[-1],flush=True)
CAND=json.load(open(ROOT/'phase23'/'media-manifest.json',encoding='utf-8'))['assets']
APPROVE=['fedb--bodyweight-squat-v1','fedb--barbell-squat-v1','fedb--dumbbell-bench-press-v1']
tmp=Path(tempfile.mkdtemp());(tmp/'media').mkdir();shutil.copytree(ROOT/'phase23',tmp/'phase23')
for f in('exercise-ids.json','manifest.json'):shutil.copy(ROOT/'media'/f,tmp/'media'/f)
rec={a['video'].split('/')[-1][:-4]:a for a in CAND}
(tmp/'media'/'approvals.json').write_text(json.dumps({'version':1,'approvals':[{'asset':k,'video_sha256':rec[k]['video_sha256'],'coach':'Test coach 2026-12-18','owner':'D-007 test only'} for k in APPROVE]}))
MAN,err=MA.build(tmp);shutil.rmtree(tmp)
assert not err,err
def man(**cfg):
    m=copy.deepcopy(MAN);m['config'].update(cfg);return m
T=_dt.date.today().isoformat()
EXN=['Bodyweight Squat','Barbell Squat','Dumbbell Bench Press']
# The open session's planned weight is '' (what the app itself stores for no planned weight). 1.2.7 and 1.2.8 both rewrite
# a planned weight of "0" to '' about 20 s after the logging sheet opens; that existing behaviour is reported, not tested here.
def seed():
    return {'clients':[{'id':'c1','name':'Ana Ruiz','goal':'','inj':'','nt':'','bw':[],'gd':3,'prg':None,'sessions':[
     {'id':'h1','date':'2026-11-02','name':'Old','fin':True,'ex':[{'n':'Barbell Squat','s':'2','r':'5','w':'135','sl':[{'r':'5','w':'135','d':True,'rpe':2},{'r':'5','w':'135','d':True}]}]},
     {'id':'s1','date':T,'name':'Legs','fin':False,'ex':[{'n':n,'s':'2','r':'8','w':'','sl':[{'r':'8','w':'0','d':False} for _ in range(2)]} for n in EXN]}]}],'tpl':[]}
INIT="(()=>{window.__live=new Set();const c=URL.createObjectURL.bind(URL),r=URL.revokeObjectURL.bind(URL);URL.createObjectURL=b=>{const u=c(b);if(b instanceof Blob)window.__live.add(u);return u};URL.revokeObjectURL=u=>{window.__live.delete(u);return r(u)}})()"
ACTIVE="()=>[...document.querySelectorAll('video')].filter(v=>v.getAttribute('src')).length"
LIVE="()=>window.__live.size"
SWJS="""([sel,dx])=>{const el=document.querySelector(sel);if(!el)return 'missing';const r=el.getBoundingClientRect();
  const X0=r.left+r.width/2,Y0=r.top+Math.min(r.height/2,20);const mk=(x,y)=>new Touch({identifier:1,target:el,clientX:x,clientY:y});
  el.dispatchEvent(new TouchEvent('touchstart',{bubbles:true,cancelable:true,touches:[mk(X0,Y0)],changedTouches:[mk(X0,Y0)]}));
  el.dispatchEvent(new TouchEvent('touchmove',{bubbles:true,cancelable:true,touches:[mk(X0+dx/2,Y0)],changedTouches:[mk(X0+dx/2,Y0)]}));
  el.dispatchEvent(new TouchEvent('touchend',{bubbles:true,cancelable:true,touches:[],changedTouches:[mk(X0+dx,Y0)]}));return 'ok'}"""
STORED="()=>{const d=JSON.parse(localStorage.getItem('trainerlog1'));return JSON.stringify(d.clients.map(c=>c.sessions.map(s=>[s.id,s.fin,s.ex.map(e=>[e.n,e.s,e.r,e.w,e.sl])])))}"
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    def page(m,pref=None,db=None):
        ctx=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler);ctx.add_init_script(INIT)
        ctx.route('**/media/manifest.json',lambda route,req:route.fulfill(status=200,headers={'content-type':'application/json'},body=json.dumps(m)))
        pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:d.accept());pg.goto(B+'index.html')
        pg.evaluate('([d,pf])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify(pf))}',[db or seed(),pref or {'mig1':1}]);pg.reload();pg.wait_for_timeout(1400)
        pg.evaluate("go('client','c1');setTab('workout')");pg.wait_for_timeout(300);return pg
    def lib(pg,n):
        pg.evaluate("n=>libS(n)",n);pg.wait_for_timeout(600)
    def play(pg):
        pg.locator('.mxpl .mxgo').last.click();pg.wait_for_timeout(1800)
    sw=lambda pg,sel,dx:pg.evaluate(SWJS,[sel,dx])
    # ---------- swipes ON, offline cache ON (object URLs in use) ----------
    S=page(man(offline='cache',cache_mb=20),{'mig1':1,'swipeOn':1});before=S.evaluate(STORED)
    S.evaluate("xTap('s1',0)");S.wait_for_timeout(400);n_log=S.evaluate("SH.length")
    # the exercise detail (library) sheet opened from the Phase 22A logging sheet carries the Phase 23 player
    lib(S,'Bodyweight Squat')
    pl=S.query_selector('.fxhero .mxpl')
    chk('I1 the exercise detail sheet opened from the logging sheet shows the approved clip as the Phase 23 player (poster first, no video yet)',pl is not None and pl.get_attribute('data-gesture')=='own' and S.evaluate(ACTIVE)==0 and S.evaluate("SH.length")==n_log+1,[pl is not None,S.evaluate(ACTIVE),S.evaluate("SH.length"),n_log])
    g=S.query_selector('.fxhero .mxpl .mxgo');nm=(g.get_attribute('aria-label') or '') if g else ''
    chk('I2 accessibility: the play button is a real button named "Play demonstration: Bodyweight Squat"',g is not None and g.evaluate("e=>e.tagName")=='BUTTON' and nm=='Play demonstration: Bodyweight Squat',nm)
    play(S)
    chk('I3 tap to play: one clip playing, from the verified cached copy (object URL)',S.evaluate(ACTIVE)==1 and S.evaluate("document.querySelector('.fxhero video').getAttribute('src').startsWith('blob:')") and S.evaluate(LIVE)==1,[S.evaluate(ACTIVE),S.evaluate(LIVE)])
    chk('I4 accessibility: the video has native controls, is muted and inline; the sheet is announced as a dialog',S.evaluate("(()=>{const v=document.querySelector('.fxhero video');return v.controls&&v.muted&&v.playsInline})()") and S.evaluate("(()=>{const v=document.querySelector('.fxhero video'),d=v.closest('[role=dialog]');return !!d&&d.getAttribute('aria-modal')=='true'})()"),S.evaluate("document.querySelector('.fxhero video').closest('.sh,.bd')?.outerHTML.slice(0,200)"))
    sw(S,'.fxhero video',-140);S.wait_for_timeout(400)
    chk('I5 GESTURE EXCLUSION: a swipe on the playing video changes nothing (same exercise, same sheet, clip still playing)',S.evaluate("XS.j")==0 and S.evaluate("SH.length")==n_log+1 and S.evaluate(ACTIVE)==1,[S.evaluate("XS.j"),S.evaluate("SH.length"),S.evaluate(ACTIVE)])
    sw(S,'.fxhero .mxpl',-140);S.wait_for_timeout(400)
    chk('I6 GESTURE EXCLUSION: a swipe on the player frame changes nothing',S.evaluate("XS.j")==0 and S.evaluate("SH.length")==n_log+1 and S.evaluate(ACTIVE)==1)
    # phone Back with a clip playing: closes only the detail sheet
    S.evaluate("history.back()");S.wait_for_timeout(700)
    chk('I7 PHONE BACK with a clip playing: closes only the detail sheet (logging sheet still open), stops the clip, frees the object URL, stays in the app',S.evaluate("SH.length")==n_log and S.evaluate(ACTIVE)==0 and S.evaluate(LIVE)==0 and S.url.startswith(B+'index.html'),[S.evaluate("SH.length"),S.evaluate(ACTIVE),S.evaluate(LIVE),S.url])
    sw(S,'.sh.full .fxtr',-140);S.wait_for_timeout(600)
    chk('I8 after that, swipes in the logging sheet still work (next exercise)',S.evaluate("XS.j")==1,S.evaluate("XS.j"))
    # repeated screen navigation: open detail, play, leave by Back / close button / exercise change, many times
    for k in range(6):
        lib(S,EXN[k%3]);play(S)
        if k%2:S.evaluate("history.back()")
        else:S.evaluate("shClose()")
        S.wait_for_timeout(450)
    chk('I9 six open-play-leave rounds (phone Back and close button): no clip left playing and no object URL left',S.evaluate(ACTIVE)==0 and S.evaluate(LIVE)==0 and S.evaluate("SH.length")==n_log,[S.evaluate(ACTIVE),S.evaluate(LIVE),S.evaluate("SH.length")])
    lib(S,'Barbell Squat');play(S)
    chk('I10 playing again after that: exactly one clip and one object URL alive',S.evaluate(ACTIVE)==1 and S.evaluate(LIVE)==1,[S.evaluate(ACTIVE),S.evaluate(LIVE)])
    S.evaluate("while(SH.length)shClose()");S.wait_for_timeout(500)
    chk('I11 closing every sheet leaves no clip and no object URL',S.evaluate(ACTIVE)==0 and S.evaluate(LIVE)==0,[S.evaluate(ACTIVE),S.evaluate(LIVE)])
    S.evaluate("setTab('overview')");S.wait_for_timeout(200);lib(S,'Bodyweight Squat');play(S);S.evaluate("shClose()");S.wait_for_timeout(400)
    sw(S,'.pfh',-140);S.wait_for_timeout(400)
    chk('I12 client-page tab swipe still works after the player was used and closed',S.evaluate("curTab(C())")=='workout',S.evaluate("curTab(C())"))
    after=S.evaluate(STORED)
    chk('I13 EXISTING RECORDS: watching clips, swiping and Back changed nothing in the stored workouts (old finished session and the open one)',after==before,[before,after])
    st=S.evaluate("JSON.parse(localStorage.getItem('trainerlog1'))")
    chk('I14 device-only settings (swipe switch, offline cache) are not written into the stored workout data',not any(k in json.dumps(st) for k in ('swipeOn','tl-media','cache_mb')))
    # ---------- a 1.2.7-shaped store boots unchanged ----------
    db=seed();E=page(man(),{'mig1':1});s127=json.dumps(db['clients'][0]['sessions'],sort_keys=True)
    chk('I15 a 1.2.7 store opens in the combined 1.2.8 app with every session, exercise and set unchanged',json.dumps(E.evaluate("JSON.parse(localStorage.getItem('trainerlog1')).clients[0].sessions"),sort_keys=True)==s127)
    chk('I16 defaults on a 1.2.7 device: swipes off, offline cache off, no clip plays by itself',E.evaluate("!pref.swipeOn") and E.evaluate(ACTIVE)==0 and E.evaluate("MXCFG.autoplay")==False and E.evaluate("caches.has('tl-media-v1')")==False,[E.evaluate("pref.swipeOn"),E.evaluate("MXCFG.autoplay")])
    chk('I17 no JavaScript errors in any run',not errs,errs[:5])
    b.close()
print('%d checks: %d failed'%(len(H.res),sum(1 for r in H.res if r.startswith('FAIL'))))
print('ALL PASSED' if H.ok else 'NOT ALL PASSED');sys.exit(0 if H.ok else 1)
