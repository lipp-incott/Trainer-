"""Library 1.2.9: interactive muscle heatmap (recovery + training volume).

Applies to index.html after lib129_swipe_patch, lib129_back_patch and Claude 3's
lib129_recovery_patch (recEst / volEst / REC_P / RC_COLORS / RC_NOTE). Works without
the recovery patch too: recovery then shows grey "Not enough data".

What it adds (UI only; no stored data, calculation or sync change):
- One "Muscles" card in Progress with a Recovery / Training volume switch
  (replaces the old Muscle volume card in the same place; every old period stays,
  plus "Workout" and "14 days").
- Character viewer: swipe to rotate with momentum (snaps to the nearest view),
  pinch to zoom (double tap resets), Front / Rear buttons, tap a muscle to select.
  The viewer is marked data-gesture="own", so tab swipes and swipe-down never
  fire from it.
- Swappable character: HM_ART (inline manifest) or HM_ART_URL (JSON file) with
  views [{id, a (degrees), img, w, h, regions:{muscleKey:["x y x y ..."]}}].
  Shipped default: the built-in vector body map (front + rear), rotated by a
  simulated turntable (it is not a 3D model).
- Recovery colours: grey none, green low, yellow mild, orange recovering, red high.
  Volume uses a separate blue scale so it is never read as fatigue.
- Collapsed "Muscle recovery" card on the coach Workout tab and the client
  Training tab when no workout is in progress.
- Back from either screen edge in the iPhone home-screen app (left- or right-handed).
Usage: python tools/lib129_heatmap_patch.py index.html
"""
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()


def R(a, b, n=1):
    global s
    assert s.count(a) == n, ('expected %d' % n, s.count(a), a[:80])
    s = s.replace(a, b)


CSS = r""".hmv{position:relative;touch-action:pan-y;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none;overflow:hidden;margin:10px -6px 0;border-radius:16px;background:radial-gradient(ellipse at 50% 38%,#2b2d3b 0,#15161e 78%)}
.hmv.zm{touch-action:none}.hmst{position:relative;height:min(58vh,430px)}.hmd .hmst{height:min(42vh,300px)}
.hmr{position:absolute;inset:8px 0;transform-origin:50% 50%;will-change:transform}
.hmvw{position:absolute;inset:0;display:flex;justify-content:center;will-change:transform,opacity}
.hmvw svg,.hmvw img{height:100%;width:auto;max-width:100%;display:block}.hmvw .hmov{position:absolute;inset:0;margin:auto;mix-blend-mode:multiply}
.hmvw polygon{transition:fill .25s,opacity .25s}
.hma{position:absolute;top:10px;left:12px;font-size:12px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--m);pointer-events:none}
.hmbar{display:flex;gap:6px;justify-content:center;padding:6px 8px 10px}.hmbar button{min-height:40px;padding:0 16px;font-size:13px}
.hmlg{display:flex;flex-wrap:wrap;gap:6px 12px;justify-content:center;margin:10px 0 4px;font-size:12px;color:var(--t2)}
.hmlg i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px;vertical-align:-1px}
.hmest{margin-left:auto;font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--m);border:1px solid var(--line);border-radius:999px;padding:2px 8px}
.hmsg{display:grid;grid-template-columns:1fr 1fr;margin-top:10px}.hmsg button{min-height:40px}
.hmnote{font-size:12px;color:var(--m);margin-top:10px}.hmun{font-size:13px;color:var(--t2);margin:8px 2px 2px}
.hmvol .mgr{background:linear-gradient(90deg,hsl(205 70% 34%),hsl(198 92% 64%))}
.hmdl{display:grid;grid-template-columns:auto 1fr;gap:4px 12px;font-size:14px;padding:2px 2px 8px}.hmdl span{color:var(--m)}
.hmd>summary{display:flex;align-items:center;gap:8px}.hmd>summary small{color:var(--m);font-size:12px;font-weight:500}
"""
R('</style></head><body>', CSS + '</style></head><body>')

