/* ---- Library 1.2.5: revision order covers dismissed revisions; unacknowledged items are kept; a newer revision between fetch and acknowledgement is never lost ---- */
/* Newest cloud revision (updated_at, ms) the coach has ACCEPTED, HELD or DISMISSED for a workout. c.imu is never trimmed, so this survives history trimming and restarts. */
function imNewest(c,sid,o){let m=imTs(imAcc(c,sid,o));(c.imc||[]).forEach(x=>{if(x.sid===sid&&!x.res&&imTs(x.ua)>m)m=imTs(x.ua)});(c.imh||[]).forEach(h=>{if(h.sid===sid&&imTs(h.ua)>m)m=imTs(h.ua)});return m}
function clgDo(r){CLGM=null;const c=clgCl(r);if(!c)return false;clgIngest(r,c);const s=clgConv(r,c),i=c.sessions.findIndex(x=>x.id==s.id),inH=imCan(s,s.ex),ua=r.updated_at||'';s.cl=s.cl||{};s.cl.ih=inH;if(ua)s.cl.ua=ua;
 const M=CLGM={cid:c.id,sid:s.id,ih:inH,ua,k:'ok'},o=i>=0?c.sessions[i]:null,n0=(c.imc||[]).length;
 /* exactly the revision the trainer already dismissed (same content, not newer): acknowledge it, never reopen it. A later revision is reviewed normally. */
 const dd=c.imd&&c.imd[s.id];if(dd&&dd.ih===inH&&ua&&dd.ua&&imTs(ua)<=imTs(dd.ua)){imAccept(c,s.id,ua);M.k='dismissed';return true}
 /* an older revision than one already accepted, held or dismissed is never applied automatically (also when the workout itself is gone) */
 const nw=imNewest(c,s.id,o);
 if(ua&&nw&&imTs(ua)<nw){imConflict(c,s,'this is an older revision of the workout than one you already accepted, held or dismissed','older',ua);M.k='conflict';M.fresh=(c.imc||[]).length>n0;return 'conflict'}
 if(!o)c.sessions.push(s);else{const m=imMerge(c,o,s,inH);if(m.r=='conflict'){imConflict(c,s,m.why,m.code,ua);M.k='conflict';M.fresh=(c.imc||[]).length>n0;return 'conflict'}
  if(m.r=='same'){imAccept(c,s.id,ua);M.k='same';return true}}
 imAccept(c,s.id,ua);c.sessions.sort((a,b)=>a.date<b.date?-1:a.date>b.date?1:0);return true}
