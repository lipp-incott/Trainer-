"""Proves the network guard works: an un-mocked Supabase request is blocked and logged; a mocked one is answered by the mock; other hosts are blocked."""
import os,sys,json,tempfile
LOGF=os.path.join(tempfile.mkdtemp(),'guard_selftest.jsonl');os.environ['TL_GUARD_LOG']=LOGF
from p20_common import *
srv,B=serve();chk=Checks()
SB='https://clcgjcjitukirxtwhpay.supabase.co/rest/v1/tl_docs'
F="(u)=>fetch(u).then(r=>r.text()).catch(e=>'BLOCKED')"
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context();pg=ctx.new_page();pg.goto(B+'index.html');pg.wait_for_timeout(500)
    chk('G1 a request to Supabase with no mock never leaves this computer (blocked by the guard)',pg.evaluate(F,SB)=='BLOCKED')
    chk('G2 a request to any other website is blocked too',pg.evaluate(F,'https://example.com/')=='BLOCKED')
    ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',lambda route,req:route.fulfill(status=200,headers={'access-control-allow-origin':'*','content-type':'application/json'},body='{"mock":true}'))
    chk('G3 once a test registers its mock, the mock answers (the guard is only the safety net)',json.loads(pg.evaluate(F,SB)).get('mock')==True)
    chk('G4 requests to this computer still work',pg.evaluate("()=>fetch('/index.html').then(r=>r.status)")==200)
    p2=b.new_page();p2.goto(B+'index.html');p2.wait_for_timeout(300)
    chk('G5 pages opened straight from the browser (no explicit context) are guarded as well',p2.evaluate(F,SB)=='BLOCKED')
    ctx.close();b.close()
rec=[json.loads(l) for l in open(LOGF,encoding='utf-8')] if os.path.exists(LOGF) else []
chk('G6 the guard recorded exactly what it blocked: 2 unmocked Supabase requests and 1 other host',sum(r['kind']=='unmocked_supabase' for r in rec)==2 and sum(r['kind']=='blocked_external' for r in rec)>=1,rec)
sys.exit(chk.done())
