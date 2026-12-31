"""Enumerate catalog views on clean trainer/client apps, with no live data.
Run: python tools/demo3d/coverage.py [output.json]
Rows are exact selectable/reference names and variations, not unique motions;
legacy aliases can count separately. The broad denominator is the union of
Program Import's piLib(), library additions and owner canonical entries.
Private user-added exercises and workout histories are not included.
"""
import json,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parents[1]/'testkit/tests'));from p20_common import serve,open_app
import embed as E
JS="""()=>{const out=[];for(const n of new Set([...(typeof piLib==='function'?piLib():lxLive().map(x=>x[0])),...Object.keys(catLib()),...XC.filter(g=>g.own).map(g=>xcUse(g.to))])){if(exRetired(n)||emHidden(n)||isA(n)||cxOwn(exKey(n)))continue;for(const [v,label] of [['','Base'],...vOpts(n)]){const m=d3Find(n,v);out.push({name:n,id:exId(n)||'name:'+exKey(n),variation:v,label,m:m?m.m:null})}}return out}"""
def main():
    srv,base=serve(); T=E.table(E.C['motions']); apps={}
    try:
        with sync_playwright() as p:
            b=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--ignore-gpu-blocklist'])
            for app in ('coach','client'):
                ctx,pg,errs=open_app(b,base,app); approved=pg.evaluate(JS);pg.evaluate('t=>window.TL_D3_REVIEW=t',T); candidates=pg.evaluate(JS)
                get=lambda r:(r['name'],r['id'],r['variation'],r['label'])
                assert list(map(get,approved))==list(map(get,candidates)),app
                assert not errs,errs
                rows=[{k:v for k,v in x.items() if k!='m'}|{'approved':x['m'],'candidate':y['m']} for x,y in zip(approved,candidates)]
                apps[app]=rows;print(app,len(rows),'covered',sum(bool(r['candidate']) for r in rows),'approved',sum(bool(r['approved']) for r in rows));ctx.close()
            b.close()
    finally:srv.shutdown()
    out=Path(sys.argv[1]) if len(sys.argv)>1 else E.ROOT/'docs/1.6.0-3d-player/FULL_COVERAGE.json'
    out.write_text(json.dumps({'scope':__doc__.split('Run:')[0].strip(),'notes':'Exact names and variations including aliases; broad catalog, not distinct clips. A candidate is not approval. No private data.','apps':apps},ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
