"""Trainer Log's own and corrected movements for the owner's animation list of 2026-12-31, built with the unmodified TalktoFit motion tools (MIT).
  python3 tools/demo3d/motions/originals.py /path/to/talktofit-3d-exercises [--only motion,motion] [--out FOLDER] [--good]
FIX changes a movement of TalktoFit after a correction note of the owner and keeps its name. NEW describes a movement TalktoFit does not have; its name ends in -tl1.
--good: only the correct form, for looking at a draft. Every changed or new movement needs the owner's approval (approvals.json)."""
import json,struct,sys,tempfile,os
sys.dont_write_bytecode=True
if '--good' in sys.argv:os.environ['GOOD']='1'
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];SRC=Path(sys.argv[1]).resolve();sys.path.insert(0,str(SRC/'motions'));sys.path.insert(1,str(HERE))
import build as B,lib,mistakes as T                              # noqa: E402
import numpy as np                                               # noqa: E402
MEDIA=ROOT/'media/demo3d/v1-61230a8'
find=lambda i:next(e for e in lib.ALL if e['id']==i)
FIX,NEW={},{}
def fix(*ids):
    def d(f):
        for i in ids:FIX[i]=f
        return f
    return d
def new(motion,name,like,muscle,keys,*a,**k):
    """like: the set of TalktoFit whose common mistakes fit."""
    lib.ex(name,muscle,keys,*a,id=motion,**k);e=lib.ALL.pop();e['set']=like;lib.ALL.append(e);NEW[motion]=e
def one(job):
    motion,out=job
    try:
        ex=find(motion)
        if motion in FIX:FIX[motion](ex)
        with tempfile.TemporaryDirectory() as t:
            t=Path(t);(t/'clips').mkdir();(t/'equipment').mkdir();B.DATA=t;line=B._build(ex,'male')
            (out/'equipment').mkdir(exist_ok=True,parents=True);(out/'clips').mkdir(exist_ok=True,parents=True);b=(t/'clips'/(motion+'-male.bin')).read_bytes();h=json.loads(b[8:struct.unpack('<I',b[4:8])[0]])
            for f in (t/'equipment').glob('set-*'):(out/'equipment'/f.name).write_bytes(f.read_bytes())
            for n in {x for x in [h.get('prop'),*[p[0] for p in h.get('pieces',[])],*h.get('rigid',[])] if x}:
                for x in('.bin','.json'):
                    if (SRC/'data/equipment'/(n+x)).exists():(out/'equipment'/(n+x)).write_bytes((SRC/'data/equipment'/(n+x)).read_bytes())
            (out/'clips'/(motion+'-male.bin')).write_bytes(b)
        return line
    except Exception:
        import traceback;return 'FAIL %s\n%s'%(motion,traceback.format_exc(limit=-3))
# mistakes of the kind of movement that cannot be seen in this one (the figure would move as in the correct form)
LESS={k+'-tl1':v.split() for k,v in {'cable-glute-step-down':'half','barbell-kneeling-jump-squat':'stiff','carioca':'stiff','cone-fast-feet':'back','scissors-jump':'back','rope-climb':'knees','kettlebell-figure-8':'over','kettlebell-single-arm-jerk':'back','double-kettlebell-jerk':'lock','single-arm-assisted-hang':'knees','smith-machine-upright-row':'high','smith-machine-single-arm-upright-row':'high','smith-machine-leg-press':'knees','three-point-start':'knees stiff','inline-skating':'stride','side-lying-quad-stretch':'hips','side-lying-belt-quad-stretch':'hips','side-lying-overhead-stretch':'hips','neck-isometric-front':'half','neck-isometric-side':'half','medicine-ball-toss-up':'slouch'}.items()}
# and one that can be seen, where only one would be left
MORE={'cable-glute-step-down-tl1':[T.M('deep','Knee bends too much','knees','side',T.add(1,0,drop=.075,lean=-8,hip=(0,0,.085)))],'medicine-ball-toss-up-tl1':[T.arch(start=0)],'rope-climb-tl1':[T.arch(start=0)],'single-arm-assisted-hang-tl1':[T.arch(start=0)],'three-point-start-tl1':[T.M('neck','Head is thrown back','neck','side',T.add(1,0,nod=-34))],'smith-machine-leg-press-tl1':[T.TEMPO]}
_of=T.of;T.of=lambda e:[m for m in _of({**e,'id':e['like']} if e.get('like') else e) if m[0] not in LESS.get(e['id'],())]+MORE.get(e['id'],[])   # like: the mistakes of another kind of movement
for _m in sorted(p.stem for p in HERE.glob('moves*.py')):__import__(_m);sys.modules[_m].add(sys.modules[__name__])
def info(motion):
    """What candidates.json needs to know."""
    e=find(motion);return {'motion':motion,'muscles':[[m,s] for m,s in e['muscles']],'mistakes':[[m[0],m[1],m[2]] for m in T.of(e)]}
if __name__=='__main__':
    o=lambda k:sys.argv[sys.argv.index(k)+1] if k in sys.argv else '';only=[x for x in o('--only').split(',') if x];L=only or [*FIX,*NEW]
    if '--info' in sys.argv:print(json.dumps([info(m) for m in L]));sys.exit()
    with ProcessPoolExecutor(4) as p:
        for r in p.map(one,[(m,Path(o('--out') or MEDIA)) for m in L]):print(r,flush=True)
