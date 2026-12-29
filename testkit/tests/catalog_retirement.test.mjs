import {readFileSync} from 'node:fs';
import {resolve,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import vm from 'node:vm';
import test from 'node:test';
import assert from 'node:assert/strict';
const root=resolve(dirname(fileURLToPath(import.meta.url)),'../..');
const read=p=>readFileSync(resolve(root,p),'utf8');
const all=JSON.parse(read('tools/catalog-display/catalog.json')).entries;
const retired=JSON.parse(read('tools/catalog-display/retired.json')).entries;
const ids=new Set(retired.map(e=>e.id));
const kept=all.filter(e=>!ids.has(e.id));
assert.equal(all.length,926);assert.equal(retired.length,241);assert.equal(ids.size,retired.length);
for(const path of ['index.html','client/app.html']){
 const src=read(path),line=p=>src.split('\n').find(l=>l.startsWith(p));
 test(path+' retires only the curated entries, never the retained entries',()=>{
  const env=vm.createContext({});
  vm.runInContext(['function exKey(','const RETIRED_CATALOG_NAMES=','const RETIRED_CATALOG=','function exRetired('].map(line).join('\n'),env);
  for(const e of retired)for(const n of [e.name,e.display])assert(env.exRetired(n),n);
  for(const e of kept)for(const n of [e.name,e.display])assert(!env.exRetired(n),n);
  for(const n of ['Band-Resisted Bench Press','Barbell Guillotine Bench Press','Bench Dips','Bench Jump','Bench Sprint'])assert(env.exRetired(n),n);
  for(const n of ['Bench Press','Dumbbell Bench Press','Incline Bench Press','Clean and Jerk','Power Clean','Trap Bar Deadlift','Squat','Deadlift','Lateral Raise','Band Pull-Apart'])assert(!env.exRetired(n),n);
  // Test the actual library filtering function with a formerly logged retired exercise,
  // an unlogged retired exercise and two current movements, in both builds.
  vm.runInContext("let LQ='bench',LC='all',LA='act',LF='all',LS='az';const emHidden=()=>false,libData=()=>[{n:'Bench Dips',u:9},{n:'Bench Jump',u:0},{n:'Bench Press',u:3},{n:'Incline Bench Press',u:2}],libAl=D=>D,xsF=(A,q,o)=>A.filter(x=>o.n(x).toLowerCase().includes(q)).sort(o.tie),isF=()=>false,isA=()=>false,EC=()=> 'push',exN=n=>n;",env);
  vm.runInContext(line('function libF('),env);
  assert.deepEqual(Array.from(vm.runInContext("libF().map(x=>x.n)",env)),['Bench Press','Incline Bench Press']);
  assert(/function pkL\(f\)\{[^\n]*return xsF\(PD\.filter\([^\n]*&&!exRetired\(x\.n\)&&!emHidden\(x\.n\)\),PQ,/.test(src));
  assert(src.includes('const ex=q&&!exRetired(PQ)&&!emHidden(PQ)'));
  assert(src.includes('const L=PSEL.filter(n=>!exRetired(n)'));
  assert(src.includes('if(exRetired(n)||exRetired(norm(n)))'));
  assert(src.includes("if(['quads','hams','glutes','calves'].includes(k))return'legs'"));
  if(path==='index.html'){
   assert(src.includes('const h=exRetired(b)&&!emHidden(b)?null:piHit(b)'));
   assert(src.includes('if(h&&!exRetired(h.n))return{ok:h,sug:[]}'));
   assert(src.includes('if(n&&!m.has(k)&&!isA(n)&&!exRetired(n)&&!emHidden(n))'));
  }
  // Definitions still exist for old exercise IDs and history; no deletion/migration.
  assert(src.includes('Bench Dips'));assert(src.includes('Bench Jump'));
 });
}
