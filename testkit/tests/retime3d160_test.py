"""Timing variants reuse base files; verify phase duration, geometry and review isolation in both real apps."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from p20_common import *
sys.path.insert(0,str(ROOT/'tools/demo3d'));import embed as E
from motions.retime import SPECS
sys.path.insert(0,str(E.HERE/'review'));import build as B
chk=Checks();T=E.table(E.C['motions']);A=json.loads((E.HERE/'approvals.json').read_text())['approved'];approved={(a['name'],a['variation']) for a in A}
# approved one by one: six watched by the owner, three on the owner's answer of 2027-01-01 (D-057)
D057={'tl-paused-dumbbell-bench-press','tl-tempo-barbell-squat','tl-hip-abduction-hold','tl-hip-adduction-hold'}
for name,var,base,review,profile in SPECS:
    m=next(x for x in E.C['motions'] if E.key(x)==(name,var));g=B.groups()
    chk(review+' shares original geometry, separate candidate/approval key',m['motion']==base and m['timing']==profile and E.review_key(m)==review and g[review]==[m] and all(not x.get('timing') for x in g[base]) and not (E.DIR/'clips'/f'{review}-{E.SEX}.bin').exists() and not m['mistakes'])
    chk(review+' requires its own review',((E.key(m) in approved)==(review in {'tl-paused-barbell-bench-press','tl-tempo-barbell-bench-press','tl-paused-deadlift','tl-tempo-deadlift','tl-tempo-squat',*D057})) and T[name]['v'][var]['tp']==profile and not T[name]['v'][''].get('tp') and E.seal(m)!=E.seal({**m,'timing':{**profile,'seconds':9}}))
srv,baseurl=serve()
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--ignore-gpu-blocklist'])
    for app in ('coach','client'):
        ctx,pg,err=open_app(browser,baseurl,app);pg.evaluate('t=>window.TL_D3_REVIEW=t',T)
        for name,var,base,review,profile in SPECS:
            pg.evaluate('([n,v])=>d3Open(n,v)',[name,var]);pg.wait_for_function("()=>D3&&(D3.st==='on'||D3.st==='err')",timeout=30000)
            result=pg.evaluate("()=>{const d=D3.demo,s=d?.inner.loaded?.skin,src=s?.clip.floats('depth');return s?[D3.st,d.forms.length,d.state.frames,d.state.fps,Array.from(s.depth),src.length,D3.a.m]:[D3.st]}")
            if len(result)==7:
                st,forms,frames,fps,d,source,motion=result
                expected=4*fps if profile['kind']=='tempo' else round(profile['seconds']*fps)+(source if profile['kind']=='pause' else 0)
                valid=st=='on' and forms==0 and motion==base and frames==expected and all(0<=x<=1 for x in d)
                if profile['kind']=='tempo':
                    turn=90 if profile['eccentricFirst'] else 30;valid=valid and abs(d[round(turn*fps/30)]-.5)<.00001 and len(set(d))==len(d)
                else:valid=valid and sum(abs(x-profile['at'])<.00001 for x in d)>=round(profile['seconds']*fps)
            else:valid=False
            chk(app+' '+review+' correct-only real timing',valid,result[:4]);pg.evaluate('()=>shClose()');pg.wait_for_function('()=>!D3')
        # Reopen a base motion after its variant: the normal frame count is unchanged.
        pg.evaluate("()=>d3Open('Bench Press','')");pg.wait_for_function("()=>D3?.st==='on'");base=pg.evaluate("()=>[D3.demo.state.frames,D3.demo.inner.loaded.skin.clip.floats('depth').length,D3.demo.forms.length]");chk(app+' base playback not modified',base[0]==base[1] and base[2]>0,base);pg.evaluate('()=>shClose()')
        chk(app+' no page errors',not err,err);ctx.close()
    browser.close()
srv.shutdown();sys.exit(chk.done())
