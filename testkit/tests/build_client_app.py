import re,sys
import os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=next((Path(c) for c in [os.environ.get('TL_ROOT'),HERE.parent/'app',HERE.parent/'tl',HERE.parent,HERE.parent.parent] if c and (Path(c)/'index.html').exists()),None)
if ROOT is None:sys.exit('Project not found. Set TL_ROOT to the folder with index.html')
SRC=str(ROOT/'index.html');OUT=str(ROOT/'client'/'app.html')
s=open(SRC,encoding='utf-8',newline='').read();i=s.rfind('<script');head,js=s[:i],s[i:]
# 1 separate storage from the coach app (same web origin)
for k in ['tl_owner','tl_stash_','tl_cf','tl_sbuid','tl_snaps','tl_snapmig','tl_bh','tl_corrupt_old','tl_corrupt_at','tl_corrupt','tl_dirty','tl_del','tl_tab','tl_pubh_','tl_lay_','trainerlog1']:
    js=js.replace("'"+k+"'","'tlc"+k[2:]+"'" if k.startswith('tl_') else "'tlcapp1'")
js=js.replace("'tl_sb'","'tlc_sb'").replace("'tlp'","'tlcp'")
# 2 picture folders live one level up
# 2b every asset path the coach app uses relative to its own folder gets one level up. A path left behind fails the build.
ASSET=re.compile(r"""(?<=["'`(])(?:ex|gv|media)/""")
n_asset=len(ASSET.findall(js));js=ASSET.sub(lambda m:'../'+m.group(0),js)
left=sorted({js[m.start()-12:m.end()+14] for m in ASSET.finditer(js)})
if left:sys.exit('Unresolved asset paths for client/app.html:\n  '+'\n  '.join(left))
if js.count("fetch('../ex/p")!=1:sys.exit('photo-pack loader path not rewritten')
n_gv=js.count('"gv/')
# 3 hide coach-only items
js=js.replace("window.claude?'':mrow('share','Client app access'","(window.claude||window.PMODE)?'':mrow('share','Client app access'")
js=js.replace('<span class="pfk">Client profile</span><button class="ib" aria-label="Client options" onclick="cMenu()">${ic(\'more\',20)}</button>','<span class="pfk">My profile</span><button class="ib" aria-label="Profile options" onclick="cMenu()">${ic(\'more\',20)}</button>')
# settings: drop the Clients section
a=js.index('<div class="sg"><div class="sgt">Clients</div>');b=js.index('openImp()")}</div></div>',a)+len('openImp()")}</div></div>')
js=js[:a]+js[b:]
js=js.replace("sv=()=>svNow();","sv=()=>{const ok=svNow();window.cxKick&&cxKick();return ok};")
a='<div class="sech"><h3>Next up</h3>';assert js.count(a)==1;js=js.replace(a,"${window.cxCard?cxCard(c):''}"+a)
a="${c&&c.prg?c.prg.days.map((d,k)=>pgWx(c.prg)&&!pgAt(c.prg,pgWk(c),d).ex.length?'':row(";assert js.count(a)==1;js=js.replace(a,"${window.cxRows?cxRows():''}"+a)
a='${stPill(c,1)}';assert js.count(a)==1;js=js.replace(a,"${window.PMODE?'':stPill(c,1)}")
a='<button class="stc" onclick="soloS()"><span class="si">${ic(\'plus\',20)}</span><div class="lt"><b>Invite someone to use the app</b><span class="m">For their own workouts, not as your client</span></div></button>'
assert js.count(a)==1;js=js.replace(a,'')

def R1(a,b):
    global js
    assert js.count(a)==1,(a[:70],js.count(a));js=js.replace(a,b)
