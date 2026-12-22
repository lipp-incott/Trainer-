"""Puts the display names and helpers of this folder into index.html (one file, no loading at run time).

    python tools/catalog-display/embed.py          write the block
    python tools/catalog-display/embed.py --check  only compare

Only the names that differ from the catalog are embedded; every other exercise shows its own name."""
import json,re,sys
from pathlib import Path
H=Path(__file__).resolve().parent;F=H.parents[1]/'index.html'
A='/* ===== catalog display names: written by tools/catalog-display/embed.py, do not edit here ===== */\n';Z='/* ===== end of catalog display names ===== */\n'
doc=json.loads((H/'catalog.json').read_text(encoding='utf-8'));D={e['id']:e['display'] for e in doc['entries'] if e['display']!=e['name']}
js=(H/'presentation.mjs').read_text(encoding='utf-8');js,n=re.subn(r'(?m)^export ','',js)
if n!=4 or 'import ' in js or '</script' in js.lower():sys.exit('presentation.mjs has an unexpected shape')
B=A+'const CDN='+json.dumps(D,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+';\nconst CDH=(()=>{\n'+js.rstrip()+'\nreturn{normalizedText,createCatalogDisplay,workoutDisplay,exactWeekSummary}})();\n'+Z
s=F.read_text(encoding='utf-8')
if s.count(A)!=1 or s.count(Z)!=1:sys.exit('markers not found exactly once in index.html')
i,j=s.index(A),s.index(Z)+len(Z)
if '--check' in sys.argv:
    if s[i:j]!=B:sys.exit('index.html does not hold the current display names. Run embed.py')
    print('display names in index.html are current:',len(D))
else:
    with open(F,'w',encoding='utf-8',newline='') as f:f.write(s[:i]+B+s[j:])
    print('embedded',len(D),'display names')
