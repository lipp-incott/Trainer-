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
function clgPend(r){if(r&&r.rev!=null&&r.imported_rev!=null)return +r.rev>+r.imported_rev;return !r.imported_at||imUs(r.updated_at)>imUs(r.imported_at)}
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
   reading them. 1.2.7 works through them first on every sync: an entry is removed only when the cloud row is gone, or is exactly the
   revision this device already has, or a newer revision has been imported, saved on this device and acknowledged. */
async function clgVerRun(){const q=clgVQ(),ks=Object.keys(q);if(!ks.length)return 0;let n=0;
 for(const k of ks){const j=k.indexOf('/');if(j<1){delete q[k];continue}
  const row=await clgReread({client_id:k.slice(0,j),id:k.slice(j+1)});if(row===undefined)continue;
  if(row===null||imUs(row.updated_at)<=imUs(q[k])){delete q[k];continue}
  if(!clgCl(row))continue;const o=clgDo2(row);if(!o.k)continue;if(!clgPersist([o.m])){clgPFail(1);continue}
  const f=await clgFollow(row);if(f.k==='ok'){delete q[k];clgSetDone(f.row);n++;CLG.list=CLG.list.filter(x=>!(x.id==row.id&&x.client_id==row.client_id))}else q[k]=q[k]}
 try{if(Object.keys(q).length)localStorage.setItem('tl_clgver',JSON.stringify(q));else localStorage.removeItem('tl_clgver')}catch(e){}return n}
async function clgAuto(){try{const n=await clgVerRun();if(n)toast(n+' earlier client workout update'+(n==1?' was':'s were')+' checked again and imported.','info')}catch(e){}return clgAuto126()}
/* ---- Rest wheels: a value is saved only after the person touches, drags, scrolls with a mouse or uses the keyboard on that wheel.
   Scrolling done by the app itself (opening the sheet, turning the timer off or on) never saves anything and never removes the
   prescribed rest of the exercise in the workout. While the timer is off nothing is saved. ---- */
function whU(w){w._ug=1}
function whS(w){clearTimeout(WHT);const i=Math.max(0,Math.min(RV5.length-1,Math.round(w.scrollTop/44)));w.querySelectorAll('.wi').forEach((x,k)=>x.classList.toggle('on',k==i+2));
 if(!w._ug)return;WHT=setTimeout(()=>{const n=w.dataset.n,k=w.dataset.k;if(!w.isConnected||rtIsOff(n))return;const v=RV5[i];if(restOf(n)[k]===v)return;
  const R0={...(pref.rest||{})};R0[n]={...restOf(n),[k]:v};pref.rest=R0;if(XS&&k=='w'){const q=S_(XS.id)&&S_(XS.id).ex[XS.j];if(q&&q.n==n)delete q.rest}
  try{localStorage.setItem('tlp',JSON.stringify(pref))}catch(e){}sv()},150)}
