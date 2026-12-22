"""Library 1.2.9 real 3D heat-map character (tools/lib129_hm3d_v2_patch.py, tools/hm3d_build.py).
The owner's model202.blend in its neutral pose (body-v2.glb), rendered with WebGL (software WebGL in headless Chromium).
Checks: lazy loading, a real render, colours painted on the mesh stay on their muscle at front, side, back and
in-between angles (ray-picked and read back from the rendered pixels), drag rotation through 360 degrees without
snapping or tab changes, tap to select, Front/Rear buttons, pinch zoom, GPU memory freed on leave, the 2D fallback
(no WebGL, failed download), payload budgets and the client app build. recEst is stubbed for exact colours.
TL_SHOTS=<dir> also saves screenshots."""
import sys,os,json,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
sys.argv=sys.argv[:1]
from p121_backend import *
from datetime import date,timedelta
res=[];bad=0
def chk(name,cond,info=''):
    global bad
    if not cond:bad+=1
    line=('PASS ' if cond else 'FAIL ')+name+('' if cond else '  -> '+str(info)[:400]);res.append(line);print(line,flush=True)
D=lambda n:(date.today()-timedelta(days=n)).isoformat()
def sess(i,d,name,ex,fin=True):return {'id':'s%d'%i,'date':d,'name':name,'fin':fin,'ex':[{'n':n,'s':'3','r':'8','w':w,'sl':[{'r':'8','w':w,'d':True} for _ in range(3)]} for n,w in ex]}
def seed():return {'clients':[{'id':'c1','name':'Maya Chen','goal':'','inj':'','nt':'','bw':[],'gd':3,'prg':None,'sessions':[sess(1,D(1),'Push',[('Barbell Bench Press - Medium Grip','135')]),sess(2,D(3),'Pull',[('Pendlay Row','115')])]}],'tpl':[]}
# every muscle gets a distinct, saturated colour so the rendered pixels show which muscle is painted where
STUB="""(()=>{const st={chest:'high',delts:'mod',tri:'mod',bi:'mild',fore:'low',lats:'high',traps:'mild',lback:'mod',abs:'low',quads:'high',hams:'mod',glutes:'mild',calves:'low'};
 window.recEst=()=>({asOf:Date.now(),estimate:true,note:'test',m:Object.fromEntries(Object.entries(st).map(([k,s])=>[k,{st:s,f:.5,last:'%s',d7:1,i7:0,trend:'flat',contrib:[],hist:[]}]))});R()})()"""%D(1)
SHOTS=os.environ.get('TL_SHOTS')
GL=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--ignore-gpu-blocklist']
DRAG="""([sel,x0,y0,dx,steps,ms])=>new Promise(res=>{const el=document.querySelector(sel);const r=el.getBoundingClientRect();const ev=(k,x,y)=>el.dispatchEvent(new PointerEvent(k,{bubbles:true,cancelable:true,pointerId:1,pointerType:'touch',isPrimary:true,clientX:r.left+x,clientY:r.top+y}));
 ev('pointerdown',x0,y0);let i=1;const st=()=>{if(i<=steps){ev('pointermove',x0+dx*i/steps,y0);i++;setTimeout(st,ms)}else{ev('pointerup',x0+dx,y0);res(1)}};setTimeout(st,ms)})"""
PINCH="""([sel,f])=>new Promise(res=>{const el=document.querySelector(sel);const r=el.getBoundingClientRect(),cx=r.left+r.width/2,cy=r.top+r.height/2;const ev=(k,i,x)=>el.dispatchEvent(new PointerEvent(k,{bubbles:true,cancelable:true,pointerId:i,pointerType:'touch',isPrimary:i==1,clientX:x,clientY:cy}));
 ev('pointerdown',1,cx-40);ev('pointerdown',2,cx+40);let i=1;const st=()=>{if(i<=6){const d=40+40*(f-1)*i/6;ev('pointermove',1,cx-d);ev('pointermove',2,cx+d);i++;setTimeout(st,20)}else{ev('pointerup',1,cx-40*f);ev('pointerup',2,cx+40*f);res(1)}};setTimeout(st,20)})"""
