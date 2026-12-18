/* ---- Library 1.2.2: data safety. Loaded after engine121; later declarations override earlier ones. ---- */
const BKERR='The backup could not be saved and checked, so nothing was changed.';
/* a backup counts only when it can be read back and matches the data that is about to change */
function bkSafe(why){try{if(!db||!db.clients.length)return false;snap(why);const b0=snaps()[0],b=bkD();return !!b0&&b0.why===why&&b0.h===b.chk&&JSON.parse(b0.d).clients.length===db.clients.length}catch(e){return false}}
/* ---- a prescription for "no variation" is recorded (pv:''), so it can be told apart from old workouts with no prescription record (pv missing) ---- */
function pfCmp(X,L,n){const t=L&&L.tgt;if(!t)return'';const pl=t.pv?(vLab(n,t.pv)||t.pv):'no variation',al=X.v?(vLab(n,X.v)||X.v):'unspecified',pre=`${t.s?t.s+' × ':''}${t.lo==t.hi?t.hi:t.lo+'-'+t.hi}${t.w&&!t.diff?' @ '+t.w:''}`;
 if(t.unk)return`<div class="m pqcmp" style="margin:2px 0 8px"><b>Prescription</b> · ${esc(pre)}; this older workout does not record which variation was prescribed, and it was performed as ${esc(al)}. Weight targets and target alerts are not compared.</div>`;
 if(t.diff)return`<div class="m pqcmp" style="margin:2px 0 8px"><b>Prescription</b> · prescribed ${esc(pl)} ${esc(pre)}; last workout was performed as ${esc(al)}. Weight targets and target alerts are not compared across variations.</div>`;
 const st=pfMet(L)?'met':pfLow(L)?'below':'partly met';return`<div class="m pqcmp" style="margin:2px 0 8px"><b>Prescription</b> · ${esc(pre)} · last workout ${st}</div>`}
/* ---- re-importing a client workout never silently overwrites what the trainer assigned or changed ---- */
const imCanE=e=>[e.n||'',e.v||'',String(e.s==null?'':e.s),String(e.r==null?'':e.r),String(e.w==null?'':e.w),e.note||'',(e.sl||[]).map(x=>[String(x.w==null?'':x.w),String(x.r==null?'':x.r),!!x.d,!!x.wu,String(x.rir||'')])];
const imCan=(s,ex)=>pubHash(JSON.stringify([[s.name||'',s.date||'',s.note||''],(ex||[]).map(imCanE)]));
/* the record as the client sent it, with the trainer's own marks (history tag, library update) taken off; null when the library update cannot be traced */
function imBase(c,s,e){const o={...e};if(e.mg){let hit=null;(pref.exmig||[]).forEach(L=>(L.s||[]).forEach(x=>{if(x[5]===e.mg&&x[0]===c.id&&x[1]===s.id)hit=x}));if(!hit)return null;o.n=hit[3];if(hit[6]&&e.v===hit[6])delete o.v;delete o.mg}
 if(e.tg){delete o.v;delete o.tg}return o}
function imMerge(c,o,s,inH){const ih=o.cl&&o.cl.ih;if(ih&&ih===inH)return{r:'same'};
 const meta=o.ex.some(e=>e.tg||e.mg),cf=w=>({r:'conflict',why:w});let edited=false;
 if(ih){const base=o.ex.map(e=>imBase(c,o,e));if(base.some(x=>!x))return cf('a library update on this workout cannot be traced');edited=imCan(o,base)!==ih}
 if(edited)return cf('you changed this workout after it was imported');
 if(!meta){['pid','pdi','pwk','pph','t0','t1'].forEach(k=>delete o[k]);Object.assign(o,s);return{r:'replaced'}}
 if(o.ex.length!==s.ex.length)return cf('the exercise list differs from the one you edited');
 const ex=[];for(let j=0;j<o.ex.length;j++){const e=o.ex[j],n=s.ex[j],b=imBase(c,o,e);if(!b||pfKey(b.n)!==pfKey(n.n))return cf('an exercise cannot be matched with certainty');const m={...n};
  if(e.mg){m.n=e.n;m.mg=e.mg;if(n.v&&n.v!==e.v)return cf('the client chose a variation for an exercise a library update already labelled');if(!n.v&&e.v)m.v=e.v}
  if(e.tg){if(n.v&&n.v!==e.v)return cf('the client chose a variation for a record you tagged');m.v=e.v;m.tg=e.tg}
  ex.push(m)}
 ['pid','pdi','pwk','pph','t0','t1'].forEach(k=>delete o[k]);Object.assign(o,s,{ex});return{r:'merged'}}
