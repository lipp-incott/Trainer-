"""Copies the files of the chosen motions from a checkout of talktofit-3d-exercises into media/demo3d/<snapshot>/.
  python3 -I tools/demo3d/assets.py /path/to/talktofit-3d-exercises
The clips listed under "own" are Trainer Log's: they stay as they are and are made by the script named there.
Refuses any other commit than the one in candidates.json. The skin picture is made smaller (1024 px), everything else is copied byte for byte."""
import json,shutil,struct,subprocess,sys
from pathlib import Path
from PIL import Image
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
C=json.loads((HERE/'candidates.json').read_text());SRC=Path(sys.argv[1]).resolve()
head=subprocess.run(['git','-C',str(SRC),'rev-parse','HEAD'],capture_output=True,text=True).stdout.strip()
if head!=C['upstream']['commit']:sys.exit('Wrong upstream commit: '+head)
D=SRC/'data';OUT=ROOT/'media/demo3d'/C['snapshot'];sex=C['body'];want={};own={}
def header(b):return json.loads(b[8:struct.unpack('<I',b[4:8])[0]])
for motion in sorted({m['motion'] for m in C['motions']}):
    f=D/'clips'/f'{motion}-{sex}.bin'
    if motion in C['own']:
        own[f'clips/{f.name}']=b=(OUT/'clips'/f.name).read_bytes();h=header(b)
    else:h=header(f.read_bytes());want[f'clips/{f.name}']=f
    for n in [h['rig']]:want.update({f'rigs/{n}{x}':D/'rigs'/(n+x) for x in('.bin','.json')})
    for n in {x for x in [h.get('prop'),h.get('stationary'),*[p[0] for p in h.get('pieces',[])],*h.get('rigid',[])] if x}:
        for x in('.bin','.json'):
            if (D/'equipment'/(n+x)).exists():want[f'equipment/{n}{x}']=D/'equipment'/(n+x)
            else:own[f'equipment/{n}{x}']=(OUT/'equipment'/(n+x)).read_bytes() # made with one of our own clips
for sub in('clips','rigs','equipment','skins'):shutil.rmtree(OUT/sub,ignore_errors=True);(OUT/sub).mkdir(parents=True)
for to,f in want.items():shutil.copyfile(f,OUT/to)
for to,b in own.items():(OUT/to).write_bytes(b)
Image.open(D/'skins'/f'{sex}.jpg').convert('RGB').resize((1024,1024),Image.LANCZOS).save(OUT/'skins'/f'{sex}.jpg',quality=88,optimize=True)
three=(HERE/'node_modules/three/LICENSE').read_text()
(OUT/'LICENSES.txt').write_text('3D exercise demonstrations in Trainer Log\n\n== TalktoFit 3D Exercises: player, motions, body model ==\nhttps://github.com/cihataykas/talktofit-3d-exercises, commit '+head+'\nChanged: skin picture reduced to 1024 px; player bundled with Trainer Log\'s own entry file; clips/barbell-deadlift-tl1-male.bin is a corrected movement made by Trainer Log with the motion tools of that repository; in 32 clips the incorrect-form demonstrations of the shoulders were made stronger, in 12 squats the knees point further out, and the Deficit and Sumo Deadlift, the Wall Sit and the Machine Preacher Curl are corrected movements, all with the same tools; the movements listed in tools/demo3d/motions/moves*.py are corrected or made by Trainer Log after the owner\'s notes, with the same tools. Eight Trainer Log timing variants preserve the correct-form poses and equipment and modify only runtime playback timing using shared source clips (profiles: tools/demo3d/motions/retime.py; player adapter: timing.js).\n\n'+(SRC/'LICENSE').read_text()+'\n== gym3d: gym machines and benches (equipment/gym-*) ==\nhttps://github.com/devteamdrew/gym3d\n\n'+(D/'equipment/gym3d-LICENSE.txt').read_text()+'\n== three.js ==\nhttps://github.com/mrdoob/three.js, version '+json.loads((HERE/'node_modules/three/package.json').read_text())['version']+'\n\n'+three)
print(len(want)+len(own)+2,'files,',sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file())//1024,'KB in',OUT.relative_to(ROOT))
