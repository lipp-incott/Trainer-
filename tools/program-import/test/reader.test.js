import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import './xml-dom-shim.js';
import {readProgramFile} from '../reader.js';
import {interpretProgram} from '../engine.js';
const fixture=new URL('./fixtures/synthetic.xlsx',import.meta.url);
test('XLSX archive, worksheet relationships, inline cells, numbers, cached formula',async()=>{
 const file=new File([fs.readFileSync(fixture)],'synthetic.xlsx');
 const grid=await readProgramFile(file);assert.equal(grid.sheets.length,2);
 assert.equal(grid.sheets[1].cells.D4.v,185);assert.match(grid.sheets[1].cells.D4.f,/ROUND/);
 const p=interpretProgram(grid);assert.equal(p.issues.filter(i=>i.level==='error').length,0);assert.equal(p.weeks.length,2);assert.equal(p.weeks[0].days[0].rows[0].load.value,185);assert.equal(p.optionalDays[0].rows.length,1);
});
test('corrupt archive or unsupported extension rejected',async()=>{
 let b=fs.readFileSync(fixture);b[0]=0;
 await assert.rejects(readProgramFile(new File([b],'bad.xlsx')));
 await assert.rejects(readProgramFile(new File(['test'],'bad.xls')));
});
test('CSV upload pipeline',async()=>{const g=await readProgramFile(new File(['Exercise,Sets,Reps\nRow,2,12'],'a.csv'));assert.equal(interpretProgram(g).weeks[0].days[0].rows[0].sets,2)});
