"""Phase 23: media allowlist (media/manifest.json v2) validator and builder refusals. No browser.
The app may only ever show clips that passed producer QC (ChatGPT phase23/media-manifest.json), are not held for
review, carry coach + owner (D-007) approval pinned to the reviewed bytes, and match the catalog exactly."""
import json,sys,hashlib,re,shutil,tempfile,subprocess
from pathlib import Path
from paths import ROOT
res=[];ok=True
def chk(n,c,i=''):
    global ok
    ok&=bool(c);res.append(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:600]));print(res[-1],flush=True)
MAX_VIDEO=150*1024;MAX_POSTER=25*1024;MAX_TOTAL=50*1024*1024
SAFE=re.compile(r'^phase23/media/[a-z0-9][a-z0-9-]*-v[0-9]+\.(mp4|jpg)$')
M=ROOT/'media'/'manifest.json';I=ROOT/'media'/'exercise-ids.json';AP=ROOT/'media'/'approvals.json';CM=ROOT/'phase23'/'media-manifest.json';TR=ROOT/'phase23'/'production-tracker.json';CS=ROOT/'phase23'/'catalog-snapshot.json'
TOOL=ROOT/'tools'/'media_allowlist.py'
chk('V0 manifest, exercise ids, approvals, ChatGPT candidate manifest, tracker, catalog snapshot and builder exist',all(p.exists() for p in(M,I,AP,CM,TR,CS,TOOL)))
man=json.load(open(M,encoding='utf-8'));ids=json.load(open(I,encoding='utf-8'));appr=json.load(open(AP,encoding='utf-8'))
cand={a['video']:a for a in json.load(open(CM,encoding='utf-8'))['assets']};track={t['id']:t for t in json.load(open(TR,encoding='utf-8'))};cat={c['id']:c for c in json.load(open(CS,encoding='utf-8'))}
known=ids['definitions'];byid={v:k for k,v in known.items()}
cfg=man.get('config',{})
chk('V1 manifest shape: version 2, assets/map objects, config valid (autoplay bool, offline http|cache, cache_mb 0-200)',man.get('version')==2 and isinstance(man.get('assets'),dict) and isinstance(man.get('map'),dict)
    and isinstance(cfg.get('autoplay'),bool) and cfg.get('offline') in('http','cache') and isinstance(cfg.get('cache_mb'),(int,float)) and 0<=cfg['cache_mb']<=200,cfg)
chk('V2 exercise-ids: %d permanent ids, one per definition, none duplicated'%len(known),len(set(known.values()))==len(known)>=924)
NEW144={'tl:rotational-medicine-ball-throw','tl:dumbbell-clean-and-press'}  # added in 1.4.4, no clips made for them
NEW160={a['id'] for a in json.load(open(ROOT/'testkit/data/exercise-catalog-1.2.json',encoding='utf-8'))['additions'] if a.get('since')=='1.6.0'}  # the owner's own exercise names, 1.6.0 (D-057)
chk('V3 catalog snapshot (ChatGPT) has the same %d ids and names as the app; only the two 1.4.4 and the 30 1.6.0 additions are newer'%len(cat),{c:cat[c]['name'] for c in cat}=={k:v for k,v in byid.items() if k not in NEW144|NEW160} and NEW144|NEW160<=set(byid) and len(NEW160)==30,[k for k in byid if cat.get(k,{}).get('name')!=byid[k]][:8])
A=man['assets'];P=man['map'];bad=[];tot=0
apk={x.get('asset'):x for x in appr.get('approvals',[])}
for aid,a in A.items():
    r=a.get('review') or {}
    if not(r.get('qc')=='passed' and str(r.get('coach','')).strip() and str(r.get('owner','')).strip()):bad.append((aid,'no coach + owner approval'));continue
    if aid not in apk:bad.append((aid,'not in media/approvals.json'))
    for f,b,h,lim in((a.get('video'),a.get('video_bytes'),a.get('video_sha256'),MAX_VIDEO),(a.get('poster'),a.get('poster_bytes'),a.get('poster_sha256'),MAX_POSTER)):
        if not isinstance(f,str) or not SAFE.match(f) or not f.split('/')[-1].startswith(aid+'.'):bad.append((aid,'unsafe path',f));continue
        p=ROOT/f
        if not p.exists():bad.append((aid,'missing',f));continue
        d=p.read_bytes();tot+=len(d)
        if len(d)!=b or hashlib.sha256(d).hexdigest()!=h:bad.append((aid,'bytes/sha256',f))
        if len(d)>lim:bad.append((aid,'over size limit',f,len(d)))
    c=cand.get(a.get('video'))
    if not c or c.get('status')!='qc_passed' or c.get('video_sha256')!=a.get('video_sha256'):bad.append((aid,'not a QC-pass candidate with these bytes'))
    if track.get(a.get('id'),{}).get('status')!='qc_passed':bad.append((aid,'tracker does not show qc_passed'))
    if byid.get(a.get('id'))!=a.get('name') or cat.get(a.get('id'),{}).get('equipment')!=a.get('equipment'):bad.append((aid,'id/name/equipment mismatch'))
    if not str(a.get('alt','')).strip():bad.append((aid,'no alt text'))