function imConflict(c,s,why){c.imc=[...(c.imc||[]),{id:s.id,at:td(),why,s:JSON.parse(JSON.stringify(s))}].slice(-10);try{toast('A workout update from '+c.name+' was not applied: '+why+'. It is kept for review.','err')}catch(e){}}
function clgDo(r){const c=clgCl(r);if(!c)return false;clgIngest(r,c);const s=clgConv(r,c),i=c.sessions.findIndex(x=>x.id==s.id),inH=imCan(s,s.ex);s.cl=s.cl||{};s.cl.ih=inH;
 if(i<0)c.sessions.push(s);else{const m=imMerge(c,c.sessions[i],s,inH);if(m.r=='conflict'){imConflict(c,s,m.why);return true}if(m.r=='same')return true}
 c.sessions.sort((a,b)=>a.date<b.date?-1:a.date>b.date?1:0);return true}
/* ---- custom exercises and labels a client created belong to that client: they resolve only inside that client's own views ---- */
var CXS=null,CXR={};
function cxHasClient(){return db.clients.some(c=>Object.values(c.cxd||{}).some(d=>d&&d.src==='client'))}
function cxDefs(){const o={},P=pref.cx||{};Object.keys(P).forEach(k=>o[k]=P[k]);
 db.clients.forEach(c=>Object.values(c.cxd||{}).forEach(d=>{if(!d||!d.id||!d.name||o[d.id])return;if(d.src==='client'&&!window.PMODE&&c.id!==CXS)return;o[d.id]=d}));
 if(CXS&&!window.PMODE)Object.values(o).filter(d=>d.src==='client').forEach(d=>Object.keys(o).forEach(k=>{if(k!==d.id&&o[k].src!=='client'&&exKey(o[k].name)===exKey(d.name))delete o[k]}));
 return o}
const _cxSync0=cxSync;cxSync=function(){_cxSync0.apply(this,arguments);Object.values(cxDefs()).forEach(d=>{CXR[d.id]={n:d.name,v:JSON.stringify((d.vars||[]).map(v=>[v.id,v.l]))}})};
function cxUnsync(){const D=cxDefs();Object.keys(CXI).forEach(id=>{if(D[id]||!CXR[id])return;const i=CXI[id],nm=CXR[id].n,k=CXK[id];
  if(k&&XM[k]===i)delete XM[k];const x=CATA.findIndex(y=>y.id===id);if(x>=0)CATA.splice(x,1);
  Object.keys(CATK).forEach(q=>{if(CATK[q]&&CATK[q].id===id)delete CATK[q]});const q=exKey(nm);if(CATNK[q]&&CATNK[q].id===id)delete CATNK[q];
  if(JSON.stringify(EXVAR[q]||null)===CXR[id].v)delete EXVAR[q];if(LX[i])LX[i]=['',[],[],'other','','','','','']});LXC=null;MUC.clear();USN=null}