# For angle a and muscle k: take the vertices of k that face the camera most, project them exactly like the shader,
# ray-pick at that screen point and read the rendered pixel there. Returns [{k,x,y,pick,px:[r,g,b],tint:[r,g,b]}].
PROBE="""(ks)=>{const HSV=c=>{const[r,g,b]=c.map(v=>v/255),M=Math.max(r,g,b),m=Math.min(r,g,b),d=M-m;let h=0;if(d){h=M==r?((g-b)/d)%6:M==g?(b-r)/d+2:(r-g)/d+4;h=(h/6+1)%1}return[h,M?d/M:0]},HUE=(p,t)=>{const[a]=HSV(t),[b,s]=HSV(p),dh=Math.min(Math.abs(a-b),1-Math.abs(a-b));return s>.25&&dh<.09};const d=HM3.d,g=HM3.g,cv=HM3.cv,r=cv.getBoundingClientRect();hm3Draw();const V=hm3View(),c=Math.cos(V.a),s=Math.sin(V.a);
 const x2=document.createElement('canvas');x2.width=cv.width;x2.height=cv.height;const X=x2.getContext('2d');X.drawImage(cv,0,0);
 const out=[];for(const k of ks){const id=MORD.indexOf(k)+1;let best=null,bz=-1e9;
  for(let i=0;i<d.h.nv;i++){if(d.mid[i]!=id)continue;const px=d.fp[i*3],py=d.fp[i*3+1]-g.cy,pz=d.fp[i*3+2];const qx=c*px+s*pz,qz=-s*px+c*pz;
   /* prefer points near the middle of the muscle's visible side: depth toward camera */ if(qz>bz){bz=qz;best=[qx,py,qz]}}
  if(!best){out.push({k,none:1});continue}
  /* candidate points: small averaged patches of k around its most camera-facing vertices (same side of the body);
     the first patch whose ray hits k is used (a patch on the border of a neighbour can be hidden by it) */
  const C=[];for(let i=0;i<d.h.nv;i++){if(d.mid[i]!=id)continue;const px=d.fp[i*3],py=d.fp[i*3+1]-g.cy,pz=d.fp[i*3+2];const qx=c*px+s*pz,qz=-s*px+c*pz;if(qz>bz-.03&&Math.hypot(qx-best[0],py-best[1])<.08)C.push([qx,py,qz])}
  C.sort((u,v)=>v[2]-u[2]);let res=null;
  for(let t=0;t<Math.min(8,C.length);t++){const e=C[Math.floor(t*C.length/8)];let sx=0,sy=0,sz=0,n=0;for(const q of C)if(Math.hypot(q[0]-e[0],q[1]-e[1])<.012){sx+=q[0];sy+=q[1];sz+=q[2];n++}
   const q=[sx/n,sy/n,sz/n],w=V.D-q[2],nx=q[0]*V.F/V.asp/w,ny=q[1]*V.F/w,cx=r.left+(nx+1)/2*r.width,cy=r.top+(1-ny)/2*r.height;
   const ix=Math.round((cx-r.left)/r.width*cv.width),iy=Math.round((cy-r.top)/r.height*cv.height),Q=X.getImageData(ix-2,iy-2,5,5).data,p=[0,0,0,0];for(let j=0;j<100;j++)p[j%4]+=Q[j]/25;
   const o={k,x:cx,y:cy,pick:hm3Pick(cx,cy),px:p.slice(0,3).map(Math.round),a:p[3],tint:(HM3.col[k]||[]).map(v=>Math.round(v*255))};if(!res)res=o;if(o.pick==k&&HUE(o.px,o.tint)){res=o;break}}
  out.push(res)}
 return out}"""
