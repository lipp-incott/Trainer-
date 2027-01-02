"""Builds the review copy of the 3D demonstrations, for a phone: python3 tools/demo3d/build_review_copy.py OUTDIR
OUTDIR gets coach.html, client/client.html and what they need. The pages are the real app files with these differences: no connection to the cloud
(address replaced, requests answered in the page, other servers blocked except GitHub, where raw.githack.com sends the motion files from), made-up data, a label, all candidate motions switched on, and a list of them.
They stop on github.io, so they never share storage with the live app. Never publish them there, never merge them into main."""
import json,shutil,sys
from pathlib import Path
import embed
R=embed.ROOT;OUT=Path(sys.argv[1]).resolve();REV=json.dumps(embed.table(embed.C['motions']),ensure_ascii=False)
if OUT==R or not str(OUT).strip('/'):sys.exit('Choose a separate folder')
HEAD="""<meta http-equiv="Content-Security-Policy" content="connect-src 'self' data: blob: https://raw.githubusercontent.com; form-action 'none'"><meta name="robots" content="noindex">
<script>
if(/github\\.io$/.test(location.hostname)){document.write('<p>This review copy does not run on the live address.</p>');window.stop();throw new Error('stopped')}
window.TL_D3_REVIEW=%s;
(()=>{const real=window.fetch.bind(window),K='review_docs',J=(s,b)=>new Response(b===undefined?null:JSON.stringify(b),{status:s,headers:{'content-type':'application/json'}}),get=()=>{try{return JSON.parse(localStorage.getItem(K))||{}}catch(e){return{}}};
window.fetch=async(u,o)=>{u=String(u&&u.url||u);if(!u.startsWith('https://preview.invalid'))return real(u,o);const m=(o&&o.method)||'GET';
 if(u.includes('/rest/v1/tl_docs')){const q=new URL(u).searchParams,s=get(),eq=k=>(q.get(k)||'').replace(/^eq\\./,''),L=Object.values(s).filter(d=>['kind','id','updated_at'].every(k=>!q.get(k)||!/^eq\\./.test(q.get(k))||d[k]==eq(k)));
  if(m=='GET')return J(200,L);if(m=='DELETE'){L.forEach(d=>delete s[d.kind+'/'+d.id]);localStorage.setItem(K,JSON.stringify(s));return J(200,L)}
  const B=[].concat(JSON.parse(o.body)),out=m=='PATCH'?L.map(d=>Object.assign(d,B[0])):B.map(d=>s[d.kind+'/'+d.id]=Object.assign(s[d.kind+'/'+d.id]||{},d));localStorage.setItem(K,JSON.stringify(s));return J(m=='POST'?201:200,out)}
 if(u.includes('/rest/v1/client_links'))return J(200,[]);return J(404,{message:'Review copy: not connected'})};
%s})();
</script>
"""
LOGIN="""const b=x=>btoa(JSON.stringify(x)).replace(/=+$/,''),e=Date.now()+31536e7;if(!localStorage.getItem('tlc_sb')){localStorage.setItem('tlc_sb',JSON.stringify({at:'h.'+b({sub:'preview',exp:Math.round(e/1000)})+'.s',rt:'r',exp:e,uid:'preview',email:'you@example.com'}));localStorage.setItem('tlc_link',JSON.stringify({id:'S1',coach:false,name:'Preview'}))}
"""
TAIL="""
<button id="d3rl" style="position:fixed;left:50%%;transform:translateX(-50%%);top:calc(env(safe-area-inset-top) + 2px);z-index:30;background:#f5c542;color:#111;font:700 12px/1 system-ui;padding:0 12px;min-height:36px;border-radius:9px" onclick="d3Rev()">3D REVIEW LIST</button>
<script>
const D3ALL=window.TL_D3_REVIEW;window.TL_D3_REVIEW=undefined;/* it starts as it would be released */
function d3RevM(all){window.TL_D3_REVIEW=all?D3ALL:undefined;R();shR()}
function d3RevGo(k){while(SH.length)shClose();const c=db.clients.find(x=>x.sessions.some(s=>s.id=='rv1'));if(k=='w'){go('client',c.id);AXP.delete('rv1');view.tab=NT(c)?'train':'workout';R()}else if(k=='l')go('lib');else pgOpen('p',db.tpl.findIndex(t=>t.id=='rvp'))}
function d3Rev(){sheet('3D review list',()=>{const all=!!window.TL_D3_REVIEW;return'<p class="m">It starts as it would be released: the approved movements, and only the approved mistakes.</p><div class="seg" style="margin:0 0 6px"><button class="'+(all?'':'on')+'" onclick="d3RevM(0)">As it would be released</button><button class="'+(all?'on':'')+'" onclick="d3RevM(1)">All candidates</button></div><p class="m">Then tap a thumbnail with the cube mark in one of these screens:</p><div class="mlist"><button type="button" data-k="w" onclick="d3RevGo(this.dataset.k)">Workout in progress</button><button type="button" data-k="l" onclick="d3RevGo(this.dataset.k)">Exercise Library</button><button type="button" data-k="p" onclick="d3RevGo(this.dataset.k)">Program Builder</button></div>'+(all?'<p class="m">Or open a movement directly:</p><div class="mlist">'+Object.entries(D3ALL).flatMap(([n,x])=>Object.keys(x.v).map(v=>'<button type="button" data-n="'+esc(n)+'" data-v="'+esc(v)+'" onclick="d3Open(this.dataset.n,this.dataset.v)">'+esc(exN(n))+(v?' · '+esc(vLab(n,v)):'')+'</button>')).join('')+'</div>':'')})}
setTimeout(()=>{const own=%s,D=n=>{const d=new Date();d.setDate(d.getDate()-n);return ymd(d)},X=(n,w,v)=>({n,s:'2',r:'5',w:String(w),rpe:'',note:'',...(v?{v}:{}),sl:[{r:'5',w:String(w),d:false},{r:'5',w:String(w),d:false}]});
 let c=own?ensureOwn():db.clients.find(x=>x.id=='pv1');if(!c){c={id:'pv1',name:'Preview Client',sessions:[],bw:[],ap:[]};db.clients.push(c)}
 if(!c.sessions.some(s=>s.id=='rv1'))c.sessions.push({id:'rv1',date:td(),name:'3D review',ex:[X('Bench Press',95,'close-grip'),X('Deadlift',135),X('Lat Pulldown',90,'neutral'),X('Barbell Curl',45),X('Leg Press',200)]});
 if(!db.tpl.some(t=>t.id=='rvp')){const P=(n,v)=>({id:uid(),n,...(v?{v}:{}),s:'3',r:'5',w:'100',rest:'',tp:'',note:'',wu:''});db.tpl.push({id:'rvp',name:'3D preview program',ex:[],days:[{id:'rvd1',name:'Day 1',ex:[P('Deadlift'),P('Deadlift','paused'),P('Bench Press'),P('Lat Pulldown','close'),P('Leg Press')]},{id:'rvd2',name:'Day 2',ex:[P('Squat'),P('Pendlay Row'),P('Barbell Curl')]}]})}
 prefSave();sv();R();d3Rev()},%d);
</script>
"""
def make(src,dst,login,own,wait):
    s=(R/src).read_text(encoding='utf-8');a='https://clcgjcjitukirxtwhpay.supabase.co';assert s.count(a)==1
    s=s.replace(a,'https://preview.invalid').replace("location.replace('index.html')","location.reload()");assert 'supabase.co' not in s,'live address left'
    i=s.index('<meta name="viewport"');j=s.index('>',i)+1;s=s[:j]+HEAD%(REV.replace('<','\\u003c'),login)+s[j:]
    (OUT/dst).parent.mkdir(parents=True,exist_ok=True);(OUT/dst).write_text(s+TAIL%(own,wait),encoding='utf-8')
make('index.html','coach.html','','false',900);make('client/app.html','client/client.html',LOGIN,'true',2500)
print('built in',OUT,'(needs media/, ex/ and gv/ beside it)')
