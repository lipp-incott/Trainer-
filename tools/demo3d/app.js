/* ===== 1.6.0 3D exercise demonstrations. This block is written by tools/demo3d/embed.py from tools/demo3d/app.js, change it there.
   D3T: exercise name -> {id, v:{variation id ('' = none chosen): {m:motion, mu:[[muscle, share]], mi:[[mistake id, words, body region]]}}}. Only motions with a coach review and the owner's
   approval get in (tools/demo3d/approvals.json), and only the mistakes approved one by one; D3ON=0 switches all of them off. A review copy of the app can pass candidates in window.TL_D3_REVIEW.
   A motion needs the exact name, id and variation: no other variation, no similar name, nothing the person renamed, matched or gave a picture. A logged name without a library entry has the
   id "name:" + its key. Only names the owner confirmed as the same exercise lead to its motion: they are part of the approval and stand in the table itself (al), the table XC is not asked.
   For display only: the record keeps its name and variation.
   Nothing is stored. It is the demonstration of an exercise: on its page (libS) the player stands in place and loads when the page is opened (d3Hero, d3On, d3Page). In lists, workouts and programs
   the thumbnail stays and nothing is loaded before a tap on one with the 3D mark (d3Th, d3Poster), which opens the same player in a sheet, d3Open. There is one figure at a time. If it cannot be loaded, the
   thumbnail stays as a poster with "Try again"; an exercise without an approved motion says so. The muscles of a motion are display only, mus() does not read them. */
/*D3T*/
const D3P='media/demo3d/'+D3V+'/',D3SP=[.25,.5,1,1.5],D3WAIT=45000;
let D3=null,D3GL=null;
function d3Can(){if(D3GL===null){D3GL=false;try{const x=document.createElement('canvas').getContext('webgl2');if(x){D3GL=true;const l=x.getExtension('WEBGL_lose_context');if(l)l.loseContext()}}catch(e){}}return D3GL}
const D3I=new WeakMap;/* a table by exercise key: long lists ask for every row */
function d3In(T,k,id,v){if(!T||typeof T!='object')return null;let I=D3I.get(T);if(!I){I=new Map;for(const n of Object.keys(T)){const q=exKey(n);I.set(q,[...(I.get(q)||[]),T[n]])}D3I.set(T,I)}
 for(const x of I.get(k)||[]){if(x&&x.id===id&&x.v&&cxOwnP(x.v,v)){const a=x.v[v];return a&&/^[a-z0-9-]+$/.test(a.m)&&Array.isArray(a.mu)?a:null}}return null}
const cxOwnP=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
/* al: other names of an exercise, or of one variation of it */
const D3L=new WeakMap;function d3Al(T,k){if(!T||typeof T!='object')return;let M=D3L.get(T);if(!M){M=new Map;for(const n of Object.keys(T)){const x=T[n]||{};for(const a of x.al||[])M.set(exKey(a),[n,'']);for(const v of Object.keys(x.v||{}))for(const a of x.v[v].al||[])M.set(exKey(a),[n,v])}D3L.set(T,M)}return M.get(k)}
const d3Same=k=>D3ON&&d3Al(D3T,k)||d3Al(window.TL_D3_REVIEW,k);
/* the approved motion, whether or not this browser can draw it */
function d3Has(n,v){if(!n||(!window.TL_D3_REVIEW&&!(D3ON&&D3N)))return null;v=vc(n,v||'');
 if(ownV(pref.exmap,n)!==undefined||cxOwnP(pref.gmap||{},n)||alT(n)!==n||cxOwn(exKey(n)))return null;
 const g=(n,v)=>{const k=exKey(n),id=exId(n)||'name:'+k;return[D3ON?d3In(D3T,k,id,v):null,d3In(window.TL_D3_REVIEW,k,id,v)]};let[a,b]=g(n,v);
 if(!a&&!b){const t=d3Same(exKey(n));if(t&&(!v||!t[1])&&!cxOwn(exKey(t[0]))&&alT(t[0])===t[0]&&!cxOwnP(pref.gmap||{},t[0])&&ownV(pref.exmap,t[0])===undefined)[a,b]=g(t[0],vc(t[0],v||t[1]))}const x=b||a;
 return x?{...x,/* 1: nothing approved yet, 2: the movement is, its mistakes are for review */rv:b?a?2:1:0}:null}