def hue_ok(px,tint):
    # the painted pixel leans toward the muscle colour: its strongest channel matches the tint's strongest channel
    # (or the tint is grey) and it is not the plain grey skin
    import colorsys
    th,ts,_=colorsys.rgb_to_hsv(*[v/255 for v in tint]);ph,ps,pv=colorsys.rgb_to_hsv(*[v/255 for v in px])
    dh=min(abs(th-ph),1-abs(th-ph));return ps>.25 and dh<.09
with sync_playwright() as p:
    exe=os.environ.get('TL_CHROMIUM')
    b=p.chromium.launch(args=GL,**({'executable_path':exe} if exe else {}));errs=[]
    def page(init=None,route=None,w=390,h=844):
        ctx=b.new_context(viewport={'width':w,'height':h},has_touch=True,is_mobile=True,device_scale_factor=2 if SHOTS else 1);ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler)
        if init:ctx.add_init_script(init)
        if route:ctx.route(route,lambda r:r.abort())
        pg=ctx.new_page();pg.reqs=[];pg.on('request',lambda r:pg.reqs.append(r.url));pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:d.accept());pg.goto(B+'index.html')
        pg.evaluate('([d,pf])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify(pf))}',[seed(),{'mig1':1,'swipeOn':1}]);pg.reload();pg.wait_for_timeout(800)
        return pg
    def ready(pg,ms=15000):
        try:pg.wait_for_function("HM3.st==2&&!!HM3.gl&&document.querySelector('.hmv.g3 canvas.hm3c')",timeout=ms);return True
        except Exception:return False
    def shot(pg,n):
        if SHOTS:Path(SHOTS).mkdir(parents=True,exist_ok=True);pg.locator('.hmv').screenshot(path=str(Path(SHOTS)/(n+'.png')))
    P=page()
    P.evaluate("go('client','c1');setTab('overview')");P.wait_for_timeout(400)
    chk('nothing 3D is downloaded before the heat map is shown (lazy)',not any('media/heatmap/body-v' in u or 'meshopt_decoder' in u for u in P.reqs),[u for u in P.reqs if 'heatmap' in u])
    P.evaluate(STUB);P.evaluate("setTab('body')")
    ok=ready(P)
    chk('opening Progress loads the 3D character and shows it in place of the flat map',ok and P.evaluate("getComputedStyle(document.querySelector('.hmvw[data-v=front]')).visibility")=='hidden',P.evaluate("[HM3.st,HM3.err]"))
    chk('the model comes from the app folder as one .glb file (no CDN)',all(u.startswith(B) for u in P.reqs if 'heatmap/' in u) and any(u.endswith('media/heatmap/body-v2.glb') for u in P.reqs))
    hd=P.evaluate("HM3.d.h")
    chk('the mesh is the optimized neutral-pose body with every app muscle mapped',hd['nv']<65536 and 20000<=hd['tri']<=60000 and hd['muscles']==P.evaluate("MORD") and P.evaluate("MORD.every((k,i)=>HM3.d.mid.includes(i+1))"),{k:hd[k] for k in ('nv','tri')})
    sz={n:(ROOT/'media'/'heatmap'/n).stat().st_size for n in ('body-v2.glb','meshopt_decoder.js')}
    gb=(ROOT/'media'/'heatmap'/'body-v2.glb').read_bytes();G=json.loads(gb[20:20+struct.unpack('<I',gb[12:16])[0]])
    chk('the .glb is a valid container with a still character: no animation, no skeleton, one mesh',gb[:4]==b'glTF' and struct.unpack('<II',gb[4:12])==(2,len(gb)) and not any(k in G for k in ('animations','skins')) and len(G['meshes'])==1 and G['asset']['extras']['muscles']==P.evaluate("MORD"))
    chk('added download stays small for phones (model with textures < 900 KB, decoder < 40 KB)',sz['body-v2.glb']<900e3 and sz['meshopt_decoder.js']<40e3,sz)
    cvs=P.evaluate("(()=>{const c=HM3.cv;return [c.width,c.height,c.clientWidth,c.clientHeight,devicePixelRatio]})()")
    chk('pixel ratio is capped (backing size <= 2x the shown size, <= 2048)',cvs[0]<=cvs[2]*2+1 and cvs[1]<=cvs[3]*2+1 and max(cvs[0],cvs[1])<=2048,cvs)
    chk('renders on demand: no animation loop runs while nothing moves',P.evaluate("new Promise(r=>{let n=0;const d0=hm3Draw;window.hm3Draw=function(){n++;return d0.apply(this,arguments)};setTimeout(()=>{window.hm3Draw=d0;r(n)},700)})")==0)
    # muscles stay attached at every angle
    PER={0:['chest','abs','quads','bi','delts','fore'],45:['chest','quads','delts'],90:['delts','tri','quads','calves','glutes'],180:['traps','lats','lback','glutes','hams','calves','tri'],270:['delts','quads','calves'],315:['chest','abs']}
    allok=True;detail=[]
    for a,ks in PER.items():
        P.evaluate("a=>{HMV.a=a;hmApply()}",a);P.wait_for_timeout(120)
        pr=P.evaluate(PROBE,ks)
        for o in pr:
            good=('none' not in o) and o['pick']==o['k'] and o['a']>200 and hue_ok(o['px'],o['tint'])
            if not good:allok=False;detail.append((a,o))
        shot(P,'a%03d'%a)
    chk('at front, side, back and in-between angles each muscle is painted on its own part of the mesh (picked and read back from the render)',allok,detail[:4])
    P.evaluate("hmTo(90)");P.wait_for_timeout(450);l90=P.locator('.hma').text_content()
    P.evaluate("hmTo(180)");P.wait_for_timeout(450);l180=P.locator('.hma').text_content()
    P.evaluate("hmTo(270)");P.wait_for_timeout(450);l270=P.locator('.hma').text_content()
    P.locator('.hmbar button',has_text='Front').click();P.wait_for_timeout(450);l0=P.locator('.hma').text_content()
    chk('the label follows the angle: Front, Right side, Rear, Left side',[l0,l90,l180,l270]==['Front','Right side','Rear','Left side'],[l0,l90,l180,l270])
    sil=P.evaluate("""(()=>{const out=[];for(const a of [0,60,90,150,180,240,300]){HMV.a=a;hm3Draw();const cv=HM3.cv,x=document.createElement('canvas');x.width=cv.width;x.height=cv.height;const X=x.getContext('2d');X.drawImage(cv,0,0);const D=X.getImageData(0,0,x.width,x.height).data;
     let n=0,sx=0,top=1e9,bot=-1;for(let y=0;y<x.height;y+=2)for(let i=0;i<x.width;i+=2){if(D[(y*x.width+i)*4+3]>128){n++;sx+=i;top=Math.min(top,y);bot=Math.max(bot,y)}}out.push({a,cx:sx/n/x.width,top:top/x.height,bot:bot/x.height,n})}HMV.a=0;hm3Draw();return out})()""")
    chk('the character stays centred and upright while turning (centre within 6%, head and feet at the same height)',all(abs(s['cx']-.5)<.06 and abs(s['top']-sil[0]['top'])<.03 and abs(s['bot']-sil[0]['bot'])<.03 for s in sil),sil)
    side=[s for s in sil if s['a']==90][0];front=sil[0]
    chk('the side view is a real side view, not a squeezed picture (still about a third of the front area)',.25<side['n']/front['n']<.9,(side['n'],front['n']))
    # rotation gesture
    tab=P.evaluate("curTab(C())");P.evaluate(DRAG,['.hmv',150,200,140,8,20]);P.wait_for_timeout(1600)
    a=P.evaluate("Math.round(((HMV.a%360)+360)%360)")
    chk('one-finger drag rotates and the character stays at the angle where it stops (no snapping back to front/rear)',a not in (0,180) and P.evaluate("HM3.cv.isConnected"),a)
    chk('rotating never changes the client tab or screen (swipes on)',P.evaluate("curTab(C())")==tab and P.evaluate("view.t")=='client')
    chk('a rotate does not select a muscle',P.evaluate("HM.rs")==None)
    P.evaluate(DRAG,['.hmv',300,200,-480,12,16]);P.wait_for_timeout(1600)
    chk('dragging further keeps turning past 360 degrees (full turn)',abs(P.evaluate("HMV.a")-a)>200,P.evaluate("HMV.a"))
    chk('the viewer is excluded from tab swipes and swipe-down and allows vertical page scroll',P.evaluate("document.querySelector('.hmv').matches('[data-gesture=\"own\"]')&&getComputedStyle(document.querySelector('.hmv')).touchAction=='pan-y'"))
    # tap to select
    P.evaluate("hmTo(0,1)");P.wait_for_timeout(450);P.evaluate("HMV.nc=0")
    pt=P.evaluate(PROBE,['chest'])[0]
    P.evaluate("([x,y])=>HM3.cv.dispatchEvent(new MouseEvent('click',{bubbles:true,clientX:x,clientY:y}))",[pt['x'],pt['y']]);P.wait_for_timeout(300)
    chk('tapping the chest on the 3D body selects Chest',P.evaluate("HM.rs")=='chest',P.evaluate("HM.rs"))
    ch=P.evaluate(PROBE,['chest','calves'])
    chk('the selected muscle stays bright and the others are dimmed',ch[0]['pick']=='chest' and P.evaluate("HM3.sel")=='chest' and hue_ok(ch[0]['px'],ch[0]['tint']) and not hue_ok(ch[1]['px'],ch[1]['tint']),ch)
    shot(P,'selected-chest')
    P.evaluate("HM.rs=null;R()");P.wait_for_timeout(200)
    chk('re-rendering the card keeps the same WebGL canvas (no new context per update)',P.evaluate("document.querySelectorAll('canvas.hm3c').length==1&&HM3.cv.isConnected&&!!HM3.gl"))
    w0=P.evaluate("HM3.cv.width");P.evaluate(PINCH,['.hmv',2]);P.wait_for_timeout(300)
    chk('pinch zoom still works and renders sharper (bigger backing canvas)',P.evaluate("HMV.z")>1.5 and P.evaluate("HM3.cv.width")>w0,[w0,P.evaluate("HM3.cv.width")])
    P.locator('.hmzr').click();P.wait_for_timeout(200)
    rc=P.evaluate("HM3.col.chest.join()");P.evaluate("hmMode('vol')");P.wait_for_timeout(400)
    chk('Training volume mode paints the same 3D body with the volume colours',P.evaluate("!!document.querySelector('.hmvol .hmv.g3 canvas.hm3c')") and P.evaluate("HM3.col.chest.join()")!=rc)
    P.evaluate("hmMode('rec')");P.wait_for_timeout(200)
    # leave and come back
    P.evaluate("setTab('overview')");P.wait_for_timeout(2000)
    chk('leaving the heat map frees the GPU (context released, canvas removed)',P.evaluate("HM3.gl==null&&HM3.cv==null"))
    P.evaluate("setTab('body')")
    chk('coming back shows the 3D body again without downloading it again',ready(P,8000) and sum(1 for u in P.reqs if u.endswith('body-v2.glb'))==1)
    n0=len(P.reqs);P.reload();P.wait_for_timeout(800);P.evaluate("go('client','c1')");P.evaluate(STUB);P.evaluate("setTab('body')")
    chk('after closing and reopening the app the model comes from the copy on the device, not the network',ready(P,8000) and not any('body-v2.glb' in u for u in P.reqs[n0:]),P.reqs[n0:])
    U=page();U.evaluate("caches.open('tl-heatmap').then(c=>c.put(location.origin+'/media/heatmap/body-v0.glb',new Response('old')))");U.evaluate(STUB);U.evaluate("go('client','c1');setTab('body')");ok=ready(U,8000);U.wait_for_timeout(300)
    ks=U.evaluate("caches.open('tl-heatmap').then(c=>c.keys()).then(k=>k.map(r=>r.url))")
    chk('a new model version replaces the stored older one',ok and len(ks)==1 and ks[0].endswith('/media/heatmap/body-v2.glb'),ks)
    X=page();X.evaluate("caches.open('tl-heatmap').then(c=>c.put(new URL(HM3.glb,location.href).href,new Response('broken')))");X.evaluate(STUB);X.evaluate("go('client','c1');setTab('body')");X.wait_for_timeout(1500);st=X.evaluate("HM3.st");left=X.evaluate("caches.open('tl-heatmap').then(c=>c.keys()).then(k=>k.length)")
    chk('a damaged stored copy shows the flat map and is thrown away, so the next start downloads a good one',st==-1 and left==0,[st,left]);U.context.close();X.context.close()
    shot(P,'back-again')
    # coach Workout tab collapsed card
    P.evaluate("setTab('workout');HM.mo=1;R()");P.wait_for_timeout(300)
    chk('the Muscle recovery card on the Workout tab shows the 3D body too',ready(P,8000) and P.locator('details.hmd .hmv.g3').count()==1)
    P.evaluate("HM.mo=0;R()")
    # fallbacks
    N=page(init="(()=>{const g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...a){return /webgl/.test(t)?null:g.call(this,t,...a)}})()")
    N.evaluate(STUB);N.evaluate("go('client','c1');setTab('body')");N.wait_for_timeout(1200)
    chk('without WebGL the existing flat map is shown and nothing 3D is downloaded',N.evaluate("HM3.st")==-1 and N.locator('.hmv.g3').count()==0 and N.evaluate("getComputedStyle(document.querySelector('.hmvw[data-v=front]')).visibility")=='visible' and not any('body-v' in u for u in N.reqs))
    F=page(route='**/media/heatmap/body-v2.glb')
    F.evaluate(STUB);F.evaluate("go('client','c1');setTab('body')");F.wait_for_timeout(2500)
    chk('if the model cannot be downloaded the flat map stays and can still be tapped',F.evaluate("HM3.st")==-1 and F.locator('.hmv.g3').count()==0 and F.locator('.hmvw[data-v=front] polygon[data-k=chest]').count()>0)
    F.evaluate("document.querySelector('.hmvw[data-v=front] polygon[data-k=chest]').dispatchEvent(new MouseEvent('click',{bubbles:true}))");F.wait_for_timeout(200)
    chk('fallback map selection still works',F.evaluate("HM.rs")=='chest')
    A=page();A.evaluate(STUB);A.evaluate("""HM_ART={views:[0,180].map(a=>({id:'v'+a,label:'View '+a,a,w:100,h:200,img:'data:image/svg+xml,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="200"/>'),regions:{chest:['30 40 70 40 70 70 30 70']}}))};go('client','c1');setTab('body')""");A.wait_for_timeout(800)
    chk('a character manifest (HM_ART) still replaces the built-in character',A.locator('.hmvw').count()==2 and A.locator('.hmv.g3').count()==0)
    # client app build
    cl=(ROOT/'client'/'app.html').read_text(encoding='utf-8')
    chk('client app build carries the 3D viewer with paths one folder up',"glb:'../media/heatmap/body-v2.glb'" in cl and "dec:'../media/heatmap/meshopt_decoder.js'" in cl and 'function hm3Draw(' in cl)
    chk('no page errors',not errs,errs[:5])
    b.close()
print('%d checks: %d failed'%(len(res),bad));print('ALL PASSED' if not bad else 'FAILURES')
sys.exit(1 if bad else 0)
