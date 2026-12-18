"""Phase 23A: media/manifest.json validator. No browser. Fails the build on any broken or unsafe manifest entry.
Budgets are provisional until ChatGPT confirms the asset format (docs/PHASE_23_REQUIREMENTS.md)."""
import json,sys,hashlib,re
from paths import ROOT
res=[];ok=True
def chk(n,c,i=''):
    global ok
    ok&=bool(c);res.append(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:600]));print(res[-1],flush=True)
MAX_CLIP=400*1024;MAX_POSTER=40*1024;MAX_TOTAL=50*1024*1024
SAFE=re.compile(r'^[a-z0-9][a-z0-9._/-]*$')
M=ROOT/'media'/'manifest.json';I=ROOT/'media'/'exercise-ids.json'
chk('V0 media/manifest.json and media/exercise-ids.json exist',M.exists() and I.exists())
man=json.load(open(M,encoding='utf-8'));ids=json.load(open(I,encoding='utf-8'))
known=set(ids['definitions'].values())
chk('V1 manifest shape: version >= 1, assets and map are objects',isinstance(man.get('assets'),dict) and isinstance(man.get('map'),dict) and int(man.get('version',0))>=1,list(man))
chk('V2 exercise-ids: %d permanent ids, one per definition, none duplicated'%len(known),len(known)==len(ids['definitions'])>=924)
A=man['assets'];P=man['map'];bad=[];tot=0;used=set()
for aid,a in A.items():
    if not isinstance(a,dict):bad.append((aid,'not an object'));continue
    paths=[a.get('poster')]+[f.get('src') for f in a.get('files',[]) if isinstance(f,dict)]
    for s in paths:
        if not isinstance(s,str) or not SAFE.match(s) or '..' in s:bad.append((aid,'unsafe or missing path',s));continue
        f=ROOT/'media'/s
        if not f.exists():bad.append((aid,'missing file',s));continue
        tot+=f.stat().st_size
    for f in a.get('files',[]):
        s=f.get('src');p=ROOT/'media'/str(s)
        if p.exists():
            b=p.read_bytes()
            if f.get('bytes') is not None and int(f['bytes'])!=len(b):bad.append((aid,'bytes mismatch',s))
            if f.get('sha256') and hashlib.sha256(b).hexdigest()!=f['sha256']:bad.append((aid,'sha256 mismatch',s))
            if len(b)>MAX_CLIP:bad.append((aid,'clip over budget',s,len(b)))
    pp=ROOT/'media'/str(a.get('poster'))
    if pp.exists() and pp.stat().st_size>MAX_POSTER:bad.append((aid,'poster over budget'))
    if not str(a.get('alt','')).strip():bad.append((aid,'no alt text'))
    if not str(a.get('licence','')).strip() or not str(a.get('author','')).strip():bad.append((aid,'licence/author missing'))
chk('V3 every asset: safe relative paths inside media/, files exist, bytes and sha256 match, alt text, licence and author',not bad,bad)
mb=[]
for eid,m in P.items():
    if eid not in known and not eid.startswith('cx:'):mb.append((eid,'unknown exercise id'))
    if not isinstance(m,dict):mb.append((eid,'not an object'));continue
    for k in [m.get('default')]+list((m.get('variants') or {}).values())+list((m.get('views') or {}).values()):
        if k is None:continue
        if k not in A:mb.append((eid,'missing asset',k))
        used.add(k)
chk('V4 every mapped exercise id exists and points at existing assets',not mb,mb)
chk('V5 no orphan assets (every asset is used by at least one exercise)',set(A)<=used,sorted(set(A)-used))
chk('V6 total media size within the budget (%d MB)'%(MAX_TOTAL//1048576),tot<=MAX_TOTAL,tot)
print('%d checks, %d failed'%(len(res),sum(r.startswith('FAIL') for r in res)));print('ALL PASS' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
