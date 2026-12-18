"""Library 1.2.8: custom-exercise muscles are counted (mus() fix).
Before: custom exercises store app muscle keys (quads, hams, delts...) but mus() read them as library words, so
8 of 13 were dropped. Checks the fix, that all 924 built-in/catalog definitions give exactly the 1.2.7 result,
and that a trainer's own muscle settings still win. Mocked Supabase, no network."""
import sys,json,re
sys.argv=sys.argv[:1]
from p121_backend import *
import p121_backend as H
from paths import HERE
def chk(n,c,i=''):
    H.ok&=bool(c);H.res.append(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:600]));print(H.res[-1],flush=True)
BASE=json.load(open(HERE/'fixtures'/'lib127_library_mus.json',encoding='utf-8'))['mus']
KEYS=['chest','delts','tri','bi','fore','lats','traps','lback','abs','quads','hams','glutes','calves']
DB={'clients':[{'id':'c1','name':'Ana Ruiz','goal':'','inj':'','nt':'','bw':[],'gd':3,'prg':None,'sessions':[]}],'tpl':[]}
CX={'cx:t1':{'id':'cx:t1','name':'Zq Test Press','eq':'machine','track':'w','pri':['quads','hams'],'sec':['delts','tri','glutes'],'aliases':[],'pattern':'','vars':[],'steps':[]}}
for k in KEYS:CX['cx:k'+k]={'id':'cx:k'+k,'name':'Zq Only '+k,'eq':'other','track':'w','pri':[k],'sec':[],'aliases':[],'pattern':'','vars':[],'steps':[]}
PREF={'s':'name','v':'list','mig1':1,'cx':CX}
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    ctx=b.new_context(viewport={'width':390,'height':800});ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler);pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:d.accept());pg.goto(B+'index.html')
    pg.evaluate('([d,pf])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify(pf))}',[DB,PREF]);pg.reload();pg.wait_for_timeout(900);ev=pg.evaluate
    m=ev("mus('Zq Test Press')")
    chk('M1 the reported case: main quads+hamstrings, secondary shoulders+triceps+glutes are all counted',m=={'quads':1,'hams':1,'delts':0.5,'tri':0.5,'glutes':0.5},m)
    one=ev("K=>Object.fromEntries(K.map(k=>[k,mus('Zq Only '+k)]))",KEYS)
    bad={k:v for k,v in one.items() if v.get(k)!=1}
    chk('M2 each of the 13 muscle choices, picked alone as main, is counted as main (before the fix 8 were dropped)',not bad,bad)
    lib=ev("()=>{MUC.clear();const o={};LX.forEach(x=>{if(x[0]&&!/^Zq /.test(x[0]))o[x[0]]=mus(x[0])});return o}")
    diff=[k for k in BASE if lib.get(k)!=BASE[k]]
    chk('M3 all %d built-in and catalog definitions give exactly the 1.2.7 muscles'%len(BASE),len(BASE)>=924 and not diff,diff[:10])
    ev("()=>{pref.mus={...(pref.mus||{}),'Zq Test Press':{chest:1}};MUC.clear()}")
    chk('M4 a trainer\'s own muscle setting for a custom exercise still wins',ev("mus('Zq Test Press')")=={'chest':1})
    ev("()=>{const o={...pref.mus};delete o['Zq Test Press'];pref.mus=o;MUC.clear()}")
    h=ev("heat([{ex:[{n:'Zq Test Press',sl:[{r:'8',w:'50',d:true},{r:'8',w:'50',d:true}]}]}])")
    chk('M5 the muscle heat map counts the custom exercise\'s quads and hamstrings',h.get('quads',0)>0 and h.get('hams',0)>0,h)
    code=lambda f:re.search(r'function musD\(n\)\{[^\n]*',open(ROOT/f,encoding='utf-8').read()).group(0)
    chk('M6 the client app has the same fixed code (built from index.html, not hand-edited)',code('index.html')==code('client/app.html') and "MORD.includes(x)" in code('client/app.html'))
    chk('M7 no page errors',not errs,errs)
    b.close()
print('%d checks, %d failed'%(len(H.res),sum(r.startswith('FAIL') for r in H.res)));print('ALL PASS' if H.ok else 'SOME FAILED')
sys.exit(0 if H.ok else 1)
