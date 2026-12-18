/* ---- Library 1.2.6: revision-checked acknowledgement is the ONLY path; timer and RPE can be turned off and on ---- */
/* Acknowledgement. The legacy mark_log_imported(client,log) is never called. The workout is acknowledged only by
   mark_log_imported(client,log,p_seen_updated_at), which marks the row only if it is still the revision that was imported.
   Nothing is acknowledged unless the server said so, so no recovery queue is needed: an unacknowledged revision simply stays listed
   (imported_at is null or older than updated_at) and is offered again on the next sync. Re-importing the same workout id is idempotent.
   If the function is not installed the app reaches a safe failure state: workouts are saved on this device, nothing is marked received,
   they stay in the list, and the trainer is told exactly what to install. */
const CLGNOFN=/Could not find the function|PGRST202|schema cache|does not exist/i;
async function clgAck1(r){
 try{const j=await(await sbReq('rpc/mark_log_imported',{method:'POST',body:JSON.stringify({p_client_id:r.client_id,p_log_id:r.id,p_seen_updated_at:r.updated_at})})).json();
  if(j===true){CLG.nofn=0;return{k:'ok'}}
  if(j===false){CLG.nofn=0;const n=await clgReread(r);return n?{k:'changed',row:n}:{k:'err'}}
  return{k:'err'}}
 catch(e){if(CLGNOFN.test((e&&e.message)||'')){CLG.nofn=1;return{k:'nofn'}}return{k:'err'}}}
/* r is a revision already saved and verified on this device. Acknowledge it; if the server says a newer revision exists, import that too. */
async function clgFollow(r){let cur=r,extra=0,conf=0;
 for(let t=0;t<5;t++){const res=await clgAck1(cur);if(res.k!=='changed')return{...res,row:cur,extra,conf};
  const o=clgDo2(res.row);if(!o.k)return{k:'err',row:cur,extra,conf};
  if(!clgPersist([o.m])){clgPFail(1);return{k:'persist',row:cur,extra,conf}}
  extra++;if(o.m.k==='conflict'&&o.m.fresh)conf++;cur=res.row}
 return{k:'err',row:cur,extra,conf}}
const clgNofnMsg='The database update that acknowledges workouts safely (lib126_mark_log_imported_revision_safe.sql) is not installed yet. The workouts are saved on this device, but NOT marked as received. They stay in the list; nothing is lost or duplicated. See docs/SQL_MIGRATION_1.2.6.md.';
async function clgAuto(){const L=CLG.list.filter(r=>clgCl(r));if(!L.length)return;snap('Before importing client workouts','sy');
 const got=[];for(const r of L){const o=clgDo2(r);if(o.k)got.push({r,m:o.m})}if(!got.length)return;
 if(!clgPersist(got.map(g=>g.m))){clgPFail(got.length);return}
 CLG.pf=0;const nm={};let n=0,nc=0,un=0,nf=0;const done=[];
 for(const g of got){const f=await clgFollow(g.r);if(g.m.k==='ok'){n++;nm[clgNm(g.r)]=1}else if(g.m.k==='conflict'&&g.m.fresh)nc++;nc+=f.conf||0;
  if(f.k==='ok'){clgSetDone(f.row);done.push(g.r)}else if(f.k==='nofn')nf++;else un++}
 CLG.list=CLG.list.filter(x=>!done.includes(x));const ns=Object.keys(nm);if(view&&(view.t=='client'||view.t=='hub'||view.t=='home')&&!SH.length)R();
 const parts=[];if(n)parts.push(n+' new workout'+(n==1?'':'s')+' from '+ns.slice(0,2).join(', ')+(ns.length>2?' and others':''));if(nc)parts.push(nc+' not imported: needs your review');
 if(nf&&(!CLG.nfAt||Date.now()-CLG.nfAt>600000)){CLG.nfAt=Date.now();parts.push(clgNofnMsg)}
 if(un&&(!CLG.unAt||Date.now()-CLG.unAt>300000||n)){CLG.unAt=Date.now();parts.push(un+' saved on this device but NOT confirmed to the cloud; kept and retried')}
 if(parts.length)toast(parts.join('. '),nc||un||nf?'err':'')}
async function clgOne(i){const r=CLG.list[i];if(!r)return;snap('Before importing client workouts','sy');const o=clgDo2(r);if(!o.k){toast('That client is not in your app','err');return}
 if(!clgPersist([o.m])){clgPFail(1,true);return}
 const f=await clgFollow(r),acked=f.k==='ok';if(acked){clgSetDone(f.row);CLG.list=CLG.list.filter(x=>x!==r)}
 shClose();R();
 if(f.k==='nofn'){toast(clgNofnMsg,'err');return}
 if(!acked){toast('Saved on this device, but NOT confirmed to the cloud. It stays in the list and will be retried; retrying cannot create a duplicate.','err');if(CLG.list.length)setTimeout(()=>clgS(),250);return}
 if(o.m.k==='conflict'||f.conf){toast('Not imported: it conflicts with changes you made. It is waiting in “Updates needing review”.','err');return}
 const nmx=clgNm(r).split(' ')[0],ex=f.extra?' A newer update arrived while saving and was imported too.':'';
 toast((o.m.k==='same'?'Already imported; nothing changed.':o.m.k==='dismissed'?'You already dismissed this update; nothing changed.':'Imported into '+nmx+'’s history.')+ex);if(CLG.list.length)setTimeout(()=>clgS(),250)}
