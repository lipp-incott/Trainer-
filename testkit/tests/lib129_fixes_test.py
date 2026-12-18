"""Library 1.2.9 section 7 fixes (mocked Supabase, local files only).
  F1 zero weight: an explicit planned weight of 0 is no longer rewritten to blank when the exercise is opened.
  F2 cross-tab cache bookkeeping: two tabs updating the video-cache record at once no longer lose updates (Web Locks).
Point TL_ROOT at an older app to see the failures this fixes."""
import sys,json,datetime as _dt
sys.argv=sys.argv[:1]
from p121_backend import *
import p121_backend as H
def chk(n,c,i=''):
    H.ok&=bool(c);H.res.append(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:600]));print(H.res[-1],flush=True)
T=_dt.date.today().isoformat()
def seed():
    return {'clients':[{'id':'c1','name':'Ana','goal':'','inj':'','nt':'','bw':[],'gd':3,'prg':None,'sessions':[
     {'id':'s1','date':T,'name':'Legs','fin':False,'ex':[
       {'n':'Bodyweight Squat','s':'2','r':'10','w':'0','sl':[{'r':'10','w':'0','d':False},{'r':'10','w':'0','d':False}]},
       {'n':'Barbell Squat','s':'2','r':'5','w':'0','sl':[{'r':'5','w':'0','d':False},{'r':'5','w':'0','d':False}]},
       {'n':'Bench Press','s':'2','r':'5','w':'','sl':[{'r':'5','w':'','d':False},{'r':'5','w':'','d':False}]}]}]}],'tpl':[]}
W="()=>JSON.parse(localStorage.getItem('trainerlog1')).clients[0].sessions[0].ex.map(e=>e.w)"
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    def page(ctx,url='index.html'):
        pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:d.accept());pg.goto(B+url);return pg
    ctx=b.new_context(viewport={'width':390,'height':844});ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler)
    A=page(ctx);A.evaluate('([d])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify({mig1:1}))}',[seed()]);A.reload();A.wait_for_timeout(1200)
    A.evaluate("go('client','c1');setTab('workout')");A.wait_for_timeout(300)
    for j in range(3):A.evaluate("j=>xTap('s1',j)",j);A.wait_for_timeout(300);A.evaluate("while(SH.length)shClose()");A.wait_for_timeout(200)
    A.evaluate("flushSv()");A.wait_for_timeout(300)
    chk('F1a opening exercises whose planned weight is 0 keeps "0" (was rewritten to blank and saved ~20 s later)',A.evaluate(W)==['0','0',''],A.evaluate(W))
    r=A.evaluate("""()=>{const t=(n,ws)=>{const e={n,s:'',r:'',w:'x',sl:ws.map(w=>({r:'5',w}))};sy(e);return e.w};
      return [t('Barbell Squat',['0','0']),t('Barbell Squat',['','']),t('Barbell Squat',['0','20']),t('Barbell Squat',['60','40']),t('Barbell Squat',[]),t('Barbell Squat',['0',''])]}""")
    chk('F1b summary weight: all 0 -> "0"; all blank -> ""; 0 and 20 -> "20"; 60/40 -> "60"; no sets -> ""; 0 and blank -> "0"',r==['0','','20','60','','0'],r)
    ws=A.evaluate("(()=>{const e={n:'Barbell Squat',s:'',r:'',w:'',sl:[{r:'5',w:'0',wu:1},{r:'5',w:'',d:false}]};sy(e);return e.w})()")
    chk('F1c warm-up sets still do not count toward the summary weight',ws=='',ws)
    tw=A.evaluate("(()=>{const e={n:'Plank',s:'',r:'',w:'x',sl:[{r:'60',w:'0'}]};sy(e);return e.w})()")
    chk('F1d exercises not tracked by weight still get no summary weight',tw=='' if A.evaluate("!isWT('Plank')") else True,tw)
    vol=A.evaluate("vol(S_('s1'))")
    chk('F1e workout volume unchanged by the fix (0-weight sets add no volume)',vol==0,vol)
    # client app is generated from the same code
    cs=(ROOT/'client'/'app.html').read_text(encoding='utf-8');ix=(ROOT/'index.html').read_text(encoding='utf-8')
    k1="W.some(x=>String(x.w==null?'':x.w).trim()!==''&&+x.w===0)?'0':''";k2="navigator.locks.request('tl-media-cache'"
    chk('F1f/F2a the generated client app carries both fixes',k1 in ix and k1 in cs and k2 in ix and k2 in cs)
    # F2: two tabs (same origin, shared Cache API) bump one counter in the cache record 8 times each, concurrently
    P1=page(ctx);P2=page(ctx,'index.html');P1.wait_for_timeout(1200);P2.wait_for_timeout(1200)
    P1.evaluate("caches.open('tl-media-v1').then(c=>c.put(MXMETA,new Response('{\"n\":0}')))")
    BUMP="""()=>Promise.all(Array.from({length:8},()=>mxSer(async()=>{const c=await caches.open('tl-media-v1');const m=await mxMeta(c);
      await new Promise(r=>setTimeout(r,15+Math.random()*25));m.n=(m.n||0)+1;await c.put(MXMETA,new Response(JSON.stringify(m)))}))).then(()=>1)"""
    P1.evaluate('(f=>{window.__p=f()})('+BUMP+'),0');P2.evaluate('(f=>{window.__p=f()})('+BUMP+'),0')   # both start before either finishes
    P1.evaluate('window.__p');P2.evaluate('window.__p')
    n=P1.evaluate("caches.open('tl-media-v1').then(c=>c.match(MXMETA)).then(r=>r.json()).then(j=>j.n)")
    chk('F2b two tabs updating the video-cache record at the same time: no update is lost (16 of 16)',n==16,n)
    single=P1.evaluate("(async()=>{const o=[];await Promise.all([1,2,3].map(i=>mxSer(async()=>{o.push('s'+i);await new Promise(r=>setTimeout(r,10));o.push('e'+i)})));return o.join(',')})()")
    chk('F2c within one tab the bookkeeping is still strictly one at a time, in order',single=='s1,e1,s2,e2,s3,e3',single)
    chk('F2d without Web Locks the old in-tab queue is used (no error)',P1.evaluate("(async()=>{const L=navigator.locks;Object.defineProperty(navigator,'locks',{value:undefined,configurable:true});try{return await mxSer(async()=>7)}finally{Object.defineProperty(navigator,'locks',{value:L,configurable:true})}})()")==7)
    chk('F3 no JavaScript errors',not errs,errs[:5])
    b.close()
print('%d checks: %d failed'%(len(H.res),sum(1 for x in H.res if x.startswith('FAIL'))))
print('ALL PASSED' if H.ok else 'NOT ALL PASSED');sys.exit(0 if H.ok else 1)
