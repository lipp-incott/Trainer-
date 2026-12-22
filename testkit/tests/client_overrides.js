/* ===== personal mode (client app): runs inside the coach engine ===== */
window.PMODE=1;
const LKEY='tlc_link';
function plink(){try{return JSON.parse(localStorage.getItem(LKEY))||null}catch(e){return null}}
function toGate(){try{localStorage.removeItem('tlc_sb');localStorage.removeItem(LKEY)}catch(e){}location.replace('index.html')}
if(!sbSes()||!plink())setTimeout(()=>{try{location.replace('index.html')}catch(e){}},0);
loading=true;
function ensureOwn(){const own=db.clients.filter(c=>c.own);let c=own[0];if(!c){c={id:uid(),name:(plink()||{}).name||'Me',own:true,goal:'',inj:'',bw:[],sessions:[]};db.clients.push(c)}
if(own.length>1){own.slice(1).forEach(o=>{const ids=new Set(c.sessions.map(s=>s.id));o.sessions.forEach(s=>{if(!ids.has(s.id))c.sessions.push(s)});const ds=new Set(c.bw.map(b=>b.d));(o.bw||[]).forEach(b=>{if(!ds.has(b.d))c.bw.push(b)});db.clients.splice(db.clients.indexOf(o),1)});c.sessions.sort((a,b)=>a.date<b.date?-1:1)}
const p=plink();let nm=p&&p.name&&p.name!='there'?p.name:'';if(!nm){try{const e=(sbSes()||{}).email||'';nm=e.split('@')[0].replace(/[._-]+/g,' ').replace(/\b\w/g,x=>x.toUpperCase())}catch(e){}}if(nm&&(c.name=='My Training'||c.name=='Me'||c.name=='there'))c.name=nm;return c}
function persHome(){const c=ensureOwn();view={t:'client',id:c.id,tab:view.tab};return cl2()}
hubV=homeV=persHome;
const _initSync=initSync;
initSync=async function(){try{await _initSync.apply(this,arguments)}catch(e){}finally{if(window.ACQ){loading=true;try{R()}catch(e){}return}try{ensureOwn();sv()}catch(e){}loading=false;view={t:'client',id:ensureOwn().id,tab:view.tab};R()}};
const _sbOut=sbOut;sbOut=function(silent){toGate()};
clgFetch=async function(){};clgBanner=()=>'';
navH=function(){document.body.classList.toggle('pmc',view.t=='client');g('nv').innerHTML=tabsFor(C()).map(([k,i,l])=>`<a class="${view.t=='client'&&curTab()==k?'on':''}" onclick="go('hub');setTab('${k}')">${ic(i)}<span>${l}</span></a>`).join('')};
function moreS(){sheet('More',()=>`<div class="stw">${mrow('target','Targets','Goals and weekly target',"shClose();go('hub');setTab('targets')")}${mrow('hist','Workout log','Every past workout',"shClose();go('hub');setTab('log')")}${mrow('book','Exercise library','Search all exercises with pictures',"shClose();go('lib')")}${mrow('plus','Programs and templates','Build and use your own programs',"shClose();go('prg')")}${mrow('gear','Settings','Backup, sync, sign out',"shClose();openSet()")}</div>`)}
migArch=function(){};
/* ===== coached clients: trainer program in, results out (automatic) ===== */
const CXA={rx:[],prog:null,wk:0,busy:0,err:'',at:0};
CXA.on=()=>{const p=plink();return !!(p&&p.coach)&&sbOn()};
const hshX=t=>{let h=5381;for(let i=0;i<t.length;i++)h=((h<<5)+h+t.charCodeAt(i))|0;return String(h)};
const PKK='tlc_pushed';
const pkGet=()=>{try{return JSON.parse(localStorage.getItem(PKK))||{}}catch(e){return{}}};
let CXT=null;
function cxKick(){if(!CXA.on())return;clearTimeout(CXT);CXT=setTimeout(cxPush,2000)}
/* op = keys of the trainer's workouts that are open here, so the trainer's app leaves them alone */
function cxState(c){const op=[...new Set(c.sessions.filter(s=>s.prx&&s.prx.k&&!isDone(c,s)).map(s=>s.prx.k))].sort().slice(-400);return{bw:(c.bw||[]).slice(-1000),gd:c.gd||null,tg:c.tg||null,goal:c.goal||'',...(op.length?{op}:{})}}
async function cxPush(){if(!CXA.on()||CXA.busy||!db||!acctOk())return;CXA.busy=1;try{const c=ensureOwn(),P=plink(),pk=pkGet(),rows=[];
for(const s of c.sessions){if(!isDone(c,s))continue;const h=hshX(JSON.stringify(s));if(pk[P.id+'/'+s.id]==h)continue;rows.push({h,id:s.id,row:{client_id:P.id,id:s.id,prescription_key:(s.prx&&s.prx.k)||null,prescription_version:(s.prx&&s.prx.v)||null,log_date:s.date,status:'finished',source:s.prx?'client':'client_added',data:{v:2,s,...cxExtra(s)}}})}
for(let i=0;i<rows.length;i+=15){const ch=rows.slice(i,i+15);await sbReq('workout_logs?on_conflict=client_id,id',{method:'POST',headers:{Prefer:'resolution=merge-duplicates,return=minimal'},body:JSON.stringify(ch.map(x=>x.row))});ch.forEach(x=>pk[P.id+'/'+x.id]=x.h);try{localStorage.setItem(PKK,JSON.stringify(pk))}catch(e){}}
const st=cxState(c),sh=hshX(JSON.stringify(st));if(pk['_state'+P.id]!=sh){await sbReq('client_state?on_conflict=client_id',{method:'POST',headers:{Prefer:'resolution=merge-duplicates,return=minimal'},body:JSON.stringify({client_id:P.id,data:st})});pk['_state'+P.id]=sh;try{localStorage.setItem(PKK,JSON.stringify(pk))}catch(e){}}
CXA.err=''}catch(e){CXA.err=e.message;setTimeout(cxKick,30000)}CXA.busy=0}
async function cxLoadRx(){if(!CXA.on())return;try{const P=plink();const pr=await(await sbReq('published_programs?select=name,version,start_date,summary&client_id=eq.'+P.id+'&is_active=eq.true&order=version.desc&limit=1')).json();if(!pr.length){CXA.prog=null;CXA.rx=[]}else{const rows=await(await sbReq('prescribed_workouts?select=key,version,week,day_name,planned_date,exercises&client_id=eq.'+P.id+'&superseded=eq.false&limit=1000')).json();const by={};rows.forEach(r=>{if(!by[r.key]||by[r.key].version<r.version)by[r.key]=r});CXA.prog=pr[0];try{cxIngest(pr[0].summary)}catch(e){}CXA.rx=Object.values(by);if(!CXA.wk)CXA.wk=cxCur()}CXA.at=Date.now();if(!SH.length&&view.t=='client')R()}catch(e){CXA.err=e.message}}
function cxCur(){const sm=(CXA.prog&&CXA.prog.summary)||{};if(!sm.weeks||!sm.start)return 1;const a=Date.parse(sm.start+'T00:00Z'),n=Date.parse(td()+'T00:00Z');const w=Math.max(1,Math.floor((n-a)/864e5/7)+1)+(+sm.wo||0);return Math.max(1,Math.min(sm.weeks,w))}
const cxWeeks=()=>{const sm=(CXA.prog&&CXA.prog.summary)||{};return sm.weeks||Math.max(1,...CXA.rx.map(r=>+r.week||1))};
const cxRowsWk=wk=>CXA.rx.filter(r=>(+r.week||0)==wk||(!r.week&&wk==1)).sort((a,b)=>{const n=x=>+(/^Day (\d+)(?: · |$)/.exec(x.day_name||'')||[])[1]||0;return(n(a)&&n(b)?n(a)-n(b):0)||String(a.planned_date||'').localeCompare(String(b.planned_date||''))||String(a.day_name).localeCompare(String(b.day_name),undefined,{numeric:true})});
function cxSess(key){const c=ensureOwn();return c.sessions.filter(x=>x.prx&&x.prx.k==key).sort((a,b)=>a.date<b.date?1:-1)[0]||null}
let CXG=0;
function cxWk(w){CXA.wk=w;R()}
function cxGrid(){CXG=CXG?0:1;WKP=0;R()}
/* the trainer's weeks and the prescriptions finished here */
function cxWkS(c,sel){const sm=CXA.prog.summary||{},W=Array.from({length:cxWeeks()},(_,i)=>({n:i+1,label:((sm.phases||[]).find(p=>i+1>=p.from&&i+1<=p.to)||{}).name||'',days:cxRowsWk(i+1).map(r=>({key:r.key,rows:r.exercises||[]}))})),fin=new Set,at={};W.forEach(w=>w.days.forEach(d=>at[d.key]=w.n));c.sessions.forEach(s=>{const k=s.prx&&s.prx.k;if(k&&at[k]&&isDone(c,s))fin.add(at[k]+'|'+k)});return{...CDH.exactWeekSummary(W,sel,fin),wk:k=>{const D=W[k-1].days.filter(d=>d.rows.length);return{t:D.length,d:D.filter(d=>fin.has(k+'|'+d.key)).length}}}}
function cxCard(c){if(!CXA.on()||!CXA.prog)return'';const wk=CXA.wk||cxCur(),W=cxWeeks(),cur=cxCur(),rows=cxRowsWk(wk),sm=CXA.prog.summary||{},ph=((sm.phases||[]).find(p=>wk>=p.from&&wk<=p.to))||null,X=cxWkS(c,wk),S={n:W,sel:wk,cur,wk:X.wk};
const up=(sm.sessions||[]).filter(x=>x.date>=td()).slice(0,3);
return`<div class="sech"><h3>From your trainer</h3><span class="m">${esc(CXA.prog.name||'Program')}</span></div><div class="card" style="padding:12px">${W>1?`<div class="wkh"><b>Week ${wk} of ${W}</b>${wk==cur?'<span class="pgtag">Current week</span>':`<button onclick="WKP=0;cxWk(${cur})">Go to week ${cur}</button>`}</div>`:''}${ph?`<div class="wkph">${esc(ph.name||'')}${ph.goal?' · '+esc(ph.goal):''}</div>`:''}${wkProg(X)}${W>1?`<div style="margin:12px 0">${wkBar(S,'cxWk','',`<button aria-expanded="${!!CXG}" onclick="cxGrid()">${CXG?'Hide weeks':'All weeks'}</button>`)}${CXG?wkGrid(S,'cxWk'):''}</div>`:''}${rows.length?rows.map(r=>{const s=cxSess(r.key),dn=s&&isDone(c,s),t=daySplit(r.day_name);return`<button class="stc ${s&&!dn?'pr':''}" onclick="startRx('${esc(r.key).replace(/'/g,'')}')"><span class="si">${ic(dn?'check':'db',20)}</span><div class="lt"><b>${esc(t.title)}${dn?' ✓':''}</b>${t.subtitle?`<span class="m">${esc(t.subtitle)}</span>`:''}<span class="m">${r.exercises.length} exercise${r.exercises.length==1?'':'s'}${r.exercises[0]?' · '+esc(r.exercises.slice(0,2).map(e=>exN(e.n)).join(', '))+(r.exercises.length>2?'…':''):''}</span></div><span class="m">${dn?'Done':s?'Resume':'Start'}</span></button>`}).join(''):'<div class="m" style="margin:0 2px">No workouts planned this week.</div>'}${up.length?`<div class="lb" style="margin:12px 2px 4px">Sessions with your trainer</div>${up.map(x=>`<div class="m" style="margin:2px">${esc(fmt(x.date))}${x.time?' · '+esc(fmtT(x.time)):''} · ${esc(x.name||'Session')}</div>`).join('')}`:''}</div>`}
function cxRows(){if(!CXA.on()||!CXA.prog)return'';const wk=cxCur();return cxRowsWk(wk).map(r=>{const s=cxSess(r.key),dn=s&&isDone(ensureOwn(),s);return`<button class="stc" onclick="shClose();startRx('${esc(r.key).replace(/'/g,'')}')"><span class="si">${ic('db',20)}</span><div class="lt"><b>${esc(r.day_name||'Workout')}</b><span class="m">From your trainer · ${r.exercises.length} exercise${r.exercises.length==1?'':'s'}${dn?' · done':''}</span></div><span class="cv">${ic('chev',18)}</span></button>`}).join('')}
function startRx(key){const c=ensureOwn(),r=CXA.rx.find(x=>x.key==key);if(!r)return;let s=cxSess(key);if(!s||isDone(c,s)&&s.date!=td()&&false){s=null}
/* finished before one set was logged: the plan is still to do. Today's is opened again, an older one stays in the log and a new one starts */
if(s&&s.fin&&!isDone(c,s)){if(s.date==td()){delete s.fin;delete s.t1}else s=null}
if(s&&isDone(c,s)){view={t:'client',id:c.id,tab:'workout',open:s.id};R();scrollTo(0,0);return}
if(!s){s={id:uid(),date:td(),name:r.day_name||'Workout',ex:pgEx(r.exercises),prx:{k:key,v:r.version}};c.sessions.push(s);c.sessions.sort((a,b)=>a.date<b.date?-1:a.date>b.date?1:0)}
view={t:'client',id:c.id,tab:'workout',open:s.id};sv();R();scrollTo(0,0)}
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&CXA.on()){cxLoadRx();cxKick()}});
setTimeout(()=>{cxLoadRx();cxKick();if(localStorage.getItem('tlc_joined')){try{localStorage.removeItem('tlc_joined')}catch(e){}toast('You are connected to your trainer. They can see your workouts, including past ones.')}},2500);
setInterval(()=>{if(!document.hidden&&CXA.on()){cxLoadRx();cxKick()}},120000);