const d3Find=(n,v)=>{const a=d3Has(n,v);return a&&d3Can()?a:null};
/* a thumbnail that opens the demonstration, in lists, workouts and programs. t is the finished thumbnail; without an approved motion for exactly this name and variation it comes back unchanged */
const D3CUBE='<path d="M12 2.8 20 7.3v9.4l-8 4.5-8-4.5V7.3z"/><path d="M4 7.3l8 4.6 8-4.6M12 11.9v9.3"/>';
function d3Th(t,n,v){return d3Find(n,v)?`<div class="d3t${t.startsWith('<div class="xth"')?' d3tx':''}">${t}<button class="d3i" type="button" aria-label="${esc(exN(n)+(v?', '+vLab(n,v):'')+': view in 3D')}" data-n="${esc(n)}" data-v="${esc(v||'')}" onclick="d3Tap(event,this)"><span aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round">${D3CUBE}</svg></span></button></div>`:t}
/* the row under it has its own tap (open, select, expand) and long press (move, group) */
function d3Tap(e,b){e.stopPropagation();if(LPf){LPf=0;return}d3Open(b.dataset.n,b.dataset.v,b)}
function d3Pic(n,v){return`<div class="d3p">${exPic(n,v)||pkTh(n)}</div>`}
/* How-To in a workout: the picture, and with an approved motion a tap on it opens the player. Entered values are not touched */
function d3Poster(n,v){const a=d3Find(n,v),p=exPic(n,v)||(a?pkTh(n):'');if(!p)return'';const t=`<div class="lxi">${p}</div>`;return a?d3Th(t,n,v).replace('class="d3t"','class="d3t d3tb"'):t+`<p class="m d3none">${d3Why(n,v)}</p>`}
/* said plainly, never another movement or an older film in its place */
function d3Why(n,v){return d3Has(n,v)?'This browser cannot show the 3D demonstration.':'There is no 3D demonstration for this '+(v?'variation':'exercise')+'.'}
/* ----- the exercise page. Its sheet knows the exercise (d3n) and the variation shown (d3v, '' = the exercise itself) ----- */
function d3Hero(n){const b=SH.at(-1),v=b&&b.d3n===n&&b.d3v||'';if(d3Find(n,v))return`<div class="d3h d3pg" data-n="${esc(n)}" data-v="${esc(v)}"></div>`;
 return`<div class="d3v d3no" data-v="${esc(v)}">${d3Pic(n,v)}<div class="d3s">${d3Why(n,v)}${!d3Has(n,v)&&d3Can()&&vOpts(n).some(o=>d3Has(n,o[0]))?' Choose a variation marked 3D below to see that one.':''}</div></div>`}
/* called by libS for the sheet it just opened */
function d3On(){const b=SH.at(-1);b.d3n=LN;b.after=()=>d3Page(b);b.free=()=>{if(D3&&D3.box===b)d3Free()};d3Page(b)}
function d3Page(b){b=b||SH.at(-1);if(!b||!b.d3n||b!==SH.at(-1))return;b.querySelectorAll('.d3v3').forEach(x=>{const o=!!b.d3v&&x.dataset.v===b.d3v;x.classList.toggle('on',o);x.setAttribute('aria-pressed',o)});
 const h=b.querySelector('.d3pg');if(!h){if(D3&&D3.box===b)d3Free();return}const{n,v}=h.dataset;if(D3&&D3.box===b&&D3.n===n&&D3.v===v)return d3Put();
 const a=d3Find(n,v);if(!a)return;d3Free();const d=d3New(n,v,a);d.box=b;d3Put();d3Ui();/* the sheet slides in first; closed at once, nothing is loaded */setTimeout(()=>{if(D3===d&&!d.st)d3Load()},260)}
