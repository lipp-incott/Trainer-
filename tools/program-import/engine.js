// Dependency-free interpreter. Workbook values are data, never executable.
const str=v=>v==null?'':String(v).trim();
const norm=v=>str(v).toLowerCase().replace(/[–—−]/g,'-').replace(/[_\s]+/g,' ').trim();
const num=v=>typeof v==='number'&&Number.isFinite(v)?v:/^\d+(?:\.\d+)?$/.test(str(v))?Number(v):null;
const slug=v=>norm(v).replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
const col=n=>{let s='';while(n){n--;s=String.fromCharCode(65+n%26)+s;n=Math.floor(n/26)}return s};
const ci=s=>[...s].reduce((a,c)=>a*26+c.charCodeAt(0)-64,0);
const phaseMap={volume:'hyp',strength:'str',recovery:'rec',deload:'dl','heavier practice':'int','strength consolidation':'str','progress check':'pk',hypertrophy:'hyp',power:'pow'};
const headers={
 exercise:/^(exercise|movement|exercise name|lift)$/,
 sets:/^sets?$/, reps:/^(reps?|repetitions)$/, prescription:/^(sets\s*[x×*]\s*reps|sets and reps|prescription)$/,
 percent:/^(% reference|% ?1rm|% ?max|percent(age)?|intensity %)$/,
 load:/^(target (lb|lbs|kg|weight|load)|weight( \((lb|lbs|kg)\))?|load( \((lb|kg)\))?|target)$/,
 effort:/^(rpe( cap)?|rir|rpe\/rir|effort)$/, rest:/^rest( (period|time|\(sec\)|\(s\)))?$/,
 note:/^(notes?|coaching( \/ purpose)?|instructions|cue[s]?)$/, tempo:/^tempo$/,
 actual:/^(actual.*|logged.*|completed.*)$/, week:/^week( number)?$/, day:/^(day|workout|session|weekday)$/,
 phase:/^(phase|block)$/, group:/^(superset|group)$/, optional:/^optional$/, date:/^date$/, ref:/^(reference|reference lift)$/
};
function header(cells){let h={actual:[]};for(const [i,v] of cells.entries()){let k=Object.keys(headers).find(k=>headers[k].test(norm(v)));if(k==='actual')h.actual.push(i);else if(k)h[k]=i}return h.exercise!=null&&(h.prescription!=null||h.sets!=null&&h.reps!=null)?h:null}
function rows(sheet){const m=new Map();for(const [a,c] of Object.entries(sheet.cells||{})){const match=/^([A-Z]+)([1-9]\d*)$/.exec(a);if(!match)continue;let n=+match[2],i=ci(match[1])-1;if(n>100000||i>1023)continue;if(!m.has(n))m.set(n,[]);m.get(n)[i]=c}return [...m].sort((a,b)=>a[0]-b[0])}
const value=c=>c?.v;
function range(v){let m=/^(\d+(?:\.\d+)?)(?:\s*[-–—]\s*(\d+(?:\.\d+)?))?$/.exec(str(v));return m?{lo:+m[1],hi:+(m[2]||m[1])}:null}
function parseRest(v){let m=/^(\d+(?:\.\d+)?(?:\s*[-–—]\s*\d+(?:\.\d+)?)?)\s*(min(?:utes?)?|m|sec(?:onds?)?|s)?$/i.exec(str(v));if(!m)return null;let r=range(m[1]),k=/^m/i.test(m[2]||'')?60:1;return {lo:r.lo*k,hi:r.hi*k}}
function percent(v){if(typeof v==='number')return v;let m=/^(\d+(?:\.\d+)?)\s*%$/.exec(str(v));return m?+m[1]/100:num(v)}
function parsePrescription(v){let m=/^(?:build\s+to\s+)?(\d+)\s*[×x*]\s*(.+)$/i.exec(str(v));if(!m)return null;let t=m[2],side=/\s*(?:\/|per)\s*side$/i.test(t);t=t.replace(/\s*(?:\/|per)\s*side$/i,'');let unit=/\s*(sec(?:onds?)?|s|min(?:utes?)?)$/i.exec(t);let r=range(unit?t.slice(0,unit.index):t);if(!r)return null;return {sets:+m[1],reps:{text:t,lo:r.lo,hi:r.hi,unit:unit?(unit[1].startsWith('m')?'minutes':'seconds'):'reps',perSide:side}}}
function baseResult(grid){return {schema:'tl-program-import/1',source:{file:str(grid?.file),sheets:[],engine:'0.1.0'},program:{name:'',unit:'lb',notes:[]},refs:[],weeks:[],optionalDays:[],ignored:[],issues:[]}}
export function interpretProgram(grid){
 const out=baseResult(grid);const issue=(level,code,src,msg)=>out.issues.push({level,code,src,msg});
 try{
 if(!Array.isArray(grid?.sheets)||!grid.sheets.length){issue('error','NO_SHEETS','','No worksheets found');return out}
 const sheets=grid.sheets.map(s=>({...s,rows:rows(s)}));out.source.sheets=sheets.map(s=>str(s.name));
 const refByCell=new Map(),refKeys=new Set(),weeks=new Map();let seq=0,explicitUnit=false;
 const source=(s,r,i)=>s.name+'!'+col(i+1)+r;
 for(const s of sheets){
  let guidance=/start here|guidance|instructions|overview|reference/i.test(s.name), guidanceTable=false;
  for(const [r,c] of s.rows){let a=str(value(c[0])),b=value(c[1]),na=norm(a);
   if(header(c.map(value)))guidanceTable=true;
   if(na==='units'){explicitUnit=true;if(/\bkg\b|kilogram/i.test(str(b))&&!/\blb\b|pounds/i.test(str(b)))out.program.unit='kg';out.program.notes.push(a+': '+str(b))}
   if(guidance&&/^(squat|bench(?: press)?|deadlift|.+(?:1rm|training max|reference))$/i.test(a)&&num(b)!=null){let key=slug(a);if(refKeys.has(key))key+='-'+r;refKeys.add(key);const ref={key,label:a,value:num(b),src:source(s,r,1)};out.refs.push(ref);refByCell.set(norm(s.name)+'!B'+r,ref)}
   else if(guidance&&!guidanceTable&&a&&str(b)&&!header(c.map(value))&&!parsePrescription(b)&&na!=='units'&&!/ — omit| - omit/i.test(a))out.program.notes.push(a+': '+str(b));
   if(!out.program.name&&a&&/\b(?:weeks? of|week[s]? (?:powerlifting|strength)|program)\b/i.test(a)&&!str(b)&&!/^week\s*\d/i.test(a)&&!header(c.map(value)))out.program.name=a;
  }
 }
 const week=(n,label='',src='')=>{if(!Number.isInteger(n)||n<1||n>52){issue('error','WEEK_RANGE',src,'Week must be 1–52');return null}if(!weeks.has(n))weeks.set(n,{n,label,phase:phaseMap[norm(label)]||null,days:[]});return weeks.get(n)};
 const day=(w,name,src,optional=false,dateRaw=null,forceNew=false)=>{const key=slug(name)||'day';let arr=w?w.days:out.optionalDays;let d=!forceNew&&arr.find(x=>x.key===key);if(!d){let k=key;let i=2;while(arr.some(x=>x.key===k))k=key+'-'+i++;d={key:k,name,date:null,dateRaw,notes:'',optional,rows:[],src};arr.push(d)}return d};
 function buildRow(s,r,c,h,d,w){
  const loc=i=>source(s,r,i);const src=source(s,r,0)+':'+col(Math.max(1,c.length))+r;const v=k=>value(c[h[k]]);const raw=str(v('exercise'));
  if(!raw)return;
  if(/(?:—|–|-)\s*omit\b/i.test(raw)){out.ignored.push({src,why:'explicitly omitted exercise'});return}
  let prescription=h.prescription!=null?str(v('prescription')):str(v('sets'))+'×'+str(v('reps'));
  const p=parsePrescription(prescription);if(!p||p.sets<1||p.sets>12||p.reps.lo<=0||p.reps.hi<p.reps.lo){issue('error','PRESCRIPTION',src,'Unsupported sets/reps: '+prescription)}
  let role='work',optional=/\boptional\b/i.test(raw)||/^(true|yes|1)$/i.test(str(v('optional'))),base=raw;
  if(/(?:—|–|-)\s*(?:optional\s+)?back[- ]off\s*$/i.test(raw)){role='backoff';base=raw.replace(/\s*(?:—|–|-)\s*(?:optional\s+)?back[- ]off\s*$/i,'')}
  else if(/(?:—|–|-)\s*(?:top\s+)?single\s*$/i.test(raw)||/^build to/i.test(prescription)){role='top';base=raw.replace(/\s*(?:—|–|-)\s*(?:top\s+)?single\s*$/i,'')}
  if(h.percent!=null&&c[h.percent]?.f)issue('error','UNSUPPORTED_PERCENT_FORMULA',src,'Percentage cell contains a formula requiring review');
  let load={kind:'none'},rawLoad=v('load'),pct=percent(v('percent')),formula=c[h.load]?.f,cache=num(rawLoad);
  if(h.percent!=null&&str(v('percent'))!==''||formula){
   let ref=null,round=null,match=/^=?ROUND\(\s*(?:'((?:[^']|'')+)'|([\w .-]+))!\$?([A-Z]+)\$?(\d+)\s*\*\s*\$?([A-Z]+)\$?(\d+)\s*\/\s*(\d+(?:\.\d+)?)\s*,\s*0\s*\)\s*\*\s*(\d+(?:\.\d+)?)$/i.exec(str(formula));
   if(match&&+match[7]===+match[8]&&match[5].toUpperCase()===col(h.percent+1)&&+match[6]===r){ref=refByCell.get(norm((match[1]||match[2]).replace(/''/g,"'"))+'!'+match[3].toUpperCase()+match[4]);round=+match[7]}
   else if(formula)issue('error','UNSUPPORTED_FORMULA',src,'Formula is not a supported percentage calculation');
   if(!ref&&str(v('ref')))ref=out.refs.find(x=>norm(x.label)===norm(v('ref'))||x.key===slug(v('ref')));
   if(!ref)issue('error','MISSING_REFERENCE',src,'Percentage target requires a confirmed lift reference');
   if(pct==null||pct<0||pct>1.5)issue('error','PERCENT_RANGE',src,'Percentage must be an explicit fraction or percentage, from 0 to 150%');
   const calculated=ref&&pct!=null&&pct>=0&&pct<=1.5?(round&&round>0?Math.round(ref.value*pct/round)*round:ref.value*pct):null;
   if(calculated!=null&&cache!=null&&Math.abs(calculated-cache)>1e-7)issue('warn','CACHE_MISMATCH',src,'Calculated load differs from saved value; review before saving');
   load={kind:'percent',pct,ref:ref?.key??null,refValue:ref?.value??null,round,value:calculated,unit:out.program.unit,cached:cache};
  }else if(str(rawLoad)){
   const t=norm(rawLoad),rr=/^(\d+(?:\.\d+)?\s*-\s*\d+(?:\.\d+)?)(?:\s*(?:lb|lbs|start|lb start))?$/.exec(t);
   if(/^(bw|body ?weight)$/.test(t))load={kind:'bodyweight'};
   else if(/^(select|choose|as needed|self.select)$/.test(t))load={kind:'select'};
   else if(rr){const a=range(rr[1]);if(a.hi<a.lo)issue('error','LOAD_RANGE',src,'Load range reversed');load={kind:'range',...a,unit:out.program.unit}}
   else if(cache!=null&&cache>=0)load={kind:'fixed',value:cache,unit:out.program.unit};
   else {issue('error','UNPARSED_LOAD',src,'Unrecognized target load');load={kind:'none',raw:str(rawLoad)}}
  }
  let effort=null,ev=str(v('effort'));if(ev){let kind=/rir/i.test(ev)||norm(value(c._headerEffort))==='rir'?'RIR':'RPE',x=range(ev.replace(/RPE|RIR|cap/gi,'').trim());if(!x||x.hi<x.lo||kind==='RPE'&&x.hi>10)issue('error','EFFORT',src,'Unrecognized effort prescription');else effort={kind,...x}}
  let rest=null;if(str(v('rest'))){rest=parseRest(v('rest'));if(!rest||rest.hi<rest.lo)issue('error','REST',src,'Unrecognized rest period')}
  for(const i of h.actual)if(str(value(c[i])))out.ignored.push({src:loc(i),why:'logged result, not a prescription'});
  d.rows.push({id:'r'+(++seq),src,name:{raw,base},role,optional,group:str(v('group'))||null,sets:p?.sets??null,reps:p?.reps??null,prescriptionRaw:prescription,load,effort,rest,tempo:str(v('tempo')),note:str(v('note')),raw:{load:rawLoad??null,formula:formula??null,effort:ev,rest:str(v('rest'))}});
 }
 for(const s of sheets){
  let w=null,d=null,h=null,optional=false,recognized=false;
  const sheetWeek=/^week\s*(\d+)\s*(?:[·:—–-]\s*)?(.*)$/i.exec(s.name);if(sheetWeek)w=week(+sheetWeek[1],sheetWeek[2],s.name);
  for(const [r,c] of s.rows){let vals=c.map(value),a=str(vals[0]),src=source(s,r,0),m;
   if((m=/^week\s*(\d+)\s*(?:[·:—–-]\s*)?(.*)$/i.exec(a))&&!str(vals[1])){if(weeks.has(+m[1])&&(w?.n!==+m[1]||w.days.length))issue('error','DUPLICATE_WEEK',src,'Repeated explicit week section; review structure');w=week(+m[1],m[2],src);d=null;h=null;optional=false;continue}
   if(/^optional (?:fourth|4th|extra) day\b/i.test(a)&&!str(vals[1])){w=null;d=day(null,a,src,true);optional=true;h=null;continue}
   if((m=/^(monday|tuesday|wednesday|thursday|friday|saturday|sunday|day\s*\d+|workout\s*\d+)(?:\s*[·:—–-]\s*.*)?$/i.exec(a))&&!str(vals[1])){
    if(!w&&!optional)w=week(1,'',src);if(w){const dm=/\s*·?\s*date:\s*(.*)$/i.exec(a),dr=dm?dm[1].trim():null;if(dr&&!/^_+$/.test(dr))issue('warn','DATE_UNRESOLVED',src,'Date is incomplete or ambiguous; no calendar date inferred');d=day(w,dm?a.slice(0,dm.index).trim():a,src,false,dr&&!/^_+$/.test(dr)?dr:null,true)}h=null;continue
   }
   const nh=header(vals);if(nh){h=nh;recognized=true;if(h.load!=null&&/kg/i.test(str(vals[h.load]))){out.program.unit='kg';explicitUnit=true}else if(h.load!=null&&/\blbs?\b/i.test(str(vals[h.load])))explicitUnit=true;h.effortHeader=str(vals[h.effort]);continue}
   if(!h)continue;if(!str(vals[h.exercise])){if([h.sets,h.reps,h.prescription,h.load,h.percent].some(i=>i!=null&&str(vals[i])))issue('error','EXERCISE_MISSING',src,'Prescription data without an exercise name');continue;}
   if(h.week!=null){let raw=vals[h.week],n=num(raw)??num(str(raw).replace(/^week\s*/i,''));let prior=w;w=week(n,str(vals[h.phase]),src);if(w!==prior)d=null}
   if(h.day!=null&&w){let dn=str(vals[h.day]);if(!dn){issue('error','DAY_MISSING',src,'Workout name required');continue}d=day(w,dn,src,false,str(vals[h.date])||null)}
   if(!d){if(!w)w=week(1,'',src);if(w)d=day(w,'Day 1',src)}if(!d)continue;
   c._headerEffort={v:h.effortHeader};buildRow(s,r,c,h,d,w);
  }
  if(!recognized&&!/start here|guidance|instructions|overview|reference/i.test(s.name))issue('warn','SHEET_UNRECOGNIZED',s.name,'No exercise headers recognized');
 }
 out.weeks=[...weeks.values()].sort((a,b)=>a.n-b.n);
 if(!out.program.name)out.program.name=str(grid.file).replace(/\.[^.]+$/,'')||'Imported program';
 for(const w of out.weeks)for(const d of w.days)if(!d.rows.length)issue('error','EMPTY_DAY',d.src,'Workout has no recognized prescriptions');
 if(!out.weeks.length||!out.weeks.some(w=>w.days.some(d=>d.rows.length)))issue('error','NO_WORKOUTS','','No scheduled exercise prescriptions recognized');
 if(out.program.unit!=='lb')issue('error','UNSUPPORTED_UNIT','','Trainer Log currently supports pounds only; explicit conversion required');
 if(!explicitUnit&&out.program.unit==='lb')issue('warn','UNIT_ASSUMED','','Confirm pounds before saving');
 return out;
 }catch(e){issue('error','INVALID_GRID','','Unable to interpret malformed grid');return out}
}

// Preview only: never mutates a program, assignment, or completed session.
export function previewReferenceChange(program, key, newValue){
 if(!Number.isFinite(newValue)||newValue<=0)throw new RangeError('Reference must be positive');
 const ref=program.refs.find(r=>r.key===key);if(!ref)throw new RangeError('Unknown reference');
 const changes=[];
 const days=[...program.weeks.flatMap(w=>w.days.map(d=>({week:w.n,day:d}))),...(program.optionalDays||[]).map(d=>({week:null,day:d}))];
 for(const {week,day} of days)for(const r of day.rows){const l=r.load;if(l.kind!=='percent'||l.ref!==key)continue;
 if(!Number.isFinite(l.pct)||l.pct<0||l.pct>1.5||l.round!=null&&(!Number.isFinite(l.round)||l.round<=0))throw new RangeError('Invalid stored percentage');
 const raw=newValue*l.pct;changes.push({week,day:day.key,rowId:r.id,previous:l.value,value:l.round?Math.round(raw/l.round)*l.round:raw,refValue:newValue});}
 return {ref:key,previous:ref.value,newValue,changes};
}
