"""Phase 23 coverage report: for every known name and definition, which picture source the app would use.
Writes docs/media-coverage.csv (name, kind, exercise_id, definition, source, asset). The shared worklist with ChatGPT.
Usage: python tools/media_coverage.py [app folder, default .]   (runs the real app in Chromium, no network)"""
import csv,sys,threading,http.server,functools
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path((sys.argv[1:] or ['.'])[0]).resolve()
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=str(root)));port=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
JS="""async()=>{for(let k=0;k<30&&typeof MX==='undefined';k++)await new Promise(r=>setTimeout(r,100));await new Promise(r=>setTimeout(r,500));
const rows=[];const add=(n,kind)=>{const m=exMedia(n),i=lxFind(n);rows.push([n,kind,m.id||'',i!=null?LX[i][0]:'',m.kind,m.aid||''])};
LX.forEach(x=>{if(x[0])add(x[0],'definition')});[...new Set([...Object.keys(XM),...Object.keys(GM)])].sort().forEach(n=>add(n,'logged name'));return rows}"""
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.route('https://**',lambda r:r.abort());pg.goto('http://127.0.0.1:%d/index.html'%port);rows=pg.evaluate(JS);b.close()
out=root/'docs'/'media-coverage.csv';out.parent.mkdir(exist_ok=True)
with open(out,'w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['name','kind','exercise_id','definition','source','asset']);w.writerows(rows)
from collections import Counter
print('wrote',out,len(rows),'rows',dict(Counter((r[1],r[4]) for r in rows)))
