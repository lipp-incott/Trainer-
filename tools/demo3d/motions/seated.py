"""Two seated movements corrected after the owner's review of 2026-12-31, built with the unmodified TalktoFit motion tools (MIT).
  python3 tools/demo3d/motions/seated.py /path/to/talktofit-3d-exercises [--only motion] [--out FOLDER]
wall-sit: hips and upper back both lie against the wall; before, only the upper back did ("glutes should also touch wall").
machine-preacher-curl: the body sat too low, with the upper arms almost level and the elbows overstretched. Now it sits as in TalktoFit's own EZ Bar Preacher Curl, the upper arms on the slope
of the pad, and lifts the lever of a machine that turns about the elbows. The arms stay a little bent at the bottom."""
import sys,tempfile
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import squats as Q                                               # noqa: E402
from body import V                                               # noqa: E402
B,lib,np=Q.B,Q.lib,Q.np
find=lambda i:next(e for e in lib.ALL if e['id']==i)
def wall_sit():
    """The lean at which the skin of the hips and of the upper back are equally far back."""
    ex=find('wall-sit');b,_,_=B.body(ex['rig'],'male');J=b.rig.joints;s=ex['spec'];s['base'].update(bend=0);W=b.rig.weight;hip=W[:,J.index('pelvis')]>.6;top=(W[:,J.index('chest')]>.6)&(b.rig.rest[:,1]>1.25)
    def gap(l):
        s['base']['lean']=l;b.stands={};q=b.rig.pose(B.solve(b,ex,s,2)[0][0]);return q[top,2].min()-q[hip,2].min()
    lo,hi=-10.,12.
    for _ in range(14):
        m=(lo+hi)/2;lo,hi=(m,hi) if gap(m)<0 else (lo,m)
    s['base']['lean']=m;print('wall-sit: lean %.1f, hips and upper back %.1f mm apart'%(m,1000*gap(m)));return ex
def preacher():
    old,ez=find('machine-preacher-curl'),find('ez-bar-preacher-curl');s=ez['spec'];bench=ez['gear']
    def gear(g):
        bench(g);ax=(g.at('elbowL')+g.at('elbowR'))/2
        for x in(-1,1):g.lever(ax,lambda i:g.mid(i),x*.37);g.beam([x*.37,0,ax[2]],[x*.37,ax[1],ax[2]],.05);g.plate_on(V(x*.43,ax[1],ax[2]),d=.32)
        g.bar(.09)
    old.update(spec={**s,'keys':[{**s['keys'][0],'eb':20},{**s['keys'][1],'eb':118}],'modes':dict(s['modes'])},gear=gear,seconds=old['seconds']);return old
MAKE={'wall-sit':wall_sit,'machine-preacher-curl':preacher}
if __name__=='__main__':
    o=lambda k:sys.argv[sys.argv.index(k)+1] if k in sys.argv else ''
    for m,f in MAKE.items():
        if o('--only') in('',m):f();print(Q.one((m,Path(o('--out') or Q.MEDIA),'made')))