/* another variation in place; a second tap goes back to the exercise itself */
function d3Var(v){const b=SH.at(-1),h=b&&b.querySelector('.d3pg,.d3no');if(!h)return;b.d3v=b.d3v===v?'':v;h.outerHTML=d3Hero(b.d3n);d3Page(b);const x=b.querySelector('.d3pg,.d3no');if(x&&x.scrollIntoView)x.scrollIntoView({block:'nearest',behavior:d3Calm()?'auto':'smooth'})}
let D3SC=null,D3TC=null;
/* Timing is a separate, approval-bound adapter; the base player is unchanged. */
function d3TimingScript(){if(window.TLDemoTiming)return Promise.resolve();if(D3TC)return D3TC;const s=document.createElement('script');s.src=D3P+'timing.js';s.async=true;D3TC=new Promise((ok,no)=>{s.onload=()=>window.TLDemoTiming?ok():no(Error('timing missing'));s.onerror=()=>no(Error('timing did not load'));document.head.appendChild(s)});D3TC.catch(()=>{s.remove();D3TC=null});return D3TC}
/* one download of the player for everybody who waits for it; after an error or a time-out the next try starts a new one */
function d3Script(src){if(window.TLDemo3D)return Promise.resolve();if(D3SC)return D3SC.p;const s=document.createElement('script'),x=D3SC={s};
 x.p=new Promise((ok,no)=>{s.src=src;s.async=true;s.onload=()=>window.TLDemo3D?ok():no(new Error('player missing'));s.onerror=()=>no(new Error('player did not load'));document.head.appendChild(s)});x.p.catch(()=>d3ScX(x));return x.p}
function d3ScX(x){if(x&&!window.TLDemo3D){x.s.remove();if(D3SC===x)D3SC=null}}
/* mistakes: id, words, region. In bad form the mistake moves and its body region is red; back in Correct Form the same place is green until the person picks a muscle */
const d3Mi=a=>Array.isArray(a.mi)?a.mi.filter(x=>Array.isArray(x)&&/^[a-z]+$/.test(x[0])&&/^[a-z]+$/.test(x[2])):[],D3RG={torso:'upper body',feet:'feet and heels'};
const d3Calm=()=>{try{return matchMedia('(prefers-reduced-motion: reduce)').matches}catch(e){return false}};
function d3Open(n,v,by){const a=d3Find(n,v);if(!a)return;/* a double tap */if(D3&&D3.box&&D3.box===SH.at(-1)&&D3.n===n&&vc(n,D3.v||'')===vc(n,v||''))return;d3Free();const t=exN(n)+(v?' · '+vLab(n,v):''),d=d3New(n,v,a);
 sheet(t,()=>'<div class="d3h"></div>','d3sh');{const b=d.box=SH.at(-1);b.after=d3Put;/* given back whichever way the sheet goes; an older demonstration below never takes the newer one along. An exercise page below gets its figure back */b.free=()=>{if(D3===d)d3Free();setTimeout(()=>d3Page(),0)};
 /* looking at a demonstration changes nothing: the screen below stays as it is */b.keep=1;if(by)b.op=by}
 d3Put();d3Load()}
