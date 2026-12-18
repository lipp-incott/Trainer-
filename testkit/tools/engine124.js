/* ---- Library 1.2.4: an incoming workout is acknowledged in the cloud only after it is verified saved on this device ---- */
var CLGM=null;
/* Newest client revision (cloud updated_at) accepted for each workout. Kept on the client record, NOT inside the workout, so an identical re-import leaves the workout byte-for-byte unchanged. */
const imTs=v=>Date.parse(v)||0;
function imAccept(c,sid,ua){if(!ua)return;c.imu=c.imu||{};if(imTs(ua)>imTs(c.imu[sid]))c.imu[sid]=ua}
function imAcc(c,sid,o){const a=imTs(o&&o.cl&&o.cl.ua),b=imTs(c.imu&&c.imu[sid]);return a||b?new Date(Math.max(a,b)).toISOString():''}
/* The core of clgDo, now also reporting exactly what happened (CLGM) and recording which revision (updated_at) it came from. */
function clgDo(r){CLGM=null;const c=clgCl(r);if(!c)return false;clgIngest(r,c);const s=clgConv(r,c),i=c.sessions.findIndex(x=>x.id==s.id),inH=imCan(s,s.ex),ua=r.updated_at||'';s.cl=s.cl||{};s.cl.ih=inH;if(ua)s.cl.ua=ua;
 const M=CLGM={cid:c.id,sid:s.id,ih:inH,ua,k:'ok'};
 if(i<0)c.sessions.push(s);else{const o=c.sessions[i],oua=imAcc(c,s.id,o);
  /* an older revision arriving after a newer one was accepted must never replace it */
  if(oua&&ua&&Date.parse(ua)<Date.parse(oua)){imConflict(c,s,'this is an older revision of the workout than the one already accepted','older',ua);M.k='conflict';return 'conflict'}
  const m=imMerge(c,o,s,inH);if(m.r=='conflict'){imConflict(c,s,m.why,m.code,ua);M.k='conflict';return 'conflict'}
  if(m.r=='same'){imAccept(c,s.id,ua);M.k='same';return true}}
 imAccept(c,s.id,ua);c.sessions.sort((a,b)=>a.date<b.date?-1:a.date>b.date?1:0);return true}
function clgDo2(r){const k=clgDo(r),M=CLGM;return {k:k||false,m:k?M:null}}
function imConflict(c,s,why,code,ua){const id='cf_'+s.id+'_'+((s.cl&&s.cl.ih)||'');c.imc=c.imc||[];ua=ua||(s.cl&&s.cl.ua)||'';
 const e=c.imc.find(x=>x.id===id&&!x.res);if(e){if(ua&&(!e.ua||Date.parse(ua)>Date.parse(e.ua)))e.ua=ua;return e}
 const x={id,sid:s.id,at:td(),ts:Date.now(),ua,why,code:code||'other',s:JSON.parse(JSON.stringify(s))};c.imc.push(x);
 try{toast('Not imported: '+c.name+'’s workout conflicts with changes you made. It is waiting in “Updates needing review”.','err')}catch(e){}return x}
/* Verified persistence: the save must succeed AND reading it back from storage must show every incoming workout (or its held conflict). */
function clgPersist(L){let ok=false;try{ok=!!svNow()}catch(e){ok=false}if(!ok)return false;
 try{const d=JSON.parse(localStorage.getItem(K));for(const x of L){const c=d.clients.find(z=>z.id===x.cid);if(!c)return false;
  if(x.k==='conflict'){if(!(c.imc||[]).some(z=>z.sid===x.sid&&!z.res&&z.s&&z.s.cl&&z.s.cl.ih===x.ih))return false}
  else{const s=c.sessions.find(z=>z.id===x.sid);if(!s||!s.cl||s.cl.ih!==x.ih)return false}}return true}catch(e){return false}}
function clgPFail(n,force){CLG.pf=(CLG.pf||0)+1;if(!force&&CLG.pfAt&&Date.now()-CLG.pfAt<300000)return;CLG.pfAt=Date.now();
 try{toast('Could not save '+n+' incoming workout'+(n==1?'':'s')+' on this device. Nothing was marked as received, so '+(n==1?'it is':'they are')+' kept and will be tried again. Free some space or export a backup.','err')}catch(e){}}
