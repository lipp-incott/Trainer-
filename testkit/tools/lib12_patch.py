"""Applies the Exercise Library 1.2 changes on top of the Library 1.1 app (baseline11/index.html -> app/index.html).
Every anchor must match exactly the expected number of times, otherwise nothing is written. Refuses to run on an already patched file.
Rerun:  cp baseline11/index.html app/index.html && python3 tools/lib12_patch.py && python3 tests/build_client_app.py"""
import json,sys,re
from pathlib import Path
R=Path(__file__).resolve().parent.parent
P=R/'app'/'index.html'
s=P.read_text()
if 'Library 1.2: variations' in s:sys.exit('already patched')
def rep(old,new,n=1):
    global s
    c=s.count(old)
    if c==0:   # the app source has line breaks where a single space is written here
        rx=re.compile(re.escape(old).replace('\\ ','[ \\n]'))
        c=len(rx.findall(s));assert c==n,'anchor matched %d times (expected %d): %s'%(c,n,old[:90])
        s=rx.sub(lambda m:new,s);return
    assert c==n,'anchor matched %d times (expected %d): %s'%(c,n,old[:90])
    s=s.replace(old,new)
def between(a,b,new,incl_b=False):
    global s
    i=s.find(a);assert i>=0 and s.count(a)==1,'start anchor: '+a[:60]
    j=s.find(b,i);assert j>=0,'end anchor: '+b[:60]
    s=s[:i]+new+(s[j:] if not incl_b else s[j+len(b):])