function d3New(n,v,a){const t=exN(n)+(v?' · '+vLab(n,v):''),el=document.createElement('div');el.className='d3';el.innerHTML=`${a.rv?`<div class="d3r"><b>Review copy.</b> ${a.rv==2?'The correct form is approved, the mistakes are not yet.':'This movement has not been checked by a coach yet.'}</div>`:''}
<div class="d3v" data-gesture="own"><canvas tabindex="0" role="img" aria-label="${esc('3D demonstration: '+t+'. Arrow keys turn the figure, plus and minus zoom.')}"></canvas>${d3Pic(n,v)}<div class="d3s" role="status"></div><button class="d3z" type="button" onclick="d3Reset()">Reset view</button></div>
${d3Mi(a).length?`<div class="d3f" role="tablist" aria-label="Form"><button type="button" role="tab" data-f="0" onclick="d3Form(0)"><i aria-hidden="true">✓</i> Correct Form</button><button type="button" role="tab" data-f="1" onclick="d3Form(1)"><i aria-hidden="true">✕</i> Incorrect Form</button></div>
<div class="d3x"><div class="lb">Common mistakes</div><div class="d3k" role="group" aria-label="Common mistakes">${d3Mi(a).map(([i,l])=>`<button class="chip" type="button" data-m="${esc(i)}" onclick="d3Miss(this.dataset.m)">${esc(l)}</button>`).join('')}</div></div><div class="d3w" role="status"></div>`:''}<div class="m d3m">Drag to turn. Pinch to zoom.</div>
<div class="d3c"><button class="d3pl p" type="button" onclick="d3Play()">Play</button><div class="seg" role="group" aria-label="Playback speed">${D3SP.map(s=>`<button type="button" data-s="${s}" onclick="d3Speed(${s})">${s}×</button>`).join('')}</div></div>
<div class="d3g"><div class="lb">Working muscles</div><div class="d3k" role="group" aria-label="Highlighted muscles">${[['All',1],...a.mu].map(([l],i)=>`<button class="chip" type="button" data-i="${i}" onclick="d3Mus(${i})">${esc(l)}</button>`).join('')}</div></div>
<a class="m d3l" href="${D3P}LICENSES.txt" target="_blank" rel="noopener">Licences</a>`;
 el.addEventListener('gesturestart',e=>e.preventDefault());
 const d=D3={el,a,n,v,t,demo:null,play:!d3Calm(),speed:1,mu:0,mi:'',bad:0,st:'',box:null,go:false,see:1};
 /* out of sight while the page is scrolled: the figure waits */
 if(typeof IntersectionObserver=='function'){d.io=new IntersectionObserver(L=>{const e=L.at(-1);if(!e.target.isConnected)return;d.see=e.isIntersecting?1:0;d3Live()},{threshold:.1});d.io.observe(el.querySelector('.d3v'))}
 return d}
/* a redraw of the sheet keeps the running figure: the same element goes back in */
function d3Put(){const h=D3&&D3.box&&D3.box.querySelector('.d3h');if(h&&D3.el.parentNode!==h)h.replaceChildren(D3.el)}
/* plays only while it is wanted, on top, in view and the app is in front */
function d3Live(){const d=D3;if(!d||!d.demo||d.st!='on')return;const on=!!(d.play&&d.see&&!document.hidden&&d.box===SH.at(-1));if(on!==d.go){d.go=on;on?d.demo.play():d.demo.pause()}}
{const _a=p22After;p22After=function(){_a();d3Live()}}
function d3Ui(){if(!D3)return;const{el,st}=D3,on=st=='on';el.dataset.st=st;el.querySelector('.d3pl').textContent=D3.play?'Pause':'Play';el.querySelectorAll('.d3c button,.d3z,.d3k button,.d3f button').forEach(b=>b.disabled=!on);
 el.querySelectorAll('.d3c .seg button').forEach(b=>{const o=+b.dataset.s==D3.speed;b.classList.toggle('on',o);b.setAttribute('aria-pressed',o)});
 const x=d3Mi(D3.a).find(y=>y[0]===D3.mi);el.classList.toggle('bad',!!D3.bad);el.querySelectorAll('.d3f button').forEach(b=>{const o=+b.dataset.f==D3.bad;b.classList.toggle('on',o);b.setAttribute('aria-selected',o);b.tabIndex=o?0:-1});
 el.querySelectorAll('.d3x button').forEach(b=>{const o=b.dataset.m===D3.mi;b.classList.toggle('on',o);b.setAttribute('aria-pressed',o)});
 {const w=el.querySelector('.d3w'),t=x?(D3.bad?'Mistake: '+x[1]+'. Red marks the '+(D3RG[x[2]]||x[2])+'.':'Correct form. Green marks the same place: '+(D3RG[x[2]]||x[2])+'.'):'';if(w&&w.textContent!==t)w.textContent=t}
 el.querySelectorAll('.d3g button').forEach(b=>{const o=!D3.mi&&+b.dataset.i==D3.mu;b.classList.toggle('on',o);b.setAttribute('aria-pressed',o)});
 el.querySelector('.d3s').innerHTML=st=='load'?'Loading 3D demonstration…':st=='err'?'The 3D demonstration could not be loaded.<button type="button" onclick="d3Load()">Try again</button>':''}