function cxScope(id){id=id||null;if(id===CXS)return;const had=cxHasClient();CXS=id;if(!had)return;cxUnsync();cxSync()}
(function(){const sc=(name,pick)=>{const f=window[name];if(typeof f!='function')return;window[name]=function(){const a=arguments,id=window.PMODE?null:pick(a),prev=CXS;if(id==null||id===prev||!cxHasClient())return f.apply(this,a);cxScope(id);try{return f.apply(this,a)}finally{cxScope(prev)}}};
 const byC=a=>a[0]&&a[0].id,byId=a=>a[0];['pfExs','pfIns','prAll','sPRs','anEx','exSeries','prEx','pfTgt','pubBuild'].forEach(n=>sc(n,byC));['hRows','exH','pfExP','exVarAll','vtRecs'].forEach(n=>sc(n,byId));
 const vs=()=>{if(window.PMODE)return;const id=(typeof view!='undefined'&&view&&view.t=='client')?view.id:null;if(id!==CXS)cxScope(id)};
 ['R','shR','sheet'].forEach(n=>{const f=window[n];if(typeof f!='function')return;window[n]=function(){vs();return f.apply(this,arguments)}})})();
/* the client's own labels (and the trainer's) are what shows for that client; another client's labels never appear */
function clgIngest(r,c){const d=r&&r.data;if(!d||window.PMODE||!c)return;const prev=CXS;cxScope(c.id);let ch=0;
 try{const D=cxDefs();const bi=(z)=>{const k=exKey(z.name);const i=lxFind0(z.name),cs=Object.values(CXI);return(CATNK[k]&&!CATNK[k].custom)||(CATK[k]&&!CATK[k].custom)||(i!=null&&!cs.includes(i))};
  const note=n=>{if(!(c.cxc||[]).some(y=>y.n===n)){c.cxc=[...(c.cxc||[]),{n,at:td()}].slice(-20);ch=1}};
  (Array.isArray(d.cx)?d.cx:[]).slice(0,40).forEach(x=>{const z=cxClean(x);if(!z)return;const cur=D[z.id];
   if(cur){const m=(c.cxd||{})[z.id];if(m&&m.src==='client'&&JSON.stringify(cxClean(m))!==JSON.stringify(z)){c.cxd[z.id]={...z,src:'client'};D[z.id]={...z,src:'client'};ch=1}return}
   if(db.clients.some(o=>o!==c&&(o.cxd||{})[z.id])){note(z.name);return}
   if(bi(z)){note(z.name);return}if(Object.values(D).some(y=>y.src==='client'&&exKey(y.name)===exKey(z.name)&&y.id!==z.id)){note(z.name);return}
   (c.cxd=c.cxd||{})[z.id]={...z,src:'client'};D[z.id]={...z,src:'client'};ch=1});
  if(d.vx&&typeof d.vx=='object'){const vx={...(c.vxd||{})},tmp={};vxMerge(tmp,d.vx);Object.keys(tmp).forEach(k=>tmp[k].forEach(y=>{const old=(vx[k]||[]).find(z=>z.id===y.id);if(old&&old.l!==y.l)note('label '+y.l)}));if(vxMerge(vx,d.vx)){c.vxd=vx;ch=1}}
  if(ch){cxScope(null);cxScope(c.id);cxSync()}}finally{cxScope(prev)}}