/* conflict resolution: both choices record the revision as decided (c.imu); a dismissal also remembers its fingerprint (c.imd) */
function imResolve(cid,id,how){const c=db.clients.find(z=>z.id===cid),x=c&&(c.imc||[]).find(z=>z.id===id&&!z.res);if(!x)return{ok:false,err:'That update is no longer waiting.'};
 if(how!=='keep'&&how!=='client')return{ok:false,err:'Unknown choice.'};
 if(how==='client'&&imNewer(c,x))return{ok:false,code:'older',err:'A newer update of this workout was already accepted or decided, so this older one cannot replace it. Dismiss it instead.'};
 if(!bkSafe('Before resolving a workout update from '+c.name+' ('+(how=='client'?'use client version':'keep my version')+')')){try{toast(BKERR,'err')}catch(e){}return{ok:false,err:BKERR}}
 const B={s:JSON.stringify(c.sessions),i:JSON.stringify(c.imc||[]),h:JSON.stringify(c.imh||[]),hh:'imh' in c,u:JSON.stringify(c.imu||{}),hu:'imu' in c,d:JSON.stringify(c.imd||{}),hd:'imd' in c};
 if(how=='client'){const s=JSON.parse(JSON.stringify(x.s)),i=c.sessions.findIndex(z=>z.id==x.sid);
  if(i>=0){const o=c.sessions[i];['pid','pdi','pwk','pph','t0','t1'].forEach(k=>delete o[k]);Object.assign(o,s)}else c.sessions.push(s);
  c.sessions.sort((a,b)=>a.date<b.date?-1:a.date>b.date?1:0)}
 imAccept(c,x.sid,x.ua);if(how=='keep'){c.imd=c.imd||{};c.imd[x.sid]={ih:(x.s.cl||{}).ih||'',ua:x.ua||''}}
 c.imc=c.imc.filter(z=>z!==x);c.imh=[...(c.imh||[]),{id:x.id,sid:x.sid,at:x.at,ua:x.ua||'',why:x.why,res:how=='client'?'client':'kept',rat:td()}].slice(-100);
 let ok=false;try{ok=!!svNow();if(ok){const d=JSON.parse(localStorage.getItem(K)),cc=d.clients.find(z=>z.id===cid);ok=!!cc&&!(cc.imc||[]).some(z=>z.id===id)&&(cc.imh||[]).some(z=>z.id===id)&&(how!='client'||((cc.sessions.find(z=>z.id==x.sid)||{}).cl||{}).ih===(x.s.cl||{}).ih)&&(!x.ua||imTs((cc.imu||{})[x.sid])>=imTs(x.ua))&&(how!='keep'||!!(cc.imd||{})[x.sid])}}catch(e){ok=false}
 if(!ok){c.sessions=JSON.parse(B.s);c.imc=JSON.parse(B.i);if(B.hh)c.imh=JSON.parse(B.h);else delete c.imh;if(B.hu)c.imu=JSON.parse(B.u);else delete c.imu;if(B.hd)c.imd=JSON.parse(B.d);else delete c.imd;try{svTry()}catch(e){}
  const m='Could not save this choice on this device, so nothing was changed. The update is still waiting. Free some space or export a backup, then try again.';try{toast(m,'err')}catch(e){}return{ok:false,code:'persist',err:m}}
 return{ok:true,how}}
/* persistence check: a dismissed revision is verified through c.imd, not through the (unchanged) session */
function clgPersist(L){let ok=false;try{ok=!!svNow()}catch(e){ok=false}if(!ok)return false;
 try{const d=JSON.parse(localStorage.getItem(K));for(const x of L){const c=d.clients.find(z=>z.id===x.cid);if(!c)return false;
  if(x.k==='conflict'){if(!(c.imc||[]).some(z=>z.sid===x.sid&&!z.res&&z.s&&z.s.cl&&z.s.cl.ih===x.ih))return false}
  else if(x.k==='dismissed'){if(!((c.imd||{})[x.sid]&&c.imd[x.sid].ih===x.ih))return false;if(x.ua&&!(imTs((c.imu||{})[x.sid])>=imTs(x.ua)))return false}
  else{const s=c.sessions.find(z=>z.id===x.sid);if(!s||!s.cl||s.cl.ih!==x.ih)return false}}return true}catch(e){return false}}
/* ---- acknowledgement that cannot lose a newer revision ----
   Contract found in phase3_logs.sql: mark_log_imported(p_client_id,p_log_id) runs  update workout_logs set imported_at=now()  with NO revision check,
   and the client's own writes set updated_at=now(). A client write that lands after the coach's fetch but before the call leaves updated_at < imported_at,
   so the list filter (updated_at > imported_at) hides it for good. Two protections, both safe with the SQL as deployed today:
   (1) if the optional revision-checked overload exists (proposed SQL, not applied by this package) it is used and refuses to acknowledge a newer revision;
   (2) otherwise, after acknowledging, the row is read again; a different updated_at means a newer revision exists and it is imported and acknowledged in turn.
   If that read cannot be completed the check is remembered (tl_clgver) and repeated on every sync. */