/* Every attempt has its own mark, d.run. Whatever comes back late from an attempt that was closed, timed out or replaced by "Try again" finds another mark and changes nothing. */
async function d3Load(){const d=D3;if(!d||d.st=='load')return;if(d.st){/* a canvas whose graphics context was given up cannot be used again */const c=d.el.querySelector('canvas');c.replaceWith(c.cloneNode())}
 const run=d.run={},live=()=>D3===d&&d.run===run;let m=null;d.st='load';d3Ui();
 const fail=e=>{if(!live())return;console.warn('3D demonstration unavailable',e);d3Stop(d);d.st='err';d3Ui()};
 d.tm=setTimeout(()=>{d3ScX(D3SC);fail(new Error('too slow'))},D3WAIT);
 try{await d3Script(D3P+'player.js');if(!live())return;
  m=d.demo=new TLDemo3D(d.el.querySelector('canvas'),{data:D3P.slice(0,-1),accent:D3AC,onMuscle:i=>{if(live())d3Mus(i&&i==D3.mu?0:i)},onLost:()=>fail(new Error('graphics memory lost'))});
  const ok=await m.load(d.a.m,D3B,d.a.mu.map(x=>x[1]));if(!live())return m.dispose();if(!ok)return fail(new Error('cancelled'));
  if(d.a.tp){await d3TimingScript();if(!live())return m.dispose();window.TLDemoTiming.apply(m,d.a.tp)}
  clearTimeout(d.tm);d.st='on';m.speed(d.speed);m.muscle(d.mu);d.a={...d.a,mi:d3Mi(d.a).filter(x=>m.forms.includes(x[0]))};d3Show();d.go=false;d3Live();d3Ui()}catch(e){if(live())fail(e);else if(m)m.dispose()}}
