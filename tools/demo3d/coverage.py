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
    # every entry without an approved motion has to be a listed exception, and the other way round; written down for people too
    NO=json.loads((E.ROOT/'docs/1.6.0-3d-player/NO_DEMONSTRATION.json').read_text(encoding='utf-8'));X=NO['exceptions']
    for app,rows in apps.items():
        miss=sorted(r['name']+('|'+r['variation'] if r['variation'] else '') for r in rows if not r['approved'])
        if miss!=sorted(x['name'] for x in X) or len(rows)!=NO['selectable']:sys.exit('%s: the entries without a demonstration are not the listed exceptions: %s'%(app,miss))
    md=['# 3D demonstrations: coverage of the selectable catalog','','Written by `tools/demo3d/coverage.py` from the running apps. Names and variations a person can choose; aliases count on their own.','','| App | Selectable | With an approved demonstration | Without |','|---|---|---|---|']
    md+=['| %s | %d | %d | %d |'%({'coach':'Trainer','client':'Client'}[a],len(R),sum(bool(r['approved']) for r in R),sum(not r['approved'] for r in R)) for a,R in apps.items()]
    md+=['','## Exceptions','','These %d keep their definition, picture, written instructions and history. Their page says "There is no 3D demonstration for this exercise." No other movement is shown in their place.'%len(X),'Authorization by the owner: %s'%(NO['authorized'] or '**open**'),'','| Exercise | Why not | |','|---|---|---|']+['| %s | %s | %s |'%(x['name'],x['group'],x['why']) for x in X]
    (E.ROOT/'docs/1.6.0-3d-player/COVERAGE.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
    out=Path(sys.argv[1]) if len(sys.argv)>1 else E.ROOT/'docs/1.6.0-3d-player/FULL_COVERAGE.json'
    out.write_text(json.dumps({'scope':__doc__.split('Run:')[0].strip(),'notes':'Exact names and variations including aliases; broad catalog, not distinct clips. A candidate is not approval. No private data.','apps':apps},ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