JS = r"""/* 1.2.9 muscle heatmap: swappable character, rotation, pinch zoom, recovery + volume modes */
let HM_ART=null;const HM_ART_URL='';let HMLD=0;
function hmArt(){if(HM_ART_URL&&!HMLD){HMLD=1;fetch(HM_ART_URL).then(r=>r.ok?r.json():null).then(j=>{if(j&&Array.isArray(j.views)&&j.views.length){HM_ART=j;R()}}).catch(()=>{})}return HM_ART&&HM_ART.views&&HM_ART.views.length?HM_ART:null}
let HMV={a:0,z:1,x:0,y:0,nc:0},HMP=new Map(),HMG=null,HMA=0;
const hmN=a=>((a%360)+360)%360;
function hmVA(){const A=hmArt();return A?A.views.map(v=>+v.a||0):[0,180]}
function hmW(){const a=hmN(HMV.a),A=hmArt();if(!A){const c=Math.cos(a*Math.PI/180),k=Math.max(.08,Math.abs(c)).toFixed(3),b=(.6+.4*Math.abs(c)).toFixed(3);return[{o:c>=0?1:0,t:'scaleX('+k+')',f:'brightness('+b+')'},{o:c<0?1:0,t:'scaleX('+k+')',f:'brightness('+b+')'}]}
 const V=A.views,d=V.map(v=>{const x=Math.abs(hmN(a-(+v.a||0)));return Math.min(x,360-x)}),o=[...d.keys()].sort((i,j)=>d[i]-d[j]),i0=o[0],i1=o.length>1?o[1]:o[0],t=(d[i0]+d[i1])||1;
 return V.map((v,i)=>({o:i==i0?(i0==i1?1:1-d[i0]/t):i==i1?1-d[i1]/t:0,t:'none',f:'none'}))}
function hmLbl(){const a=hmN(HMV.a),A=hmArt();if(A){let b=A.views[0],bd=1e9;A.views.forEach(v=>{const x=Math.abs(hmN(a-(+v.a||0))),y=Math.min(x,360-x);if(y<bd){bd=y;b=v}});return b.label||b.id||''}return Math.cos(a*Math.PI/180)>=0?'Front':'Rear'}
function hmClamp(){const v=document.querySelector('.hmv');const w=v?v.clientWidth:300,h=v?v.clientHeight:400,mx=(HMV.z-1)*w/2,my=(HMV.z-1)*h/2;HMV.x=Math.max(-mx,Math.min(mx,HMV.x));HMV.y=Math.max(-my,Math.min(my,HMV.y))}
function hmApply(){const W=hmW(),l=hmLbl();document.querySelectorAll('.hmv').forEach(v=>{const r=v.querySelector('.hmr');if(!r)return;r.style.transform='translate('+HMV.x+'px,'+HMV.y+'px) scale('+HMV.z+')';v.classList.toggle('zm',HMV.z>1.01);v.dataset.a=Math.round(hmN(HMV.a));
 v.querySelectorAll('.hmvw').forEach((e,i)=>{const w=W[i]||{o:0};e.style.opacity=w.o;e.style.transform=w.t;e.style.filter=w.f;e.style.visibility=w.o>.01?'visible':'hidden';e.style.pointerEvents=w.o>=.5?'auto':'none'});const L=v.querySelector('.hma');if(L)L.textContent=l;const z=v.parentNode.querySelector('.hmzr');if(z)z.hidden=HMV.z<=1.01})}
function hmSnap(a){let b=a,bd=1e9;hmVA().forEach(s=>{const c=s+360*Math.round((a-s)/360);[c-360,c,c+360].forEach(x=>{if(Math.abs(x-a)<bd){bd=Math.abs(x-a);b=x}})});return b}
function hmTo(t,exact){cancelAnimationFrame(HMA);const a0=HMV.a;if(!exact)t=t+360*Math.round((a0-t)/360);const t0=performance.now(),D=280,st=n=>{const p=Math.min(1,(n-t0)/D),e=1-Math.pow(1-p,3);HMV.a=a0+(t-a0)*e;hmApply();if(p<1)HMA=requestAnimationFrame(st)};HMA=requestAnimationFrame(st)}
function hmSpin(v){cancelAnimationFrame(HMA);let lt=performance.now();const st=t=>{const dt=Math.min(40,Math.max(1,t-lt));lt=t;if(Math.abs(v)>.04){HMV.a+=v*dt;v*=Math.pow(.93,dt/16);hmApply();HMA=requestAnimationFrame(st)}else hmTo(hmSnap(HMV.a),1)};HMA=requestAnimationFrame(st)}
function hmZoom(z){HMV.z=Math.min(3,Math.max(1,z));if(HMV.z<=1.01){HMV.z=1;HMV.x=HMV.y=0}hmClamp();hmApply()}
document.addEventListener('pointerdown',e=>{const v=e.target&&e.target.closest&&e.target.closest('.hmv');if(!v)return;HMP.set(e.pointerId,{x:e.clientX,y:e.clientY});cancelAnimationFrame(HMA);
 if(HMP.size==1)HMG={x:e.clientX,y:e.clientY,a:HMV.a,px:HMV.x,py:HMV.y,lt:performance.now(),lx:e.clientX,v:0,mv:0};else if(HMP.size==2){const[p,q]=[...HMP.values()];HMG={pinch:1,d:Math.hypot(p.x-q.x,p.y-q.y)||1,z:HMV.z,mv:1}}});
document.addEventListener('pointermove',e=>{if(!HMG||!HMP.has(e.pointerId))return;HMP.set(e.pointerId,{x:e.clientX,y:e.clientY});
 if(HMG.pinch){if(HMP.size<2)return;const[p,q]=[...HMP.values()];hmZoom(HMG.z*Math.hypot(p.x-q.x,p.y-q.y)/HMG.d);return}
 const dx=e.clientX-HMG.x,dy=e.clientY-HMG.y;if(Math.abs(dx)>6||Math.abs(dy)>6)HMG.mv=1;if(HMV.z>1.01){HMV.x=HMG.px+dx;HMV.y=HMG.py+dy;hmClamp();hmApply();return}
 const t=performance.now(),dt=Math.max(1,t-HMG.lt);HMG.v=.7*((e.clientX-HMG.lx)/dt)+.3*HMG.v;HMG.lt=t;HMG.lx=e.clientX;HMV.a=HMG.a+dx*.75;hmApply()});
function hmUp(e){if(!HMP.has(e.pointerId))return;HMP.delete(e.pointerId);const G=HMG;if(G&&G.mv)HMV.nc=Date.now();if(HMP.size)return;HMG=null;if(!G||G.pinch||HMV.z>1.01||!G.mv)return;if(performance.now()-G.lt>120)G.v=0;hmSpin(G.v*.75)}
document.addEventListener('pointerup',hmUp);document.addEventListener('pointercancel',hmUp);
document.addEventListener('dblclick',e=>{if(e.target.closest&&e.target.closest('.hmv'))hmZoom(HMV.z>1.01?1:2)});
function hmPoly(L,col,sel){return L.map(([n,P])=>P.map(p=>{const k=MP[n],on=sel&&k==sel,dm=sel&&k&&k!=sel;return`<polygon points="${p}" fill="${col(k)}" stroke="${on?'#fff':'#14151d'}" stroke-width="${on?8:2}" stroke-linejoin="round"${dm?' opacity=".38"':''}${k?` data-k="${k}" onclick="hmTap('${k}')"`:''}/>`}).join('')).join('')}
function hmFig(col,sel,lab){const A=hmArt(),W=hmW();let vw;
 if(A)vw=A.views.map((v,i)=>{const w=+v.w||1000,h=+v.h||2200,rg=v.regions||{};return`<div class="hmvw" data-v="${esc(v.id||'')}" style="opacity:${W[i].o}">${v.img?`<img src="${esc(v.img)}" alt="" draggable="false">`:''}<svg class="hmov" viewBox="0 0 ${w} ${h}" aria-hidden="true">${Object.keys(rg).filter(k=>MORD.includes(k)).map(k=>(rg[k]||[]).map(p=>`<polygon points="${esc(p)}" fill="${col(k)}" opacity="${sel&&k!=sel?.25:.8}" stroke="${sel==k?'#fff':'none'}" stroke-width="6" data-k="${k}" onclick="hmTap('${k}')"/>`).join('')).join('')}</svg></div>`}).join('');
 else vw=[BA,BP].map((L,i)=>`<div class="hmvw" data-v="${i?'back':'front'}" style="opacity:${W[i].o};transform:${W[i].t};filter:${W[i].f}"><svg viewBox="0 0 1000 2200" aria-hidden="true">${hmPoly(L,col,sel)}</svg></div>`).join('');
 return`<div class="hmv ${HMV.z>1.01?'zm':''}" data-gesture="own" data-a="${Math.round(hmN(HMV.a))}" role="img" aria-label="${esc(lab||'Muscle map')}. Use the muscle list below for the same information."><span class="hma">${hmLbl()}</span><div class="hmst"><div class="hmr" style="transform:translate(${HMV.x}px,${HMV.y}px) scale(${HMV.z})">${vw}</div></div></div>
 <div class="hmbar"><button onclick="hmTo(0)">Front</button><button onclick="hmTo(180)">Rear</button><button class="hmzr" onclick="hmZoom(1)" ${HMV.z>1.01?'':'hidden'}>Reset zoom</button></div>`}
let HMLT=0;function hmTap(k){if(Date.now()-HMV.nc<350)return;if(HM.v=='vol')mSel(k,1);else{HM.rs=HM.rs==k?null:k;R()}}
/* recovery */
const HMS={none:['Not enough data','#5d6175'],low:['Low fatigue','#35b26b'],mild:['Mild fatigue','#e3c341'],mod:['Recovering','#ef8a37'],high:['High fatigue','#e5484d']},HMCK={none:'none',low:'green',mild:'yellow',mod:'orange',high:'red'};
function hmCol(st){st=HMS[st]?st:'none';const C=typeof RC_COLORS=='object'&&RC_COLORS;return(C&&C[HMCK[st]])||HMS[st][1]}
function hmRec(c){try{return typeof recEst=='function'?recEst(c,Date.now()):null}catch(e){console.warn('recEst',e);return null}}
function hmAgo(d){if(!d)return'Never';const n=Math.round((Date.parse(td()+'T00:00')-Date.parse(String(d).slice(0,10)+'T00:00'))/864e5);return n<=0?'Today':n==1?'Yesterday':n<14?n+' days ago':fmt(String(d).slice(0,10))}
function hmMode(v){HM.v=v;R()}
function hmSeg(){return`<div class="seg hmsg"><button class="${HM.v!='vol'?'on':''}" aria-pressed="${HM.v!='vol'}" onclick="hmMode('rec')">Recovery</button><button class="${HM.v=='vol'?'on':''}" aria-pressed="${HM.v=='vol'}" onclick="hmMode('vol')">Training volume</button></div>`}
function hmCard(c){return HM.v=='vol'?wkMap(c):recCard(c)}
function recCard(c,mini){const E=hmRec(c),M=(E&&E.m)||{},q=k=>M[k]||{},st=k=>HMS[q(k).st]?q(k).st:'none',sel=MORD.includes(HM.rs)?HM.rs:null,TR={up:'Fatigue rising',down:'Recovering',flat:'Steady'};
 const note=(E&&E.note)||(typeof RC_NOTE=='string'&&RC_NOTE)||'Estimate from logged training only. It is not a measure of physical recovery or readiness to train.';
 const ord=MORD.slice().sort((a,b)=>(q(b).f||0)-(q(a).f||0)),fig=hmFig(k=>k?hmCol(st(k)):'#2c2e3c',sel,'Estimated muscle recovery');
 const det=k=>{const m=q(k),C=m.contrib||[],H=m.hist||[];return`<div class="mdet"><div class="hmdl"><span>Status</span><b>${HMS[st(k)][0]}${m.hoursToGreen>0&&st(k)!='low'&&st(k)!='none'?` · about ${Math.round(m.hoursToGreen)} h to low`:''}</b><span>Last trained</span><b>${m.last?fmt(String(m.last).slice(0,10)):'Not in recent history'}</b><span>Last 7 days</span><b>${m.d7||0} direct · ${m.i7||0} indirect sets</b><span>Trend</span><b>${TR[m.trend]||'—'}</b></div>
 ${C.length?`<div class="lb" style="margin:4px 2px">Exercises adding to recent load</div>${C.slice(0,6).map(x=>`<div class="mex" onclick="exH('${c.id}',${JSON.stringify(x.n).replace(/"/g,'&quot;')})"><div class="lt"><b>${esc(x.n)}</b><span class="m">${x.sets} set${x.sets==1?'':'s'} · ${x.direct?'direct':'indirect'}${x.last?' · '+hmAgo(x.last):''}</span></div></div>`).join('')}`:''}
 ${H.length?`<div class="lb" style="margin:8px 2px 4px">Recent workouts</div>${H.slice(0,5).map(x=>`<div class="mex" onclick="sumS('${x.sid}')"><div class="lt"><b>${fmt(String(x.date).slice(0,10))}</b><span class="m">Load ${Math.round((+x.load||0)*10)/10}</span></div></div>`).join('')}`:''}</div>`};
 const row=k=>{const on=k==sel;return`<div class="mrw ${on?'on':''}" id="rr_${k}"><button class="mrb" onclick="HM.rs=HM.rs=='${k}'?null:'${k}';R()" aria-expanded="${on}"><i class="mdt" style="background:${hmCol(st(k))}"></i><b>${MN[k]}</b><span class="m" style="font-size:13px">${HMS[st(k)][0]}</span><em style="font-size:12px;font-weight:500;color:var(--m)">${q(k).last?hmAgo(q(k).last):''}</em><span class="cv">${ic(on?'back':'chev',16)}</span></button>${on?det(k):''}</div>`};
 const lg=`<div class="hmlg">${Object.keys(HMS).map(s=>`<span><i style="background:${hmCol(s)}"></i>${HMS[s][0]}</span>`).join('')}</div>`;
 const head=mini?'':`<div class="cdh"><b>Muscles</b><span class="hmest">Estimate</span></div>${hmSeg()}`;
 return`<div class="${mini?'':'card mc '}hmc hmrec">${head}${sel?`<div class="msel"><i class="mdt" style="background:${hmCol(st(sel))}"></i><b>${MN[sel]}</b><span class="m">${HMS[st(sel)][0]}</span><button onclick="HM.rs=null;R()" aria-label="Clear selection">${ic('plus',16)}</button></div>`:`<div class="m" style="margin:6px 0 0">Tap a muscle to see its recent training.</div>`}${fig}${lg}${E?'':`<div class="hmun">Not enough logged training yet.</div>`}<div class="mrs" style="margin-top:8px">${ord.map(row).join('')}</div><div class="hmnote">${esc(note)}</div></div>`}
function hmLive(c){return c.sessions.some(x=>x.date==td()&&!x.fin)}
function hmMini(c){if(!c||hmLive(c))return'';const E=hmRec(c),M=(E&&E.m)||{},top=MORD.filter(k=>M[k]&&(M[k].st=='high'||M[k].st=='mod')).sort((a,b)=>(M[b].f||0)-(M[a].f||0)).slice(0,3).map(k=>MN[k]);
 return`<details class="dsec hmd" ${HM.mo?'open':''} ontoggle="if(HM.mo!=this.open){HM.mo=this.open;R()}"><summary><b>Muscle recovery</b><small>${top.length?'Still recovering: '+esc(top.join(', ')):'Estimate'}</small></summary>${HM.mo?recCard(c,1):''}</details>`}
"""
R('hbInit();\nsbBoot();', JS + 'hbInit();\nsbBoot();')

