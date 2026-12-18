"""Library 1.2.8 data, decision D1: point logged exercise names at the right definition.

Changes ONLY the XM lookup table in index.html (name -> library definition).
No stored data, exercise name, ID, history, program, template or PR changes.
Targets are given by definition NAME; the index is computed from the file being patched,
so the script also works on top of a later release (for example 1.2.7).

  python tools/lib128_d1_patch.py path/to/index.html          patch in place (keeps index.html.bak-d1)
  python tools/lib128_d1_patch.py path/to/index.html --check  report only, change nothing
Idempotent: running it twice gives the same file."""
import json,re,sys,shutil
from pathlib import Path

# logged name (lower case, as stored in XM) -> definition name. Audit doc sections 9-10.
D1={
 'split squat':'Split Squat with Dumbbells',              # A1 owner: Bulgarian split squat (this definition is rear-foot-elevated). Was Split Squats (a stretch)
 'barbell split squat':'Barbell Split Squat (Stationary)',# A2 was Split Squats (a stretch)
 'reverse lunge':'Dumbbell Rear Lunge',                   # A3 was Crossover Reverse Lunge (a stretch)
 'single leg press':'Single-Leg Leg Press',               # A4 was Leg Press (two legs)
 'kettlebell swing':'Two-Hand Kettlebell Swing',          # A5/D3 was One-Arm Kettlebell Swings
 'cable curl':'Standing Biceps Cable Curl',               # A6 was High Cable Curls
 'lateral raise machine':'Plate-Loaded Lateral Raise',    # A7/D4 was Side Lateral Raise (dumbbell)
 'step up':'Dumbbell Step Ups',                           # A8 was Step-up with Knee Raise
 'walking lunge':'Bodyweight Walking Lunge',              # D5 was Barbell Walking Lunge
 'rear delt fly':'Reverse Flyes',                         # A9/D8 had no definition
 'cable hammer curl':'Cable Hammer Curls - Rope Attachment',
 'jump squat':'Freehand Jump Squat',
 'clap push up':'Plyo Push-up',
 'low cable fly':'Low Cable Crossover',
 'lateral cable raise':'Standing Low-Pulley Deltoid Raise',  # owner 2026-12-17: standing cable lateral raise (Cable Seated Lateral Raise is a seated bent-over rear-delt raise)
 'cable bench press':'Cable Chest Press',                 # D9
 'assisted pull up':'Band Assisted Pull-Up',              # D9
}

def bal(s,i,o,c):
    d=0;q=False;e=False
    for j in range(i,len(s)):
        ch=s[j]
        if q:
            if e:e=False
            elif ch=='\\':e=True
            elif ch=='"':q=False
            continue
        if ch=='"':q=True
        elif ch==o:d+=1
        elif ch==c:
            d-=1
            if d==0:return j+1
    raise SystemExit('unbalanced literal')

def load(src):
    a=src.index('const LX=[')+len('const LX=');b=bal(src,a,'[',']');LX=json.loads(src[a:b])
    x=src.index('const XM={')+len('const XM=');y=bal(src,x,'{','}');XM=json.loads(src[x:y])
    c=src.index('const EXCAT=/*EXCAT*/')+len('const EXCAT=/*EXCAT*/');d=bal(src,c,'{','}');EX=json.loads(src[c:d])
    return LX,XM,EX,(x,y)

def runtime_names(LX,XM,EX):
    """Reproduce the app's start-up: catalog additions are appended to LX unless XM already points at a same-named base entry."""
    names=[r[0] for r in LX];xm=dict(XM)
    for a in EX['additions']:
        k=a['name'].lower()
        if k in xm and xm[k]<len(names) and names[xm[k]].lower()==k:continue
        xm[k]=len(names);names.append(a['name'])
    return names

def main():
    args=[a for a in sys.argv[1:] if not a.startswith('--')];check='--check' in sys.argv
    if len(args)!=1:raise SystemExit(__doc__)
    p=Path(args[0]);src=p.read_text(encoding='utf-8')
    LX,XM,EX,(x,y)=load(src);names=runtime_names(LX,XM,EX)
    idx={}
    for n,i in ((n,i) for i,n in enumerate(names)):idx.setdefault(n,i)
    new=dict(XM);rows=[]
    for k,t in D1.items():
        if t not in idx:raise SystemExit('definition not found: '+t)
        if [n for n in names if n==t].__len__()!=1:raise SystemExit('definition name not unique: '+t)
        old=XM.get(k);new[k]=idx[t]
        rows.append((k,names[old] if old is not None else '(none)',t,idx[t]))
    for r in rows:print('%-22s %-34s -> %s [%d]'%r)
    other=[k for k in XM if k not in D1 and new[k]!=XM[k]]
    if other:raise SystemExit('unexpected change to other keys: %r'%other)
    out=src[:x]+json.dumps(new,ensure_ascii=False,separators=(',',':'))+src[y:]
    if check:print('check only:', 'already applied' if out==src else 'not applied');return
    if out==src:print('already applied, file unchanged');return
    shutil.copyfile(p,str(p)+'.bak-d1');p.write_text(out,encoding='utf-8',newline='')
    print('patched %s: %d XM keys (%d before), backup %s.bak-d1'%(p,len(new),len(XM),p))
if __name__=='__main__':main()
