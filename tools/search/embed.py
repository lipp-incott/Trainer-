"""Write the exercise-search vocabulary into index.html from vocabulary.json.
Usage: python tools/search/embed.py [--check]   Then run testkit/tests/build_client_app.py.
The file holds words only, never exercise names of its own: names, aliases and variations come from the app's catalog."""
import json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];APP=ROOT/'index.html'
V=json.loads(Path(__file__).with_name('vocabulary.json').read_text(encoding='utf-8'))
ok=re.compile(r'^[a-z0-9]+( [a-z0-9]+)*$')
def bad(m):sys.exit('vocabulary.json: '+m)
for g in V['same']:
    if set(g)-{'has','find'} or not g.get('has'):bad('each group needs "has" and may have "find": %s'%g)
    for p in g['has']+g.get('find',[]):
        if not ok.match(p):bad('use lower-case words without punctuation: %r'%p)
for k in ('split','forms'):
    for a,b in V[k].items():
        if not ok.match(a) or ' ' in a or not ok.match(b):bad('%s: %r -> %r'%(k,a,b))
V.pop('note',None)
line='const XSV='+json.dumps(V,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+';'
s=open(APP,encoding='utf-8',newline='').read()
new,n=re.subn(r'^const XSV=.*;$',lambda m:line,s,flags=re.M)
if n!=1:sys.exit('Search vocabulary not found in index.html')
if '--check' in sys.argv:sys.exit(0 if new==s else 'index.html is not up to date: run tools/search/embed.py')
open(APP,'w',encoding='utf-8',newline='').write(new);print(len(V['same']),'word groups, version',V['version'])