/* ---- history tagging: every record can be reviewed and excluded; large or all-client lists start with nothing selected ---- */
const VTP=25,VTBIG=100;
function vtOpen(cid,n){if(!exCanEdit())return;const own=window.PMODE?db.clients.find(c=>c.own):null,cur=(typeof view!='undefined'&&view&&view.t=='client')?view.id:'';VT={cid:own?own.id:(cid||cur||''),n:n||'',v:'',sel:null,page:0};sheet('Tag history with a variation',vtH)}
function vtSet(k,v){VT[k]=v;if(k=='cid'||k=='n'){VT.v='';VT.sel=null;VT.page=0}shR()}
function vtSelSet(recs){const V=VT;if(V.sel===null)V.sel=new Set((V.cid&&recs.length<=VTBIG)?recs.map(vtKey):[]);return V.sel}
function vtTog(key,on){const V=VT;vtSelSet(vtSel());if(on)V.sel.add(key);else V.sel.delete(key)}
function vtChosen(){const recs=vtSel(),S=vtSelSet(recs);return recs.filter(r=>S.has(vtKey(r)))}
function vtPg(d){VT.page=Math.max(0,VT.page+d);shR()}
function vtBulk(m){const recs=vtSel(),S=vtSelSet(recs),pg=recs.slice(VT.page*VTP,VT.page*VTP+VTP);if(m=='all')recs.forEach(r=>S.add(vtKey(r)));else if(m=='none')S.clear();else if(m=='pon')pg.forEach(r=>S.add(vtKey(r)));else pg.forEach(r=>S.delete(vtKey(r)));shR()}
function vtH(){const V=VT;if(!V)return'';const names=vtNames(V.cid),recs=vtSel(),S=vtSelSet(recs),on=recs.filter(r=>S.has(vtKey(r))),opts=V.n?vOpts(V.n):[],lab=V.v?(vLab(V.n,V.v)||V.v):'',np=Math.max(1,Math.ceil(recs.length/VTP));if(V.page>=np)V.page=np-1;
 const done=(pref.vtag||[]).filter(b=>!b.undone).slice(-3).reverse(),pg=recs.slice(V.page*VTP,V.page*VTP+VTP);
 const rows=pg.map(r=>{const St=prSets(r.e),top=St.slice().sort((a,b)=>b.w-a.w||b.r-a.r)[0];return`<label class="pqi" style="align-items:flex-start"><input type="checkbox" ${S.has(vtKey(r))?'checked':''} onchange="vtTog('${vtKey(r)}',this.checked)" aria-label="Include"><span style="flex:1;min-width:0">${window.PMODE?'':esc(r.c.name.split(' ')[0])+' · '}${esc(fmt(r.s.date))} <span class="m">${St.length} set${St.length==1?'':'s'}${top?' · best '+esc(fmtSet(r.e.n,top)):''}</span></span></label>`}).join('');
 const big=!V.cid||recs.length>VTBIG;
 return`<div class="m" style="margin:0 2px 10px">For workouts logged before variations existed. Nothing is tagged until you confirm, a backup is saved first, and you can undo it. Records that already have a variation are never changed.</div>
${window.PMODE?'':`<label class="lb" style="margin:0 2px 4px">Client</label><select class="w" style="width:100%;margin-bottom:8px" onchange="vtSet('cid',this.value)"><option value="">All clients</option>${db.clients.map(c=>`<option value="${esc(c.id)}" ${c.id==V.cid?'selected':''}>${esc(c.own?'Me':c.name)}</option>`).join('')}</select>`}
<label class="lb" style="margin:0 2px 4px">Exercise</label><select class="w" style="width:100%;margin-bottom:8px" onchange="vtSet('n',this.value)"><option value="">Choose an exercise…</option>${names.map(x=>`<option value="${esc(x.n)}" ${V.n&&pfKey(x.n)==pfKey(V.n)?'selected':''}>${esc(x.n)} · ${x.c} untagged</option>`).join('')}</select>
${V.n?`<label class="lb" style="margin:0 2px 4px">Tag as</label><select class="w" style="width:100%;margin-bottom:8px" onchange="vtSet('v',this.value)"><option value="">Choose a variation…</option>${opts.map(([i,l])=>`<option value="${i}" ${V.v==i?'selected':''}>${esc(l)}</option>`).join('')}</select>${opts.length?'':'<div class="m" style="margin:0 2px 8px">This exercise has no variation labels yet. Add one from its variation chip in a workout, then come back.</div>'}`:''}
${V.n&&V.v?`<div class="card" style="padding:10px;margin:8px 0"><b>Preview</b><div class="m">${on.length} of ${recs.length} untagged record${recs.length==1?'':'s'} of ${esc(V.n)} will be tagged “${esc(lab)}”${window.PMODE?'':' for '+new Set(on.map(r=>r.c.id)).size+' client'+(new Set(on.map(r=>r.c.id)).size==1?'':'s')}${on.length?', '+esc(fmt(on.map(r=>r.s.date).sort()[0]))+' to '+esc(fmt(on.map(r=>r.s.date).sort().at(-1))):''}. They leave “Unspecified” and get their own history, PRs and progress. Nothing else changes: sets, weights, reps, dates and notes stay as logged.</div>${big?`<div class="m" style="margin-top:4px">${V.cid?'This is a long history':'This covers all clients'}, so nothing is selected until you choose. Review each page or use Select all.</div>`:''}</div>
<div class="row" style="flex-wrap:wrap;gap:6px;margin:4px 0"><button onclick="vtBulk('all')">Select all ${recs.length}</button><button onclick="vtBulk('none')">Select none</button><button onclick="vtBulk('pon')">Select this page</button><button onclick="vtBulk('poff')">Clear this page</button></div>
<div class="pqi-list" style="max-height:34vh;overflow:auto">${rows}</div>
<div class="row" style="align-items:center;justify-content:space-between;margin:6px 2px"><button ${V.page>0?'':'disabled'} onclick="vtPg(-1)" aria-label="Previous page">‹ Prev</button><span class="m">Page ${V.page+1} of ${np} · ${on.length} of ${recs.length} selected</span><button ${V.page<np-1?'':'disabled'} onclick="vtPg(1)" aria-label="Next page">Next ›</button></div>
<button class="stc pr" ${on.length?'':'disabled'} onclick="vtGo()"><span class="si">${ic('check',20)}</span><div class="lt"><b>Tag ${on.length} record${on.length==1?'':'s'}</b><span class="m">You will be asked to confirm.</span></div></button>`:''}
${done.length?`<div class="lb" style="margin:14px 2px 4px">Recent tagging</div>${done.map(b=>`<div class="row" style="align-items:center;margin:2px"><span style="flex:1;min-width:0" class="m">${esc(b.n)} · ${esc(b.l)} · ${b.count} record${b.count==1?'':'s'} · ${esc(fmt(b.d))}</span><button onclick="vtUndo('${b.id}')">Undo</button></div>`).join('')}`:''}`}
function vtGo(){const V=VT;if(!V||!V.n||!V.v)return;const recs=vtChosen();if(!recs.length)return;const lab=vLab(V.n,V.v)||V.v;
 ask('Tag '+recs.length+' record'+(recs.length==1?'':'s')+' of '+V.n+' as “'+lab+'”? A backup is saved first and you can undo it.',null,()=>vtApply(recs,V.n,V.v,lab),{ok:'Tag'})}
