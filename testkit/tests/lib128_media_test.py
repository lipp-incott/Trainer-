"""[1.6.0] The older demonstrations are gone from both apps: clips, photo sequences, YouTube, "View in 3D" buttons.
The strictest case is served: a media/manifest.json with clips that carry valid approvals, built by the real builder from
ChatGPT's real phase23/media clips. Until 1.5.1 these played; now nothing may ask for them. Every exercise of the library is drawn."""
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
# what a demonstration of the older kinds needs, in the code of the finished apps
OLD={'video element':r"<video|createElement\('video'\)",'YouTube':r'youtu\.?be|xXq-B2esF9Y','embedded page':r'<iframe|createElement\(.iframe','photo sequence':r'@keyframes lxf|lxSpd|lxFr\(|\$\{i\}b"|class="b"','clip player':r'\bmx(Play|Player|Hero|Src|Load|Asset)\b|tl-media-v1|media/manifest\.json|MXP','second button':r'>\s*View in 3D|class="d3b"|d3Btn'}
for f in('index.html','client/app.html'):
    t=(ROOT/f).read_text(encoding='utf-8');r={k:re.search(x,t) and re.search(x,t)[0] for k,x in OLD.items()}
    chk('B1 '+f+': no code for a video, a photo sequence, an embedded page, a clip or a second demonstration button is left',not any(r.values()),r)
SCAN="""async L=>{const bad=[],W=ms=>new Promise(r=>setTimeout(r,ms));const look=(n,w,el)=>{const x=el.querySelector('video,audio,iframe,embed,object,.mxpl,.mxgo,.fxsp,.fxths,.csdvideo,.d3b,a[href*="youtu"],a[href*="search_query"]');if(x)bad.push([n,w,x.outerHTML.slice(0,80)]);const q=[...el.querySelectorAll('img[data-ex]')];if(q.some(i=>/b$/.test(i.dataset.ex)))bad.push([n,w,'second photo'])};
 const d=document.createElement('div');for(const n of L){for(const[v]of[[''],...vOpts(n)]){d.innerHTML=exHowP(n,v);look(n,'How-To '+v,d);if(d.querySelectorAll('.lxi img').length>1)bad.push([n,'How-To','two pictures'])}d.innerHTML=pkTh(n)+gvTh(n)+xth(n)+d3Hero(n);look(n,'pictures',d)}return bad}"""
PAGE="""n=>{libS(n);const s=SH.at(-1),r=[...s.querySelectorAll('video,iframe,.mxgo,.fxsp,.fxths,.d3b')].length,i=s.getAnimations({subtree:true}).filter(a=>a.animationName==='lxf').length,o=[r,i,s.querySelectorAll('.d3h.d3pg,.d3no').length,/Watch video|Find video|View in 3D/.test(s.innerText)];shClose();return o}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--ignore-gpu-blocklist']);errs=[]
    for url in('index.html','client/app.html'):
        K='coach: ' if url=='index.html' else 'client: '
        ctx=b.new_context(viewport={'width':390,'height':800});ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler)
        ctx.route('**/media/manifest.json',lambda route,req:route.fulfill(status=200,headers={'content-type':'application/json'},body=json.dumps(MAN)))
        pg=ctx.new_page();reqs=[];pg.on('request',lambda r:reqs.append(r.url));pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:d.accept());pg.goto(B+url)
        if url.startswith('client'):
            sc=sess('cl@x.com');pg.evaluate("([s])=>{localStorage.clear();localStorage.setItem('tlc_sb',JSON.stringify({at:s.access_token,rt:s.refresh_token,exp:Date.now()+3600000,uid:s.user.id,email:'cl@x.com'}));localStorage.setItem('tlc_link',JSON.stringify({id:'S1',coach:false,name:'Sam'}))}",[sc])
        else:pg.evaluate('([d,pf])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify(pf))}',[DB,PREF])
        reqs.clear();pg.goto(B+url);pg.wait_for_timeout(2000)
        L=pg.evaluate("()=>[...new Set([...LX.map(x=>x[0]),...Object.keys(catLib()),...Object.keys(XTD)])]")
        r=pg.evaluate(SCAN,L);chk(K+'B2 all %d library names with their variations: How-To, lists, workout rows and the exercise page hold one still picture or the 3D figure, nothing that plays in the old way'%len(L),len(L)>900 and r==[],r[:5])
        r={n:pg.evaluate(PAGE,n) for n in NAMES+['Cable Step Down','Stomach Vacuum','Half Squat Step Down']};chk(K+'B3 the opened exercise page has exactly one place for the demonstration and no link or button to another one',all(x==[0,0,1,False] for x in r.values()),r)
        pg.wait_for_timeout(600);bad=[u for u in reqs if re.search(r'\.mp4|\.webm|phase23|manifest\.json|cache-meta|youtu|ytimg',u)];chk(K+'B4 no clip, clip list or outside film is asked for, although an approved one is offered',not bad,bad[:4])
        x=pg.evaluate("()=>{libS('Cable Step Down');const s=SH.at(-1),r=[!!s.querySelector('.d3pg'),s.querySelector('#fxtab').innerText.includes('raised step'),exHowP('Cable Step Down').includes('raised step')];shClose();return r}");chk(K+'B5 Cable Step Down: the 3D figure instead of the YouTube film, its written steps stay',x==[True,True,True],x)
        x=pg.evaluate("()=>[exMedia('Squat').frames.length,exMedia('Dead Hang').frames]");chk(K+'B6 the older pictures are not deleted, only no longer played',x==[2,None],x);ctx.close()
    chk('B7 no JavaScript errors',not errs,errs[:4]);b.close()
print('%d checks: %d failed'%(len(H.res),sum(1 for r in H.res if r.startswith('FAIL'))))
print('ALL PASSED' if H.ok else 'NOT ALL PASSED');sys.exit(0 if H.ok else 1)