# 1. catalog
i=s.find('const EXCAT=/*EXCAT*/');j=s.find('\n',i);assert s[j-1]==';'
cat=json.load(open(R/'data'/'exercise-catalog-1.2.json'))
s=s[:i]+'const EXCAT=/*EXCAT*/'+json.dumps(cat,ensure_ascii=False,separators=(',',':'))+';'+s[j:]
# 2. search finds alias names
rep("x.aliases.some(a=>a.includes(q)))m[x.name]={n:x.name,u:0,c:new Set}})}","x.aliases.some(a=>a.includes(q)))m[x.name]={n:x.name,u:0,c:new Set}});Object.keys(EXAL).forEach(k=>{if(!exAlHit(EXAL[k].to,q)||!(k.includes(q)||k.includes(exKey(q))))return;const to=EXAL[k].to;if(!(to in m)&&!ks.has(exKey(to)))m[to]={n:to,u:exUse(to),c:new Set}})}")
# 2b. a definition the library lacks gets its own row even when an old name-map key pointed at another entry
rep("CATA.forEach(x=>{const k=x.name.toLowerCase();if(k in XM)return;XM[k]=LX.length;","CATA.forEach(x=>{const k=x.name.toLowerCase();if(k in XM&&LX[XM[k]]&&LX[XM[k]][0].toLowerCase()===k)return;XM[k]=LX.length;")
# 2c. the add-exercise picker also finds an entry by one of its aliases
rep("let L=PD.filter(x=>x.n.toLowerCase().includes(q)),","let L=PD.filter(x=>x.n.toLowerCase().includes(q)||exAlHit(x.n,q)),") if False else rep("let L=PD.filter(x=>x.n.toLowerCase().includes(q));","let L=PD.filter(x=>x.n.toLowerCase().includes(q)||exAlHit(x.n,q));")
# 2d. entries that now carry an old addition's name as an alias stay offered in the picker
rep("m[x.name]=0;ks.add(k)}})}","m[x.name]=0;ks.add(k)}});(EXCAT.aliases||[]).forEach(a=>{const k=exKey(a.to);if(!ks.has(k)&&!A.has(a.to)){m[a.to]=0;ks.add(k)}})}")
# 3. title-casing keeps apostrophes
rep("function exT(n){return n.replace(/\\b\\w/g,c=>c.toUpperCase())}","function exT(n){return n.replace(/(^|[\\s(\\-])\\w/g,c=>c.toUpperCase())}")
# 4. migration sheet: variation shown, unused held rows hidden
rep("const L=exMigCur(),PL=exPlan(EXSEL),R0=PL.rows,sel=","const L=exMigCur(),PL=exPlan(EXSEL),R0=PL.rows.filter(r=>r.src.length||r.done||r.status!='hold'),sel=")
rep("→ ${esc(r.tgt)}</b>","→ ${esc(r.tgt)}${r.v?' · '+esc(vLab(r.tgt,r.v)||r.v):''}</b>")
# 5. stamped apply
rep("P.forEach(r=>r.src.forEach(n=>{if(n!==r.tgt)map[n]=r.tgt}));","P.forEach(r=>r.src.forEach(n=>{if(n!==r.tgt)map[n]=r.tgt}));const mv={};P.forEach(r=>{if(r.v)r.src.forEach(n=>{mv[n]=r.v})});")
rep("{const t=map[e.n];if(t){L.s.push([c.id,s.id,j,e.n,t]);e.n=t}}","{const t=map[e.n];if(t){const mg=exStamp(L),vs=(!e.v&&mv[e.n])||'';L.s.push([c.id,s.id,j,e.n,t,mg,vs]);e.n=t;e.mg=mg;if(vs)e.v=vs}}")
rep("exRoots((e,p)=>{const t=map[e.n];if(t){L.t.push([p,e.n,t]);e.n=t}});","exRoots((e,p)=>{const t=map[e.n];if(t){const mg=exStamp(L),vs=(!e.v&&mv[e.n])||'';L.t.push([p,e.n,t,mg,vs]);e.n=t;e.mg=mg;if(vs)e.v=vs}});")
# 6. remove the 1.1 versions that engine12 replaces
between("function applyAlias(){","{const _d=clgDo;","")
between("function exMigUndo(){","const exPl=","")
ENG=(R/'tools'/'engine12.js').read_text()
i=s.find("function exMigRb(){");assert i>=0 and s.count("function exMigRb(){")==1
j=s.find("\n",i);s=s[:i]+ENG.strip()+s[j:]
# 7. PRs, prior sessions, series: per variation
rep("function prEx(c,s,n){const cur=s.ex.filter(e=>e.n==n).flatMap(prSets);","function prEx(c,s,n,v){const cur=s.ex.filter(e=>e.n==n&&vm(e,v)).flatMap(prSets);")
rep("flatMap(x=>x.ex.filter(e=>e.n==n).flatMap(prSets));if(!pri.length)","flatMap(x=>x.ex.filter(e=>e.n==n&&vm(e,v)).flatMap(prSets));if(!pri.length)")
rep("isPR=(c,s,e)=>prEx(c,s,e.n).some(","isPR=(c,s,e)=>prEx(c,s,e.n,e.v||'').some(")
rep("prior=(c,s,n)=>c.sessions.filter(x=>x.date<s.date).flatMap(x=>x.ex.filter(e=>e.n==n).map(","prior=(c,s,n,v)=>c.sessions.filter(x=>x.date<s.date).flatMap(x=>x.ex.filter(e=>e.n==n&&vm(e,v)).map(")
rep("const p=prior(c,s,e.n).at(-1);","const p=prior(c,s,e.n,e.v||'').at(-1);")
between("function sPRs(c,s){","function prevS(","function sPRs(c,s){const o=[];[...new Set(s.ex.map(e=>e.n+'\\u0001'+(e.v||'')))].forEach(k=>{const[n,v]=k.split('\\u0001');prEx(c,s,n,v).forEach(p=>{if(p.k!='first')o.push(v?{n,v,...p}:{n,...p})})});return o} ")
rep("pr=prEx(c,s,e.n),isf=","pr=prEx(c,s,e.n,e.v||''),isf=")
rep("pe=pv&&pv.ex.find(x=>x.n==e.n),","pe=pv&&pv.ex.find(x=>x.n==e.n&&(x.v||'')==(e.v||'')),")
rep('<div class="smx"><div class="row" style="margin:0;align-items:flex-start"><b style="flex:1">${esc(e.n)}</b>','<div class="smx"><div class="row" style="margin:0;align-items:flex-start"><b style="flex:1">${esc(e.n)}${vTag(e)}</b>')
between("function exSeries(c,n){","function exRec(","""function exSeries(c,k){const n=vsN(k),v=vsV(k),o=[];c.sessions.forEach(s=>{if(s.date>td()||!isDone(c,s))return;const S=s.ex.filter(e=>e.n==n&&vm(e,v)).flatMap(prSets);if(!S.length)return;const top=S.slice().sort((x,y)=>y.w-x.w||y.r-x.r)[0];o.push({d:s.date,id:s.id,top,e1:Math.max(...S.map(x=>e1(x.w,x.r))),vol:S.reduce((a,x)=>a+x.w*x.r,0),sets:S})});return o} function anEx(c){const m={},ns={};c.sessions.forEach(s=>{if(s.date>td()||!isDone(c,s))return;const seen=new Set;s.ex.forEach(e=>{if(!prSets(e).length)return;const k=vsK(e.n,e.v||'');if(seen.has(k))return;seen.add(k);m[k]=(m[k]||0)+1;(ns[e.n]=ns[e.n]||new Set).add(e.v||'')})});return Object.entries(m).map(([k,n])=>{const nm=vsN(k),v=vsV(k);return[k,n,v?nm+' · '+(vLab(nm,v)||v):ns[nm].size>1?nm+' · Unspecified':nm]}).sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0]))} """)
rep("const names=L.map(x=>x[0]),sn=names.includes(view.cx)?view.cx:names[0],ser=exSeries(c,sn),","const names=L.map(x=>x[0]),sk=names.includes(view.cx)?view.cx:names[0],sn=vsN(sk),sv_=vsV(sk),sl=(L.find(x=>x[0]==sk)||[])[2]||sn,ser=exSeries(c,sk),")
rep("pr=prAll(c).filter(p=>p.n==sn),","pr=prAll(c).filter(p=>p.n==sn&&(p.v||'')==sv_),")
rep("${L.map(([n,k])=>`<option value=\"${esc(n)}\" ${n==sn?'selected':''}>${esc(n)} · ${k} workout${k==1?'':'s'}</option>`).join('')}","${L.map(([n,k,lb])=>`<option value=\"${esc(n)}\" ${n==sk?'selected':''}>${esc(lb)} · ${k} workout${k==1?'':'s'}</option>`).join('')}")
rep("""onclick="exH('${c.id}',${q})">Full history for ${esc(sn)}</button>""","""onclick="exH('${c.id}',${q},'${sv_}')">Full history for ${esc(sl)}</button>""")
rep("L.slice(0,view.prx?99:8).map(([n])=>{const rc=exRec(exSeries(c,n)),q=JSON.stringify(n).replace(/\"/g,'&quot;');return`<div class=\"smr\" onclick=\"exH('${c.id}',${q})\" style=\"cursor:pointer\"><b>${esc(n)}</b>","L.slice(0,view.prx?99:8).map(([k,,lb])=>{const n=vsN(k),rc=exRec(exSeries(c,k)),q=JSON.stringify(n).replace(/\"/g,'&quot;');return`<div class=\"smr\" onclick=\"exH('${c.id}',${q},'${vsV(k)}')\" style=\"cursor:pointer\"><b>${esc(lb)}</b>")
rep("""<div class="smr"><div class="row" style="margin:0;justify-content:space-between"><b>${esc(p.n)}</b>""","""<div class="smr"><div class="row" style="margin:0;justify-content:space-between"><b>${esc(p.n)}${p.v?' · '+esc(vLab(p.n,p.v)||p.v):''}</b>""")
# 8. history screen
rep("function hRows(cid,n){","function hRows(cid,n,v){")
rep("s.ex.forEach(e=>{if(e.n==n){const S=hSets(e);","s.ex.forEach(e=>{if(e.n==n&&vm(e,v)){const S=hSets(e);")
rep("function hist(id,j){exH(C()?C().id:null,ES(id,j).n)}","function hist(id,j){exH(C()?C().id:null,ES(id,j).n,ES(id,j).v||'')}")
rep("function exH(cid,n){","function exH(cid,n,v){")
rep("HX={c:cid,n,m:isBB(n)?'e':'t'};","HX={c:cid,n,v,m:isBB(n)?'e':'t'};")
rep("function exHV(){const n=HX.n,cid=HX.c,R0=hRows(cid,n),who=","function exHV(){const n=HX.n,cid=HX.c,VS=hVars(cid,n);if(VS.length==1)HX.v=VS[0];else if(VS.length>1&&(HX.v===undefined||(HX.v!=='*'&&!VS.includes(HX.v))))HX.v='*';if(HX.v==='*')return exVarAll(cid,n,VS);const R0=hRows(cid,n,HX.v),who=")
rep("""<option value="" ${!cid?'selected':''}>All clients</option></select></div>\n${R0.length?""","""<option value="" ${!cid?'selected':''}>All clients</option></select></div>${VS.length>1?vTabs(VS,n):''}\n${R0.length?""")
rep("${pfExP(cid,n)}${pfRngH()}","${pfExP(cid,n,HX.v)}${pfRngH()}")
# 9. performance engine
rep("function pfExs(c,name){const key=pfKey(name),T=td(),out=[],ty=xtOf(name);let skipped=0,disp=name; if(ty!='w'&&ty!='bw')return{name,key,kind:null,mode:'',sess:[],skipped:0,tm:pfTm(c,key)};","function pfExs(c,name,v){const nk=pfKey(name),key=nk+(v?'~'+v:''),T=td(),out=[],ty=xtOf(name);let skipped=0,disp=name; if(ty!='w'&&ty!='bw')return{name,nl:name,v:v||'',key,kind:null,mode:'',sess:[],skipped:0,tm:pfTm(c,nk,v)};")
rep("const es=s.ex.filter(e=>pfKey(e.n)==key);","const es=s.ex.filter(e=>pfKey(e.n)==nk&&vm(e,v));")
rep("return{name:disp,key,kind,mode,sess:out,skipped,tm:pfTm(c,key)}","return{name:disp,nl:disp+(v?' ('+(vLab(disp,v)||v)+')':''),v:v||'',key,kind,mode,sess:out,skipped,tm:pfTm(c,nk,v)}")
rep("const pfTm=(c,key)=>(c.tm||[]).filter(m=>m&&m.w>0&&pfKey(pfAl(m.n))==key)","const pfTm=(c,key,v)=>(c.tm||[]).filter(m=>m&&m.w>0&&pfKey(pfAl(m.n))==key&&(v===undefined||(m.v||'')===(v||'')))")
rep("function pfTmAdd(cid,name,w,d,sid){","function pfTmAdd(cid,name,w,d,sid,vv){")
rep("pfKey(pfAl(m.n))==key&&m.w==w&&m.d==d))return false;c.tm=c.tm||[];c.tm.push({id:uid(),n:name,w,d,...(sid?{sid}:{})});","pfKey(pfAl(m.n))==key&&m.w==w&&m.d==d&&(m.v||'')===(vv||'')))return false;c.tm=c.tm||[];c.tm.push({id:uid(),n:name,w,d,...(sid?{sid}:{}),...(vv?{v:vv}:{})});")
rep("function pfTmNew(cid,name){const c=db.clients.find(x=>x.id==cid);if(!c||window.PMODE)return;const hs=pfSingle(pfExs(c,name));","function pfTmNew(cid,name,vv){const c=db.clients.find(x=>x.id==cid);if(!c||window.PMODE)return;const hs=pfSingle(pfExs(c,name,vv||''));")
rep("toast(pfTmAdd(c.id,name,w,td())?'Tested max recorded'","toast(pfTmAdd(c.id,name,w,td(),undefined,vv)?'Tested max recorded'")
rep("function pfTmMark(cid,name){const c=db.clients.find(x=>x.id==cid);if(!c||window.PMODE)return;const hs=pfSingle(pfExs(c,name));","function pfTmMark(cid,name,vv){const c=db.clients.find(x=>x.id==cid);if(!c||window.PMODE)return;const hs=pfSingle(pfExs(c,name,vv||''));")
rep("toast(pfTmAdd(c.id,name,hs.single,hs.d,hs.id)?","toast(pfTmAdd(c.id,name,hs.single,hs.d,hs.id,vv)?")
between("function pfAll(c){","/* consistency:","function pfAll(c){const seen={},ss=[];c.sessions.forEach(s=>s.ex.forEach(e=>{const nk=pfKey(e.n),k=nk+(e.v?'~'+e.v:'');if(nk&&!seen[k]&&e.sl&&e.sl.length){seen[k]=1;ss.push([e.n,e.v||''])}})); return ss.map(([n,v])=>{const X=pfExs(c,n,v),tr=pfTrend(X);return{X,tr,rec:pfRec(X,tr)}}).filter(o=>o.X.sess.length).sort((a,b)=>b.X.sess.length-a.X.sess.length||a.X.nl.localeCompare(b.X.nl))} ")
rep("add=(type,key,sev,title,text,sig,name)=>o.push({c,type,key,sev,title,text,sig,name});","add=(type,key,sev,title,text,sig,name,v)=>o.push({c,type,key,sev,title,text,sig,name,v});")
rep("X.name+': repeated declines',`${rec.text}`,tr.since,X.name)","X.nl+': repeated declines',`${rec.text}`,tr.since,X.name,X.v)")
rep("X.name+': no improvement',`Flat for ${tr.len} sessions since ${fmt(tr.since)}.`,tr.since,X.name)","X.nl+': no improvement',`Flat for ${tr.len} sessions since ${fmt(tr.since)}.`,tr.since,X.name,X.v)")
rep("X.name+': beating the targets','Exceeded the prescribed reps or weight in the last '+(S.length-q)+' sessions.',S[q].d,X.name)","X.nl+': beating the targets','Exceeded the prescribed reps or weight in the last '+(S.length-q)+' sessions.',S[q].d,X.name,X.v)")
rep("""go_=it.name?`exH('${it.c.id}',${q})`""","""go_=it.name?`exH('${it.c.id}',${q},${JSON.stringify(it.v||'').replace(/"/g,'&quot;')})`""")
rep("""onclick="exH('${c.id}',${q(o.X.name)})"><b>${esc(o.X.name)}</b>""","""onclick="exH('${c.id}',${q(o.X.name)},'${o.X.v||''}')"><b>${esc(o.X.nl)}</b>""")
rep("function pfExP(cid,n){const c=cid&&db.clients.find(x=>x.id==cid);if(!c)return'';const X=pfExs(c,n);","function pfExP(cid,n,v){const c=cid&&db.clients.find(x=>x.id==cid);if(!c)return'';const X=pfExs(c,n,v);")
rep("""onclick="pfTmNew('${c.id}',${q})">Record tested max</button>""","""onclick="pfTmNew('${c.id}',${q},'${X.v||''}')">Record tested max</button>""")
rep("""onclick="pfTmMark('${c.id}',${q})">Mark heaviest single as tested</button>""","""onclick="pfTmMark('${c.id}',${q},'${X.v||''}')">Mark heaviest single as tested</button>""")
rep("""<span class="m">${S.length} logged session${S.length==1?'':'s'}""","""<span class="m">${X.v?esc(vLab(n,X.v)||X.v)+' · ':''}${S.length} logged session${S.length==1?'':'s'}""")
rep("const X=pfExs(c,e.n);X.sess=X.sess.filter(x=>x.id!=id&&x.d<=s.date);if(!X.sess.length)return'';","const X=pfExs(c,e.n,e.v||'');X.sess=X.sess.filter(x=>x.id!=id&&x.d<=s.date);if(!X.sess.length)return'';",2)
rep("x=d&&d.ex.find(y=>pfKey(y.n)==pfKey(e.n));if(!x)return null;","x=d&&(d.ex.find(y=>pfKey(y.n)==pfKey(e.n)&&(y.v||'')==(e.pv||e.v||''))||d.ex.find(y=>pfKey(y.n)==pfKey(e.n)));if(!x)return null;")
# 10. logging, program editor, adding exercises
rep("""<h1 class="fxt">${esc(e.n||'Exercise')}</h1>${fxMus(e,c)}""","""<h1 class="fxt">${esc(e.n||'Exercise')}</h1>${vChip(id,j,e)}${fxMus(e,c)}""")
rep("""<b class="xn">${esc(e.n||'New exercise')}</b>""","""<b class="xn">${esc(e.n||'New exercise')}${vTag(e)}</b>""")
rep("""<label class="pgn"><span class="lb">Notes</span><input value="${esc(e.note||'')}" oninput="pgF(${j},'note',this.value)"></label>""","""${vOpts(e.n).length?`<label><span class="lb">Variation</span><select onchange="pgF(${j},'v',this.value)"><option value="">None</option>${vOpts(e.n).map(([i,l])=>`<option value="${i}" ${e.v==i?'selected':''}>${esc(l)}</option>`).join('')}</select></label>`:''}<label class="pgn"><span class="lb">Notes</span><input value="${esc(e.note||'')}" oninput="pgF(${j},'note',this.value)"></label>""")
rep("function pgSum(e){const a=[(e.s||'—')","function pgSum(e){const a=[...(e.v?[vLab(e.n,e.v)||e.v]:[]),(e.s||'—')")
rep("const o={n:e.n,s:e.s,r:e.r,w:e.w,rpe:'',note:e.note||''};","const o={n:e.n,s:e.s,r:e.r,w:e.w,rpe:'',note:e.note||''};if(e.v){o.v=e.v;o.pv=e.v}")
rep("PSEL.forEach(n=>s0.ex.push({n:norm(n),s:'',r:'',w:'',rpe:'',note:''}));","PSEL.forEach(n=>s0.ex.push({...exV0(n,1),n:norm(n),s:'',r:'',w:'',rpe:'',note:''}));")
rep("S_(PS).ex.push({n:norm(n),s:'',r:'',w:'',rpe:'',note:''});sv();if(PAX)","S_(PS).ex.push({...exV0(n,1),n:norm(n),s:'',r:'',w:'',rpe:'',note:''});sv();if(PAX)")
rep("if(e){e.n=norm(n);sv();shClose();toast('Replaced with '+e.n);return}","if(e){e.n=norm(n);delete e.v;delete e.pv;Object.assign(e,exV0(n,1));sv();shClose();toast('Replaced with '+e.n);return}")
rep("PSEL.forEach(n=>D.ex.push(pgNew(norm(n))))","PSEL.forEach(n=>D.ex.push({...pgNew(norm(n)),...exV0(n)}))")
rep("if(PRJ!=null&&D.ex[PRJ])D.ex[PRJ].n=norm(n);else D.ex.push(pgNew(norm(n)))","if(PRJ!=null&&D.ex[PRJ]){D.ex[PRJ].n=norm(n);delete D.ex[PRJ].v}else D.ex.push({...pgNew(norm(n)),...exV0(n)})")
rep("""as a new exercise</b></div>`:'')""","""as a new exercise</b></div>${exCanEdit()?`<div class="lr" onclick="cxOpen(PQ.trim(),'',1)"><div class="th" style="border:2px solid var(--m);color:var(--a)">＋</div><b style="color:var(--a)">Add “${esc(PQ.trim())}” with details…</b></div>`:''}`:'')""")
rep("""onclick="shClose();rvOpen()">⚡ Review duplicates</button></div>""","""onclick="shClose();rvOpen()">⚡ Review duplicates</button></div>${exCanEdit()?`<div class="row"><button style="flex:1" onclick="shClose();cxList()">Custom exercises</button></div>`:''}""")
P.write_text(s)
print('patched',len(s))
