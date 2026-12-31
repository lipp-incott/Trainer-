"""New correct-only timing variants: retain every correct-form geometry array, change timing only, never silently approve; render all eight in both apps."""
import sys,json,struct
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent));from p20_common import *
sys.path.insert(0,str(ROOT/'tools/demo3d'));import embed as E
from motions import retime as R
chk=Checks();T=E.table(E.C['motions']);A=json.loads((E.HERE/'approvals.json').read_text())['approved'];approved={a['motion'] for a in A}
for name,var,source,new,kind,desc in R.SPECS:
    old,a=R.read(E.DIR/'clips'/f'{source}-{E.SEX}.bin'); h,b=R.read(E.DIR/'clips'/f'{new}-{E.SEX}.bin')
    m=next(x for x in E.C['motions'] if x['motion']==new); d=np.frombuffer(b['depth'],'<f4')
    chk(new+' exact geometry, only reviewed source path',h['paths']=={'good':'good'} and 'guides' not in h and all(b[k]==a[k] for k in b if k!='depth') and set(b)=={'depth','faces'}|{k for k in a if k.startswith('good')} and not m['mistakes'])
    chk(new+' finite timing and expected duration',np.isfinite(d).all() and np.all((d>=0)&(d<=1)) and np.array_equal(d,R.timing(old,a,kind)) and (len(d)>=60 if 'pause' in kind else len(d)>=90))
    chk(new+' does not inherit approval',new not in approved and (m['name'],m['variation'])==(name,var))
srv,base=serve()
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--ignore-gpu-blocklist'])
    for app in ('coach','client'):
        ctx,pg,err=open_app(browser,base,app);pg.evaluate('t=>window.TL_D3_REVIEW=t',T)
        for name,var,source,new,kind,desc in R.SPECS:
            pg.evaluate('([n,v])=>d3Open(n,v)',[name,var]);pg.wait_for_function("()=>D3&&(D3.st==='on'||D3.st==='err')",timeout=30000)
            result=pg.evaluate("()=>[D3.st,D3.demo?.forms?.length,D3.demo?.state?.frames]");h,b=R.read(E.DIR/'clips'/f'{new}-{E.SEX}.bin');chk(app+' '+new+' renders correct form only',result==['on',0,len(b['depth'])//4],result);pg.evaluate('()=>shClose()');pg.wait_for_function('()=>!D3')
        chk(app+' no page errors',not err,err);ctx.close()
    browser.close()
srv.shutdown();sys.exit(chk.done())
