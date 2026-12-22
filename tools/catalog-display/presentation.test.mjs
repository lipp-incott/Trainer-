import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {createCatalogDisplay,workoutDisplay,exactWeekSummary} from './presentation.mjs';
const doc=JSON.parse(fs.readFileSync(new URL('./catalog.json',import.meta.url)));
const catalog=createCatalogDisplay(doc.entries);
test('all catalog IDs and both spellings round-trip',()=>{
 assert.equal(doc.entries.length,924);
 assert.equal(catalog.size,924);
 for(const e of doc.entries){
  assert.equal(catalog.displayName(e.id),e.display);
  assert.equal(catalog.lookupLabel(e.name)?.id,e.id);
  assert.equal(catalog.lookupLabel(e.display)?.id,e.id);
  assert.equal(catalog.matches(e.id,e.display),true);
 }
});
test('bench primary name is clean without conflating distinct records',()=>{
 const id='fedb:barbell-bench-press-medium-grip';
 assert.equal(catalog.displayName(id),'Bench Press');
 assert.equal(catalog.lookupLabel('Bench Press').id,id);
 assert.notEqual(catalog.lookupLabel('Close-Grip Bench Press').id,id);
 assert.notEqual(catalog.lookupLabel('Dumbbell Bench Press').id,id);
 assert.equal(catalog.lookupLabel('Paused Bench Press'),null); // app's established paused alias adds variation, never guessed here
 assert.equal(catalog.lookupLabel('Chest-Supported Row'),null); // no inferred equipment
 assert.equal(catalog.displayName('cx:test','My custom lift'),'My custom lift');
});
test('ambiguous names fail closed',()=>{
 const x=createCatalogDisplay([{id:'a',name:'A',display:'Same'},{id:'b',name:'B',display:'Same'}]);
 assert.equal(x.lookupLabel('Same'),null);
});
test('display day titles do not alter identity or dates',()=>{
 const d={id:'d1',name:'MONDAY · coached · Squat focus',date:'2026-12-28'};
 assert.deepEqual(workoutDisplay(d,0,{imported:true}),{title:'Day 1',subtitle:'Squat focus'});
 assert.deepEqual(workoutDisplay(d,0),{title:d.name,subtitle:''});
 assert.equal(d.name,'MONDAY · coached · Squat focus');assert.equal(d.date,'2026-12-28');
 assert.deepEqual(workoutDisplay({name:'SATURDAY · independent · Bench focus'},2,{imported:true}),{title:'Day 3',subtitle:'Bench focus'});
});
test('week summary uses exact nonempty sessions and unique finished keys',()=>{
 const w=[{n:1,label:'Volume',days:[{key:'a',rows:[{}]},{key:'b',rows:[]}]},{n:2,label:'Recovery',days:[{key:'a',rows:[{}]}]}];
 const s=exactWeekSummary(w,2,['1|a','1|a']);
 assert.equal(s.totalWorkouts,2);assert.equal(s.completedWorkouts,1);assert.equal(s.selectedWeek,2);assert.equal(s.phase,'Recovery');assert.equal(s.days.length,1);
});
