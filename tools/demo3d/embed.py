"""Writes tools/demo3d/app.js and the table of approved 3D motions into index.html. Then run testkit/tests/build_client_app.py.
  python3 tools/demo3d/embed.py            write
  python3 tools/demo3d/embed.py --check    fail if index.html is not up to date
  python3 tools/demo3d/embed.py --hashes   the value a review of each candidate is pinned to
  python3 tools/demo3d/embed.py --review   print the table of ALL candidates, for a review copy (window.TL_D3_REVIEW). Never goes into index.html.
An approval counts only with a coach, the owner's approval and the exact files that were reviewed: motion, body, skin, equipment and player."""
import hashlib,json,re,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];APP=ROOT/'index.html'
C=json.loads((HERE/'candidates.json').read_text(encoding='utf-8'));DIR=ROOT/'media/demo3d'/C['snapshot'];SEX=C['body'];ON=1
ids=set(json.loads((ROOT/'media/exercise-ids.json').read_text(encoding='utf-8'))['definitions'].values())
def files(motion):
    clip=DIR/'clips'/f'{motion}-{SEX}.bin';b=clip.read_bytes();h=json.loads(b[8:struct.unpack('<I',b[4:8])[0]])
    if hashlib.sha256((DIR/'rigs'/(h['rig']+'.bin')).read_bytes()).hexdigest()!=h['rigHash']:sys.exit('Body does not belong to the motion: '+motion)
    eq=sorted({x for x in [h.get('prop'),h.get('stationary'),*[p[0] for p in h.get('pieces',[])],*h.get('rigid',[])] if x})
    return h,[clip,DIR/'skins'/f'{SEX}.jpg',DIR/'player.js']+[DIR/d/(n+x) for d,L in(('rigs',[h['rig']]),('equipment',eq)) for n in L for x in('.bin','.json')]
def digest(motion):
    d=hashlib.sha256()
    for f in files(motion)[1]:d.update(f.relative_to(DIR).as_posix().encode()+hashlib.sha256(f.read_bytes()).digest())
    return d.hexdigest()
def key(m):return m['name'],m['variation']
NO={(r['name'],r['variation'],r['motion']) for r in C.get('rejected',[])}
def table(rows):
    T={}
    for m in rows:
        if (*key(m),m['motion']) in NO:sys.exit('Rejected by the owner: %s %s'%key(m))
        x=T.setdefault(m['name'],{'id':m['id'],'v':{}})
        if x['id']!=m['id'] or m['variation'] in x['v']:sys.exit('Listed twice: %s %s'%key(m))
        if m['id'] not in ids:sys.exit('Unknown exercise id: '+m['id'])
        if len(files(m['motion'])[0]['counts'])!=len(m['muscles'])+1:sys.exit('Muscles do not fit the motion: '+m['motion'])
        x['v'][m['variation']]={'m':m['motion'],'mu':m['muscles']}
    return T
def main(a):
    if '--hashes' in a:
        for m in C['motions']:print(digest(m['motion']),m['motion'],'|',*key(m),sep=' ')
        return
    if '--review' in a:return print(json.dumps(table(C['motions']),ensure_ascii=False,separators=(',',':')))
    by={(*key(m),m['id'],m['motion']):m for m in C['motions']};ok=[]
    for r in json.loads((HERE/'approvals.json').read_text(encoding='utf-8'))['approved']:
        m=by.get((r.get('name'),r.get('variation',''),r.get('id'),r.get('motion')))
        if not m:sys.exit('Approval without a candidate: %s'%r)
        if not str(r.get('coach') or '').strip() or not str(r.get('owner') or '').strip():sys.exit('Approval without coach and owner: %s'%r)
        if r.get('sha256')!=digest(m['motion']):sys.exit('The files changed after the review: '+m['motion'])
        ok.append(m)
    line='const D3ON=%d,D3V=%s,D3B=%s,D3AC=\'#f2503a\',D3N=%d,D3T=%s;'%(ON,json.dumps(C['snapshot']),json.dumps(SEX),len(ok),json.dumps(table(ok),ensure_ascii=False,separators=(',',':')))
    block=(HERE/'app.js').read_text(encoding='utf-8').replace('/*D3T*/',line,1)
    s=open(APP,encoding='utf-8',newline='').read()
    new,n=re.subn(r'/\* ===== 1\.6\.0 3D exercise demonstrations\..*?/\* ===== end of 3D exercise demonstrations ===== \*/\n',lambda m:block,s,flags=re.S)
    if n!=1:sys.exit('Block for the 3D demonstrations not found in index.html')
    if '--check' in a:sys.exit(0 if new==s else 'index.html is not up to date: run tools/demo3d/embed.py')
    open(APP,'w',encoding='utf-8',newline='').write(new);print(len(ok),'approved motions,',len(C['motions']),'candidates')
if __name__=='__main__':main(sys.argv[1:])
