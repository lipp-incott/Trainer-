"""What the person reads with a demonstration: the name the app displays for an exercise, and its written instructions.
Both are worked out by the app itself from several tables (catalog display names, aliases, library entries), so they are read from the running app and kept in shown.json:
  python3 tools/demo3d/shown.py            write shown.json (after any change of index.html outside the 3D block)
  python3 tools/demo3d/shown.py --check    fail if it is not what the app shows
An approval is pinned to them (identity() in embed.py): another displayed name or another instruction takes the approval away. embed.py refuses a shown.json that belongs to another state of index.html,
so a rename cannot slip past. shown.json approves nothing: writing it after a rename is what makes embed.py see the rename."""
import functools,hashlib,http.server,json,re,sys,threading
from pathlib import Path
import embed as E
FILE=E.HERE/'shown.json'
JS="""L=>L.map(n=>{const i=lxFind(n),d=document.createElement('div');LXT='i';d.innerHTML=lxTabH(n);const t=(i==null&&!csdIs(n))?'':[...d.querySelectorAll('p,li')].map(x=>x.textContent).join('\\n'),h=document.createElement('div');h.innerHTML=exHowP(n,'');return[n,exN(n),t,[...h.querySelectorAll('li')].map(x=>x.textContent).join('\\n')]})"""
def wanted():
    """Every name that leads to a motion, confirmed or not."""
    N=set()
    for m in E.C['motions']:
        for ok in(True,False):
            s,v=E.names(m,ok);N.update([m['name'],*m.get('also',[]),*s,*v])
    return sorted(N)
def read(root,names,page='index.html'):
    """{name: [displayed name, sha256 of the instructions or '']} from a real page. Nothing but this folder can be reached."""
    from playwright.sync_api import sync_playwright
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*a):pass
    class H(http.server.ThreadingHTTPServer):
        def handle_error(self,*a):pass # the page is closed while a picture is still on its way
    srv=H(('127.0.0.1',0),functools.partial(Q,directory=str(root)));threading.Thread(target=srv.serve_forever,daemon=True).start();base='http://127.0.0.1:%d/'%srv.server_address[1]
    try:
        with sync_playwright() as p:
            b=p.chromium.launch();c=b.new_context(service_workers='block');c.route(re.compile(r'^https?://(?!127\.0\.0\.1[:/])'),lambda r:r.abort());g=c.new_page();g.goto(base+page);g.wait_for_function("()=>typeof exHowP=='function'&&typeof d3Find=='function'")
            R=g.evaluate(JS,names);c.unroute_all(behavior='ignoreErrors');g.goto('about:blank');g.wait_for_timeout(150);b.close()
    finally:srv.shutdown()
    for n,d,t,h in R:
        if t!=h:sys.exit('The exercise page and How-To give different instructions: '+n)
    return {n:[d,hashlib.sha256(t.encode()).hexdigest() if t else ''] for n,d,t,_ in R}
def text(T,app):return json.dumps({'note':'Written by tools/demo3d/shown.py from the running app. name: [displayed name, sha256 of the instructions shown with it]','source':E.source(app),'names':T},ensure_ascii=False,indent=0)+'\n'
if __name__=='__main__':
    t=text(read(E.ROOT,wanted()),E.APP)
    if '--check' in sys.argv:sys.exit(0 if FILE.read_text(encoding='utf-8')==t else 'shown.json is not what the app shows: run tools/demo3d/shown.py')
    FILE.write_text(t,encoding='utf-8');print(len(json.loads(t)['names']),'names')