async function clgAll(linkId){const L=CLG.list.filter(r=>!linkId||r.client_id==linkId);if(!L.length)return;snap('Before importing client workouts','sy');
 let ok=0,bad=0,nc=0,kept=0,unc=0,nf=0,ext=0;
 for(let q=0;q<L.length;q++){const r=L[q],o=clgDo2(r);if(!o.k){bad++;continue}
  if(!clgPersist([o.m])){kept=L.length-q-bad;clgPFail(kept,true);break}
  const f=await clgFollow(r);ext+=f.extra||0;nc+=f.conf||0;
  if(f.k==='ok'){if(o.m.k==='conflict'&&o.m.fresh)nc++;else if(o.m.k==='ok')ok++;clgSetDone(f.row);CLG.list=CLG.list.filter(x=>!(x.id==r.id&&x.client_id==r.client_id))}
  else if(f.k==='nofn'){nf++;if(o.m.k==='ok')ok++}else unc++}
 shClose();R();const P=[];
 if(nf){P.push((ok?ok+' workout'+(ok==1?'':'s')+' saved on this device. ':'')+clgNofnMsg)}else if(ok)P.push('Imported '+ok+' workout'+(ok==1?'':'s'));
 if(unc)P.push(unc+' saved on this device but NOT confirmed to the cloud: kept in the list and will be retried (no duplicates)');if(nc)P.push(nc+' NOT imported: conflicts with your changes, waiting in “Updates needing review”');if(ext)P.push(ext+' newer update'+(ext==1?'':'s')+' that arrived while saving '+(ext==1?'was':'were')+' imported too');if(kept)P.push(kept+' could not be saved on this device and were NOT marked as received; they are kept and will be tried again');if(bad)P.push(bad+' skipped (client not in your app)');
 toast(P.length?P.join('. ')+'.':'Nothing new to import.',bad||nc||kept||unc||nf?'err':'')}
/* ---- Turn the rest timer off / on (per exercise, same scope as the timer settings; the saved values are kept untouched) ---- */
function rtIsOff(n){return !!((pref.rtOff||{})[n])}
function prefSave(){try{localStorage.setItem('tlp',JSON.stringify(pref))}catch(e){}sv()}
function rtTog(n){const o={...(pref.rtOff||{})};if(o[n])delete o[n];else o[n]=1;pref.rtOff=o;prefSave();if(o[n]&&RT&&RT.lbl===n){clearInterval(ti);RT=null;if(RP)rtShow();else rtHide()}
 shR();setTimeout(()=>document.querySelectorAll('.wh').forEach(w=>{const v=restOf(w.dataset.n)[w.dataset.k],i=Math.max(0,RV5.indexOf(v));w.scrollTop=i*44}),60);toast(o[n]?'Rest timer is off for '+n+'. Your times are kept.':'Rest timer is on for '+n+'.','info')}
function restBtn(id,j){const n=ES(id,j).n,q=JSON.stringify(n).replace(/"/g,'&quot;');sheet('Rest timer',()=>{const r=restOf(n),off=rtIsOff(n);
 return`<div class="m" style="text-align:center">Rest after each set of <b>${esc(n)}</b> (saved for every client)</div>${off?`<div class="m" style="text-align:center;margin:6px 0"><b>The rest timer is off for this exercise.</b> Your times below are kept.</div>`:''}<div class="whs" style="${off?'opacity:.45;pointer-events:none':''}" ${off?'aria-disabled="true"':''}>${['w','u'].map(k=>`<div class="whw"><div class="lb">${k=='w'?'Working sets':'Warm-up sets'}</div><div class="whx"><div class="wh" data-k="${k}" data-n="${esc(n)}" onscroll="whS(this)"><div class="wi"></div><div class="wi"></div>${RV5.map(v=>`<div class="wi ${v==r[k]?'on':''}">${v?restLbl(v):'Off'}</div>`).join('')}<div class="wi"></div><div class="wi"></div></div></div></div>`).join('')}</div><div class="row">${off?'':`<button class="p" style="flex:1" onclick="shClose();rt(restOf(${q}).w,${q})">Start rest now</button>`}<button id="rtoff" class="${off?'p':''}" style="flex:1" onclick="rtTog(${q})">${off?'Turn timer back on':'Turn off timer'}</button></div>`});
 setTimeout(()=>document.querySelectorAll('.wh').forEach(w=>{const v=restOf(n)[w.dataset.k],i=Math.max(0,RV5.indexOf(v));w.scrollTop=i*44}),60)}
/* ---- Turn RPE prompts off / on (all exercises; ratings already logged are kept and still shown) ---- */
function rpeSet(off,fromMore){if(off)pref.rpeOff=1;else delete pref.rpeOff;prefSave();if(off){RP=null;if(RT)rbR();else rtHide()}if(fromMore)shR();toast(off?'RPE is off. Ratings already logged are kept. Turn it back on in More.':'RPE is on again. You will be asked after each logged set.','info')}
