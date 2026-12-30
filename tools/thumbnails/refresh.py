"""Take a folder of 512 px WebP pictures into media/thumbs/. Usage: python tools/thumbnails/refresh.py FOLDER   (needs Pillow and numpy)
Only pictures named in mapping.json are taken, except m3d-*, which from_motion.py makes. A picture with a lot of empty background is zoomed in around the person and the equipment:
the content is found by its edges, 5 % of its size stays free on each side, and nothing found is cut off. All others are copied unchanged.
Then run embed.py and testkit/tests/build_client_app.py."""
import json,shutil,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
ROOT=Path(__file__).resolve().parents[2];DIR=ROOT/'media'/'thumbs';SRC=Path(sys.argv[1])
EDGE=16      # brightness step that counts as content, not as backdrop or soft shadow
FREE=.05     # free margin per side, as a share of the content
MIN_GAIN=1.06 # smaller gains are not worth a second encoding
def content(im):
    g=np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(1.2))).astype(int);e=np.zeros_like(g)
    e[2:-2,2:-2]=np.maximum(abs(g[2:-2,4:]-g[2:-2,:-4]),abs(g[4:,2:-2]-g[:-4,2:-2]));m=e>EDGE
    x,y=np.where(m.sum(0)>=4)[0],np.where(m.sum(1)>=4)[0];return int(x[0]),int(y[0]),int(x[-1])+1,int(y[-1])+1
def crop(im):
    x0,y0,x1,y1=content(im);S=im.width;side=round(max(x1-x0,y1-y0)*(1+2*FREE))
    if S/side<MIN_GAIN:return None
    at=lambda a,b:min(max(round((a+b-side)/2),0),S-side)
    x,y=at(x0,x1),at(y0,y1);return x,y,x+side,y+side
want=sorted({a for _,_,a in json.loads(Path(__file__).with_name('mapping.json').read_text(encoding='utf-8'))['map'] if a and not a.startswith('m3d-')})
gone=[a for a in want if not (SRC/(a+'.webp')).is_file()]
if gone:sys.exit('Missing in %s: %s'%(SRC,gone))
zoomed=[]
for a in want:
    f=SRC/(a+'.webp');im=Image.open(f);im.load()
    if im.format!='WEBP' or im.size!=(512,512):sys.exit('Not a 512 px WebP: '+a)
    c=crop(im)
    if c:im.convert('RGB').crop(c).resize((512,512),Image.LANCZOS).save(DIR/(a+'.webp'),quality=88,method=6);zoomed.append('%s %.2f'%(a,512/(c[2]-c[0])))
    else:shutil.copyfile(f,DIR/(a+'.webp'))
print(len(want),'pictures,',len(zoomed),'zoomed:',', '.join(zoomed))
