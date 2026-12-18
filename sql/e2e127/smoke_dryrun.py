#!/usr/bin/env python3
"""Dry run of testkit/smoke/live_smoke.py on the local stack (real PostgreSQL 16 + real PostgREST + Auth stand-in, 1.2.7
schema): sets up a test coach + linked test client through the apps, then runs the exact smoke steps. Proves the smoke
script before it is pointed at real Supabase. Env as run_e2e.py (PGHOST=127.0.0.1 PGPORT PGUSER PGRST_BIN)."""
import os,sys,datetime
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
ROOT=os.path.abspath(os.path.join(HERE,'..','..'));sys.path.insert(0,os.path.join(ROOT,'testkit','smoke'))
import stack as S,live_smoke as L
from playwright.sync_api import sync_playwright
start=(datetime.date.today()-datetime.timedelta(days=7)).isoformat()
DB={'clients':[{'id':'c1','name':'Test Client','goal':'','inj':'','nt':'','bw':[],'gd':3,'sessions':[],
  'prg':{'id':'pg1','src':'','name':'Block','start':start,'days':[{'id':'d1','name':'Push','ex':[{'id':'e1','n':'Bench Press','s':'3','r':'5','w':'100'}]}]}}],'tpl':[]}
CO,CL='testcoach@e2e.test','testclient@e2e.test'
S.build_126();S.run_sql_file('migrations/lib127_revision_guard.sql');S.start_api();W=S.serve(ROOT)
S.add_user(CO,'coachpass1','coach');S.add_user(CL,'clientpass1')
with sync_playwright() as p:
    br=p.chromium.launch()
    c=br.new_context();c.route(S.SUPA+'/**',S.handler)
    A=c.new_page();A.on('dialog',lambda d:d.accept());A.goto(W+'index.html');A.wait_for_timeout(800)
    A.evaluate("(d)=>{localStorage.setItem('trainerlog1',JSON.stringify(d));localStorage.setItem('tlp',JSON.stringify({mig1:1}))}",DB);A.reload();A.wait_for_timeout(1200)
    A.evaluate("sbS()");A.wait_for_timeout(300);A.fill('#sbe',CO);A.fill('#sbpw','coachpass1');A.evaluate("sbPw('in')");A.wait_for_timeout(2000)
    A.evaluate("acctGo('move')");A.wait_for_timeout(400);A.click("button:has-text('Add data')");A.wait_for_timeout(3500)
    tok=A.evaluate("(async()=>await (await sbReq('rpc/create_invite',{method:'POST',body:JSON.stringify({p_local_client_id:'c1',p_display_name:'Test Client'})})).json())()")
    k=br.new_context();k.route(S.SUPA+'/**',S.handler);P=k.new_page();P.goto(W+'client/index.html');P.evaluate("t=>localStorage.setItem('tlc_inv',typeof t=='string'?t:JSON.stringify(t))",tok);P.reload();P.wait_for_timeout(1000)
    P.fill('#em',CL);P.fill('#pw','clientpass1');P.click('button.pr');P.wait_for_timeout(3500)
    print('setup: client linked ->',P.url.endswith('/client/app.html'),flush=True)
    c.close();k.close()
    R,stop=L.run(br,W,(CO,'coachpass1'),(CL,'clientpass1'),route=S.handler)
    br.close()
S.stop_api()
bad=sum(1 for r in R if not r[1]);print('SMOKE DRY RUN (local stack): %d passed, %d failed%s'%(len(R)-bad,bad,(' STOPPED: '+stop) if stop else ''))
sys.exit(0 if not bad and not stop else 1)
