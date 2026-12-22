import { readFileSync, existsSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import assert from 'node:assert/strict';
import test from 'node:test';
import vm from 'node:vm';
const root=resolve(dirname(fileURLToPath(import.meta.url)),'../..');
for(const path of ['index.html','client/app.html']){
 const src=readFileSync(resolve(root,path),'utf8'),line=(prefix)=>src.split('\n').find(l=>l.startsWith(prefix));
 test(path+' uses the approved asset for every still muscle view',()=>{
  const js=src.slice(src.lastIndexOf('<script')+8,src.lastIndexOf('</script>'));new vm.Script(js);
  const env=vm.createContext({});
  const defs=['const MORD=','const HMI=','function mIcon(','function bodySvg(','const HMF=','const HMB=','function hmRegions(','function hmStill(','function hmFront('].map(line);
  assert(defs.every(Boolean));
  vm.runInContext(defs.join('\n'),env);
  const pair=vm.runInContext("bodySvg({chest:4,glutes:3,fore:.75},300,6)",env);
  assert.match(pair,/front-v2\.webp/);assert.match(pair,/back-v2\.webp/);
  assert.match(pair,/fill="hsl\(18 92% 54%\)"[^>]*data-k="chest"/);
  assert.match(pair,/fill="#4a4e66"[^>]*data-k="fore"/);
  assert(!pair.includes('onclick='));
  const fallback=vm.runInContext("hmFront(()=> '#e5484d',null,HMB)",env);
  assert.match(fallback,/back-v2\.webp/);assert.match(fallback,/data-k="glutes"/);
  assert.match(fallback,/hmTap\('glutes'\)/);
  for(const k of vm.runInContext('MORD',env)){
    assert.match(vm.runInContext(`mIcon('${k}',40)`,env),/v2\.webp/);
    assert.match(vm.runInContext(`mIcon('${k}',40)`,env),new RegExp('data-k="'+k+'"'));
  }
  for(const k of vm.runInContext('[HMF.img,HMB.img]',env))assert(existsSync(resolve(root,dirname(path),k)));
  assert(!src.includes('function hmPoly('));assert(!src.includes('const MP='));
  assert(src.includes('hmFront(col,sel,i?HMB:HMF)'));
 });
}
