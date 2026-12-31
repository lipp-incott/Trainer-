"""Squats with the knees further out, over the toes (owner's review of 2026-12-31: "Make the knees open up a bit more"), built with the unmodified TalktoFit motion tools (MIT).
  python3 tools/demo3d/motions/squats.py /path/to/talktofit-3d-exercises [--only motion,motion] [--out FOLDER] [--check]
Only two numbers of the feet and knees are new: how far the toes and the knees point outwards. Depth, lean, tempo, equipment and camera stay TalktoFit's.
"Knees cave in" ends at the same place as before, so the difference to the correct form is larger.
--check: builds TalktoFit's own numbers and compares them with their file."""
import json,struct,sys,tempfile
sys.dont_write_bytecode=True
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];SRC=Path(sys.argv[1]).resolve();sys.path.insert(0,str(SRC/'motions'))
import build as B,lib,mistakes as T                              # noqa: E402
import numpy as np                                               # noqa: E402
MEDIA=ROOT/'media/demo3d/v1-61230a8'
#          direction of the knee outwards per step forward, toes out in degrees
WIDER={**{k:(.60,25) for k in ('barbell-squat','pause-squat','barbell-banded-back-squat','front-squat','kettlebell-goblet-squat','bodyweight-squat','smith-machine-squat','zercher-squat','kettlebell-thruster')},
       'barbell-box-squats':(.62,27),'barbell-hack-squat':(.50,21),'dumbbell-squat':(.50,21)}
def read(p):
    d=p.read_bytes();s=struct.unpack('<I',d[4:8])[0];h=json.loads(d[8:s]);return h,{k:d[s+o:s+o+n] for k,(o,n) in h['layout'].items()}
def one(job):
    motion,out,check=job;ex=next(e for e in lib.ALL if e['id']==motion);old=T.of
    if not check: # 'made': seated.py has changed the exercise itself
        base=ex['spec']['base'];kn0=base['kn'];kn,fo=WIDER[motion];base.update(kn=(kn,kn0[1],kn0[2]),fo=fo)
        T.of=lambda e:[(*m[:4],(T.add(1,.10,'',kn=(-1.3*.44-(kn-kn0[0]),0,0)),)) if m[0]=='knees' else m for m in old(e)]
    with tempfile.TemporaryDirectory() as t:
        t=Path(t);(t/'clips').mkdir();(t/'equipment').mkdir();B.DATA=t
        try:line=B._build(ex,'male')
        finally:T.of=old
        new=t/'clips'/(motion+'-male.bin');h,a=read(new);H,A=read(SRC/'data/clips'/(motion+'-male.bin'))
        if h['rigHash']!=H['rigHash'] or h['counts']!=H['counts'] or check!='made' and set(a)!=set(A):return motion+': something else than the movement differs'
        if check is True:return '%s: %s'%(motion,', '.join('%s %.2f mm'%(k,1000*np.abs(np.frombuffer(a[k],'<f4')-np.frombuffer(A[k],'<f4')).max()) for k in a if len(a[k])==len(A[k]) and k in h['paths']))
        for f in (t/'equipment').glob('set-*'):(out/'equipment').mkdir(exist_ok=True,parents=True);(out/'equipment'/f.name).write_bytes(f.read_bytes())
        (out/'clips').mkdir(exist_ok=True,parents=True);(out/'clips'/new.name).write_bytes(new.read_bytes())
    return line+(' set %s'%h['stationary'] if 'stationary' in h else '')
def main():
    o=lambda k:sys.argv[sys.argv.index(k)+1] if k in sys.argv else '';only=set(filter(None,o('--only').split(',')))
    with ProcessPoolExecutor(4) as p:
        for r in p.map(one,[(k,Path(o('--out') or MEDIA),'--check' in sys.argv) for k in WIDER if not only or k in only]):print(r,flush=True)
if __name__=='__main__':main()
