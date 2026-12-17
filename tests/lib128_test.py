"""Library 1.2.8 data, on top of Library 1.2.7 (decision D1): 17 logged exercise names point at the right definition.
Only the name -> definition table changes. Checks: the 17 names (coach and client app), every other name
unchanged from 1.2.6, stored data untouched, history still found by name. Mocked Supabase, no network."""
import sys,json
sys.argv=sys.argv[:1]
from p121_backend import *
import p121_backend as H
from paths import HERE
def chk(n,c,i=''):
    H.ok&=bool(c);H.res.append(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:600]));print(H.res[-1],flush=True)
D1={'split squat':'Split Squat with Dumbbells','barbell split squat':'Barbell Split Squat (Stationary)','reverse lunge':'Dumbbell Rear Lunge','single leg press':'Single-Leg Leg Press','kettlebell swing':'Two-Hand Kettlebell Swing','cable curl':'Standing Biceps Cable Curl','lateral raise machine':'Plate-Loaded Lateral Raise','step up':'Dumbbell Step Ups','walking lunge':'Bodyweight Walking Lunge','rear delt fly':'Reverse Flyes','cable hammer curl':'Cable Hammer Curls - Rope Attachment','jump squat':'Freehand Jump Squat','clap push up':'Plyo Push-up','low cable fly':'Low Cable Crossover','lateral cable raise':'Standing Low-Pulley Deltoid Raise','cable bench press':'Cable Chest Press','assisted pull up':'Band Assisted Pull-Up'}
BASE=json.load(open(HERE/'fixtures'/'lib127_resolution.json',encoding='utf-8'))
NAMES=['Split Squat','Single Leg Press','Kettlebell Swing','Rear Delt Fly','Cable Bench Press','Bench Press']
DB={'clients':[{'id':'c1','name':'Ana Ruiz','goal':'','inj':'','nt':'','bw':[],'gd':3,'prg':None,'sessions':[
  {'id':'s1','date':'2026-11-02','name':'Legs','fin':True,'ex':[{'n':n,'s':'2','r':'8','w':'40','sl':[{'r':'8','w':'40','d':True},{'r':'8','w':'45','d':True}]} for n in NAMES]},
  {'id':'s2','date':'2026-11-09','name':'Legs','fin':True,'ex':[{'n':n,'s':'1','r':'8','w':'50','sl':[{'r':'8','w':'50','d':True}]} for n in NAMES]}]}],'tpl':[]}
PREF={'s':'name','v':'list','mig1':1}
RES="(ks)=>Object.fromEntries(ks.map(k=>{const i=lxFind(k);return[k,i==null?null:LX[i][0]]}))"
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    def newpage(url,init=None,args=None):
        ctx=b.new_context(viewport={'width':390,'height':800});ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler);pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:d.accept());pg.goto(url)
        if init:pg.evaluate(init,args);pg.reload()
        pg.wait_for_timeout(900);return pg
    init='([d,pf])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify(pf))}'
    A=newpage(B+'index.html',init,[DB,PREF]);ev=A.evaluate
    r=ev(RES,list(D1))
    bad={k:(r[k],t) for k,t in D1.items() if r[k]!=t}
    chk('D1 coach app: all 17 logged names resolve to the D1 definition',not bad,bad)
    for k,t in D1.items():
        if BASE['resolve'].get(k)==t:chk('D1b %s already pointed at %s in the baseline'%(k,t),False)
    others=[k for k in BASE['resolve'] if k not in D1];r2=ev(RES,others)
    bad={k:(r2[k],BASE['resolve'][k]) for k in others if r2[k]!=BASE['resolve'][k]}
    chk('D2 coach app: every other mapped or pictured name (%d) resolves exactly as the running 1.2.7 candidate did'%len(others),len(others)>150 and not bad,bad)
    chk('D3 the baseline really had the wrong definitions (split squat -> the stretch, single leg press -> two-leg Leg Press)',BASE['resolve']['split squat']=='Split Squats' and BASE['resolve']['single leg press']=='Leg Press')
    ev("sv()");A.wait_for_timeout(300)
    st=ev("JSON.parse(localStorage.getItem('trainerlog1'))")
    names=[e['n'] for c in st['clients'] for s in c['sessions'] for e in s['ex']]
    chk('D4 stored workouts keep every exercise name exactly as logged (no rename or merge)',names==[n for _ in range(2) for n in NAMES],names)
    sets=[(e['n'],[(x['r'],x['w']) for x in e['sl']]) for c in st['clients'] for s in c['sessions'] for e in s['ex']]
    exp=[(n,[('8','40'),('8','45')]) for n in NAMES]+[(n,[('8','50')]) for n in NAMES]
    chk('D5 stored sets and weights unchanged',sets==exp,sets)
    h=ev("NS=>NS.map(n=>hRows('c1',n,'').length)",NAMES)
    chk('D6 history is still found by the logged name (2 workouts each)',h==[2]*len(NAMES),h)
    chk('D7 the how-to for a repointed name is the new definition (Split Squat no longer shows the stretch)','Split Squat with Dumbbells'==ev("LX[lxFind('Split Squat')][0]") and ev("LX[lxFind('Split Squat')][7]")!='stretching')
    import re
    lit=lambda f:re.search(r'const XM=\{[^}]*\}',open(ROOT/f,encoding='utf-8').read()).group(0)
    chk('D8 client app: carries the identical name -> definition table (built from index.html, not hand-edited)',lit('index.html')==lit('client/app.html') and "'rear delt fly'" not in lit('client/app.html') and '"rear delt fly":591' in lit('client/app.html'))
    ex=ev("(()=>{const i=LX.findIndex(x=>x[0]=='Smith Single-Leg Split Squat');pref.exmap={...(pref.exmap||{}),'Split Squat':i};MUC&&MUC.clear&&MUC.clear();return LX[lxFind('Split Squat')][0]})()")
    chk('D10 a trainer\'s own re-match on the device (pref.exmap) still wins over the new table',ex=='Smith Single-Leg Split Squat',ex)
    chk('D9 no page errors',not errs,errs)
    b.close()
print('%d checks, %d failed'%(len(H.res),sum(r.startswith('FAIL') for r in H.res)));print('ALL PASS' if H.ok else 'SOME FAILED')
sys.exit(0 if H.ok else 1)
