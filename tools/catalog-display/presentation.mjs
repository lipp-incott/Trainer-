export function normalizedText(value){return String(value??"").toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g,"").replace(/[^a-z0-9]+/g," ").trim();}

export function createCatalogDisplay(entries){
 const ids=new Map(),labels=new Map(),legacy=new Map();
 for(const entry of entries){
  if(!entry.id||!entry.name||!entry.display||ids.has(entry.id))throw new Error("Invalid or duplicate catalog ID");
  const copy=Object.freeze({...entry});ids.set(copy.id,copy);
  for(const [map,name] of [[labels,copy.display],[legacy,copy.name]]){const k=normalizedText(name);if(!map.has(k))map.set(k,new Set());map.get(k).add(copy.id);}
 }
 const byLabel=(name)=>{const k=normalizedText(name);const candidates=new Set([...(labels.get(k)||[]),...(legacy.get(k)||[])]);return candidates.size===1?ids.get([...candidates][0]):null;};
 return Object.freeze({
  displayName(id,fallback=""){return ids.get(id)?.display??fallback},
  lookupLabel(name){return byLabel(name)},
  get(id){return ids.get(id)??null},
  matches(id,query){const e=ids.get(id);if(!e)return false;const text=normalizedText(e.name+" "+e.display);return normalizedText(query).split(" ").every(t=>text.includes(t))},
  size:ids.size
 });
}

export function workoutDisplay(day,index,{imported=false}={}){
 const source=String(day?.name??"").trim();
 if(!imported)return {title:source||"Day "+(index+1),subtitle:""};
 const pieces=source.split(/\s*[·|]\s*/).map(s=>s.trim()).filter(Boolean);
 const rest=pieces.filter(s=>! /^(monday|tuesday|wednesday|thursday|friday|saturday|sunday|mon|tue|wed|thu|fri|sat|sun|day\s*\d+|coached|coach|independent|date\s*:.*)$/i.test(s));
 return {title:"Day "+(index+1),subtitle:rest.join(" · ")};
}

export function exactWeekSummary(weeks,selected,finishedKeys){
 const done=new Set(finishedKeys||[]);
 const all=weeks.flatMap(w=>w.days.filter(d=>Array.isArray(d.rows)&&d.rows.length).map(d=>({week:w.n,key:d.key})));
 const current=weeks.find(w=>w.n===selected);
 return {totalWeeks:weeks.length,totalWorkouts:all.length,completedWorkouts:all.filter(d=>done.has(d.week+"|"+d.key)).length,selectedWeek:current?.n??null,phase:current?.label??"",days:(current?.days??[]).filter(d=>Array.isArray(d.rows)&&d.rows.length)};
}