const clgAck=k=>k===true||k==='sql';
const clgSetDone=(r)=>{try{const dm=clgDoneM();dm[r.client_id+'/'+r.id]=r.updated_at;localStorage.setItem('tl_clgdone',JSON.stringify(dm))}catch(e){}};
async function clgAuto(){const L=CLG.list.filter(r=>clgCl(r));if(!L.length)return;snap('Before importing client workouts','sy');
 const got=[];for(const r of L){const o=clgDo2(r);if(o.k)got.push({r,m:o.m})}if(!got.length)return;
 if(!clgPersist(got.map(g=>g.m))){clgPFail(got.length);return}
 CLG.pf=0;const nm={};let n=0,nc=0;const done=[];
 for(const g of got){const k=await clgMark(g.r);if(clgAck(k)){clgSetDone(g.r);done.push(g.r)}
  if(g.m.k==='conflict')nc++;else if(g.m.k==='ok'){n++;nm[clgNm(g.r)]=1}}
 CLG.list=CLG.list.filter(x=>!done.includes(x));const ns=Object.keys(nm);if(view&&(view.t=='client'||view.t=='hub'||view.t=='home')&&!SH.length)R();
 if(n)toast(n+' new workout'+(n==1?'':'s')+' from '+ns.slice(0,2).join(', ')+(ns.length>2?' and others':'')+(nc?'. '+nc+' not imported: needs your review':''),nc?'err':'');else if(nc)toast(nc+' client workout update'+(nc==1?'':'s')+' not imported: needs your review','err')}
async function clgOne(i){const r=CLG.list[i];if(!r)return;snap('Before importing client workouts','sy');const o=clgDo2(r);if(!o.k){toast('That client is not in your app','err');return}
 if(!clgPersist([o.m])){clgPFail(1,true);return}
 const k=await clgMark(r);CLG.list=CLG.list.filter(x=>x!==r);shClose();R();
 if(o.m.k==='conflict'){toast('Not imported: it conflicts with changes you made. It is waiting in “Updates needing review”.','err');return}
 toast(k===true?(o.m.k==='same'?'Already imported; nothing changed':'Imported into '+clgNm(r).split(' ')[0]+'’s history'):k=='sql'?'Imported. Run phase3_logs.sql in Supabase so it is not listed again.':'Imported, but it could not be marked in the cloud. It may be listed again; importing twice is safe.',k===true?'':'err');if(CLG.list.length)setTimeout(()=>clgS(),250)}
async function clgAll(linkId){const L=CLG.list.filter(r=>!linkId||r.client_id==linkId);if(!L.length)return;snap('Before importing client workouts','sy');
 let ok=0,bad=0,sql=0,nc=0,kept=0;for(let q=0;q<L.length;q++){const r=L[q],o=clgDo2(r);if(!o.k){bad++;continue}
  if(!clgPersist([o.m])){kept=L.length-q-bad;clgPFail(kept,true);break}
  const k=await clgMark(r);if(k=='sql')sql++;if(o.m.k==='conflict')nc++;else if(o.m.k==='ok')ok++;CLG.list=CLG.list.filter(x=>!(x.id==r.id&&x.client_id==r.client_id))}
 shClose();R();toast('Imported '+ok+' workout'+(ok==1?'':'s')+(nc?'. '+nc+' NOT imported: conflicts with your changes, waiting in “Updates needing review”.':'')+(kept?'. '+kept+' could not be saved on this device and were NOT marked as received; they are kept and will be tried again.':'')+(bad?'. '+bad+' skipped (client not in your app).':'')+(sql?' Run phase3_logs.sql so they are not listed again.':''),bad||sql||nc||kept?'err':'')}
/* ---- conflict resolution: revision order and verified persistence ---- */
function imNewer(c,x){if(!x.ua)return'';let m=0;const s=c.sessions.find(z=>z.id==x.sid);m=imTs(imAcc(c,x.sid,s));(c.imh||[]).forEach(h=>{if(h.sid===x.sid&&h.ua&&imTs(h.ua)>m)m=imTs(h.ua)});return m>imTs(x.ua)?new Date(m).toISOString():''}
function imResolve(cid,id,how){const c=db.clients.find(z=>z.id===cid),x=c&&(c.imc||[]).find(z=>z.id===id&&!z.res);if(!x)return{ok:false,err:'That update is no longer waiting.'};
 if(how!=='keep'&&how!=='client')return{ok:false,err:'Unknown choice.'};
 if(how==='client'&&imNewer(c,x))return{ok:false,code:'older',err:'A newer update of this workout was already accepted or decided, so this older one cannot replace it. Dismiss it instead.'};
 if(!bkSafe('Before resolving a workout update from '+c.name+' ('+(how=='client'?'use client version':'keep my version')+')')){try{toast(BKERR,'err')}catch(e){}return{ok:false,err:BKERR}}
 const B={s:JSON.stringify(c.sessions),i:JSON.stringify(c.imc||[]),h:JSON.stringify(c.imh||[]),hh:'imh' in c,u:JSON.stringify(c.imu||{}),hu:'imu' in c};
 if(how=='client'){const s=JSON.parse(JSON.stringify(x.s)),i=c.sessions.findIndex(z=>z.id==x.sid);
  if(i>=0){const o=c.sessions[i];['pid','pdi','pwk','pph','t0','t1'].forEach(k=>delete o[k]);Object.assign(o,s)}else c.sessions.push(s);
  c.sessions.sort((a,b)=>a.date<b.date?-1:a.date>b.date?1:0)}
 if(how=='client')imAccept(c,x.sid,x.ua);c.imc=c.imc.filter(z=>z!==x);c.imh=[...(c.imh||[]),{id:x.id,sid:x.sid,at:x.at,ua:x.ua||'',why:x.why,res:how=='client'?'client':'kept',rat:td()}].slice(-100);
 let ok=false;try{ok=!!svNow();if(ok){const d=JSON.parse(localStorage.getItem(K)),cc=d.clients.find(z=>z.id===cid);ok=!!cc&&!(cc.imc||[]).some(z=>z.id===id)&&(cc.imh||[]).some(z=>z.id===id)&&(how!='client'||((cc.sessions.find(z=>z.id==x.sid)||{}).cl||{}).ih===(x.s.cl||{}).ih)}}catch(e){ok=false}
 if(!ok){c.sessions=JSON.parse(B.s);c.imc=JSON.parse(B.i);if(B.hh)c.imh=JSON.parse(B.h);else delete c.imh;if(B.hu)c.imu=JSON.parse(B.u);else delete c.imu;try{svTry()}catch(e){}
  const m='Could not save this choice on this device, so nothing was changed. The update is still waiting. Free some space or export a backup, then try again.';try{toast(m,'err')}catch(e){}return{ok:false,code:'persist',err:m}}
 return{ok:true,how}}