# Progress: the Muscles card replaces the Muscle volume card in the same place
R('${wkMap(c)}', '${hmCard(c)}')
# Coach Workout tab and client Training tab: collapsed recovery card when no workout is in progress
R('workout:tWork,', 'workout:c=>tWork(c)+hmMini(c),')
R('train:pTrain,', 'train:c=>pTrain(c)+hmMini(c),')

# Volume mode: extra periods, the Recovery/Volume switch, blue scale, direct/indirect, untrained muscles
R("let HM={m:'wk',o:0,a:'',b:''};", "let HM={m:'wk',o:0,a:'',b:'',v:'rec'};")
R("else if(HM.m=='30'){a=d0(29);b=d0(0);l='Last 30 days'}",
  "else if(HM.m=='30'){a=d0(29);b=d0(0);l='Last 30 days'}else if(HM.m=='14'){a=d0(13);b=d0(0);l='Last 14 days'}else if(HM.m=='ws'){a=b=td();l='Workout'}")
i = s.index('const wkMap=c=>{')
j = s.index('\n', s.index('No workouts in this period.', i))
W = s[i:j]
W0 = W
def RW(a, b):
    global W
    assert W.count(a) == 1, a[:60]
    W = W.replace(a, b)
RW("S=c.sessions.filter(s=>s.date>=a&&s.date<=b)",
   "S=HM.m=='ws'?(()=>{const L=c.sessions.filter(x=>x.date==td()&&!x.fin),Z=L.length?L:c.sessions.slice().sort((x,y)=>x.date<y.date?-1:x.date>y.date?1:0).slice(-1);return Z.slice(-1)})():c.sessions.filter(s=>s.date>=a&&s.date<=b)")
