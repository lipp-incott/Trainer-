/* ---- Library 1.2.7: exact revisions, integer revision acknowledgement, recovery of 1.2.5 verification entries, rest wheels change only on a real touch ---- */
/* Exact cloud time in MICROSECONDS since 1970 (a whole Number, exact up to the year 2255). JavaScript Date keeps only milliseconds,
   so two revisions saved in the same millisecond looked identical before 1.2.7. Accepts the server text as sent (trailing zeros trimmed,
   "+00:00", "+00" or "Z") and older millisecond strings already stored on this device. */
function imUs(v){if(!v)return 0;const s=String(v).trim().replace(' ','T'),m=/^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.(\d+))?(Z|[+-]\d\d(?::?\d\d)?)?$/i.exec(s);
 if(!m){const t=Date.parse(s);return t?t*1000:0}
 let z=(m[3]||'Z').toUpperCase();if(z!=='Z'){z=z.length===3?z+':00':z.indexOf(':')<0?z.slice(0,3)+':'+z.slice(3):z}
 const b=Date.parse(m[1]+z);return isNaN(b)?0:b*1000+parseInt(((m[2]||'')+'000000').slice(0,6),10)}
/* Which cloud rows are waiting. With the 1.2.7 database: the integer revision (rev) is newer than the acknowledged one (imported_rev).
   Rows acknowledged before the upgrade, and databases without 1.2.7, use the timestamp rule, compared exactly. */
function clgPend(r){if(r&&r.rev!=null){if(r.imported_rev==null)return true;if(+r.imported_rev===0)return false;return +r.rev>+r.imported_rev}
 return !r.imported_at||imUs(r.updated_at)>imUs(r.imported_at)}
const CLGNOREV=/rev\b.*does not exist|column .*rev|42703|PGRST204/i;
const clgSel=()=>'client_id,id,prescription_key,prescription_version,log_date,status,data,source,finished_at,updated_at,imported_at'+(CLG.norev?'':',rev,imported_rev');
async function clgRows(){const q=()=>sbReq('workout_logs?select='+clgSel()+'&status=eq.finished&order=updated_at.desc&limit=200');
 try{return await(await q()).json()}catch(e){if(!CLG.norev&&CLGNOREV.test((e&&e.message)||'')){CLG.norev=1;return await(await q()).json()}throw e}}
async function clgReread(r){const q=()=>sbReq('workout_logs?select='+clgSel()+'&client_id=eq.'+encodeURIComponent(r.client_id)+'&id=eq.'+encodeURIComponent(r.id));
 try{let a;try{a=await(await q()).json()}catch(e){if(!CLG.norev&&CLGNOREV.test((e&&e.message)||'')){CLG.norev=1;a=await(await q()).json()}else throw e}
  return Array.isArray(a)?(a[0]?{...a[0],again:true}:null):undefined}catch(e){return undefined}}
/* Acknowledge exactly the revision this device saved. 1.2.7 database: compare-and-set on the integer revision.
   Otherwise (database not upgraded yet, or rolled back): the 1.2.6 compare-and-set on the exact updated_at text. The legacy
   two-argument function is never called. Nothing is acknowledged unless the server said true. */
async function clgAck1(r){
 if(r.rev!=null&&!CLG.norevfn){
  try{const j=await(await sbReq('rpc/mark_log_imported_rev',{method:'POST',body:JSON.stringify({p_client_id:r.client_id,p_log_id:r.id,p_seen_rev:+r.rev})})).json();
   if(j===true){CLG.nofn=0;return{k:'ok'}}
   if(j===false){CLG.nofn=0;const n=await clgReread(r);return n?{k:'changed',row:n}:{k:'err'}}
   return{k:'err'}}
  catch(e){if(!CLGNOFN.test((e&&e.message)||''))return{k:'err'};CLG.norevfn=1}}
 try{const j=await(await sbReq('rpc/mark_log_imported',{method:'POST',body:JSON.stringify({p_client_id:r.client_id,p_log_id:r.id,p_seen_updated_at:r.updated_at})})).json();
  if(j===true){CLG.nofn=0;return{k:'ok'}}
  if(j===false){CLG.nofn=0;const n=await clgReread(r);return n?{k:'changed',row:n}:{k:'err'}}
  return{k:'err'}}
 catch(e){if(CLGNOFN.test((e&&e.message)||'')){CLG.nofn=1;return{k:'nofn'}}return{k:'err'}}}
