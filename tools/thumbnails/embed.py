"""Write the exercise thumbnail table into index.html from mapping.json and media/thumbs/.
Usage: python tools/thumbnails/embed.py [--check]   Then run testkit/tests/build_client_app.py.
The revision is a hash of the pictures and the mapping; it is part of every picture address, so a changed picture is never served from an old cache."""
import hashlib,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];APP=ROOT/'index.html';DIR=ROOT/'media'/'thumbs'
rows=json.loads((Path(__file__).with_name('mapping.json')).read_text(encoding='utf-8'))['map']
T={};h=hashlib.sha256()
for n,v,a in rows:
    if v in T.setdefault(n,{}):sys.exit('Listed twice: %s %s'%(n,v))
    T[n][v]=a
used={a for _,_,a in rows if a};have={p.stem for p in DIR.glob('*.webp')}
if used!=have:sys.exit('Missing pictures: %s\nPictures without an exercise: %s'%(sorted(used-have),sorted(have-used)))
for a in sorted(used):
    b=(DIR/(a+'.webp')).read_bytes()
    if b[:4]!=b'RIFF' or b[8:12]!=b'WEBP':sys.exit('Not a WebP file: '+a)
    h.update(a.encode()+b)
h.update(json.dumps(rows).encode())
line='const XTV=%s,XTD=%s;'%(json.dumps(h.hexdigest()[:8]),json.dumps(T,ensure_ascii=False,separators=(',',':')))
s=APP.read_text(encoding='utf-8',newline='') if sys.version_info>=(3,13) else open(APP,encoding='utf-8',newline='').read()
new,n=re.subn(r'^const XTV=.*;$',lambda m:line,s,flags=re.M)
if n!=1:sys.exit('Thumbnail table not found in index.html')
if '--check' in sys.argv:sys.exit(0 if new==s else 'index.html is not up to date: run tools/thumbnails/embed.py')
open(APP,'w',encoding='utf-8',newline='').write(new);print(len(used),'pictures,',len(T),'exercises, revision',h.hexdigest()[:8])
