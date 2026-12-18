"""Library 1.2.3 patch. baseline122/index.html (Library 1.2.2 as delivered) -> app/index.html.
Every anchor must match exactly the expected number of times or nothing is written.
Rerun: cp baseline122/index.html app/index.html && python3 tools/lib123_patch.py && python3 tests/build_client_app.py"""
import sys
from pathlib import Path
R=Path(__file__).resolve().parent.parent
P=R/'app'/'index.html';s=P.read_text(encoding='utf-8')
if 'Library 1.2.3' in s:sys.exit('already patched')
def rep(old,new,n=1):
    global s
    c=s.count(old);assert c==n,'anchor matched %d times (expected %d): %s'%(c,n,old[:100]);s=s.replace(old,new)
# 1. automatic import: a conflicting workout is not counted or announced as imported
rep("const nm={};let n=0;const got=[];for(const r of L){if(clgDo(r)){n++;nm[clgNm(r)]=1;got.push(r)}}if(!n)return;",
    "const nm={};let n=0,nc=0;const got=[];for(const r of L){const k=clgDo(r);if(k==='conflict'){nc++;got.push(r)}else if(k){n++;nm[clgNm(r)]=1;got.push(r)}}if(!n&&!nc)return;")
rep("const ns=Object.keys(nm);if(view&&(view.t=='client'||view.t=='hub'||view.t=='home')&&!SH.length)R();toast(n+' new workout'+(n==1?'':'s')+' from '+ns.slice(0,2).join(', ')+(ns.length>2?' and others':''))}",
    "const ns=Object.keys(nm);if(view&&(view.t=='client'||view.t=='hub'||view.t=='home')&&!SH.length)R();if(n)toast(n+' new workout'+(n==1?'':'s')+' from '+ns.slice(0,2).join(', ')+(ns.length>2?' and others':'')+(nc?'. '+nc+' not imported: needs your review':''),nc?'err':'');else if(nc)toast(nc+' client workout update'+(nc==1?'':'s')+' not imported: needs your review','err')}")
# 2. one-by-one import
rep("if(!clgDo(r)){toast('That client is not in your app','err');return}sv();const k=await clgMark(r);CLG.list.splice(i,1);shClose();R();toast(k===true?",
    "const dq=clgDo(r);if(!dq){toast('That client is not in your app','err');return}sv();const k=await clgMark(r);CLG.list.splice(i,1);shClose();R();if(dq==='conflict'){toast('Not imported: it conflicts with changes you made. It is waiting in “Updates needing review”.','err');return}toast(k===true?")
# 3. import all
rep("let ok=0,bad=0,sql=0;for(const r of L){if(!clgDo(r)){bad++;continue}sv();const k=await clgMark(r);if(k=='sql')sql++;ok++;",
    "let ok=0,bad=0,sql=0,nc=0;for(const r of L){const dq=clgDo(r);if(!dq){bad++;continue}sv();const k=await clgMark(r);if(k=='sql')sql++;if(dq==='conflict')nc++;else ok++;")
rep("toast('Imported '+ok+' workout'+(ok==1?'':'s')+(bad?'. '+bad+' skipped (client not in your app).':'')+(sql?' Run phase3_logs.sql so they are not listed again.':''),bad||sql?'err':'')}",
    "toast('Imported '+ok+' workout'+(ok==1?'':'s')+(nc?'. '+nc+' NOT imported: conflicts with your changes, waiting in “Updates needing review”.':'')+(bad?'. '+bad+' skipped (client not in your app).':'')+(sql?' Run phase3_logs.sql so they are not listed again.':''),bad||sql||nc?'err':'')}")
rep("sbBoot();applyAlias();","/* Library 1.2.3 */\n"+(R/'tools'/'engine123.js').read_text(encoding='utf-8').strip()+"\nsbBoot();applyAlias();")
P.write_text(s,encoding='utf-8');print('patched',len(s))
