"""Replace duplicate geometry clips with exact, review-bound playback profiles.
Run once or repeat safely: python tools/demo3d/motions/retime.py.
Tempo uses 90 frames (3s) eccentric and 30 (1s) concentric at 30fps.
Approach/exit of near-static source sections each take a single frame; no
additional hold. Each profile uses the same approved underlying motion.
"""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent.parent; CFILE=HERE/'candidates.json'
C=json.loads(CFILE.read_text()); MEDIA=HERE.parents[1]/'media/demo3d'/C['snapshot']
# Each phase reserves one frame at each end for the source's tiny settling
# movement, not a pause. Explicit phase direction for deadlift (lift first).
def tempo(down_first, a,b,c,d):
    first,second=(90,30) if down_first else (30,90)
    return {'kind':'tempo','eccentricFirst':down_first,'segments':[[a,1],[b,first-2],[.5,1],[c,1],[d,second-2],[1,1]]}
def pause(at):return {'kind':'pause','at':at,'seconds':2}
# owner, 2026-12-31: from the start position into the contraction, hold exactly five seconds, and back
def hold(at):return {'kind':'pause','at':at,'seconds':5}
SPECS=[
 ('Bench Press','paused','barbell-bench-press','tl-paused-barbell-bench-press',pause(.5)),
 ('Bench Press','tempo','barbell-bench-press','tl-tempo-barbell-bench-press',tempo(True,9/54,23/54,32/54,44/54)),
 ('Dumbbell Bench Press','paused','dumbbell-bench-press','tl-paused-dumbbell-bench-press',pause(.5)),
 ('Deadlift','paused','barbell-deadlift-tl1','tl-paused-deadlift',pause(14/63)),
 ('Deadlift','tempo','barbell-deadlift-tl1','tl-tempo-deadlift',tempo(False,4/63,27/63,34/63,58/63)),
 ('Squat','tempo','barbell-squat','tl-tempo-squat',tempo(True,6/60,29/60,34/60,53/60)),
 ('Barbell Squat','tempo','barbell-squat','tl-tempo-barbell-squat',tempo(True,6/60,29/60,34/60,53/60)),
 ('Abductor Machine','c-isometric-hold','machine-hip-abduction','tl-hip-abduction-hold',hold(.5)),
 ('Adductor Machine','c-isometric-hold','machine-hip-adduction','tl-hip-adduction-hold',hold(.5)),
]
def main():
    approved=json.loads((HERE/'approvals.json').read_text())['approved']
    for name,var,base,old,profile in SPECS:
        row=next(x for x in C['motions'] if (x['name'],x['variation'])==(name,var));assert row['motion'] in (base,old)
        if any((x['name'],x['variation'])==(name,var) for x in approved):assert row.get('timing')==profile,'Review changed timing before approving';continue
        row.update(motion=base,review=old,timing=profile,mistakes=[])
        assert any(x['motion']==base and not x['variation'] and x['name']==name for x in C['motions'])
        C['own'].pop(old,None);(MEDIA/'clips'/f'{old}-{C["body"]}.bin').unlink(missing_ok=True)
    dump=lambda x:json.dumps(x,ensure_ascii=False)
    CFILE.write_text('{\n'+''.join(' %s: %s,\n'%(dump(k),dump(v)) for k,v in C.items() if k!='motions')+' "motions": [\n'+',\n'.join('  '+dump(x) for x in C['motions'])+'\n ]\n}\n')
if __name__=='__main__':main()
