"""Library 1.2.9: copy licensed Gym visual media (from a local clone of github.com/plataformafitness/exercises-library)
for the matches in media/gymvisual-map.json into media/gymvisual/, and write media/gymvisual-candidates.json.

REFUSES unless media/approvals.json says licences.gymvisual.confirmed = true with a reference (the owner's written
licence confirmation). Files are copied byte-for-byte: no re-encoding, no resizing (licence: 180x180, keep the
"© Gym visual — https://gymvisual.com/" attribution). Candidates are status "mapped"; each still needs its own line in
media/approvals.json (coach + owner) before tools/media_allowlist.py lets it into the app.

  python tools/gymvisual_import.py PATH/TO/exercises-library-clone [--only fedb:barbell-deadlift,...]"""
import sys,json,hashlib,shutil,re
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
def main():
    a=[x for x in sys.argv[1:] if not x.startswith('--')]
    if not a:raise SystemExit(__doc__)
    src=Path(a[0]);only=None
    if '--only' in sys.argv:only=set(sys.argv[sys.argv.index('--only')+1].split(','))
    appr=json.loads((ROOT/'media/approvals.json').read_text(encoding='utf-8'))
    lic=(appr.get('licences') or {}).get('gymvisual') or {}
    if lic.get('confirmed') is not True or not str(lic.get('reference','')).strip():
        raise SystemExit('REFUSED: no confirmed Gym visual licence in media/approvals.json (licences.gymvisual). Nothing copied.')
    gv={g['id']:g for g in json.load(open(src/'data/exercises.json',encoding='utf-8'))}
    cat={c['id']:c for c in json.load(open(ROOT/'phase23/catalog-snapshot.json',encoding='utf-8'))}
    mp=json.load(open(ROOT/'media/gymvisual-map.json',encoding='utf-8'))['map']
    out=ROOT/'media/gymvisual';out.mkdir(exist_ok=True);recs=[]
    for oid,m in sorted(mp.items()):
        if only and oid not in only:continue
        g=gv[m['gv_id']];c=cat[oid];stem=oid.replace(':','--')+'-gv'+g['id']+'-v1'
        if not re.match(r'^[a-z0-9][a-z0-9-]*-v[0-9]+$',stem):print('skip (id not file-safe):',oid);continue
        vs=src/g['gif_url'];ps=src/g['image'];vd=out/(stem+'.gif');pd=out/(stem+'.jpg')
        shutil.copyfile(vs,vd);shutil.copyfile(ps,pd)
        w,h=Image.open(vd).size;vb=vd.read_bytes();pb=pd.read_bytes()
        recs.append({'id':oid,'name':c['name'],'equipment':c['equipment'],'status':'mapped','source':'gymvisual','source_id':g['id'],'source_name':g['name'],
                     'match':m['match'],'video':'media/gymvisual/'+stem+'.gif','poster':'media/gymvisual/'+stem+'.jpg','format':'image/gif','width':w,'height':h,
                     'video_bytes':len(vb),'video_sha256':hashlib.sha256(vb).hexdigest(),'poster_bytes':len(pb),'poster_sha256':hashlib.sha256(pb).hexdigest(),
                     'loop':True,'cue':'','attribution':g.get('attribution','')})
    (ROOT/'media/gymvisual-candidates.json').write_text(json.dumps({'version':1,'source':'github.com/plataformafitness/exercises-library; media (c) Gym visual',
        'licence_reference':lic['reference'],'assets':recs},indent=1,ensure_ascii=False)+'\n',encoding='utf-8')
    print('copied %d clips to media/gymvisual/ (status mapped; approve per clip in media/approvals.json)'%len(recs))
if __name__=='__main__':main()