chk('V4 every allowed clip: coach + owner approval, QC-pass candidate with the same bytes, not held, exact id/name/equipment, safe paths, sha256/bytes, size limits, alt text',not bad,bad)
mb=[];used=set()
for eid,m in P.items():
    if eid not in byid:mb.append((eid,'unknown exercise id'))
    if not isinstance(m,dict) or m.get('default') not in A:mb.append((eid,'missing asset'));continue
    if A[m['default']].get('id')!=eid:mb.append((eid,'asset belongs to another exercise'))
    used.add(m['default'])
chk('V5 every mapped exercise id exists and points at its own asset',not mb,mb)
chk('V6 no orphan assets',set(A)<=used,sorted(set(A)-used))
chk('V7 total media size within the budget (%d MB)'%(MAX_TOTAL//1048576),tot<=MAX_TOTAL,tot)
held=[t for t in track.values() if t.get('status')=='review_required']
chk('V8 no clip held for review (%d) is allowed'%len(held),not any(a.get('id') in {t['id'] for t in held} for a in A.values()))
r=subprocess.run([sys.executable,str(TOOL),'--check'],capture_output=True,text=True)
chk('V9 media/manifest.json is exactly what tools/media_allowlist.py builds from media/approvals.json',r.returncode==0,r.stdout+r.stderr)
# builder refusals, on a temporary copy of the repository's media data
def trial(mut):
    d=Path(tempfile.mkdtemp());(d/'media').mkdir();shutil.copytree(ROOT/'phase23',d/'phase23')
    for f in('exercise-ids.json','manifest.json'):shutil.copy(ROOT/'media'/f,d/'media'/f)
    cs=list(cand.values());ap=[{'asset':c['video'].split('/')[-1][:-4],'video_sha256':c['video_sha256'],'coach':'Coach T 2026-12-18','owner':'D-007 test'} for c in cs[:3]]
    mut(d,ap);(d/'media'/'approvals.json').write_text(json.dumps({'version':1,'approvals':ap}))
    q=subprocess.run([sys.executable,str(TOOL),'--root',str(d)],capture_output=True,text=True)
    out=json.loads((d/'media'/'manifest.json').read_text());shutil.rmtree(d);return q.returncode,out,q.stdout
rc,out,_=trial(lambda d,ap:None)
chk('V10 builder: three approved QC-pass clips are allowed with the review record attached',rc==0 and len(out['assets'])==3 and all(a['review']['coach'] for a in out['assets'].values()),(rc,len(out['assets'])))
def noowner(d,ap):ap[0]['owner']=''
def shaoff(d,ap):ap[0]['video_sha256']='0'*64
def heldclip(d,ap):
    h=[t for t in track.values() if t.get('status')=='review_required']
    ap.append({'asset':h[0]['id'].replace(':','--')+'-v1','video_sha256':'x','coach':'c','owner':'o'}) if h else None
def tamper(d,ap):
    f=d/cand[next(iter(cand))]['video'];f.write_bytes(f.read_bytes()+b'x')
def unknown(d,ap):ap.append({'asset':'fedb--not-a-clip-v1','video_sha256':'x','coach':'c','owner':'o'})
for n,f in(('missing owner approval',noowner),('approval pinned to other bytes',shaoff),('a clip held for review',heldclip),('a file changed after review',tamper),('an unknown clip',unknown)):
    rc,out,so=trial(f);chk('V11 builder refuses %s and writes nothing'%n,rc==1 and out.get('assets')==man['assets'],(rc,so[-300:]))
print('%d checks, %d failed'%(len(res),sum(r.startswith('FAIL') for r in res)));print('ALL PASS' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
