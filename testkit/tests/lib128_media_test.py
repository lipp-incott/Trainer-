"""Library 1.2.8 Phase 23A: media manifest, one resolver, fallback (format-independent). Mocked Supabase, no network.
Empty or missing manifest = every picture function returns exactly the 1.2.7 output. A mapped asset's poster is shown
in the exercise hero, How-To panel, picker and library; device picture choice wins; a broken poster falls back."""
import sys,json,re,shutil,tempfile,base64
sys.argv=sys.argv[:1]
from p121_backend import *
import p121_backend as H
def chk(n,c,i=''):
    H.ok&=bool(c);H.res.append(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:600]));print(H.res[-1],flush=True)
IDS=json.load(open(ROOT/'media'/'exercise-ids.json',encoding='utf-8'))
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==')
NAMES=['Squat','Bench','Bench Press','Deadlift','Split Squat','Lat Pulldown','Cable Row','Face Pull','Plank','Hip Thrust','Kettlebell Swing','Rear Delt Fly','Lateral Cable Raise','Cossack Squat','Assisted Pull Up','Zq Unknown Move']
DB={'clients':[{'id':'c1','name':'Ana Ruiz','goal':'','inj':'','nt':'','bw':[],'gd':3,'prg':None,'sessions':[{'id':'s1','date':'2026-11-02','name':'A','fin':True,'ex':[{'n':'Squat','s':'1','r':'5','w':'100','sl':[{'r':'5','w':'100','d':True}]}]}]}],'tpl':[]}
PREF={'s':'name','v':'list','mig1':1}
SQ=IDS['names']['squat'];BP=IDS['names']['bench']
MAN={'version':1,'assets':{'a-squat':{'poster':'test/sq.png','width':1,'height':1,'alt':'Squat demo','licence':'test','author':'test'},'a-squat-low':{'poster':'test/sql.png','alt':'Low bar','licence':'test','author':'test'},'a-bad':{'poster':'test/missing.png','alt':'x','licence':'t','author':'t'}},
     'map':{SQ:{'default':'a-squat','variants':{'low-bar':'a-squat-low'}},BP:{'default':'a-bad'}}}
