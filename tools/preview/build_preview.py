"""Builds the two preview pages of the exercise search: python3 tools/preview/build_preview.py
The pages are the real app files with three differences: no connection to the cloud (address replaced, requests answered in the page, and a content policy
that blocks every other server), made-up data, and a PREVIEW label. They stop on github.io, so they can never share storage with the live app. Never publish them there."""
import re
from pathlib import Path
R=Path(__file__).resolve().parents[2]
HEAD="""<meta http-equiv="Content-Security-Policy" content="connect-src 'self' data: blob:; form-action 'none'"><meta name="robots" content="noindex">
<script>
if(/github\\.io$/.test(location.hostname)){document.write('<p>This preview does not run on the live address.</p>');window.stop();throw new Error('preview stopped')}
(()=>{const real=window.fetch.bind(window),K='preview_docs',J=(s,b)=>new Response(b===undefined?null:JSON.stringify(b),{status:s,headers:{'content-type':'application/json'}}),get=()=>{try{return JSON.parse(localStorage.getItem(K))||{}}catch(e){return{}}};
window.fetch=async(u,o)=>{u=String(u&&u.url||u);if(!u.startsWith('https://preview.invalid'))return real(u,o);const m=(o&&o.method)||'GET';
 if(u.includes('/rest/v1/tl_docs')){const q=new URL(u).searchParams,s=get(),eq=k=>(q.get(k)||'').replace(/^eq\\./,''),L=Object.values(s).filter(d=>['kind','id','updated_at'].every(k=>!q.get(k)||!/^eq\\./.test(q.get(k))||d[k]==eq(k)));
  if(m=='GET')return J(200,L);if(m=='DELETE'){L.forEach(d=>delete s[d.kind+'/'+d.id]);localStorage.setItem(K,JSON.stringify(s));return J(200,L)}
  const B=[].concat(JSON.parse(o.body)),out=m=='PATCH'?L.map(d=>Object.assign(d,B[0])):B.map(d=>s[d.kind+'/'+d.id]=Object.assign(s[d.kind+'/'+d.id]||{},d));localStorage.setItem(K,JSON.stringify(s));return J(m=='POST'?201:200,out)}
 if(u.includes('/rest/v1/client_links'))return J(200,[]);
 return J(404,{message:'Preview: not connected'})};
%s})();
</script>
"""
LOGIN="""const b=x=>btoa(JSON.stringify(x)).replace(/=+$/,''),e=Date.now()+31536e7;if(!localStorage.getItem('tlc_sb')){localStorage.setItem('tlc_sb',JSON.stringify({at:'h.'+b({sub:'preview',exp:Math.round(e/1000)})+'.s',rt:'r',exp:e,uid:'preview',email:'you@example.com'}));localStorage.setItem('tlc_link',JSON.stringify({id:'S1',coach:false,name:'Preview'}))}
"""
TAIL="""
<div style="position:fixed;left:8px;top:calc(env(safe-area-inset-top) + 2px);z-index:9999;pointer-events:none;background:#f5c542;color:#111;font:700 10px/16px system-ui;padding:0 6px;border-radius:5px">PREVIEW 1.4.9</div>
<script>
setTimeout(()=>{const D=n=>{const d=new Date();d.setDate(d.getDate()-n);return ymd(d)},X=(n,w)=>({n,s:'2',r:'5',w:String(w),rpe:'',note:'',sl:[{r:'5',w:String(w),d:true},{r:'5',w:String(w),d:true}]}),own=%s;
 let c=own?ensureOwn():db.clients.find(x=>x.id=='pv1');if(!c){c={id:'pv1',name:'Preview Client',sessions:[],bw:[],ap:[]};db.clients.push(c)}
 if(!c.sessions.some(s=>s.id=='h1'))c.sessions.push({id:'h1',date:D(20),fin:1,ex:[X('Bench Press',90),X('Dumbbell Shoulder Press',35),X('Leg Press',200),X('Lat Pulldown',110)]},{id:'h2',date:D(5),fin:1,ex:[X('Bench Press',95),X('Lateral Raise',15),X('Leg Press',210)]});
 let s=c.sessions.find(x=>x.date==td()&&!x.fin);if(!s){s={id:'now'+Date.now(),date:td(),name:'Push day',ex:[{n:'Bench Press',s:'2',r:'5',w:'95',rpe:'',note:'',sl:[{r:'5',w:'95',d:false},{r:'5',w:'95',d:false}]}]};c.sessions.push(s)}
 if(!(pref.fav||[]).length)pref.fav=['Leg Press'];prefSave();sv();go('client',c.id);axResume(c.id);R();setTimeout(()=>pickS(s.id),300)},%d);
</script>
"""
def make(src,dst,login,own,wait):
    s=(R/src).read_text(encoding='utf-8');a='https://clcgjcjitukirxtwhpay.supabase.co';assert s.count(a)==1
    s=s.replace(a,'https://preview.invalid').replace("location.replace('index.html')","location.reload()");assert 'supabase.co' not in s,'live address left'
    i=s.index('<meta name="viewport"');j=s.index('>',i)+1;s=s[:j]+HEAD%login+s[j:]
    (R/dst).write_text(s+TAIL%(own,wait),encoding='utf-8')
make('index.html','preview-1.4.9-coach.html','','false',800)
make('client/app.html','client/preview-1.4.9-client.html',LOGIN,'true',2500)
print('built')
