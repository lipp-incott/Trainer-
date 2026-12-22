// Browser-side XLSX/CSV reader, no external requests/dependencies.
// Only reads ZIP entries required for workbook data, with decompression bounds.
const MAX_FILE=20*1024*1024, MAX_ENTRY=24*1024*1024, MAX_TOTAL=64*1024*1024, MAX_CELLS=200000;
const utf8=new TextDecoder('utf-8',{fatal:true});
const fail=m=>{throw new Error(m)};
function zip(bytes){
 if(bytes.length>MAX_FILE||bytes.length<22)fail('Unsupported workbook size');
 const v=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength),u16=i=>v.getUint16(i,true),u32=i=>v.getUint32(i,true);
 let end=-1;
 for(let i=bytes.length-22;i>=Math.max(0,bytes.length-65557);i--)if(u32(i)===0x06054b50&&i+22+u16(i+20)===bytes.length){end=i;break}
 if(end<0)fail('Invalid ZIP directory');
 if(u16(end+4)||u16(end+6)||u16(end+8)!==u16(end+10))fail('Multi-disk ZIP unsupported');
 const count=u16(end+10),size=u32(end+12),start=u32(end+16);if(count>2048||start+size>end)fail('Invalid ZIP directory bounds');
 const entries=new Map();let p=start,total=0;
 for(let n=0;n<count;n++){
  if(p+46>start+size||u32(p)!==0x02014b50)fail('Invalid ZIP entry');
  const flags=u16(p+8),method=u16(p+10),compressed=u32(p+20),expanded=u32(p+24),nl=u16(p+28),el=u16(p+30),cl=u16(p+32),offset=u32(p+42),next=p+46+nl+el+cl;
  if(next>start+size||flags&1||expanded>MAX_ENTRY||(total+=expanded)>MAX_TOTAL||offset+30>start)fail('Unsafe ZIP entry');
  const name=utf8.decode(bytes.subarray(p+46,p+46+nl));if(entries.has(name)||name.startsWith('/')||name.split('/').includes('..')||name.includes('\\'))fail('Invalid ZIP path');
  entries.set(name,{method,compressed,expanded,offset,flags,crc:u32(p+16)});p=next;
 }
 const crcTable=Array.from({length:256},(_,n)=>{for(let j=0;j<8;j++)n=n&1?0xedb88320^(n>>>1):n>>>1;return n>>>0});
 const crc32=data=>{let c=0xffffffff;for(const b of data)c=crcTable[(c^b)&255]^(c>>>8);return (c^0xffffffff)>>>0};
 return {has:name=>entries.has(name),async get(name){
  const e=entries.get(name);if(!e)fail('Missing workbook entry: '+name);
  let q=e.offset;if(u32(q)!==0x04034b50||u16(q+8)!==e.method)fail('Invalid local entry');
  const data=q+30+u16(q+26)+u16(q+28);if(data+e.compressed>start)fail('Invalid compressed bounds');
  const raw=bytes.subarray(data,data+e.compressed);let result;
  if(e.method===0)result=raw;else if(e.method===8){
   if(typeof DecompressionStream==='undefined')fail('Browser does not support workbook decompression');
   const rd=new Blob([raw]).stream().pipeThrough(new DecompressionStream('deflate-raw')).getReader();let chunks=[],len=0;
   try{while(true){const {done,value}=await rd.read();if(done)break;len+=value.length;if(len>e.expanded||len>MAX_ENTRY){await rd.cancel();fail('Decompression size exceeded')}chunks.push(value)}}finally{rd.releaseLock()}
   result=new Uint8Array(len);let at=0;for(const c of chunks){result.set(c,at);at+=c.length}
  }else fail('Unsupported ZIP compression');
  if(result.length!==e.expanded||crc32(result)!==e.crc)fail('Workbook entry integrity check failed');
  return result;
 }};
}
function xml(bytes){
 const text=utf8.decode(bytes);if(/<!DOCTYPE|<!ENTITY/i.test(text))fail('Unsafe XML declaration');
 const doc=new DOMParser().parseFromString(text,'application/xml');
 if(doc.getElementsByTagName('parsererror').length)fail('Invalid XML');return doc;
}
const all=(n,local)=>Array.from(n.getElementsByTagNameNS('*',local));
const children=(n,local)=>Array.from(n.children||[]).filter(x=>x.localName===local);
const first=(n,local)=>children(n,local)[0];
const texts=n=>all(n,'t').filter(x=>x.parentElement?.localName!=='rPh').map(x=>x.textContent).join('');
function resolve(path){if(!path||path.includes('\\')||/^[a-z]+:/i.test(path))fail('Invalid relationship');let parts=(path.startsWith('/')?path.slice(1):'xl/'+path).split('/'),out=[];for(const x of parts){if(x==='..'){if(!out.length)fail('Invalid relationship path');out.pop()}else if(x&&x!=='.')out.push(x)}return out.join('/')}
async function xlsx(bytes,file){
 const z=zip(bytes),get=async p=>xml(await z.get(p)),work=await get('xl/workbook.xml'),rels=await get('xl/_rels/workbook.xml.rels');
 const links=new Map();for(const el of all(rels,'Relationship'))if(el.getAttribute('TargetMode')!=='External')links.set(el.getAttribute('Id'),{path:resolve(el.getAttribute('Target')),type:el.getAttribute('Type')});
 const getType=type=>[...links.values()].find(x=>x.type.endsWith('/'+type))?.path;
 let shared=[],formats=new Map(),styleIds=[];
 const ss=getType('sharedStrings');if(ss)shared=all(await get(ss),'si').map(texts);
 const st=getType('styles');if(st){const x=await get(st);for(const n of all(x,'numFmt'))formats.set(+n.getAttribute('numFmtId'),n.getAttribute('formatCode'));const xf=all(x,'cellXfs')[0];if(xf)styleIds=children(xf,'xf').map(n=>+n.getAttribute('numFmtId'))}
 const sheets=[];let count=0;for(const info of all(work,'sheet')){
  if(sheets.length>=128)fail('Too many worksheets');
  const id=info.getAttributeNS('http://schemas.openxmlformats.org/officeDocument/2006/relationships','id')||info.getAttribute('r:id');
  const rel=links.get(id);if(!rel||!rel.type.endsWith('/worksheet'))fail('Unsupported worksheet relationship');
  const d=await get(rel.path),cells=Object.create(null),merges=all(d,'mergeCell').map(n=>n.getAttribute('ref'));
  for(const c of all(d,'c')){
   if(++count>MAX_CELLS)fail('Too many spreadsheet cells');
   const a=c.getAttribute('r');if(!/^[A-Z]{1,3}[1-9]\d{0,6}$/.test(a||'')||Object.hasOwn(cells,a))fail('Invalid or duplicate cell address');
   let type=c.getAttribute('t')||'n',f=first(c,'f'),v=first(c,'v')?.textContent??null,nf=styleIds[+c.getAttribute('s')||0]??0,format=formats.get(nf)??(nf===9?'0%':nf===10?'0.00%':nf>=14&&nf<=22?'date/time':null);
   if(type==='inlineStr')v=texts(c);
   else if(type==='s'){if(v==null||!/^\d+$/.test(v)||+v>=shared.length)fail('Invalid shared string');v=shared[+v]}
   else if(type==='n'&&v!=null&&v!==''){v=Number(v);if(!Number.isFinite(v))fail('Invalid numeric cell')}
   else if(type==='b')v=v==='1';
   if(v!=null||f)cells[a]={v,f:f?'='+f.textContent:null,t:type,z:format};
  }
  sheets.push({name:info.getAttribute('name'),cells,merges});
 }
 return {file,sheets};
}
const column=n=>{let s='';while(n){n--;s=String.fromCharCode(65+n%26)+s;n=Math.floor(n/26)}return s};
export function parseCSV(text,file='program.csv'){
 if(typeof text!=='string'||text.length>MAX_FILE)fail('Unsupported CSV size');
 text=text.replace(/^\uFEFF/,'');let rows=[],row=[],field='',quoted=false,closed=false;
 const push=()=>{row.push(field);field='';closed=false;if(row.length>1024)fail('Too many columns')};
 const end=()=>{push();rows.push(row);row=[];if(rows.length>100000)fail('Too many rows')};
 for(let i=0;i<text.length;i++){const c=text[i];if(quoted){if(c==='"'){if(text[i+1]==='"'){field+='"';i++}else{quoted=false;closed=true}}else field+=c;continue}
 if(c==='"'){if(field||closed)fail('Invalid CSV quote');quoted=true}
 else if(c===',')push();else if(c==='\n'||c==='\r'){if(c==='\r'&&text[i+1]==='\n')i++;end()}
 else {if(closed)fail('Invalid CSV after closing quote');field+=c}}
 if(quoted)fail('Unterminated CSV quote');if(field||row.length||closed)end();
 const cells=Object.create(null);let count=0;for(let r=0;r<rows.length;r++)for(let i=0;i<rows[r].length;i++){if(++count>MAX_CELLS)fail('Too many CSV cells');if(rows[r][i]!=='')cells[column(i+1)+(r+1)]={v:rows[r][i],f:null,t:'str',z:null}}
 return {file,sheets:[{name:'CSV',cells,merges:[]}]};
}
export async function readProgramFile(file){
 if(!file||typeof file.arrayBuffer!=='function'||!Number.isFinite(file.size)||file.size>MAX_FILE)fail('Select a file no larger than 20 MB');
 const name=String(file.name||'');const bytes=new Uint8Array(await file.arrayBuffer());if(bytes.length>MAX_FILE)fail('File too large');
 if(/\.csv$/i.test(name))return parseCSV(utf8.decode(bytes),name);
 if(!/\.xlsx$/i.test(name))fail('Only .xlsx and .csv are supported');
 return xlsx(bytes,name);
}