/* Library 1.2.5 left "check again" entries in tl_clgver when it could not confirm that no newer revision was hidden. 1.2.6 stopped
   reading them. 1.2.7 works through them first on every sync. An entry is removed ONLY when one of these is confirmed:
   - the cloud row is exactly the revision this device recorded (same microsecond time);
   - a newer revision has been imported, saved on this device and acknowledged;
   - the cloud row is gone AND this trainer can still see the client (so the empty answer is a real deletion, not missing access);
   - the revision history is ambiguous (the cloud row is OLDER than the one recorded): the cloud revision is then held in
     "Updates needing review" (saved and checked on this device) instead of being decided automatically.
   Anything else (cloud unreadable, client not visible or not in this app, save failed) keeps the entry for the next sync. */
async function clgVerRun(){const q=clgVQ(),ks=Object.keys(q);if(!ks.length)return 0;let n=0,kept=0;
 for(const k of ks){const j=k.indexOf('/');if(j<1){kept++;continue}const cid=k.slice(0,j),id=k.slice(j+1);
  const row=await clgReread({client_id:cid,id});if(row===undefined){kept++;continue}
  if(row===null){if(CLG.map&&CLG.map[cid]&&clgCl({client_id:cid}))delete q[k];else kept++;continue}
  const a=imUs(row.updated_at),b=imUs(q[k]);if(!b){kept++;continue}
  if(a===b){delete q[k];continue}
  if(!clgCl(row)){kept++;continue}
  if(a<b){const c=clgCl(row),s=clgConv(row,c);s.cl=s.cl||{};s.cl.ih=imCan(s,s.ex);s.cl.ua=row.updated_at;const o=c.sessions.find(x=>x.id==s.id);
   if(o&&o.cl&&o.cl.ih===s.cl.ih){delete q[k];continue}
   imConflict(c,s,'the cloud copy of this workout is older than the one this device recorded, so it was not applied automatically','ambiguous',row.updated_at);
   if(clgPersist([{cid:c.id,sid:s.id,ih:s.cl.ih,ua:row.updated_at,k:'conflict'}]))delete q[k];else{clgPFail(1);kept++}continue}
  const o=clgDo2(row);if(!o.k){kept++;continue}if(!clgPersist([o.m])){clgPFail(1);kept++;continue}
  const f=await clgFollow(row);if(f.k==='ok'){delete q[k];clgSetDone(f.row);n++;CLG.list=CLG.list.filter(x=>!(x.id==row.id&&x.client_id==row.client_id))}else kept++}
 try{if(Object.keys(q).length)localStorage.setItem('tl_clgver',JSON.stringify(q));else localStorage.removeItem('tl_clgver')}catch(e){}
 CLG.verKept=kept;return n}
/* Reconciliation of acknowledgements made before Library 1.2.7 (database marks them imported_rev = 0, "not verified").
   For each such row: if this device recorded exactly this revision, or holds exactly this content, it is acknowledged by its
   revision number (nothing changes on the device). Otherwise the revision may never have reached this device: it is held in
   "Updates needing review" (saved and checked first), never applied automatically and never used to bring back a workout
   that was deleted here. Clients not in this app are left for later. */
