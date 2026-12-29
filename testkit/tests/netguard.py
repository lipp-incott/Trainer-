"""Network guard. Imported by every test harness (paths.py, p20_common.py).
Every Playwright browser context the tests create gets a lowest-priority route that
  * lets requests to this computer (127.0.0.1 / localhost) through, and
  * ABORTS everything else, recording it in $TL_GUARD_LOG (one JSON line each).
The tests register their own mock for the Supabase host AFTER the context is created, so the mock answers first.
A request to Supabase that reaches this guard was NOT mocked: it is blocked here, never sent, and run_all.py fails the suite.
Nothing the tests do can therefore reach a real Supabase project (or any other server)."""
import os,json,urllib.parse
from playwright.sync_api import Browser
LOG=os.environ.get('TL_GUARD_LOG')
LOCAL={'127.0.0.1','localhost','::1'}
def _rec(request,kind):
    if not LOG:return
    try:
        with open(LOG,'a',encoding='utf-8') as f:f.write(json.dumps({'kind':kind,'method':request.method,'url':request.url[:300],'suite':os.environ.get('TL_SUITE','')})+'\n')
    except Exception:pass
def _handler(route,request):
    u=urllib.parse.urlparse(request.url);host=(u.hostname or '').lower()
    if u.scheme in('data','blob','about') or host in LOCAL:return route.continue_()
    _rec(request,'unmocked_supabase' if host.endswith('supabase.co') or host.endswith('supabase.in') else 'blocked_external')
    return route.abort('blockedbyclient')
# 1.5.0: an empty browser is a new user, who gets the tour, the first-set question and the timer switched off. Every suite written before that is about
# an established user, so each new browser context starts as one. onboarding150_test.py tests new users: it sets netguard.ESTABLISHED=False.
ESTABLISHED=True
_EST="try{for(const k of['tlp','tlcp'])if(!localStorage.getItem(k)){localStorage.setItem(k,'{\"s\":\"name\",\"v\":\"list\",\"obK\":0}')}}catch(e){}"
def install(ctx):
    if getattr(ctx,'_tl_guard',False):return ctx
    if ESTABLISHED:ctx.add_init_script(_EST)
    ctx.route('**/*',_handler);ctx._tl_guard=True;return ctx
if not getattr(Browser,'_tl_guard',False):
    _nc,_np=Browser.new_context,Browser.new_page
    def new_context(self,*a,**k):return install(_nc(self,*a,**k))
    def new_page(self,*a,**k):
        pg=_np(self,*a,**k);install(pg.context);return pg
    Browser.new_context,Browser.new_page,Browser._tl_guard=new_context,new_page,True
