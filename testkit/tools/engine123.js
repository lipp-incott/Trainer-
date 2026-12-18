/* ---- Library 1.2.3: same-name safety on re-import, and a persistent sync-conflict review list ---- */
/* Two exercises in one workout can share a name. Their order is then NOT proof of identity, so a re-import
   merges trainer marks (history tag, library-update stamp) onto an incoming exercise only when its content is
   exactly what was imported before for that position AND no two same-named exercises are indistinguishable. */
function imMerge(c,o,s,inH){const ih=o.cl&&o.cl.ih;if(ih&&ih===inH)return{r:'same'};
 const meta=o.ex.some(e=>e.tg||e.mg),cf=(w,k)=>({r:'conflict',why:w,code:k||'other'});let edited=false;
 if(ih){const base=o.ex.map(e=>imBase(c,o,e));if(base.some(x=>!x))return cf('a library update on this workout cannot be traced','untraceable');edited=imCan(o,base)!==ih}
 if(edited)return cf('you changed this workout after it was imported','edited');
 if(!meta){['pid','pdi','pwk','pph','t0','t1'].forEach(k=>delete o[k]);Object.assign(o,s);return{r:'replaced'}}
 if(o.ex.length!==s.ex.length)return cf('the exercise list differs from the one you edited','structure');
 const B=o.ex.map(e=>imBase(c,o,e));if(B.some(x=>!x))return cf('a library update on this workout cannot be traced','untraceable');
 const kB=B.map(b=>pfKey(b.n)),kC=o.ex.map(e=>pfKey(e.n)),mk=e=>(e.tg||'')+'|'+(e.mg||'')+'|'+((e.tg||e.mg)&&e.v||'');
 const grp=j=>o.ex.map((_,k)=>k).filter(k=>kB[k]===kB[j]||kC[k]===kC[j]);
 for(let j=0;j<o.ex.length;j++){const G=grp(j);if(G.length<2||!G.some(k=>o.ex[k].tg||o.ex[k].mg))continue;
  /* a group of same-named exercises that carries trainer marks: identity needs distinguishable content */
  for(const k of G)if(k>j&&JSON.stringify(imCanE(B[k]))===JSON.stringify(imCanE(B[j]))&&mk(o.ex[k])!==mk(o.ex[j]))return cf('two exercises called “'+o.ex[j].n+'” look identical but carry different trainer marks, so they cannot be told apart','duplicate');
  if(JSON.stringify(imCanE(B[j]))!==JSON.stringify(imCanE(s.ex[j])))return cf('two or more exercises are called “'+o.ex[j].n+'” and the incoming one at position '+(j+1)+' does not match the one you imported there (reordered or changed), so it cannot be matched with certainty','duplicate')}
 const ex=[];for(let j=0;j<o.ex.length;j++){const e=o.ex[j],n=s.ex[j],b=B[j];if(pfKey(b.n)!==pfKey(n.n))return cf('an exercise cannot be matched with certainty','unmatched');const m={...n};
  if(e.mg){m.n=e.n;m.mg=e.mg;if(n.v&&n.v!==e.v)return cf('the client chose a variation for an exercise a library update already labelled','variation');if(!n.v&&e.v)m.v=e.v}
  if(e.tg){if(n.v&&n.v!==e.v)return cf('the client chose a variation for a record you tagged','variation');m.v=e.v;m.tg=e.tg}
  ex.push(m)}
 ['pid','pdi','pwk','pph','t0','t1'].forEach(k=>delete o[k]);Object.assign(o,s,{ex});return{r:'merged'}}
/* A conflict is stored with the complete incoming workout and stays until the trainer decides. Nothing is capped or dropped. */
function imConflict(c,s,why,code){const id='cf_'+s.id+'_'+((s.cl&&s.cl.ih)||'');c.imc=c.imc||[];
 if(c.imc.some(x=>x.id===id&&!x.res))return c.imc.find(x=>x.id===id);
 const x={id,sid:s.id,at:td(),ts:Date.now(),why,code:code||'other',s:JSON.parse(JSON.stringify(s))};c.imc.push(x);
 try{toast('Not imported: '+c.name+'’s workout conflicts with changes you made. It is waiting in “Updates needing review”.','err')}catch(e){}return x}
function clgDo(r){const c=clgCl(r);if(!c)return false;clgIngest(r,c);const s=clgConv(r,c),i=c.sessions.findIndex(x=>x.id==s.id),inH=imCan(s,s.ex);s.cl=s.cl||{};s.cl.ih=inH;
 if(i<0)c.sessions.push(s);else{const m=imMerge(c,c.sessions[i],s,inH);if(m.r=='conflict'){imConflict(c,s,m.why,m.code);return 'conflict'}if(m.r=='same')return true}
 c.sessions.sort((a,b)=>a.date<b.date?-1:a.date>b.date?1:0);return true}