function vtApply(recs,name,v,lab){const rs=recs.filter(r=>!r.e.v);if(!rs.length)return{ok:false,n:0};if(!bkSafe('Before tagging '+name+' history as '+lab)){try{toast(BKERR,'err')}catch(e){}return{ok:false,n:0,err:BKERR}}
 const id=Date.now().toString(36)+uid().slice(0,3);rs.forEach((r,k)=>{r.e.v=v;r.e.tg=id+'.'+(k+1)});
 const b={id,n:name,v,l:lab,count:rs.length,d:td(),at:Date.now()};setP('vtag',[...(pref.vtag||[]),b].slice(-20));sv();toast('Tagged '+rs.length+' record'+(rs.length==1?'':'s'));if(SH.length)shR();return{ok:true,n:rs.length,id}}
function vtUndo(id){const b=(pref.vtag||[]).find(x=>x.id===id);if(!b||b.undone)return{ok:false};if(!bkSafe('Before undoing the '+b.n+' history tagging')){try{toast(BKERR,'err')}catch(e){}return{ok:false,err:BKERR}}let ok=0,chg=0,seen=0;
 db.clients.forEach(c=>c.sessions.forEach(s=>s.ex.forEach(e=>{if(typeof e.tg=='string'&&e.tg.startsWith(id+'.')){seen++;if(e.v===b.v){delete e.v;delete e.tg;ok++}else{chg++}}})));
 const lost=Math.max(0,b.count-seen);setP('vtag',(pref.vtag||[]).map(x=>x.id===id?{...x,undone:Date.now(),res:{ok,chg,lost}}:x));sv();USN=null;toast('Undone for '+ok+' record'+(ok==1?'':'s')+(chg||lost?' ('+(chg+lost)+' left as they are: changed or removed since)':''));if(SH.length)shR();R();return{ok:true,restored:ok,changed:chg,gone:lost}}
cxSync();