function d3Stop(d){d.run=null;clearTimeout(d.tm);const m=d.demo;d.demo=null;if(m)m.dispose()}
function d3Play(){if(!D3||!D3.demo)return;D3.play=!D3.play;d3Live();d3Ui()}
function d3Speed(s){if(!D3||!D3.demo)return;D3.speed=s;D3.demo.speed(s);d3Ui()}
function d3Show(){const x=d3Mi(D3.a).find(y=>y[0]===D3.mi);D3.demo.form(x?{id:x[0],region:x[2]}:null,!!D3.bad)}
function d3Miss(id){if(!D3||!D3.demo||!d3Mi(D3.a).some(x=>x[0]===id))return;D3.mi=id;D3.bad=1;d3Show();/* a mistake is only visible in motion */if(!D3.play&&!d3Calm()){D3.play=true;d3Live()}d3Ui()}
function d3Form(b){if(!D3||!D3.demo)return;const L=d3Mi(D3.a);if(b){if(!D3.bad&&L.length)d3Miss(D3.mi||L[0][0])}else{/* a second tap leaves the comparison: whole movement, all muscles */if(!D3.bad)D3.mi='';D3.bad=0;d3Show();d3Ui()}}
function d3Reset(){if(!D3||!D3.demo)return;/* in Incorrect Form back to the marked place, otherwise the whole movement */if(D3.mi&&!D3.bad){D3.mi='';d3Show();d3Ui()}D3.demo.reset()}
function d3Mus(i){if(!D3||!D3.demo||D3.bad)return;if(D3.mi){D3.mi='';d3Show()}D3.mu=i;D3.demo.muscle(i);d3Ui()}
function d3Free(){const d=D3;D3=null;if(d){if(d.io)d.io.disconnect();d3Stop(d);/* on a page below: its picture, until the figure is back */d.el.dataset.st=''}}
document.addEventListener('visibilitychange',()=>{d3Live()});
/* leaving the page: the figure is given back. An exercise page stays and gets it again on return; the player's own sheet goes, wherever it is in the pile, and what lies above or below stays for a return */
window.addEventListener('pagehide',()=>{const b=D3&&D3.box;if(!b||b.d3n)return d3Free();if(SH.at(-1)===b)return shClose();const i=SH.indexOf(b);if(i>=0)SH.splice(i,1);shOff(b);d3Free();b.remove();p22After()});
window.addEventListener('pageshow',e=>{if(e.persisted)d3Page()});
document.head.insertAdjacentHTML('beforeend','<style id="d3css">.d3pg,.d3no{margin:10px 0 14px}.d3no .d3p>img{opacity:1}.d3none{margin:4px 2px 8px;font-size:13px}.d3p .th{font-size:44px}.lxi>.th{position:absolute;inset:0;margin:auto;width:96px;height:96px;font-size:36px}.d3r{margin:0 0 10px;padding:9px 12px;border-radius:12px;background:rgba(228,187,127,.14);color:var(--warn);font-size:13px}.d3v{position:relative;height:clamp(220px,42dvh,440px);border-radius:18px;overflow:hidden;background:radial-gradient(circle at 50% 38%,#2b3032,#161819 78%)}.d3v canvas{display:block;width:100%;height:100%;touch-action:none;opacity:0;outline-offset:-3px;-webkit-user-select:none;user-select:none}.d3[data-st=on] canvas{opacity:1}.d3p{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;pointer-events:none}.d3p>img{width:100%;height:100%;object-fit:contain;opacity:.55}.d3p .th{width:120px;height:120px}.d3[data-st=on] .d3p,.d3[data-st=on] .d3s{display:none}.d3s{position:absolute;left:12px;right:12px;bottom:12px;padding:10px 12px;border-radius:12px;background:rgba(17,19,20,.86);color:var(--t);font-size:13px;text-align:center}.d3s button{display:block;margin:8px auto 0;min-height:44px}.d3z{position:absolute;right:10px;top:10px;min-height:44px;padding:0 14px;border-radius:999px;background:rgba(40,44,46,.8);color:var(--t);font-size:13px}.d3:not([data-st=on]) .d3z{display:none}.d3f{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:12px 0 10px}.d3 .d3f button{min-height:54px!important;padding:0 6px;border-radius:14px;background:var(--s2);color:var(--t2);border:2px solid transparent;font-size:clamp(13px,4.1vw,16px);font-weight:700}.d3f i{font-style:normal;margin-right:4px}.d3 .d3f .on{background:rgba(3,209,115,.16);border-color:#03d173;color:#7be8b4}.d3.bad .d3f .on{background:rgba(255,70,55,.17);border-color:#ff5a4d;color:#ffa39b}.d3x,.d3.bad .d3g,.d3.bad .d3m{display:none}.d3.bad .d3x{display:block}.d3 .d3x .chip.on{background:#ff5a4d;color:#1b0503}.d3w{min-height:20px;margin:4px 0;font-size:14px;color:var(--t);text-align:center}.d3w:empty{display:none}.d3m{text-align:center;margin:8px 0}.d3c{display:flex;gap:10px;align-items:center;margin:4px 0 14px}.d3c .d3pl{flex:none;width:92px;min-height:48px}.d3c .seg{flex:1;min-width:0}.d3c .seg button{flex:1;padding:0 4px;min-height:44px}.d3k{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 12px}.d3k .chip{min-height:44px;padding:0 14px}.d3k .chip.on{background:var(--a);color:var(--a-ink);border-color:transparent}.d3 button:disabled{opacity:.45}.d3l{display:inline-block;padding:10px 0;font-size:12px}.d3t{position:relative;flex:none}.d3tx{margin-right:4px}.d3tx>.xth,.pgxh .d3t{margin-right:0}.d3t .d3i,#app .d3t .d3i,.sh .d3t .d3i{position:absolute;inset:0;width:auto;height:auto;min-width:44px;min-height:44px;padding:0;margin:0;border:0;border-radius:14px;background:none;box-shadow:none}.d3i:focus-visible{outline:2px solid var(--a);outline-offset:1px}.d3i>span{position:absolute;left:4px;top:4px;width:20px;height:20px;border-radius:7px;display:grid;place-items:center;background:rgba(17,19,20,.74);color:var(--a)}.d3i svg{width:13px;height:13px;display:block}.d3tb .d3i>span{left:50%;top:50%;width:60px;height:60px;margin:-30px 0 0 -30px;border-radius:50%}.d3tb .d3i svg{width:30px;height:30px}.d3v3.on{background:var(--a);color:var(--a-ink)}.lvt{align-items:center}.d3v3{border:0;font:inherit;font-size:12px;font-weight:600;min-height:36px;padding:0 12px}</style>');
/* ===== end of 3D exercise demonstrations ===== */
