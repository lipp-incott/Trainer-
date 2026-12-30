"""Library 1.2.8 Phase 23A-C: exercise media in the real coach and client apps (mocked Supabase, local files only).
23A quality gate + resolver + fallback, 23B tap-to-play player, 23C optional offline cache. Uses ChatGPT's real
phase23/media clips with a test-only allowlist served in place of media/manifest.json (the shipped one is empty)."""
import sys,json,re,copy,base64,tempfile,shutil
from pathlib import Path
sys.argv=sys.argv[:1]
from p121_backend import *
import p121_backend as H
sys.path.insert(0,str(ROOT/'tools'))
import media_allowlist as MA
def chk(n,c,i=''):
    H.ok&=bool(c);H.res.append(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:600]));print(H.res[-1],flush=True)
IDS=json.load(open(ROOT/'media'/'exercise-ids.json',encoding='utf-8'))
CAND=json.load(open(ROOT/'phase23'/'media-manifest.json',encoding='utf-8'))['assets']
NAMES=['Squat','Bench','Bench Press','Deadlift','Split Squat','Lat Pulldown','Cable Row','Face Pull','Plank','Hip Thrust','Kettlebell Swing','Rear Delt Fly','Lateral Cable Raise','Cossack Squat','Assisted Pull Up','Bodyweight Squat','Barbell Squat','Dumbbell Bench Press','Zq Unknown Move']
DB={'clients':[{'id':'c1','name':'Ana Ruiz','goal':'','inj':'','nt':'','bw':[],'gd':3,'prg':None,'sessions':[{'id':'s1','date':'2026-11-02','name':'A','fin':True,'ex':[{'n':'Bodyweight Squat','s':'1','r':'5','w':'0','sl':[{'r':'5','w':'0','d':True}]},{'n':'Plank','s':'1','r':'1','w':'0','sl':[{'r':'1','w':'0','d':True}]}]}]}],'tpl':[]}
PREF={'s':'name','v':'list','mig1':1}
# test allowlist: built by the real builder from three approvals on a temporary copy
APPROVE=['fedb--bodyweight-squat-v1','fedb--barbell-squat-v1','fedb--dumbbell-bench-press-v1']
tmp=Path(tempfile.mkdtemp());(tmp/'media').mkdir();shutil.copytree(ROOT/'phase23',tmp/'phase23')
for f in('exercise-ids.json','manifest.json'):shutil.copy(ROOT/'media'/f,tmp/'media'/f)
rec={a['video'].split('/')[-1][:-4]:a for a in CAND}
(tmp/'media'/'approvals.json').write_text(json.dumps({'version':1,'approvals':[{'asset':k,'video_sha256':rec[k]['video_sha256'],'coach':'Test coach 2026-12-18','owner':'D-007 test only'} for k in APPROVE]}))
MAN,err=MA.build(tmp);shutil.rmtree(tmp)
assert not err,err
SQ=MAN['assets']['fedb--bodyweight-squat-v1'];BS=MAN['assets']['fedb--barbell-squat-v1']
def man(**cfg):
    m=copy.deepcopy(MAN);m['config'].update(cfg);return m
