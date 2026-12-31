/* Source-level deterministic tests. A real mobile browser is still needed for native iOS gestures. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const files=['index.html','client/app.html'];
for(const file of files){
 const src=fs.readFileSync(new URL('../../'+file,import.meta.url),'utf8');
 const lines=src.split('\n');
 const between=(a,b)=>src.slice(src.indexOf(a),src.indexOf(b,src.indexOf(a)));
 const gesture=between('let LBt=0','function setTap(id,j,k,el)');
 const paint=between('function axLogPaint(id,j)','function axE(');
 const toggle=lines.find(l=>l.startsWith('function tgd('));
 test(file+' scripts parse',()=>{for(const m of src.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/g)){if(m[1].trim())new vm.Script(m[1])}});
 test(file+' passive row tap, hold, cancellation, editing and fast subsequent tap',()=>{
  let timer,opened=[],claim=true;
  const c=vm.createContext({setTimeout:f=>(timer=f,1),clearTimeout:()=>{timer=null},gxCancel:()=>claim,navigator:{},axI:()=>{},setTap:(id,j,k)=>opened.push([id,j,k])});
  vm.runInContext(gesture,c);
  const row={isConnected:true},event=(edit=false,x=0)=>({currentTarget:row,target:{closest:()=>edit?{}:null},isPrimary:true,button:0,pointerId:1,clientX:x,clientY:0});
  c.setRowDown(event(),'w',0,2);c.setRowClick(event(),'w',0,2);c.setRowEnd(event());assert.deepEqual(opened,[['w',0,2]]);
  c.setRowDown(event(),'w',0,0);timer();c.setRowClick(event(),'w',0,0);assert.equal(opened.length,2);assert.deepEqual(opened[1],['w',0,0]);
  c.setRowDown(event(),'w',0,1);c.setRowClick(event(),'w',0,1);assert.deepEqual(opened[2],['w',0,1]);
  c.setRowDown(event(),'w',0,1);c.setRowMove(event(false,12));assert.equal(timer,null);
  c.setRowDown(event(),'w',0,1);c.setRowEnd(event());assert.equal(timer,null);
  c.setRowDown(event(true),'w',0,1);c.setRowClick(event(true),'w',0,1);assert.equal(timer,null);assert.equal(opened.length,3);
  claim=false;c.setRowDown(event(),'w',0,1);timer();assert.equal(opened.length,3);
 });
 test(file+' rapid out-of-order set completion preserves live buttons, state and durable snapshots',()=>{
  const sets=[{r:'15',w:'100',wu:true,d:false},{r:'15',w:'130',d:false},{r:'15',w:'140',d:false}];
  let saves=[],after=[],redraws=0,paints=0;
  const elem=(initial={})=>{const e={innerHTML:'',className:'',value:'',attrs:{},...initial};e.getAttribute=k=>e.attrs[k]??null;e.setAttribute=(k,v)=>e.attrs[k]=v;e.removeAttribute=k=>delete e.attrs[k];return e};
  const tree=()=>{const rows=sets.map((v,k)=>{
    const kv={'.axn':elem({innerHTML:v.wu?'W':String(k)}),'.axp':elem(),'.axk':elem({attrs:{'aria-pressed':String(v.d),'aria-label':v.d?'Undo':'Complete'},innerHTML:'check'})};
    const inputs=[elem({value:v.r}),elem({value:v.w})];return elem({className:v.d?'axs dn':'axs',attrs:{onclick:'row'+k},querySelector:q=>kv[q],querySelectorAll:q=>inputs})});
    const name=elem({innerHTML:'Leg Extension'}),ring=elem({outerHTML:'ring'});ring.replaceWith=()=>{};
    const xr=elem({lastElementChild:ring,attrs:{onclick:'exercise0'},querySelector:()=>name});
    const rowbox={getBoundingClientRect:()=>({top:300})};
    const exercise=elem({querySelectorAll:()=>rows,querySelector:q=>q==='.xr'?xr:rowbox});
    const stat=elem({innerHTML:String(sets.filter(x=>x.d).length)});
    return {querySelectorAll:()=>[exercise],querySelector:()=>stat,rows}
  };
  const root=tree(),buttons=root.rows.map(r=>r.querySelector('.axk')),session={id:'w',ex:[{sl:sets}]};
  const c=vm.createContext({SH:[],axFocus:()=>session,C:()=>({}),g:()=>root,document:{createElement:()=>({content:tree()}),activeElement:null},axWork:()=>'',scrollBy:()=>{},p22After:()=>paints++,ES:()=>session.ex[0],stp:()=>{},fillS:()=>{},sy:()=>{},sv:()=>{saves.push(sets.map(x=>x.d));return true},shR:()=>redraws++,afterLog:(id,j,k)=>after.push(k),obSet1:()=>{},console});
  vm.runInContext(paint+'\n'+toggle,c);
  for(const k of [2,0,1])c.tgd('w',0,k);
  assert.deepEqual(saves,[[false,false,true],[true,false,true],[true,true,true]]);
  assert.deepEqual(after,[2,0,1]);assert.equal(redraws,0);assert.equal(paints,3);
  assert.deepEqual(buttons.map(b=>b.getAttribute('aria-pressed')),['true','true','true']);
  assert.ok(root.rows.every((r,i)=>r.querySelector('.axk')===buttons[i]));
  c.tgd('w',0,1);assert.deepEqual(sets.map(x=>x.d),[true,false,true]);assert.deepEqual(sets.map(x=>x.w),['100','130','140']);assert.equal(buttons[1].getAttribute('aria-pressed'),'false');
 });
}
