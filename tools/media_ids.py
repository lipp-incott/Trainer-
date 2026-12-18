"""Write media/exercise-ids.json: the permanent exercise ids that media is keyed by (Phase 23A).

Runs the real coach app in Chromium (no network) and asks it, so the ids are exactly what the app computes:
  definitions: every built-in and catalog definition name -> id (fedb:<slug> or tl:<slug>)
  names:       every logged/known name the app maps (XM table, picture map, catalog aliases, 1.2 merges) -> id
Custom exercises (cx:...) live on each device and already carry permanent ids; they are not listed.

  python tools/media_ids.py [app folder, default .] [--check]
--check compares with the existing file and fails if any existing id changed or disappeared (ids are permanent)."""
import json,sys,threading,http.server,functools,os
from pathlib import Path
from playwright.sync_api import sync_playwright
args=[a for a in sys.argv[1:] if not a.startswith('--')];root=Path(args[0] if args else '.').resolve()
out=root/'media'/'exercise-ids.json'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=str(root)));port=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
JS="""()=>{const defs={};LX.forEach((x,i)=>{if(!x[0])return;const id=i<LXN0?'fedb:'+x[0].toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,''):(CATA.find(y=>y.name===x[0])||{}).id;if(id&&!/^cx:/.test(id))defs[x[0]]=id});
const N=new Set([...Object.keys(XM),...Object.keys(GM)]);CATA.forEach(a=>{if(a.custom)return;(a.aliases||[]).forEach(x=>N.add(String(x).toLowerCase()))});(EXCAT.aliases||[]).forEach(a=>a.names.forEach(x=>N.add(x.toLowerCase())));EXCAT.merges.forEach(r=>{N.add(r.from.toLowerCase());N.add(r.to.toLowerCase())});
const names={};[...N].sort().forEach(n=>{const id=exId(n);if(id&&!/^cx:/.test(id))names[n]=id});return{defs,names}}"""
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.route('https://**',lambda r:r.abort());pg.goto('http://127.0.0.1:%d/index.html'%port);pg.wait_for_timeout(1500)
    r=pg.evaluate(JS);b.close()
ids=sorted(set(r['defs'].values()))
doc={'version':1,'note':'Permanent exercise ids for media (Phase 23). Ids are never renamed or reused. definitions: definition name -> id. names: known logged names -> id.','count':{'ids':len(ids),'definitions':len(r['defs']),'names':len(r['names'])},'definitions':dict(sorted(r['defs'].items())),'names':r['names']}
if '--check' in sys.argv:
    old=json.load(open(out,encoding='utf-8'));bad=[(k,v,doc['definitions'].get(k)) for k,v in old['definitions'].items() if doc['definitions'].get(k)!=v]
    bad+=[(k,v,doc['names'].get(k)) for k,v in old['names'].items() if doc['names'].get(k)!=v]
    if bad:raise SystemExit('ids changed or disappeared: %r'%bad[:20])
    print('ids unchanged:',doc['count']);sys.exit(0)
out.parent.mkdir(exist_ok=True);json.dump(doc,open(out,'w',encoding='utf-8'),indent=1,ensure_ascii=False);print('wrote',out,doc['count'])