# 1.4.6 thumbnails sit in front of this layer and have their own suite (thumbs146_test): switched off here, so this still compares the clip layer with the old pictures
FN="(ns)=>{XTOFF=1;try{return Object.fromEntries(ns.map(n=>{const i=lxFind(n);return[n,[exHero(n),exHowP(n),pkTh(n),gvTh(n),lxImg(i)]]}))}finally{XTOFF=0}}"
FNO="(ns)=>Object.fromEntries(ns.map(n=>{const i=lxFind(n);return[n,[MXO.exHero(n),MXO.exHowP(n),MXO.pkTh(n),MXO.gvTh(n),MXO.lxImg(i)]]}))"
INIT="(()=>{window.__live=new Set();const c=URL.createObjectURL.bind(URL),r=URL.revokeObjectURL.bind(URL);URL.createObjectURL=b=>{const u=c(b);if(b instanceof Blob)window.__live.add(u);return u};URL.revokeObjectURL=u=>{window.__live.delete(u);return r(u)};const of=window.fetch.bind(window);window.fetch=(u,o)=>{const k=String(u&&u.url||u);return window.__slow&&k.includes(window.__slowk||'bodyweight-squat')&&k.endsWith('.mp4')?new Promise(x=>setTimeout(x,window.__slow)).then(()=>of(u,o)):of(u,o)}})()"
ACTIVE="()=>[...document.querySelectorAll('video')].filter(v=>v.getAttribute('src')).length"
PLAYER="n=>{document.querySelectorAll('#zq').forEach(x=>x.remove());document.body.insertAdjacentHTML('beforeend','<div id=zq style=\"position:fixed;top:0;left:0;z-index:9999;width:360px;height:240px\">'+exHero(n)+'</div>')}"
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    def page(m,url='index.html',pref=None,reduce=False,mp4=None):
        ctx=b.new_context(viewport={'width':390,'height':800},reduced_motion='reduce' if reduce else 'no-preference');ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler);ctx.add_init_script(INIT)
        def mf(route,req):
            if m is None:return route.fulfill(status=404,body='')
            return route.fulfill(status=200,headers={'content-type':'application/json'},body=json.dumps(m))
        ctx.route('**/media/manifest.json',mf)
        if mp4:ctx.route('**/phase23/media/*.mp4',mp4)
        pg=ctx.new_page();pg.reqs=[];pg.resps=[]
        pg.on('request',lambda r:pg.reqs.append(r.url));pg.on('response',lambda r:pg.resps.append(r))
        pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:d.accept());pg.goto(B+url)
        if url.startswith('client'):
            sc=sess('cl@x.com');pg.evaluate("([s])=>{localStorage.clear();localStorage.setItem('tlc_sb',JSON.stringify({at:s.access_token,rt:s.refresh_token,exp:Date.now()+3600000,uid:s.user.id,email:'cl@x.com'}));localStorage.setItem('tlc_link',JSON.stringify({id:'S1',coach:false,name:'Sam'}))}",[sc]);pg.reqs.clear();pg.goto(B+url);pg.wait_for_timeout(2500);return pg
        pg.evaluate('([d,pf])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify(pf))}',[DB,pref or PREF]);pg.reqs.clear();pg.reload();pg.wait_for_timeout(1400);return pg
    def tap(pg,n):
        pg.evaluate(PLAYER,n);pg.click('#zq .mxgo');pg.wait_for_timeout(1500)
    E=page({'version':2,'config':{},'assets':{},'map':{}})
    a=E.evaluate(FN,NAMES);o=E.evaluate(FNO,NAMES)
    chk('B1 empty allowlist (as shipped): hero, How-To, picker, icon and library pictures identical to 1.2.7 for %d names'%len(NAMES),a==o,[k for k in a if a[k]!=o[k]])
    chk('B2 empty allowlist: exMedia reports the legacy sources; workout row and library detail unchanged',E.evaluate("['Squat','Zq Unknown Move'].map(n=>exMedia(n).kind)")==['legacy-photo','none'] and 'phase23' not in E.evaluate("xth('Bodyweight Squat')") and E.evaluate("mxHero('Bodyweight Squat')")=='')
    chk('B3 no media request at start-up except the manifest',not [u for u in E.reqs if '/phase23/' in u or u.endswith('.mp4')],[u for u in E.reqs if 'phase23' in u])
    N=page(None);chk('B4 manifest missing (404): pictures identical to 1.2.7',N.evaluate(FN,NAMES)==o)
    v3=man();v3['version']=3;V=page(v3);chk('B5 newer manifest without compat is ignored (1.2.7 pictures)',V.evaluate(FN,['Bodyweight Squat'])=={'Bodyweight Squat':o['Bodyweight Squat']})
    v3['compat']=2;V=page(v3);chk('B6 newer manifest that declares compat 2 is used',V.evaluate("exMedia('Bodyweight Squat').kind")=='asset')
    g=man();g['assets']['fedb--bodyweight-squat-v1']['review']={'qc':'passed','coach':'Coach','owner':''};g['assets']['fedb--barbell-squat-v1'].pop('review')
    G=page(g);chk('B7 QUALITY GATE: a clip without owner approval, or without any review record, never shows',G.evaluate("['Bodyweight Squat','Barbell Squat'].map(n=>exMedia(n).kind)")==['legacy-photo','legacy-photo'] and G.evaluate(FN,['Bodyweight Squat','Barbell Squat'])=={k:o[k] for k in['Bodyweight Squat','Barbell Squat']})
    g=man();g['assets']['fedb--bodyweight-squat-v1']['name']='Bodyweight Squats';g['assets']['fedb--barbell-squat-v1']['equipment']='dumbbell'
    G=page(g);chk('B8 IDENTITY: a clip whose name or equipment does not match the definition the app resolves never shows',G.evaluate("['Bodyweight Squat','Barbell Squat'].map(n=>exMedia(n).kind)")==['legacy-photo','legacy-photo'])
    T=page(man())
    h=T.evaluate("exHero('Bodyweight Squat')")
    chk('B9 approved clip: hero shows the poster and a Play button named for the exercise, no video element yet',SQ['poster'] in h and 'aria-label="Play demonstration: Bodyweight Squat"' in h and '<video' not in h and 'data-gesture="own"' in h,h[:400])
    hp=T.evaluate("exHowP('Bodyweight Squat')")
    chk('B10 How-To panel: poster + coaching cue as text, steps unchanged',SQ['poster'] in hp and json.dumps(SQ['cue'])[1:-1].replace("'","&#39;")[:20] in hp and hp.split('<ol class="lxo">')[1]==T.evaluate("MXO.exHowP('Bodyweight Squat')").split('<ol class="lxo">')[1],hp[:400])
    XOFF='(()=>{XTOFF=1;try{return %s}finally{XTOFF=0}})()' # the exercise has its own thumbnail since 1.6.0, and a thumbnail comes before a poster
    chk('B11 picker, library cards and workout row use the poster (never a video)',all(SQ['poster'] in T.evaluate(XOFF%x) and '<video' not in T.evaluate(XOFF%x) for x in["pkTh('Bodyweight Squat')","lxImg(lxFind('Bodyweight Squat'))","xth('Bodyweight Squat')"]))
    T.evaluate("libS('Bodyweight Squat')");T.wait_for_timeout(500);sh=T.evaluate("document.querySelector('.sh').outerHTML")
    chk('B12 library detail: player in the hero, back and favourite buttons kept, old two-frame controls gone',SQ['poster'] in sh and 'class="fxbk"' in sh and 'class="fxfv' in sh and 'fxths' not in sh and 'mxgo' in sh,sh[:300])
    T.reqs.clear();T.click('.sh .mxgo');T.wait_for_timeout(1800)
    st=T.evaluate("(()=>{const v=document.querySelector('.sh video');return v&&{m:v.muted,pi:v.playsInline,l:v.loop,pre:v.preload,c:v.controls,lab:v.getAttribute('aria-label'),t:v.currentTime,p:v.paused,src:v.getAttribute('src')}})()")
    mp=[u for u in T.reqs if u.endswith('.mp4')]
    chk('B13 tap Play: one clip request, muted/inline/loop/preload none/controls/accessible name, and it plays',st and st['m'] and st['pi'] and st['l'] and st['pre']=='none' and st['c'] and st['lab']=='Bodyweight Squat demonstration' and not st['p'] and st['t']>0 and len(mp)==1 and mp[0].endswith(SQ['video']),(st,mp))
    rs=[r for r in T.resps if r.url.endswith(SQ['video'])]
    chk('B14 the clip response is local, video/mp4, and its size matches the allowlist',rs and rs[-1].headers.get('content-type','').startswith('video/mp4') and int(rs[-1].headers.get('content-length',0))==SQ['video_bytes'] and rs[-1].url.startswith(B),[(r.url,r.headers) for r in rs][:1])
    T.evaluate("shClose()");T.wait_for_timeout(400)
    chk('B15 closing the sheet stops and releases the clip',T.evaluate(ACTIVE)==0 and T.evaluate("MXV===null"))
    tap(T,'Bodyweight Squat');a1=T.evaluate(ACTIVE)
    for k in range(10):
        T.evaluate(PLAYER,['Barbell Squat','Dumbbell Bench Press'][k%2]);T.click('#zq .mxgo');T.wait_for_timeout(60)
    T.wait_for_timeout(900)
    chk('B16 one clip at a time: after 10 rapid exercise switches only the last clip is loaded',a1==1 and T.evaluate(ACTIVE)==1 and T.evaluate("document.querySelector('#zq video').dataset.mxa")=='fedb--dumbbell-bench-press-v1',(a1,T.evaluate(ACTIVE)))
    T.evaluate("()=>{const r=document.getElementById('zq');r.innerHTML=exHero('Bodyweight Squat')}");T.wait_for_timeout(300)
    chk('B17 changing exercise releases the playing clip',T.evaluate(ACTIVE)==0 and T.evaluate("MXV===null"))
    T.reqs.clear();tap(T,'Barbell Squat');T.evaluate("()=>{const z=document.getElementById('zq');z.innerHTML=exHero('Barbell Squat')}");T.wait_for_timeout(500)
    chk('B18 a re-render of the same exercise keeps the clip playing (same element moved, no new request)',T.evaluate(ACTIVE)==1 and T.evaluate("!document.querySelector('#zq video').paused") and len([u for u in T.reqs if u.endswith(BS['video'])])==1)
    T.evaluate("()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'))}");T.wait_for_timeout(300)
    chk('B19 app hidden: clip stopped, src cleared, poster and Play button back',T.evaluate(ACTIVE)==0 and T.evaluate("!!document.querySelector('#zq .mxgo')"))
    T.evaluate("()=>{delete document.hidden}")
    T.evaluate("()=>{pref.gmap={...(pref.gmap||{}),'Bodyweight Squat':'0001'}}")
    chk('B20 a trainer\'s own picture choice on the device wins over the clip',T.evaluate("exMedia('Bodyweight Squat').kind")!='asset' and 'phase23' not in T.evaluate("exHero('Bodyweight Squat')"));T.evaluate("()=>{const g={...pref.gmap};delete g['Bodyweight Squat'];pref.gmap=g}")
    F=page(man(),mp4=lambda r,q:r.fulfill(status=404,body=''))
    tap(F,'Bodyweight Squat');F.wait_for_timeout(800)
    chk('B21 clip fails to load: poster stays with a short note, no Play button, nothing else breaks',F.evaluate(ACTIVE)==0 and SQ['poster'] in F.evaluate("document.getElementById('zq').innerHTML") and F.evaluate("!document.querySelector('#zq .mxgo')") and F.evaluate("exMedia('Bodyweight Squat').media")=='poster',F.evaluate("document.getElementById('zq').innerHTML")[:300])
    pb=man();pb['assets']['fedb--bodyweight-squat-v1']['poster']='phase23/media/fedb--missing-v1.jpg'
    P=page(pb);P.evaluate(PLAYER,'Bodyweight Squat');P.wait_for_timeout(900)
    chk('B22 poster fails to load: the 1.2.7 picture comes back for the session',P.evaluate("MXBAD.has('fedb--bodyweight-squat-v1')") and P.evaluate("exHero('Bodyweight Squat')")==P.evaluate("MXO.exHero('Bodyweight Squat')"))
    bad=T.evaluate("()=>{const m=JSON.parse(JSON.stringify(MX));m.assets['fedb--bodyweight-squat-v1'].poster='https://example.com/x.jpg';m.assets['fedb--barbell-squat-v1'].poster='../x.jpg';const o=MX;MX=m;const r=[exMedia('Bodyweight Squat').kind,exMedia('Barbell Squat').kind];MX=o;return r}")
    chk('B23 unsafe paths (other sites, ../) are refused and fall back',bad==['legacy-photo','legacy-photo'],bad)
    # 23C offline cache
    K=page(man(offline='cache',cache_mb=20));tap(K,'Bodyweight Squat')
    inC=K.evaluate("caches.open('tl-media-v1').then(c=>c.keys()).then(k=>k.map(r=>r.url))")
    chk('B24 cache mode: the played clip is stored (only that clip) and plays from the verified copy',any(u.endswith(SQ['video']) for u in inC) and not any(u.endswith(BS['video']) for u in inC) and K.evaluate("document.querySelector('#zq video').getAttribute('src').startsWith('blob:')") and K.evaluate("!document.querySelector('#zq video').paused"),inC)
    K.evaluate("mxStop()");K.context.set_offline(True);K.reqs.clear();tap(K,'Bodyweight Squat')
    chk('B25 offline: a cached clip still plays',K.evaluate("!!document.querySelector('#zq video')&&!document.querySelector('#zq video').paused"))
    tap(K,'Barbell Squat');K.wait_for_timeout(800)
    chk('B26 offline: a clip that was never played falls back to poster + note, logging untouched',K.evaluate(ACTIVE)==0 and K.evaluate("!!document.querySelector('#zq .mxna')") and K.evaluate("JSON.parse(localStorage.getItem('trainerlog1')).clients[0].sessions.length")==1)
    K.context.set_offline(False)
    L=page(man(offline='cache',cache_mb=0.05));tap(L,'Bodyweight Squat');tap(L,'Barbell Squat');L.wait_for_timeout(500)
    inL=L.evaluate("caches.open('tl-media-v1').then(c=>c.keys()).then(k=>k.map(r=>r.url))")
    chk('B27 cache budget: least recently used clip is evicted (budget 0.05 MB holds one clip)',any(u.endswith(BS['video']) for u in inL) and not any(u.endswith(SQ['video']) for u in inL),inL)
    bs=man(offline='cache');bs['assets']['fedb--bodyweight-squat-v1']['video_sha256']='0'*64
    S=page(bs);tap(S,'Bodyweight Squat');S.wait_for_timeout(500)
    chk('B28 cache mode: a file whose SHA-256 does not match is refused and not stored',S.evaluate(ACTIVE)==0 and not any(u.endswith(SQ['video']) for u in S.evaluate("caches.open('tl-media-v1').then(c=>c.keys()).then(k=>k.map(r=>r.url))")))
    Hm=page(man());chk('B29 http mode (default): nothing is put in the Cache API',Hm.evaluate("caches.has('tl-media-v1')")==False or Hm.evaluate("caches.open('tl-media-v1').then(c=>c.keys()).then(k=>k.length)")==0)
    Au=page(man(autoplay=True));Au.evaluate(PLAYER,'Bodyweight Squat');Au.wait_for_timeout(1500)
    Ar=page(man(autoplay=True),reduce=True);Ar.evaluate(PLAYER,'Bodyweight Squat');Ar.wait_for_timeout(1500)
    chk('B30 autoplay option: plays when on screen; never with reduced motion',Au.evaluate(ACTIVE)==1 and Ar.evaluate(ACTIVE)==0,(Au.evaluate(ACTIVE),Ar.evaluate(ACTIVE)))
    Au.evaluate("()=>{const z=document.getElementById('zq');z.style.top='3000px'}");Au.wait_for_timeout(700)
    chk('B31 scrolled off screen: the clip pauses',Au.evaluate("document.querySelector('#zq video').paused"))
    C=page(man(),'client/app.html');src=open(ROOT/'client'/'app.html',encoding='utf-8').read()
    chk('B32 client app reads ../media/ and resolves clips under ../phase23/media/ (built from index.html)',"MXP='../media/'" in src and C.evaluate("mxPath('phase23/media/x.mp4')")=='../phase23/media/x.mp4')
    tap(C,'Bodyweight Squat')
    chk('B33 client app: the clip plays from the app root',C.evaluate("!!document.querySelector('#zq video')&&!document.querySelector('#zq video').paused") and any(u==B+SQ['video'] for u in C.reqs),[u for u in C.reqs if 'mp4' in u])
    # ChatGPT review of PR 14: stale async loads, serialized bookkeeping, normalized URLs, observer cleanup
    LIVE="()=>window.__live.size"
    D=page(man(offline='cache'));D.evaluate("window.__slow=1500")
    D.evaluate(PLAYER,'Bodyweight Squat');D.click('#zq .mxgo');D.wait_for_timeout(150)
    D.evaluate(PLAYER,'Barbell Squat');D.click('#zq .mxgo');D.wait_for_timeout(2600)
    chk('B38 delayed cached load: the slower earlier request cannot take over playback or leave an object URL behind',D.evaluate(ACTIVE)==1 and D.evaluate("document.querySelector('#zq video').dataset.mxa")=='fedb--barbell-squat-v1' and D.evaluate("MXV.dataset.mxa")=='fedb--barbell-squat-v1' and D.evaluate(LIVE)==1,(D.evaluate(ACTIVE),D.evaluate(LIVE)))
    D.evaluate("mxStop()");D.wait_for_timeout(200)
    chk('B39 stopping releases the object URL',D.evaluate(LIVE)==0 and D.evaluate(ACTIVE)==0)
    D.evaluate(PLAYER,'Bodyweight Squat');D.click('#zq .mxgo');D.wait_for_timeout(150);D.evaluate("shClose(),mxStop()");D.wait_for_timeout(2200)
    chk('B40 closing during a delayed load: nothing starts afterwards and no object URL is created',D.evaluate(ACTIVE)==0 and D.evaluate(LIVE)==0 and D.evaluate("MXV===null"))
    D.evaluate("window.__slow=400;window.__slowk='squat'")
    for k in range(12):
        D.evaluate(PLAYER,['Bodyweight Squat','Barbell Squat','Dumbbell Bench Press'][k%3]);D.click('#zq .mxgo');D.wait_for_timeout(40)
    D.wait_for_timeout(1500)
    chk('B41 12 rapid switches with delayed cached loads: one clip loaded, at most one object URL alive',D.evaluate(ACTIVE)==1 and D.evaluate(LIVE)==1 and D.evaluate("document.querySelector('#zq video').dataset.mxa")=='fedb--dumbbell-bench-press-v1',(D.evaluate(ACTIVE),D.evaluate(LIVE)))
    D.evaluate("window.__slow=0;mxStop()")
    Q=page(man(offline='cache',cache_mb=20))
    qm=Q.evaluate("""async()=>{const ks=['fedb--bodyweight-squat-v1','fedb--barbell-squat-v1','fedb--dumbbell-bench-press-v1'];await Promise.all(ks.map(k=>mxSrc({...MX.assets[k],aid:k})));await MXQ;const c=await caches.open('tl-media-v1');const m=await (await c.match(MXMETA)).json();return{m:Object.keys(m).sort(),k:(await c.keys()).map(r=>r.url).sort()}}""")
    exp=sorted(B+MAN['assets'][k]['video'] for k in ['fedb--bodyweight-squat-v1','fedb--barbell-squat-v1','fedb--dumbbell-bench-press-v1'])
    chk('B42 three clips cached at the same moment: bookkeeping serialized, all three recorded under absolute URLs',qm['m']==exp and [k for k in qm['k'] if k.endswith('.mp4')]==exp and B+'media/cache-meta.json' in qm['k'],qm)
    Cc=page(man(offline='cache'),'client/app.html');tap(Cc,'Bodyweight Squat')
    ck=Cc.evaluate("caches.open('tl-media-v1').then(c=>c.keys()).then(k=>k.map(r=>r.url).sort())")
    chk('B43 client app uses the same normalized cache keys as the coach app (one copy per clip)',ck==sorted([B+SQ['video'],B+'media/cache-meta.json']) and Cc.evaluate("MXMETA")==B+'media/cache-meta.json',ck)
    O=page(man());O.evaluate(PLAYER,'Bodyweight Squat');O.wait_for_timeout(200)
    for k in range(20):O.evaluate("()=>{document.getElementById('zq').innerHTML=exHero(['Bodyweight Squat','Barbell Squat'][%d%%2])}"%k);O.wait_for_timeout(20)
    O.wait_for_timeout(300)
    chk('B44 replaced players: observer keeps only elements still on screen (no growing target list)',O.evaluate("MXOBS.size")==1 and O.evaluate("[...MXOBS].every(w=>w.isConnected)"),O.evaluate("MXOBS.size"))
    O.evaluate("document.querySelectorAll('#zq').forEach(x=>x.remove())");O.wait_for_timeout(50)
    for k in range(15):
        O.evaluate("libS('Bodyweight Squat')");O.wait_for_timeout(120);O.click('.sh .mxgo');O.wait_for_timeout(150);O.evaluate("shClose()");O.wait_for_timeout(330)
    O.evaluate("mxGc()")
    chk('B45 15 open/play/close rounds of the library detail: no clip left playing, no observer targets left, no object URLs',O.evaluate(ACTIVE)==0 and O.evaluate("MXV===null") and O.evaluate("MXOBS.size")==0 and O.evaluate(LIVE)==0 and len([u for u in O.reqs if u.endswith(SQ['video'])])>=1,(O.evaluate(ACTIVE),O.evaluate("MXOBS.size")))
    ex=[];
    for pg in(T,C):
        for r in CAND:
            got=pg.evaluate("n=>{const i=lxFind(n);return i==null?null:[exId(n),LX[i][0],LX[i][3]]}",r['name'])
            if got!=[r['id'],r['name'],r['equipment']]:ex.append((r['name'],got))
    chk('B34 all %d QC-pass candidate clips match the coach and client catalogs exactly (id, name, equipment)'%len(CAND),not ex,ex)
    ids=T.evaluate("()=>{const o={};LX.forEach((x,i)=>{if(!x[0]||i>=LXN0+CATA.filter(y=>!y.custom).length)return;const id=i<LXN0?'fedb:'+x[0].toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,''):(CATA.find(y=>y.name===x[0])||{}).id;o[x[0]]=id});return o}")
    chk('B35 every one of the %d definitions has the permanent id in media/exercise-ids.json'%len(ids),ids==IDS['definitions'])
    chk('B36 stored workouts unchanged (media is never written into data)',T.evaluate("JSON.parse(localStorage.getItem('trainerlog1'))")==DB)
    chk('B37 no page errors',not errs,errs)
    b.close()
print('%d checks, %d failed'%(len(H.res),sum(r.startswith('FAIL') for r in H.res)));print('ALL PASS' if H.ok else 'SOME FAILED')
sys.exit(0 if H.ok else 1)