const CLGSEL='client_id,id,prescription_key,prescription_version,log_date,status,data,source,finished_at,updated_at,imported_at';
async function clgReread(r){try{const a=await(await sbReq('workout_logs?select='+CLGSEL+'&client_id=eq.'+encodeURIComponent(r.client_id)+'&id=eq.'+encodeURIComponent(r.id))).json();return Array.isArray(a)?(a[0]?{...a[0],again:true}:null):undefined}catch(e){return undefined}}
async function clgAck1(r){
 if(CLG.cas!==0){try{const j=await(await sbReq('rpc/mark_log_imported',{method:'POST',body:JSON.stringify({p_client_id:r.client_id,p_log_id:r.id,p_seen_updated_at:r.updated_at})})).json();
   if(j===true)return{k:'ok'};if(j===false){const n=await clgReread(r);return n?{k:'changed',row:n}:{k:'err'}}}
  catch(e){if(/Could not find the function|PGRST202|schema cache/i.test((e&&e.message)||''))CLG.cas=0;else return{k:'err'}}}
 const k=await clgMark(r);if(k==='sql')return{k:'sql'};if(!k)return{k:'err'};
 const n=await clgReread(r);if(n===undefined)return{k:'unv'};if(n===null)return{k:'ok'};
 return imTs(n.updated_at)!==imTs(r.updated_at)?{k:'changed',row:n}:{k:'ok'}}
const clgVQ=()=>{try{return JSON.parse(localStorage.getItem('tl_clgver'))||{}}catch(e){return{}}};
function clgVQset(r,seen){try{const q=clgVQ();q[r.client_id+'/'+r.id]=seen||r.updated_at;localStorage.setItem('tl_clgver',JSON.stringify(q))}catch(e){}}
/* r is a revision already saved and verified on this device. Acknowledge it; follow any newer revision found. */
async function clgFollow(r){let cur=r,extra=0,conf=0,res={k:'err'};
 for(let t=0;t<5;t++){res=await clgAck1(cur);if(res.k!=='changed')break;
  const o=clgDo2(res.row);if(!o.k){res={k:'err'};break}
  if(!clgPersist([o.m])){res={k:'persist'};clgPFail(1);clgVQset(res.row||cur,cur.updated_at);break}
  extra++;if(o.m.k==='conflict'&&o.m.fresh)conf++;cur=res.row;res={k:'err'}}
 if(res.k==='unv')clgVQset(cur,cur.updated_at);
 return{...res,row:cur,extra,conf}}
async function clgVerRun(){const q=clgVQ(),ks=Object.keys(q);if(!ks.length)return;
 for(const k of ks){const j=k.indexOf('/'),n=await clgReread({client_id:k.slice(0,j),id:k.slice(j+1)});if(n===undefined)continue;
  if(n===null||imTs(n.updated_at)<=imTs(q[k])){delete q[k];continue}
  const o=clgDo2(n);if(!o.k)continue;if(!clgPersist([o.m])){clgPFail(1);continue}
  const f=await clgFollow(n);if(f.k==='ok'||f.k==='sql'){delete q[k];clgSetDone(f.row)}else q[k]=n.updated_at}
 try{localStorage.setItem('tl_clgver',JSON.stringify(q))}catch(e){}}
const clgOkK=k=>k==='ok'||k==='sql'||k==='unv';
async function clgAuto(){try{await clgVerRun()}catch(e){}const L=CLG.list.filter(r=>clgCl(r));if(!L.length)return;snap('Before importing client workouts','sy');
 const got=[];for(const r of L){const o=clgDo2(r);if(o.k)got.push({r,m:o.m})}if(!got.length)return;
 if(!clgPersist(got.map(g=>g.m))){clgPFail(got.length);return}
 CLG.pf=0;const nm={};let n=0,nc=0,un=0;const done=[];
 for(const g of got){const f=await clgFollow(g.r);if(g.m.k==='ok'){n++;nm[clgNm(g.r)]=1}else if(g.m.k==='conflict'&&g.m.fresh)nc++;nc+=f.conf||0;
  if(clgOkK(f.k)||f.k==='persist'){clgSetDone(f.row);done.push(g.r)}else un++}
 CLG.list=CLG.list.filter(x=>!done.includes(x));const ns=Object.keys(nm);if(view&&(view.t=='client'||view.t=='hub'||view.t=='home')&&!SH.length)R();
 const parts=[];if(n)parts.push(n+' new workout'+(n==1?'':'s')+' from '+ns.slice(0,2).join(', ')+(ns.length>2?' and others':''));if(nc)parts.push(nc+' not imported: needs your review');if(un&&(!CLG.unAt||Date.now()-CLG.unAt>300000||n)){CLG.unAt=Date.now();parts.push(un+' saved on this device but NOT confirmed to the cloud; kept and retried')}
 if(parts.length)toast(parts.join('. '),nc||un?'err':'')}
