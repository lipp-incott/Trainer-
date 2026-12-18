"""Exercise Library 1.1 patch. Applies to app/index.html (the source). Every anchor must match exactly once.
Run:  python3 tools/lib11_patch.py   (refuses to run twice)"""
import json,sys
from pathlib import Path
W=Path(__file__).resolve().parent.parent;P=W/'app'/'index.html'
s=P.read_text()
if '/* ===== Exercise Library 1.1' in s:sys.exit('already patched')
cat=json.loads((W/'data'/'exercise-catalog.json').read_text())
j=s.rfind('<script>');head,js=s[:j],s[j:]
def rep(old,new,cnt=1):
    global js
    n=js.count(old);assert n==cnt,('anchor count',n,old[:90]);js=js.replace(old,new)
CAT=json.dumps(cat,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
ENGINE=r"""
/* ===== Exercise Library 1.1: catalog, canonical names, safe migration =====
   The catalog (definitions) is data and works without any picture or video. Media stays where it was: the photo packs and the icon folder.
   Historical workouts keep storing names; nothing here converts them to ids. */
const EXCAT=/*EXCAT*/__CAT__/*/EXCAT*/;
const LXN0=LX.length,CATA=EXCAT.additions,CATK={},CATNK={};
/* one canonical key for every comparison: case, spacing, hyphens, common abbreviations and simple plurals */
function exKey(n){return String(n==null?'':n).replace(/[^\x20-\x7e]/g,'').toLowerCase().replace(/[-_/.,]+/g,' ').replace(/\s+/g,' ').trim().replace(/\bdb\b/g,'dumbbell').replace(/\bkb\b/g,'kettlebell').replace(/\bbb\b/g,'barbell').replace(/\brdl\b/g,'romanian deadlift').replace(/\b(pull|push|chin|sit)ups?\b/g,'$1 up').replace(/^ssb$/,'ssb squat').replace(/(squat|lunge|jump|curl|raise|row|fly|pull|up|hyper|dip|shell|extension|kickback|deadlift|hold|carry|walk|pushdown)s$/,'$1').replace(/(crunch|press)es$/,'$1')}
CATA.forEach(x=>{CATNK[exKey(x.name)]=x;[x.name,...x.aliases].forEach(a=>{const k=exKey(a);if(!(k in CATK))CATK[k]=x})});
/* catalog additions join the built-in library as definitions only (index >= LXN0 = no media) */
CATA.forEach(x=>{const k=x.name.toLowerCase();if(k in XM)return;XM[k]=LX.length;LX.push([x.name,x.primary,x.secondary,x.eq,x.level,x.force,x.mechanic,x.category,x.steps.join('\n')])});LXC=null;
function lxHM(i){return i!=null&&i<LXN0}
const catTrack=n=>{const x=CATNK[exKey(n)];return x?x.track:''};
/* permanent catalog ids (definitions). Built-in entries: fedb:<slug>, additions: tl:<slug> */
function exId(n){const i=lxFind(n);if(i==null)return null;if(i<LXN0)return'fedb:'+LX[i][0].toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');const x=CATA.find(y=>y.name===LX[i][0]);return x?x.id:null}
/* media lookup kept apart from definitions. EXMEDIA is empty until the new media set exists; legacy files are reported as they are. */
const EXMEDIA={};
function exMedia(n){const id=exId(n),i=lxFind(n),g=gmI(n);if(id&&EXMEDIA[id])return{id,...EXMEDIA[id]};return{id,legacy:true,icon:g?'gv/'+g+'.jpg':null,frames:lxHM(i)?[i+'a',i+'b']:null}}
/* aliases resolved by exact name first, then by canonical key; chains followed */
let ALR=null,ALN=-1,ALK={};
function alK(){const A=pref.alias||{},n=Object.keys(A).length;if(ALR!==A||ALN!==n){ALR=A;ALN=n;ALK={};Object.keys(A).forEach(k=>{const q=exKey(k);if(!(q in ALK))ALK[q]=A[k]})}return ALK}
function alT(n){if(!n)return n;const A=pref.alias||{};let cur=n;for(let k=0;k<8;k++){let t=Object.prototype.hasOwnProperty.call(A,cur)?A[cur]:undefined;if(t==null)t=alK()[exKey(cur)];if(t==null||t===cur)break;const same=exKey(t)===exKey(cur);cur=t;if(same)break}return cur}
let USN=null,USC=-1;
function usedNames(){let c=0;db.clients.forEach(x=>c+=x.sessions.length);if(USN&&USC===c)return USN;USC=c;USN=new Set;db.clients.forEach(x=>x.sessions.forEach(s=>s.ex.forEach(e=>e.n&&USN.add(e.n))));return USN}
/* what a newly entered name becomes: an alias target, else the catalog spelling (never over a name already in history) */
function exCanon(n){const a=alT(n);if(a!==n)return a;const x=CATK[exKey(n)];if(x&&x.name!==n&&!usedNames().has(n))return x.name;return n}
function exWalk(o,f,p){if(!o||typeof o!='object')return;if(Array.isArray(o)){o.forEach((x,i)=>exWalk(x,f,p+'|'+i));return}for(const k in o){const v=o[k];if(k=='ex'&&Array.isArray(v))v.forEach((e,i)=>{if(e&&typeof e=='object'&&typeof e.n=='string')f(e,p+'|ex|'+i)});else if(v&&typeof v=='object')exWalk(v,f,p+'|'+k)}}
function exAt(p){const a=p.split('|');let o;if(a[0]=='t')o=db.tpl;else{const c=db.clients.find(x=>'c:'+x.id==a[0]);o=c&&c[a[1]];a.splice(0,1)}for(let i=a[0]=='t'?1:1;i<a.length&&o!=null;i++)o=o[a[i]];return o}
function exRoots(f){exWalk(db.tpl,f,'t');db.clients.forEach(c=>{exWalk(c.prg,f,'c:'+c.id+'|prg');exWalk(c.pgh,f,'c:'+c.id+'|pgh')})}
const exMigCur=()=>(pref.exmig||[]).filter(x=>!x.rb).at(-1)||null;
function applyAlias(){const A=pref.alias||{};if(!Object.keys(A).length)return;const M=exMigCur(),MK=M?new Set(M.al.map(x=>exKey(x[0]))):null;let ch=0;
 const f=(e,rec)=>{if(!e||!e.n)return;const t=alT(e.n);if(t&&t!==e.n){if(M&&MK.has(exKey(e.n)))rec(e.n,t);e.n=t;ch=1}};
 db.clients.forEach(c=>c.sessions.forEach(s=>s.ex.forEach((e,j)=>f(e,(a,b)=>M.s.push([c.id,s.id,j,a,b])))));exRoots((e,p)=>f(e,(a,b)=>M.t.push([p,a,b])));
 if(ch){if(M)try{localStorage.setItem('tlp',JSON.stringify(pref))}catch(e){}sv()}}
{const _d=clgDo;clgDo=function(r){const k=_d(r);if(k)applyAlias();return k}}
/* library lists: catalog additions are available before anyone has logged them */
function catPD(m,A){const ks=new Set(Object.keys(m).map(exKey));CATA.forEach(x=>{const k=exKey(x.name);if(!ks.has(k)&&!A.has(x.name)){m[x.name]=0;ks.add(k)}})}
function catLib(){const m={},ks=new Set([...usedNames()].map(exKey));CATA.forEach(x=>{if(!ks.has(exKey(x.name)))m[x.name]={n:x.name,u:0,c:new Set,last:''}});return m}
function catSrch(m,q){const ks=new Set(Object.keys(m).map(exKey)),U=new Set([...usedNames()].map(exKey));CATA.forEach(x=>{const k=exKey(x.name);if(ks.has(k)||U.has(k))return;if(x.name.toLowerCase().includes(q)||x.aliases.some(a=>a.includes(q)))m[x.name]={n:x.name,u:0,c:new Set}})}
/* ---- migration: preview, verified backup, one save, idempotent, full rollback ---- */
let EXSEL=null;
function exIdx(){const m={},add=n=>{if(!n)return;const k=exKey(n);(m[k]||(m[k]={}))[n]=(m[k][n]||0)+1};db.clients.forEach(c=>c.sessions.forEach(s=>s.ex.forEach(e=>add(e.n))));exRoots(e=>add(e.n));return m}
function exT(n){return n.replace(/\b\w/g,c=>c.toUpperCase())}
function exPlan(sel){const I=exIdx(),A=pref.alias||{},K=alK(),P=[];
 EXCAT.merges.forEach(r=>{const fk=exKey(r.from),tk=exKey(r.to),tv=I[tk]||{},tn=Object.keys(tv),want=exT(r.to),tgt=alT(tn.includes(want)?want:fk!==tk&&tn.length?tn.sort((a,b)=>tv[b]-tv[a])[0]:want),src=Object.keys(I[fk]||{}).filter(n=>n!==tgt),on=sel?sel.has(fk):r.status=='ready',ex=K[fk];
  let conflict='';if(ex!=null&&ex!==tgt&&exKey(alT(ex))!==exKey(tgt))conflict='You already map "'+r.from+'" to "'+alT(ex)+'". Left unchanged.';else if(exKey(tgt)!==tk)conflict='"'+r.to+'" is itself merged into "'+tgt+'". Left unchanged.';
  const S=new Set(src),cn={w:0,cl:new Set,hist:0,t:0,prg:0,pgh:0,pf:0,tm:0,ins:0};
  db.clients.forEach(c=>{c.sessions.forEach(s=>s.ex.forEach(e=>{if(S.has(e.n)){cn.w++;cn.cl.add(c.id);if((e.sl||[]).some(x=>x.d))cn.hist++}}));exWalk(c.prg,e=>{if(S.has(e.n))cn.prg++},'');exWalk(c.pgh,e=>{if(S.has(e.n))cn.pgh++},'');(c.tm||[]).forEach(m=>{if(exKey(m.n)==fk)cn.tm++});Object.keys(c.ins||{}).forEach(k=>{if(exKey(k.split('|')[1]||'')==fk)cn.ins++})});exWalk(db.tpl,e=>{if(S.has(e.n))cn.t++},'');
  ['fav','arch'].forEach(k=>(pref[k]||[]).forEach(n=>{if(S.has(n))cn.pf++}));['exmap','gmap','rest','mus','xt'].forEach(k=>Object.keys(pref[k]||{}).forEach(n=>{if(S.has(n))cn.pf++}));
  const done=!src.length&&ex!=null&&exKey(alT(ex))===tk;
  P.push({...r,fk,src,tgt,on,conflict,done,n:{workouts:cn.w,clients:cn.cl.size,logged:cn.hist,templates:cn.t,programs:cn.prg,archived:cn.pgh,prefs:cn.pf,tested:cn.tm,insights:cn.ins}})});
 const ar=(EXCAT.archive||[]).flatMap(k=>Object.keys(I[exKey(k)]||{})).filter(n=>!isA(n));
 return{rows:P,archive:ar}}
function exMigApply(sel){if(window.PMODE)return{ok:false,err:'Only the coach app can do this.'};
 const PL=exPlan(sel),P=PL.rows.filter(r=>r.on&&!r.conflict&&!r.done);if(!P.length&&!PL.archive.length)return{ok:true,n:0,msg:'Nothing to change.'};
 const fks=new Set(P.filter(r=>r.fk!==exKey(r.to)).map(r=>r.fk));for(const r of P){if(!r.tgt||fks.has(exKey(r.tgt)))return{ok:false,err:'Invalid row: '+r.from+' → '+r.to}}
 const why='Before exercise library '+EXCAT.version+' update';snap(why);const b0=snaps()[0];let okb=false;try{okb=!!b0&&b0.why===why&&b0.h===bkD().chk&&JSON.parse(b0.d).clients.length===db.clients.length}catch(e){}
 if(!okb)return{ok:false,err:'The backup could not be saved and checked, so nothing was changed.'};
 const L={v:EXCAT.version,at:Date.now(),why,rows:P.map(r=>[r.from,r.to,r.tgt,r.src]),s:[],t:[],al:[],pf:[],fav:[],arch:[],nk:['alias','fav','arch','exmap','gmap','rest','mus','xt'].filter(k=>pref[k]===undefined),rb:0},map={};P.forEach(r=>r.src.forEach(n=>{if(n!==r.tgt)map[n]=r.tgt}));
 db.clients.forEach(c=>c.sessions.forEach(s=>s.ex.forEach((e,j)=>{const t=map[e.n];if(t){L.s.push([c.id,s.id,j,e.n,t]);e.n=t}})));
 exRoots((e,p)=>{const t=map[e.n];if(t){L.t.push([p,e.n,t]);e.n=t}});
 const A={...(pref.alias||{})};P.forEach(r=>{[...new Set([r.from,...r.src])].forEach(k=>{if(k===r.tgt)return;if(!(k in A)){L.al.push([k,null,r.tgt]);A[k]=r.tgt}});Object.keys(A).forEach(k=>{if(r.src.includes(A[k])){L.al.push([k,A[k],r.tgt]);A[k]=r.tgt}})});
 P.forEach(r=>r.src.forEach(n=>{['exmap','gmap','rest','mus','xt'].forEach(k=>{const o=pref[k]||{};if(o[n]!=null&&o[r.tgt]==null){pref[k]={...o,[r.tgt]:o[n]};L.pf.push([k,r.tgt,JSON.stringify(o[n])])}});
  if(!(pref.exmap||{})[r.tgt]){const ia=lxFind(n),ib=lxFind(r.tgt);if(ia!=null&&ib==null){pref.exmap={...(pref.exmap||{}),[r.tgt]:ia};L.pf.push(['exmap',r.tgt,JSON.stringify(ia)])}}
  if(!gmI(r.tgt)&&gmI(n)){pref.gmap={...(pref.gmap||{}),[r.tgt]:gmI(n)};L.pf.push(['gmap',r.tgt,JSON.stringify(gmI(n))])}
  const F=pref.fav||[];if(F.includes(n)){const add=!F.includes(r.tgt);L.fav.push([n,r.tgt,add?1:0,F.indexOf(n)]);pref.fav=[...new Set(F.map(x=>x==n?r.tgt:x))]}
  if(isA(n)){L.arch.push([n,-1,pref.arch.indexOf(n)]);pref.arch=pref.arch.filter(x=>x!=n)}}));
 PL.archive.forEach(n=>{pref.arch=[...(pref.arch||[]),n];L.arch.push([n,1])});
 pref.alias=A;pref.exmig=[...(pref.exmig||[]).slice(-2),L];MUC.clear();USN=null;
 try{localStorage.setItem('tlp',JSON.stringify(pref))}catch(e){}sv();R();if(SH.length)shR();
 return{ok:true,n:P.length,workouts:L.s.length,other:L.t.length,archived:PL.archive.length}}
function exMigUndo(){const L=exMigCur();if(!L)return{ok:false,err:'There is no update to roll back.'};snap('Before rolling back exercise library '+L.v+' update');let ok=0,miss=0;const used=new Set;
 L.s.slice().reverse().forEach(([cid,sid,j,a,b])=>{const c=db.clients.find(x=>x.id==cid),s=c&&c.sessions.find(x=>x.id==sid);if(!s){miss++;return}let e=s.ex[j];if(!(e&&e.n===b&&!used.has(e)))e=s.ex.find(x=>x.n===b&&!used.has(x));if(!e){miss++;return}used.add(e);e.n=a;ok++});
 L.t.slice().reverse().forEach(([p,a,b])=>{const e=exAt(p);if(e&&e.n===b){e.n=a;ok++}else miss++});
 const A={...(pref.alias||{})};L.al.slice().reverse().forEach(([k,prev,nw])=>{if(A[k]!==nw)return;if(prev==null)delete A[k];else A[k]=prev});pref.alias=A;
 L.pf.slice().reverse().forEach(([k,n,v])=>{const o={...(pref[k]||{})};if(JSON.stringify(o[n])===v){delete o[n];pref[k]=o}});
 L.fav.slice().reverse().forEach(([a,b,add,ix])=>{let F=[...(pref.fav||[])];if(add){const k=F.indexOf(b);if(k>=0)F[k]=a;else F.splice(ix,0,a)}else if(!F.includes(a))F.splice(Math.min(ix,F.length),0,a);pref.fav=F});
 L.arch.slice().reverse().forEach(([n,d,ix])=>{const R0=[...(pref.arch||[])];if(d>0)pref.arch=R0.filter(x=>x!==n);else if(!R0.includes(n)){R0.splice(Math.min(ix,R0.length),0,n);pref.arch=R0}});(L.nk||[]).forEach(k=>{const v=pref[k];if(v!=null&&(Array.isArray(v)?!v.length:!Object.keys(v).length))delete pref[k]});
 L.rb=Date.now();L.miss=miss;MUC.clear();USN=null;try{localStorage.setItem('tlp',JSON.stringify(pref))}catch(e){}sv();R();if(SH.length)shR();return{ok:true,restored:ok,miss}}
const exPl=(n,a,b)=>n+' '+(n==1?a:(b||a+'s'));
function exMigOpen(){const PL=exPlan(EXSEL);if(!EXSEL)EXSEL=new Set(PL.rows.filter(r=>r.on).map(r=>r.fk));sheet('Exercise library update',()=>exMigH())}
function exMigH(){const L=exMigCur(),PL=exPlan(EXSEL),R0=PL.rows,sel=R0.filter(r=>r.on&&!r.conflict&&!r.done),tot=k=>sel.reduce((a,r)=>a+r.n[k],0);
 const row=r=>{const f=pfEnc(r.fk),bad=r.conflict||r.done;return`<div class="pqi" style="align-items:flex-start"><input type="checkbox" ${r.on&&!bad?'checked':''} ${bad?'disabled':''} onchange="exMigT('${f}',this.checked)" aria-label="Include ${esc(r.from)}" style="margin-top:4px;width:20px;height:20px"><div class="lt"><b>${esc(r.src.length?r.src.join(', '):exT(r.from))} → ${esc(r.tgt)}</b><span>${esc(r.class)}${r.status=='hold'?' · held for your decision':''}</span>${r.note?`<span>${esc(r.note)}</span>`:''}<span>${r.done?'Already applied.':r.src.length?`${exPl(r.n.workouts,'workout entry','workout entries')} (${exPl(r.n.clients,'client')}, ${r.n.logged} with logged sets) · ${exPl(r.n.templates,'template')} · ${exPl(r.n.programs,'program entry','program entries')} · ${exPl(r.n.archived,'past-program entry','past-program entries')} · ${exPl(r.n.prefs,'setting')} · ${exPl(r.n.tested,'tested max','tested maxes')} · ${exPl(r.n.insights,'insight state','insight states')}`:'Not in your data. Only stops the old name coming back.'}</span>${r.conflict?`<span style="color:#e5484d">${esc(r.conflict)}</span>`:''}</div></div>`};
 return`<div class="m">Nothing changes until you press Apply. A full backup is saved and checked first, and everything can be rolled back.</div>
${L?`<div class="card" style="margin-top:10px"><b>Applied ${new Date(L.at).toLocaleString()}</b><div class="m">${L.rows.length} name group${L.rows.length==1?'':'s'} merged · ${L.s.length} workout entries and ${L.t.length} template/program entries renamed.</div><div class="row" style="margin-top:8px"><button onclick="exMigRb()">Roll back this update</button></div></div>`:''}
<div class="card" style="margin-top:10px"><b>Selected: ${sel.length} of ${R0.length}</b><div class="m">${exPl(tot('workouts'),'workout entry','workout entries')} · ${exPl(tot('templates'),'template')} · ${exPl(tot('programs'),'program entry','program entries')} · ${exPl(tot('archived'),'past-program entry','past-program entries')} · ${exPl(tot('prefs'),'setting')} · ${exPl(tot('tested'),'tested max','tested maxes')}${PL.archive.length?` · archive: ${esc(PL.archive.join(', '))} (past workouts keep the name)`:''}</div><div class="row" style="margin-top:8px"><button class="p" ${sel.length||PL.archive.length?'':'disabled'} onclick="exMigGo()">Apply ${sel.length} selected</button></div></div>
<div class="card pqc" style="margin-top:10px">${R0.map(row).join('')}</div>`}
function exMigT(f,v){f=decodeURIComponent(f);if(v)EXSEL.add(f);else EXSEL.delete(f);shR()}
function exMigGo(){const n=exPlan(EXSEL).rows.filter(r=>r.on&&!r.conflict&&!r.done).length;ask('Apply '+n+' exercise name merges? A backup is saved first and you can roll back.',null,()=>{const r=exMigApply(EXSEL);toast(r.ok?(r.n?'Updated: '+r.n+' merges, '+r.workouts+' workout entries':r.msg||'Done'):r.err,r.ok?'':'err');shR()},{ok:'Apply'})}
function exMigRb(){ask('Roll back the exercise library update? Names and settings go back to how they were. Workouts logged since then are kept.',null,()=>{const r=exMigUndo();toast(r.ok?'Rolled back'+(r.miss?' ('+r.miss+' entries had been edited and were left as they are)':''):r.err,r.ok?'':'err');shR()},{ok:'Roll back'})}
"""
ENGINE=ENGINE.replace('__CAT__',CAT)
boot="sbBoot();applyAlias();tmB();R();window._sbNew?sbIn():initSync();bootChk();"
rep(boot,ENGINE+boot)
# remove the old applyAlias (replaced above)
a="function applyAlias(){const A=pref.alias||{};if(!Object.keys(A).length)return;let ch=0;db.clients.forEach(c=>c.sessions.forEach(s=>s.ex.forEach(e=>{const t=A[e.n];if(t&&t!==e.n){e.n=t;ch=1}})));if(ch)sv()}"
rep(a,"")
# canonical names for anything newly entered
rep("return(pref.alias&&pref.alias[n])||n}","return exCanon(n)}")
rep("const pfAl=n=>{let k=0;while(pref&&pref.alias&&pref.alias[n]&&k++<6)n=pref.alias[n];return n};","const pfAl=n=>alT(n);")
# tracking type from the catalog before name guessing
rep("const xtOf=n=>(pref.xt||{})[n]||xtGuess(n)","const xtOf=n=>(pref.xt||{})[n]||catTrack(n)||xtGuess(n)")
rep("function xtSet(n,t){const o={...(pref.xt||{})};if(t==xtGuess(n))delete o[n]","function xtSet(n,t){const o={...(pref.xt||{})};if(t==(catTrack(n)||xtGuess(n)))delete o[n]")
# lists: picker, library, search
rep("})));PD=Object.entries(m).map(([n,u])","})));catPD(m,A);PD=Object.entries(m).map(([n,u])")
rep("function libData(){const m={};","function libData(){const m=catLib();")
rep("LF=='le2'?x.u<=2:","LF=='le2'?x.u>=1&&x.u<=2:")
rep("${libData().length} exercises in your logs","${libData().filter(x=>x.u).length} exercises in your logs")
rep("<span class=\"m\">${x.u} logged · ${x.c.size} client${x.c.size==1?'':'s'}${x.last?","<span class=\"m\">${x.u?`${x.u} logged · ${x.c.size} client${x.c.size==1?'':'s'}`:'Not logged yet'}${x.last?")
rep("<span class=\"m\">${x.u} logged · ${esc(mTop(x.n)||'')}</span>","<span class=\"m\">${x.u?x.u+' logged':'Not logged yet'} · ${esc(mTop(x.n)||'')}</span>")
rep("const es=Object.values(m).sort((a,b)=>b.u-a.u||a.n.localeCompare(b.n));","if(!sc)catSrch(m,q);const es=Object.values(m).sort((a,b)=>b.u-a.u||a.n.localeCompare(b.n));")
# no media = existing "no picture" states, never an empty frame
rep("function exHero(n){const i=lxFind(n),id=gmI(n);if(i!=null)return","function exHero(n){const i=lxFind(n),id=gmI(n);if(lxHM(i))return")
rep("return`<div class=\"howp\">${i!=null?lxImg(i):id?","return`<div class=\"howp\">${lxHM(i)?lxImg(i):id?")
rep("const hero=i!=null?`<div class=\"fxhero\">${lxImg(i)}<button class=\"fxbk\"","const hero=lxHM(i)?`<div class=\"fxhero\">${lxImg(i)}<button class=\"fxbk\"")
rep(":i!=null?`<img src=\"${PH}\" data-ex=\"${i}a\" alt=\"\" onerror=\"this.style.display='none'\">`",":lxHM(i)?`<img src=\"${PH}\" data-ex=\"${i}a\" alt=\"\" onerror=\"this.style.display='none'\">`")
rep("if(i!=null)return`<div class=\"th gvt ld\"","if(lxHM(i))return`<div class=\"th gvt ld\"")
rep("function lxImg(i){return`<div class=\"lxi\">","function lxImg(i){if(!lxHM(i))return'';return`<div class=\"lxi\">")
rep("<div class=\"m lxu\">Logged by ${tot} client${tot==1?'':'s'}: ${Object.entries(o)","<div class=\"m lxu\">${tot?'':'Not logged yet'}${tot?`Logged by ${tot} client${tot==1?'':'s'}: `:''}${Object.entries(o)")
# coach-only entry point in Library tools
rep("⚡ Review duplicates</button></div>","⚡ Review duplicates</button></div>${window.PMODE?'':`<div class=\"row\"><button style=\"flex:1\" onclick=\"shClose();exMigOpen()\">Exercise library update</button></div>`}")
P.write_text(head+js);print('patched',len(head+js))