async function clgRecon(){if(CLG.norev||CLG.norevfn||CLG.recBusy)return 0;CLG.recBusy=1;let n=0,held=0;
 try{let last=null;for(let pg=0;pg<20;pg++){
  const qs='workout_logs?select='+clgSel()+'&status=eq.finished&imported_rev=eq.0&order=client_id.asc,id.asc&limit=200'+(last?'&or=(client_id.gt.'+encodeURIComponent(last.client_id)+',and(client_id.eq.'+encodeURIComponent(last.client_id)+',id.gt.'+encodeURIComponent(last.id)+'))':'');
  let rows;try{rows=await(await sbReq(qs)).json()}catch(e){break}if(!Array.isArray(rows)||!rows.length)break;
  for(const r of rows){const c=clgCl(r);if(!c)continue;const s=clgConv(r,c);s.cl=s.cl||{};s.cl.ih=imCan(s,s.ex);s.cl.ua=r.updated_at;
   const o=c.sessions.find(x=>x.id==s.id),seen=c.imu&&c.imu[s.id]&&imUs(c.imu[s.id])===imUs(r.updated_at),same=o&&o.cl&&o.cl.ih===s.cl.ih,dis=c.imd&&c.imd[s.id]&&c.imd[s.id].ih===s.cl.ih;
   if(!(seen||same||dis)){imConflict(c,s,'found while re-checking workouts acknowledged before Library 1.2.7: this version may never have reached this device','recheck',r.updated_at);
    if(!clgPersist([{cid:c.id,sid:s.id,ih:s.cl.ih,ua:r.updated_at,k:'conflict'}])){clgPFail(1);continue}held++}
   else{/* confirmed: record exactly this revision as the newest one accepted on this device (never moves backwards), save it and
          read it back BEFORE telling the cloud. Otherwise an older revision arriving later could look newer than what was confirmed. */
    imAccept(c,s.id,r.updated_at);if(!clgRecSave(c.id,s.id,r.updated_at)){clgPFail(1);continue}}
   const a=await clgAck1(r);if(a.k==='ok')n++}
  last=rows[rows.length-1];if(rows.length<200)break}}
 finally{CLG.recBusy=0}
 if(held)toast(held+' earlier client workout'+(held==1?'':'s')+' could not be confirmed as received and '+(held==1?'is':'are')+' waiting in “Updates needing review”.','err');
 return n}
/* Verified save of a confirmed revision: the save must succeed AND reading this device's storage back must show that revision
   (or a newer one) recorded for that workout. */
function clgRecSave(cid,sid,ua){let ok=false;try{ok=!!svNow()}catch(e){ok=false}if(!ok)return false;
 try{const d=JSON.parse(localStorage.getItem(K)),c=d.clients.find(z=>z.id===cid);return !!(c&&c.imu&&c.imu[sid]&&imUs(c.imu[sid])>=imUs(ua))}catch(e){return false}}
async function clgAuto(){try{const n=await clgVerRun();if(n)toast(n+' earlier client workout update'+(n==1?' was':'s were')+' checked again and imported.','info')}catch(e){}
 try{await clgRecon()}catch(e){}return clgAuto126()}
/* ---- Rest wheels: each wheel has its own state and its own save timer. A value is saved only while a gesture of the person is
   active on THAT wheel: from touch / pointer down until 1.5 s after the finger lifts (covers momentum scrolling), or 1.5 s after
   a mouse-wheel or key step. After that the gesture is over and scrolling done by the app (opening the sheet, turning the timer
   off or on) saves nothing. Nothing is saved while the timer is off, or if the value did not change. ---- */
const WHG=1500;
function whU(w,ev){const t=ev&&ev.type;if(t==='pointerdown'||t==='touchstart'){w._down=1;w._gEnd=0}else w._gEnd=Date.now()}
function whE(w){if(w._down){w._down=0;w._gEnd=Date.now()}}
const whLive=w=>!!w._down||(w._gEnd>0&&Date.now()-w._gEnd<WHG);
function whS(w){const i=Math.max(0,Math.min(RV5.length-1,Math.round(w.scrollTop/44)));w.querySelectorAll('.wi').forEach((x,k)=>x.classList.toggle('on',k==i+2));
 if(!whLive(w))return;clearTimeout(w._t);w._t=setTimeout(()=>{w._t=0;if(!w.isConnected)return;const n=w.dataset.n,k=w.dataset.k;if(rtIsOff(n))return;
  const j=Math.max(0,Math.min(RV5.length-1,Math.round(w.scrollTop/44))),v=RV5[j];if(restOf(n)[k]===v)return;
  const R0={...(pref.rest||{})};R0[n]={...restOf(n),[k]:v};pref.rest=R0;if(XS&&k=='w'){const q=S_(XS.id)&&S_(XS.id).ex[XS.j];if(q&&q.n==n)delete q.rest}
  try{localStorage.setItem('tlp',JSON.stringify(pref))}catch(e){}sv()},150)}