async function clgOne(i){const r=CLG.list[i];if(!r)return;snap('Before importing client workouts','sy');const o=clgDo2(r);if(!o.k){toast('That client is not in your app','err');return}
 if(!clgPersist([o.m])){clgPFail(1,true);return}
 const f=await clgFollow(r),acked=clgOkK(f.k)||f.k==='persist';if(acked){clgSetDone(f.row);CLG.list=CLG.list.filter(x=>x!==r)}
 shClose();R();
 if(f.k==='persist'){toast('Imported, but a newer update of this workout arrived and could not be saved on this device. It will be picked up automatically.','err');return}
 if(!acked){toast('Saved on this device, but NOT confirmed to the cloud. It stays in the list and will be retried; retrying cannot create a duplicate.','err');if(CLG.list.length)setTimeout(()=>clgS(),250);return}
 if(o.m.k==='conflict'||f.conf){toast('Not imported: it conflicts with changes you made. It is waiting in “Updates needing review”.','err');return}
 const nmx=clgNm(r).split(' ')[0],ex=f.extra?' A newer update arrived while saving and was imported too.':'',un=f.k==='unv'?' The final check with the cloud could not be completed and will be repeated.':'';
 toast(f.k=='sql'?'Imported. Run phase3_logs.sql in Supabase so it is not listed again.'+ex:(o.m.k==='same'?'Already imported; nothing changed.':o.m.k==='dismissed'?'You already dismissed this update; nothing changed.':'Imported into '+nmx+'’s history.')+ex+un,f.k=='sql'||f.k=='unv'?'err':'');if(CLG.list.length)setTimeout(()=>clgS(),250)}
async function clgAll(linkId){const L=CLG.list.filter(r=>!linkId||r.client_id==linkId);if(!L.length)return;snap('Before importing client workouts','sy');
 let ok=0,bad=0,sql=0,nc=0,kept=0,unc=0,un=0,ext=0;
 for(let q=0;q<L.length;q++){const r=L[q],o=clgDo2(r);if(!o.k){bad++;continue}
  if(!clgPersist([o.m])){kept=L.length-q-bad;clgPFail(kept,true);break}
  const f=await clgFollow(r);ext+=f.extra||0;nc+=f.conf||0;
  if(clgOkK(f.k)||f.k==='persist'){if(f.k=='sql')sql++;if(f.k=='unv')un++;if(f.k=='persist')kept++;if(o.m.k==='conflict'&&o.m.fresh)nc++;else if(o.m.k==='ok')ok++;clgSetDone(f.row);CLG.list=CLG.list.filter(x=>!(x.id==r.id&&x.client_id==r.client_id))}
  else unc++}
 shClose();R();const P=[];if(ok)P.push('Imported '+ok+' workout'+(ok==1?'':'s'));if(unc)P.push(unc+' saved on this device but NOT confirmed to the cloud: kept in the list and will be retried (no duplicates)');if(nc)P.push(nc+' NOT imported: conflicts with your changes, waiting in “Updates needing review”');if(ext)P.push(ext+' newer update'+(ext==1?'':'s')+' that arrived while saving '+(ext==1?'was':'were')+' imported too');if(un)P.push(un+' final cloud check'+(un==1?'':'s')+' could not be completed and will be repeated');if(kept)P.push(kept+' could not be saved on this device and were NOT marked as received; they are kept and will be tried again');if(bad)P.push(bad+' skipped (client not in your app)');if(sql)P.push('Run phase3_logs.sql so they are not listed again');
 toast(P.length?P.join('. ')+'.':'Nothing new to import.',bad||sql||nc||kept||unc||un?'err':'')}