function imH(){const L=imOpen(IMV&&IMV.cid);if(!L.length)return'<div class="m" style="margin:0 2px" role="status">Nothing is waiting for review.</div>';
 return`<div class="m" style="margin:0 2px 10px" id="imhelp">These client workouts were <b>not imported</b> because they conflict with changes you made, or because the match was not certain. Nothing has been overwritten. Choose what to keep for each one.</div>`+L.map(({c,x})=>{const cur=c.sessions.find(z=>z.id==x.sid),nm=esc(c.name),w=esc(x.s.name||'Workout'),dt=esc(x.s.date||''),a=esc(c.id),b=esc(x.id),old=imNewer(c,x),
  mine=cur?imSum(cur.ex,true):['(this workout is no longer in the client’s history)'],theirs=imSum(x.s.ex,false),sent=x.ua?new Date(x.ua).toLocaleString():'';
  return`<section class="card imc" role="group" aria-label="${old?'Older update':'Update'} from ${nm}, ${w}, ${dt}" style="margin:0 0 12px"><b>${nm} · ${w}</b> <span class="m">${dt}</span>${sent?`<div class="m">Sent by the client: ${esc(sent)}</div>`:''}<div class="m" style="margin:4px 0 8px"><b>Why it was not imported:</b> ${esc(x.why)}.</div>
${old?`<div class="m" role="note" style="margin:0 0 8px"><b>Older update.</b> A newer update of this workout was already accepted or decided, so this one can only be dismissed.</div>`:''}
<div class="m"><b>Your version</b></div><ul class="m" style="margin:2px 0 8px;padding-left:18px">${mine.map(t=>`<li>${t}</li>`).join('')}</ul>
<div class="m"><b>Client’s update</b></div><ul class="m" style="margin:2px 0 10px;padding-left:18px">${theirs.map(t=>`<li>${t}</li>`).join('')}</ul>
<button class="stc pr" aria-label="${old?'Dismiss the older update to':'Keep my version of'} ${nm}’s ${w} workout${old?'':' and dismiss the client’s update'}" onclick="imAsk('keep','${a}','${b}')"><span class="si">${ic('check',20)}</span><div class="lt"><b>${old?'Dismiss older update':'Keep my version'}</b><span class="m">${old?'Keeps what is in the workout now':'Dismisses the client’s update'}</span></div></button>
${old?'':`<button class="stc" aria-label="Replace my version of ${nm}’s ${w} workout with the client’s update" onclick="imAsk('client','${a}','${b}')"><span class="si">${ic('note',20)}</span><div class="lt"><b>Use the client’s version</b><span class="m">Replaces this workout; my tags and edits on it are lost</span></div></button>`}</section>`}).join('')}
function imAsk(how,cid,id){const k=how=='client'
 ?'Replace your version of this workout with the client’s update? Your history tags, library-update marks and edits on this workout are lost. A backup is saved first.'
 :'Keep your version and dismiss the client’s update? The update is removed from this list. A backup is saved first.';
 ask(k,null,()=>{const r=imResolve(cid,id,how);if(r.ok){try{toast(how=='client'?'Replaced with the client’s version':'Kept your version')}catch(e){}}else if(r.code!=='persist'&&r.err&&r.err!==BKERR){try{toast(r.err,'err')}catch(e){}}if(SH.length)shR();R()},{ok:how=='client'?'Replace':'Keep',danger:how=='client'})}