FN="(ns)=>Object.fromEntries(ns.map(n=>{const i=lxFind(n);return[n,[exHero(n),exHowP(n),pkTh(n),gvTh(n),lxImg(i)]]}))"
FNO="(ns)=>Object.fromEntries(ns.map(n=>{const i=lxFind(n);return[n,[MXO.exHero(n),MXO.exHowP(n),MXO.pkTh(n),MXO.gvTh(n),MXO.lxImg(i)]]}))"
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    def page(man,url='index.html',pref=None):
        ctx=b.new_context(viewport={'width':390,'height':800});ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler)
        def mf(route,req):
            if man is None:return route.fulfill(status=404,body='')
            return route.fulfill(status=200,headers={'content-type':'application/json'},body=json.dumps(man))
        ctx.route('**/media/manifest.json',mf)
        ctx.route('**/media/test/s*.png',lambda r,q:r.fulfill(status=200,headers={'content-type':'image/png'},body=PNG))
        ctx.route('**/media/test/missing.png',lambda r,q:r.fulfill(status=404,body=''))
        pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:d.accept());pg.goto(B+url)
        pg.evaluate('([d,pf])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify(pf))}',[DB,pref or PREF]);pg.reload();pg.wait_for_timeout(1200);return pg
    E=page({'version':1,'assets':{},'map':{}})
    a=E.evaluate(FN,NAMES);o=E.evaluate(FNO,NAMES)
    chk('A1 empty manifest: hero, How-To, picker, icon and library pictures identical to 1.2.7 for %d names'%len(NAMES),a==o,[k for k in a if a[k]!=o[k]])
    chk('A2 empty manifest: exMedia still reports the legacy sources (photos/icon/none)',E.evaluate("['Squat','Zq Unknown Move'].map(n=>exMedia(n).kind)")==['legacy-photo','none'],E.evaluate("['Squat','Zq Unknown Move'].map(n=>exMedia(n).kind)"))
    N=page(None);a2=N.evaluate(FN,NAMES)
    chk('A3 manifest missing (404): pictures identical to 1.2.7, no errors',a2==o and not errs,errs)
    T=page(MAN);T.wait_for_timeout(400)
    h=T.evaluate("exHero('Squat')");chk('A4 mapped exercise: the hero shows the manifest poster with alt text',"media/test/sq.png" in h and 'alt="Squat demo"' in h and 'data-mx="a-squat"' in h,h)
    hp=T.evaluate("exHowP('Squat')");chk('A5 How-To panel: poster replaces the old picture, steps unchanged',"media/test/sq.png" in hp and hp.split('<ol class="lxo">')[1]==T.evaluate("MXO.exHowP('Squat')").split('<ol class="lxo">')[1],hp[:300])
    chk('A6 picker and library thumbnails use the poster',"media/test/sq.png" in T.evaluate("pkTh('Squat')") and "media/test/sq.png" in T.evaluate("lxImg(lxFind('Squat'))"))
    chk('A7 a variation with its own asset gets it; an unmapped variation falls back to the exercise asset',T.evaluate("exMedia('Squat','low-bar').aid")=='a-squat-low' and T.evaluate("exMedia('Squat','paused').aid")=='a-squat',T.evaluate("[exMedia('Squat','low-bar').aid,exMedia('Squat','paused').aid]"))
    un=[n for n in NAMES if T.evaluate('n=>exId(n)',n) not in(SQ,BP)];chk('A8 unmapped exercises keep their 1.2.7 pictures',T.evaluate(FN,un)=={k:o[k] for k in un})
    T.evaluate("()=>{pref.gmap={...(pref.gmap||{}),'Squat':'0001'}}");chk('A9 a trainer\'s own picture choice on the device wins over the manifest',T.evaluate("exMedia('Squat').kind")!='asset' and 'media/test' not in T.evaluate("exHero('Squat')"));T.evaluate("()=>{const g={...pref.gmap};delete g['Squat'];pref.gmap=g}")
    T.evaluate("()=>{document.body.insertAdjacentHTML('beforeend','<div id=zq>'+exHero('Bench')+'</div>')}");T.wait_for_timeout(800)
    chk('A10 a poster that fails to load is skipped for the session and the 1.2.7 picture comes back',T.evaluate("MXBAD.has('a-bad')") and T.evaluate("exHero('Bench')")==T.evaluate("MXO.exHero('Bench')"))
    bad=T.evaluate("()=>{MX={version:1,assets:{x:{poster:'https://example.com/x.png'},y:{poster:'../x.png'}},map:{'"+SQ+"':{default:'x'},'"+BP+"':{default:'y'}}};return [exMedia('Squat').kind,exMedia('Bench').kind]}")
    chk('A11 unsafe poster paths (other sites, ../) are refused and fall back',bad==['legacy-photo','legacy-photo'],bad)
    st=T.evaluate("JSON.parse(localStorage.getItem('trainerlog1'))");chk('A12 stored workouts unchanged (media is never written into data)',st==DB,st)
    C=page(MAN,'client/app.html');C.wait_for_timeout(400)
    src=open(ROOT/'client'/'app.html',encoding='utf-8').read()
    chk('A13 client app reads ../media/ (built from index.html, not hand-edited)',"MXP='../media/'" in src and "MXP='media/'" not in src)
    ids=T.evaluate("()=>{const o={};LX.forEach((x,i)=>{if(!x[0]||i>=LXN0+CATA.filter(y=>!y.custom).length)return;const j=XM[x[0].toLowerCase()];const id=i<LXN0?'fedb:'+x[0].toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,''):(CATA.find(y=>y.name===x[0])||{}).id;o[x[0]]=id});return o}")
    chk('A14 every one of the %d definitions has the permanent id in media/exercise-ids.json (by definition, the same rule as exId)'%len(ids),ids==IDS['definitions'],[k for k in ids if ids[k]!=IDS['definitions'][k]][:10])
    chk('A15 no page errors',not errs,errs)
    b.close()
print('%d checks, %d failed'%(len(H.res),sum(r.startswith('FAIL') for r in H.res)));print('ALL PASS' if H.ok else 'SOME FAILED')
sys.exit(0 if H.ok else 1)