RW("ms=[['wk','Week'],['mo','Month'],['30','30 days']",
   "ms=[['ws','Workout'],['wk','7 days'],['14','14 days'],['30','30 days'],['mo','Month']")
RW("const pre=`<div class=\"chs\">", "const pre=`${hmSeg()}<div class=\"chs\">")
RW("<b>${l}</b>", "<b>${HM.m=='ws'&&S.length?esc((S[0].name||'Workout')+' · '+(S[0].date==td()?'Today':fmt(S[0].date))):l}</b>")
RW("`<div class=\"card mc\"><div class=\"cdh\"><b>Muscle volume</b></div>${pre}",
   "`<div class=\"card mc hmvol\"><div class=\"cdh\"><b>Muscles</b></div>${pre}")
s = s[:i] + W + s[j:]

i = s.index('function mscard(')
j = s.index('\n', s.index('per working set</div></div>`}', i))
M = s[i:j]
def RM(a, b, n=1):
    global M
    assert M.count(a) == n, (a[:60], M.count(a))
    M = M.replace(a, b)
RM('hC(', 'hmVcv(', 3)
RM("${bodySvg(h,'100%',G,sel,1)}<div class=\"mfb\"><span>Front</span><span>Back</span></div>",
   "${hmFig(k=>hmVc(h,k,G),sel,'Training volume by muscle')}")