const imOpen=cid=>{const o=[];db.clients.forEach(c=>{if(cid&&c.id!==cid)return;(c.imc||[]).forEach(x=>{if(!x.res)o.push({c,x})})});return o.sort((a,b)=>(a.x.ts||0)-(b.x.ts||0))};
function imResolve(cid,id,how){const c=db.clients.find(z=>z.id===cid),x=c&&(c.imc||[]).find(z=>z.id===id&&!z.res);if(!x)return{ok:false,err:'That update is no longer waiting.'};
 if(how!=='keep'&&how!=='client')return{ok:false,err:'Unknown choice.'};
 if(!bkSafe('Before resolving a workout update from '+c.name+' ('+(how=='client'?'use client version':'keep my version')+')')){try{toast(BKERR,'err')}catch(e){}return{ok:false,err:BKERR}}
 if(how=='client'){const s=JSON.parse(JSON.stringify(x.s)),i=c.sessions.findIndex(z=>z.id==x.sid);
  if(i>=0){const o=c.sessions[i];['pid','pdi','pwk','pph','t0','t1'].forEach(k=>delete o[k]);Object.assign(o,s)}else c.sessions.push(s);
  c.sessions.sort((a,b)=>a.date<b.date?-1:a.date>b.date?1:0)}
 c.imc=c.imc.filter(z=>z!==x);c.imh=[...(c.imh||[]),{id:x.id,sid:x.sid,at:x.at,why:x.why,res:how=='client'?'client':'kept',rat:td()}].slice(-100);
 sv();return{ok:true,how}}
const imSum=(ex,tag)=>(ex||[]).map(e=>esc(e.n||'Exercise')+(e.v?' · '+esc((typeof vLab=='function'&&vLab(e.n,e.v))||e.v):'')+(tag&&e_t(e)?' · trainer mark':'')+' · '+(e.sl||[]).filter(x=>!x.wu).length+' sets'+(w0(e)?' · first set '+esc(String(w0(e).w))+' × '+esc(String(w0(e).r)):''));
const w0=e=>(e.sl||[]).find(x=>!x.wu);
const e_t=e=>!!(e.tg||e.mg);
var IMV=null;
function imS(cid){IMV={cid:cid||''};sheet('Updates needing review',imH)}
function imH(){const L=imOpen(IMV&&IMV.cid);if(!L.length)return'<div class="m" style="margin:0 2px" role="status">Nothing is waiting for review.</div>';
 return`<div class="m" style="margin:0 2px 10px" id="imhelp">These client workouts were <b>not imported</b> because they conflict with changes you made, or because the match was not certain. Nothing has been overwritten. Choose what to keep for each one.</div>`+L.map(({c,x})=>{const cur=c.sessions.find(z=>z.id==x.sid),nm=esc(c.name),w=esc(x.s.name||'Workout'),dt=esc(x.s.date||''),a=esc(c.id),b=esc(x.id),
  mine=cur?imSum(cur.ex,true):['(this workout is no longer in the client’s history)'],theirs=imSum(x.s.ex,false);
  return`<section class="card imc" role="group" aria-label="Update from ${nm}, ${w}, ${dt}" style="margin:0 0 12px"><b>${nm} · ${w}</b> <span class="m">${dt}</span><div class="m" style="margin:4px 0 8px"><b>Why it was not imported:</b> ${esc(x.why)}.</div>
<div class="m"><b>Your version</b></div><ul class="m" style="margin:2px 0 8px;padding-left:18px">${mine.map(t=>`<li>${t}</li>`).join('')}</ul>
<div class="m"><b>Client’s update</b></div><ul class="m" style="margin:2px 0 10px;padding-left:18px">${theirs.map(t=>`<li>${t}</li>`).join('')}</ul>
<button class="stc pr" aria-label="Keep my version of ${nm}’s ${w} workout and dismiss the client’s update" onclick="imAsk('keep','${a}','${b}')"><span class="si">${ic('check',20)}</span><div class="lt"><b>Keep my version</b><span class="m">Dismisses the client’s update</span></div></button>
<button class="stc" aria-label="Replace my version of ${nm}’s ${w} workout with the client’s update" onclick="imAsk('client','${a}','${b}')"><span class="si">${ic('note',20)}</span><div class="lt"><b>Use the client’s version</b><span class="m">Replaces this workout; my tags and edits on it are lost</span></div></button></section>`}).join('')}
function imAsk(how,cid,id){const k=how=='client'
 ?'Replace your version of this workout with the client’s update? Your history tags, library-update marks and edits on this workout are lost. A backup is saved first.'
 :'Keep your version and dismiss the client’s update? The update is removed from this list. A backup is saved first.';
 ask(k,null,()=>{const r=imResolve(cid,id,how);if(r.ok){try{toast(how=='client'?'Replaced with the client’s version':'Kept your version')}catch(e){}if(SH.length)shR();R()}},{ok:how=='client'?'Replace':'Keep',danger:how=='client'})}
function imBanner(cid){const n=imOpen(cid).length;if(!n)return'';const nm=[...new Set(imOpen(cid).map(z=>z.c.name))];
 return`<button class="stc pr" style="margin:0 0 12px" aria-label="${n} client workout update${n==1?'':'s'} not imported and waiting for your review. Open the review list." onclick="imS('${esc(cid||'')}')"><span class="si">${ic('more',20)}</span><div class="lt"><b>${n} workout update${n==1?'':'s'} need${n==1?'s':''} review</b><span class="m">Not imported · ${esc(nm.slice(0,3).join(', ')+(nm.length>3?' and more':''))}</span></div><span class="cv">${ic('chev',18)}</span></button>`}
try{if(typeof clgBanner=='function'){const _b=clgBanner;clgBanner=function(){return imBanner('')+_b()}}}catch(e){}
try{if(typeof cl2=='function'){const _c=cl2;cl2=function(){const h=_c.apply(this,arguments);try{const c=C&&C();return c&&imOpen(c.id).length?imBanner(c.id)+h:h}catch(e){return h}}}}catch(e){}