async function cxVerify(){if(!sbOn())return;try{const u=sbSes().uid,r=await(await sbReq('client_links?select=id,status,coach_id,display_name&auth_user_id=eq.'+u+'&limit=1')).json(),p=plink();if(!r.length||!p)return;const l=r[0],coach=l.status=='active'&&l.coach_id!==null;if(p.id!=l.id||p.coach!==coach){localStorage.setItem(LKEY,JSON.stringify({id:l.id,coach,name:p.name||l.display_name}));if(p.coach&&!coach&&l.status=='revoked')toast('Your trainer turned off sharing. Your own workouts stay in this app.');if(!p.coach&&coach){cxLoadRx();cxKick()}R()}}catch(e){}}
setTimeout(cxVerify,1500);document.addEventListener('visibilitychange',()=>{if(!document.hidden)cxVerify()});
setTimeout(()=>{try{const n=localStorage.getItem('tlc_notice');if(n){localStorage.removeItem('tlc_notice');toast(n)}}catch(e){}},2600);
/* ===== personal profile menu and home ===== */
document.head.appendChild(Object.assign(document.createElement('style'),{textContent:`select[aria-label="Filter by client"]{display:none!important}`}));

/* personal menu + cleaner overview */
const _tOver=tOver;
tOver=function(c){if(!window.PMODE)return _tOver(c);const up=cUp(c),prs=cRecPR(c),pg=cProg(c);
return msbH(c)+`<div class="sech" style="margin-top:4px"><h3>Next up</h3><a onclick="apNew(td(),'${c.id}')">+ Schedule</a></div>${up.length?`<div class="cevl">${up.slice(0,3).map(u=>kEv(u.x)).join('')}</div>${up.length>3?`<div class="m" style="margin:6px 2px">+${up.length-3} more in the calendar</div>`:''}`:`<div class="card empty cde2"><span class="m">Nothing scheduled</span><button onclick="apNew(td(),'${c.id}')">${ic('plus',16)} Schedule</button></div>`}
<div class="sech"><h3>Program</h3><a onclick="go('prg')">Library</a></div>${pgCard(c)}
${prs.length?`<div class="sech"><h3>Recent records</h3></div><div class="card smp">${prs.map(p=>`<div class="smr"><b>${esc(exN(p.n))}</b><span>${prTxt(p)} · ${fmt(p.d)}</span></div>`).join('')}</div>`:''}
${pg.length?`<div class="sech"><h3>Recent progress</h3><span class="m">last 90 days</span></div><div class="card ovl">${pg.map(p=>`<div class="ovr"><div class="lt"><b>${esc(p.t)}</b><span class="m">${esc(p.v)}</span></div>${p.dl?`<span class="ovd ${p.cl}">${p.dl}</span>`:''}</div>`).join('')}</div>`:''}`+cnsC(c,aRng(c))+bwCard(c)};
document.head.appendChild(Object.assign(document.createElement('style'),{textContent:'body.pmc #bk{display:none!important}'}));
document.head.appendChild(Object.assign(document.createElement('style'),{textContent:'.arg button,.fxseg button{min-height:44px!important}.arg button{height:44px!important}.sech a{display:inline-flex;align-items:center;min-height:44px;padding:0 6px!important;margin:-10px -6px}.sh .x,.sh .cl,.sh [onclick="shClose()"]{min-width:44px;min-height:44px}#app button:not(.rbx):not(.fxx),.sh button:not(.rbx):not(.fxx){min-height:44px}body:has(#rb.on){padding-bottom:calc(var(--nvh,72px) + 170px + env(safe-area-inset-bottom))}'}));
/* exercise history: only completed workouts and completed sets */
const _hRows=hRows;
hRows=function(cid,n){if(!window.PMODE)return _hRows(cid,n);const r=[];db.clients.filter(c=>cid?c.id==cid:c.own).forEach(c=>c.sessions.forEach(s=>{if(s.date>td()||!isDone(c,s))return;s.ex.forEach(e=>{if(e.n!=n)return;const S=(e.sl&&e.sl.length)?e.sl.filter(x=>x.d&&(String(x.r||'').trim()||String(x.w||'').trim())).map(x=>({r:x.r,w:x.w,wu:!!x.wu,rir:x.rir||''})):hSets(e);if(S.length)r.push({c,s,e,S,W:S.filter(x=>!x.wu)})})}));return r.sort((a,b)=>a.s.date<b.s.date?-1:a.s.date>b.s.date?1:0)};