# Program import is a coach tool: the block and its link are left out of the client app
pa,pb='/* ===== Program import (coach app only','/* ===== end of program import ===== */\n'
assert js.count(pa)==1 and js.count(pb)==1;js=js[:js.index(pa)]+js[js.index(pb)+len(pb):]
R1('<a onclick="piOpen()">Import</a>','')
# catalogue of built-in exercises (LX) for the picker, library and search
R1("PD=Object.entries(m).map(([n,u])=>({n,u,c:EC(n),e:eqOf(n),m:topM(n)}));","PD=Object.entries(m).map(([n,u])=>({n,u,c:EC(n),e:eqOf(n),m:topM(n)}));if(window.PMODE){PD.forEach(x=>{if(!x.u&&XCO[exKey(x.n)])x.g=1});const hv=new Set(PD.map(x=>x.n.toLowerCase())),gi=new Set();Object.keys(GM).forEach(k=>{if(gi.has(GM[k]))return;gi.add(GM[k]);const n=k.replace(/\\b\\w/g,z=>z.toUpperCase());if(!A.has(n)&&!hv.has(k)&&!xcOff(n)){hv.add(k);PD.push({n,u:0,g:1,c:EC(n),e:eqOf(n),m:topM(n)})}});LX.forEach(x=>{const n=x[0];if(n&&!A.has(n)&&!hv.has(n.toLowerCase())&&!xcOff(n)){hv.add(n.toLowerCase());PD.push({n,u:0,c:EC(n),e:eqOf(n),m:topM(n)})}})}")
R1("if(s.date>o.last)o.last=s.date})));return Object.values(m)}","if(s.date>o.last)o.last=s.date})));if(window.PMODE){const KS=new Set(Object.keys(m).map(exKey));[...LX,...XC.filter(G=>G.own).map(G=>[G.to])].forEach(x=>{const n=x[0];if(n&&!m[n]&&!KS.has(exKey(n))&&!xcOff(n)){KS.add(exKey(n));m[n]={n,u:0,c:new Set,last:''}}})}return Object.values(m)}")
R1("return new Set(db.clients.flatMap(c=>c.sessions.flatMap(s=>s.ex.map(e=>e.n))).filter(n=>!A.has(n)))}","const SS=new Set(db.clients.flatMap(c=>c.sessions.flatMap(s=>s.ex.map(e=>e.n))).filter(n=>!A.has(n)));if(window.PMODE)[...LX,...XC.filter(G=>G.own).map(G=>[G.to])].forEach(x=>{if(x[0]&&!A.has(x[0])&&!xcOff(x[0]))SS.add(x[0])});return SS}")
# finished workouts no longer count as 'resume'
# profile wording
R1("""<div><span class="lb">Status</span><div class="seg kat">${Object.entries(STL).map(([k,[l]])=>`<button class="${k==k0?'on':''}" onclick="C().st='${k}';sv();shR();R()">${l}</button>`).join('')}</div></div></div>`})}""","</div>`})}")
for a,b in [("'Client details'","'My details'"),("'Client since'","'Member since'"),("Client start date","Start date"),("Anything else worth remembering about this client","Anything else worth remembering about me"),("Anything the client reported","Anything you want to note"),("'Assign to client…'","'Use as my program'"),("'Choose client…'","'Choose…'"),("Gives the client their own copy","Gives you your own copy"),("(saved for every client)","(saved for everything)"),(" Other clients and the library are not changed."," The library is not changed."),("The library program and other clients are not changed.","The library program is not changed."),("'Copy to another client'","'Make a copy'"),("'Choose a client'","'Choose one'")]:
    js=js.replace(a,b)

for a,b in [("Client details","My details"),("Client since ","Member since "),('aria-label="Edit client details"','aria-label="Edit my details"'),
 ("${x.u} logged · ${x.c.size} client${x.c.size==1?'':'s'}","${x.u} logged"),
 ("Logged by ${tot} client${tot==1?'':'s'}: ","Logged ${tot} time${tot==1?'':'s'}: "),
 ("Saved for this exercise across all clients.","Saved for this exercise."),
 ("then assign a copy to any client.","then start a workout from them."),
 ("Your own workouts, separate from clients","Your workouts"),
 ("'<option value=\"\">Choose client…</option>'","'<option value=\"\">Choose…</option>'"),
 ("(all clients, history, library, search)","(history, library, search)"),("${nC} clients · ${nS} workouts","${nS} workouts"),("Export client list (.csv)","Export profile (.csv)")]:
    js=js.replace(a,b)
R1("L.sort((a,b)=>b.u-a.u||exN(a.n).localeCompare(exN(b.n)))","L.sort((a,b)=>b.u-a.u||(b.g||0)-(a.g||0)||exN(a.n).localeCompare(exN(b.n)))")
# 4 overrides before the boot line
# the start-up line, found by its first and last calls so that new start-up steps do not break the build
B=re.findall(r"sbBoot\(\);applyAlias\(\);[^;\n]*?(?:;[^;\n]*?)*?bootChk\(\);",js)
if len(B)!=1:sys.exit('Start-up line not found exactly once (found %d)'%len(B))
boot=B[0]
js=js.replace(boot,open(HERE/'client_overrides.js',encoding='utf-8',newline='').read()+'\n'+boot)
head=head.replace('<title>Trainer Log</title>','<title>Trainer Log</title>',1)
open(OUT,'w',encoding='utf-8',newline='').write(head+js)
print('built',len(head+js),'asset paths rewritten',n_asset,'gv refs left',n_gv)