RM('<div class="card mc"><div class="cdh"><b>Muscle volume</b>', '<div class="card mc hmvol"><div class="cdh"><b>Muscles</b>', 2)
RM("${L.length} exercise${L.length==1?'':'s'} contributed · ${L.reduce((a,x)=>a+x.sets,0)} working sets counted",
   "${L.length} exercise${L.length==1?'':'s'} contributed · ${L.filter(x=>x.w>=1).reduce((a,x)=>a+x.sets,0)} direct · ${L.filter(x=>x.w<1).reduce((a,x)=>a+x.sets,0)} indirect sets")
RM('<div class="mrs">${k.map(row).join(\'\')}</div>',
   '<div class="mrs">${k.map(row).join(\'\')}</div>${(()=>{const u=MORD.filter(m=>!(h[m]>=1));return u.length?`<div class="hmun">Little or no work this period: ${u.map(m=>MN[m]).join(\', \')}</div>`:\'\'})()}')
s = s[:i] + M + s[j:]
R("const hC=(p,G)=>{", "const hmVcv=(p,G)=>{if(p<1)return'#4a4e66';const v=Math.min(1,p/G);return`hsl(${Math.round(210-12*v)} ${Math.round(60+32*v)}% ${Math.round(34+30*v)}%)`},hmVc=(h,k,G)=>k?hmVcv(h[k]||0,G):'#2c2e3c';\nconst hC=(p,G)=>{")

# Left- or right-handed: in the iPhone home-screen app, Back works from either screen edge
# (swipe right from the left edge, or swipe left from the right edge).
R("if(p.clientX<=SWEDGE&&swEdgeBack()&&", "if((p.clientX<=SWEDGE||p.clientX>=innerWidth-SWEDGE)&&swEdgeBack()&&")
R("SW={z:'back',x:p.clientX,", "SW={z:'back',e:p.clientX<=SWEDGE?1:-1,x:p.clientX,")
R("if(w.z=='back'){if(dx>0)goBack();return}", "if(w.z=='back'){if(dx*(w.e||1)>0)goBack();return}")

open(p, 'w', encoding='utf-8').write(s)
print('lib129 heatmap patch applied')
