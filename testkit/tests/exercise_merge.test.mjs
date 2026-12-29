import {readFileSync} from 'node:fs';
import {resolve,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import test from 'node:test';
const root=resolve(dirname(fileURLToPath(import.meta.url)),'../..');
function harness(path){
 const src=readFileSync(resolve(root,path),'utf8'),line=p=>src.split('\n').find(l=>l.startsWith(p)),block=(a,b)=>src.slice(src.indexOf(a),src.indexOf(b,src.indexOf(a)+a.length));
 const ctx=vm.createContext({console});
 vm.runInContext(`
 let pref={},USN=null,BKERR='backup failed',SH=[],MV={},XVJ={},MUC=new Map,window={PMODE:false},EXCAT={version:'1.2'},badSave=false,saved=0;
 const localStorage={d:{},setItem(k,v){this.d[k]=v},getItem(k){return this.d[k]}};
 let db={clients:[{id:'c1',sessions:[{id:'s1',date:'2025-01-01',fin:true,ex:[{n:'CG Bench',s:'2',r:'5',w:'185',note:'Pause at chest',sl:[{w:'185',r:'5',d:true},{w:'185',r:'5',d:true}]}]},{id:'s2',date:'2025-02-01',fin:true,ex:[{n:'Bench Press',w:'225',sl:[{w:'225',r:'5',d:true}]}]}],prg:{blk:{wd:{1:{d1:{ex:[{n:'CG Bench',w:'175'}]}}}}},pgh:[{days:[{ex:[{n:'CG Bench'}]}]}],tm:[{id:'m1',n:'CG Bench',w:225,d:'2025-01-01'}]}],tpl:[{days:[{ex:[{n:'CG Bench'}]}]}]};
 const td=()=> '2026-12-22',exCanEdit=()=>true,exRetired=()=>false,isA=n=>(pref.arch||[]).includes(n),isF=n=>(pref.fav||[]).includes(n),xtOf=()=> 'w',lxFind=()=>1,gmI=()=>null;
 const vKeyOf=n=>exKey(alT(n)),vOpts=n=>[['paused','Paused'],['close-grip','Close Grip'],['wide-grip','Wide Grip'],...((pref.vx||{})[vKeyOf(n)]||[]).map(x=>[x.id,x.l])];
 const bkD=()=>({chk:JSON.stringify([db,pref])});let backup=[];function snap(why){backup=[{why,h:bkD().chk,d:JSON.stringify(db)}]}const snaps=()=>backup,bkSafe=()=>true,snapDrop=()=>false;
 function svTry(){return !badSave}function sv(){saved++}function R(){}function shR(){}
 function alT(n){let t=n;for(let i=0;i<8;i++){const q=Object.entries(pref.alias||{}).find(([a])=>exKey(a)===exKey(t));if(!q||q[1]===t)break;t=q[1]}return t}function norm(n){return alT(n)}
 `,ctx);
 const code=[line('const ownV='),line('function vc('),line('const eV='),line('function exKey('),line('const emHidden='),block('function emPlan(','function emTargets('),line('function exWalk('),line('function exRoots('),line('const exMigCur='),block('function exMigApply(','const exPl='),line('function exImpl('),line('function exStamp('),block('function applyAlias(','function exMigRb(')].join('\n');
 vm.runInContext(code,ctx);
 return {src,ev:x=>vm.runInContext(x,ctx)};
}
for(const path of ['index.html','client/app.html']){
 test(path+' merges close grip without changing historical loads, dates, notes or standard PR data, and rolls back',()=>{
  const {src,ev}=harness(path);
  const source=JSON.parse(ev('JSON.stringify(db.clients[0].sessions[0].ex[0])')),target=JSON.parse(ev('JSON.stringify(db.clients[0].sessions[1].ex[0])'));
  const p=JSON.parse(ev("JSON.stringify(emPlan('CG Bench','Bench Press','close-grip',''))"));assert.equal(p.reason,'');assert.equal(p.sessions,1);assert.equal(p.sets,2);assert.equal(p.plans.length,3);assert.equal(p.maxes.length,1);
  const r=JSON.parse(ev("JSON.stringify(exMigApply(null,{a:'CG Bench',b:'Bench Press',v:'close-grip',label:'',plan:emPlan('CG Bench','Bench Press','close-grip','')}))"));assert.equal(r.ok,true,r.err);
  const result=JSON.parse(ev('JSON.stringify(db.clients[0].sessions[0].ex[0])'));assert.equal(result.n,'Bench Press');assert.equal(result.v,'close-grip');assert(result.mg);delete result.mg;delete result.v;result.n='CG Bench';assert.deepEqual(result,source);
  assert.deepEqual(JSON.parse(ev('JSON.stringify(db.clients[0].sessions[1].ex[0])')),target);
  assert.equal(ev("db.clients[0].tm[0].v"),'close-grip');assert.equal(ev("db.clients[0].prg.blk.wd[1].d1.ex[0].v"),'close-grip');
  assert.equal(ev("emHidden('CG Bench')"),true);assert.equal(ev("exImpl('CG Bench')"),'close-grip');
  // Older client workout arriving after further manual journal creation still uses the first merge's tag.
  ev("db.clients[0].sessions.push({id:'late',date:'2025-02-12',fin:true,ex:[{n:'CG Bench',w:'190'}]});applyAlias()");
  assert.equal(ev("db.clients[0].sessions.at(-1).ex[0].v"),'close-grip');assert.equal(ev('exMigCur().s.length'),2);
  assert.equal(ev('exMigUndo().ok'),true);
  assert.equal(ev("db.clients[0].sessions[0].ex[0].n"),'CG Bench');assert.equal(ev("db.clients[0].sessions.at(-1).ex[0].n"),'CG Bench');
  assert.equal(ev("db.clients[0].tm[0].n"),'CG Bench');assert.equal(ev("db.clients[0].tm[0].v"),undefined);
  assert.equal(ev("emHidden('CG Bench')"),false);
  assert(src.includes('How should history merge?'));assert(src.includes('What will move'));assert(!src.includes('Merge all logs into another exercise'));
 });
 test(path+' can create a new variation, blocks already-tagged conflicts, rechecks stale previews, and aborts on failed local save',()=>{
  const {ev}=harness(path);assert.equal(ev("emPlan('CG Bench','Bench Press','c-tempo','Tempo').reason"),'');
  ev("db.clients[0].sessions[0].ex[0].v='paused'");assert.match(ev("emPlan('CG Bench','Bench Press','close-grip','').reason"),/different variation/);
  ev("delete db.clients[0].sessions[0].ex[0].v;let p=emPlan('CG Bench','Bench Press','c-tempo','Tempo');db.clients[0].tm.push({id:'new',n:'CG Bench',w:200})");
  assert.equal(ev("exMigApply(null,{a:'CG Bench',b:'Bench Press',v:'c-tempo',label:'Tempo',plan:p}).ok"),false);
  ev("p=emPlan('CG Bench','Bench Press','c-tempo','Tempo');badSave=true");
  assert.equal(ev("exMigApply(null,{a:'CG Bench',b:'Bench Press',v:'c-tempo',label:'Tempo',plan:p}).ok"),false);
  assert.equal(ev("db.clients[0].sessions[0].ex[0].n"),'CG Bench');assert.equal(ev("!!pref.alias"),false);
  ev("badSave=false;p=emPlan('CG Bench','Bench Press','c-tempo','Tempo')");
  assert.equal(ev("exMigApply(null,{a:'CG Bench',b:'Bench Press',v:'c-tempo',label:'Tempo',plan:p}).ok"),true);
  assert.equal(ev("pref.vx['bench press'][0].l"),'Tempo');
 });
}
