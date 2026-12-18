"""Library 1.2.8: custom-exercise muscles are counted (mus() fix). Separate from D1; apply either or both.

Custom exercises store their muscles with the app's own keys (quads, hams, delts, tri, bi, fore, lback, abs,
chest, lats, traps, glutes, calves). musD() read every definition through LXM, the table for the built-in
library's words (quadriceps, hamstrings, shoulders...). Keys that are not library words were dropped, so a custom
exercise lost 8 of the 13 possible muscles and fell back to guessing from its name. The fix accepts an app key
when it is not a library word. Built-in definitions give exactly the same result as before.

  python tools/lib128_mus_patch.py path/to/index.html [--check]     then  python testkit/tests/build_client_app.py"""
import sys,shutil
from pathlib import Path
OLD="LX[i][1].forEach(x=>a(LXM[x],1));LX[i][2].forEach(x=>a(LXM[x],.5));"
NEW="LX[i][1].forEach(x=>a(LXM[x]||(MORD.includes(x)?x:''),1));LX[i][2].forEach(x=>a(LXM[x]||(MORD.includes(x)?x:''),.5));"
def main():
    a=[x for x in sys.argv[1:] if not x.startswith('--')]
    if len(a)!=1:raise SystemExit(__doc__)
    p=Path(a[0]);s=p.read_text(encoding='utf-8')
    if s.count(NEW)==1 and s.count(OLD)==0:print('already applied, file unchanged');return
    if s.count(OLD)!=1:raise SystemExit('musD() not found exactly once; refusing')
    if 'const MORD=' not in s:raise SystemExit('MORD not found; refusing')
    if '--check' in sys.argv:print('check only: not applied');return
    shutil.copyfile(p,str(p)+'.bak-mus');p.write_text(s.replace(OLD,NEW),encoding='utf-8',newline='');print('patched',p)
if __name__=='__main__':main()
