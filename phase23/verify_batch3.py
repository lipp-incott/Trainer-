"""Verify cumulative Phase 23 release candidates and retain versioned batch provenance.
Run: python phase23/verify_batch3.py. All current media decoded; previous hashes preserved.
No app, catalog, identity or synchronization edits.
"""
from verify import sha,probe,dec,image,diff
from render_batch3 import ASSETS3,ROOT
import json,time,statistics
from PIL import Image,ImageDraw
CAT=ROOT/'catalog-snapshot.json'
BASE='1c3e0f284851ed98028399b94b8e8042de8f4f4c'
# Individual, explicit QC decisions from the pose inspection. A candidate still requires owner/coach approval.
HOLD={
 'preacher':'EZ bar illustration conflicts with catalog barbell classification; resolve straight-bar intent and pad contact before enabling.',
 'boxjump':'Return currently slides both feet from box together; needs a deliberate step-off reset and more natural landing.',
 'tuckjump':'Tuck/landing pose lengths and airborne timing need refinement before client demonstration.',
 'cossack':'Frontal working-knee tracking and extended-foot orientation need correction before demonstration.',
 'slbridge':'Free leg and hands overlap; support and hugged-knee variant need clearer pose and confirmation.',
 'pushpress':'Dip/drive and overhead transition require independent barbell coach review and timing refinement.',
 'cleanpull':'Straight-arm extension and shrug timing need a dedicated rig; do not substitute for a clean.',
 'snatchpull':'Wide-grip extension timing and foot pressure need review; do not substitute for a snatch.',
 'clam':'Side-lying stacked hips and feet contact are not clear in this projection; revise camera.',
 'seatedcurl':'Thigh restraint and lower-leg roller contact are too schematic; refine machine illustration.',
 'stepup':'Leading and trailing foot clearance around the box edge is ambiguous; refine stepping phases.',
 'hack':'Sled shoulder contact and platform geometry need clearer machine depiction before enabling.',
 'landmine':'Anchored arc revised, but grip/plate contact and press alignment need further review.',
}
NOTES={
 'band3':'Near-front projection separates arms at full horizontal abduction and exposes the band; starting grip still foreshortened.',
 'assisted2':'Visible band strand routed beneath bent knee and anchored overhead; coach to inspect actual secure band setup.',
 'inclinebar':'Barbell press with incline back pad and both plates; forearm alignment and hand detail schematic.',
 'gm':'Rear shoulder bar position and hip hinge distinguish from deadlift; fixed feet.',
 'dips':'Hands fixed on parallel rails; upright torso and flexing elbows, triceps-oriented range.',
 'fly':'Independent dumbbells follow opening arc; bench and shoulder position identifiable.',
 'revfly':'Inclined chest-supported rear-delt fly; avoid mapping to standing variants.',
 'skull':'EZ bar distinction, fixed upper arms and elbow flexion toward head; grip schematic.',
 'concurl':'One dumbbell and seated inner-thigh brace; isolated elbow bend.',
 'crossover':'High bilateral cables converge down and forward; grip schematic.',
 'pallof':'Lateral cable tension and forward two-hand press with stationary trunk.',
 'straightarm':'Single high pulley and bar sweep toward thighs with fixed elbow angle.',
 'vbar':'Close neutral attachment distinct from wide-grip bar; seated pull to upper chest.',
 'singlelat':'One handle descends while opposite hand remains still; front camera.',
 'backext':'Supported thigh pad and fixed lower legs; hip flexion and return to straight line.',
 'slrdl':'Single stance leg, counterbalancing rear leg and two dumbbells; hips illustrated schematically.',
 'bandwalk':'Front-facing side steps with band visible above knees; maintain lateral tension.',
 'tibialis':'Wall support and heel-grounded toe lift; ankle excursion deliberately modest.',
 'slcalf':'Single-leg support on raised surface, hand balance and heel movement; exact toe contact schematic.',
}
def main():
 t0=time.perf_counter();catalog=json.loads(CAT.read_text());lookup={x['id']:x for x in catalog};assert len(catalog)==len(lookup)==924
 assert len({x[0] for x in ASSETS3})==len(ASSETS3)
 prior=json.loads((ROOT/'docs/qc-results-through-batch2.json').read_text())
 recs={x['id']:x for x in prior['assets']}
 batch=[];imgs=[]
 for id,scene,ver,dur,camera,cue in ASSETS3:
    assert id in lookup
    if id in recs:assert ver>recs[id].get('version',0)
    stem=id.replace(':','--')+f'-v{ver}';p=ROOT/'media'/(stem+'.mp4');poster=ROOT/'media'/(stem+'.jpg')
    info=probe(p);v=info['streams'][0]
    assert len(info['streams'])==1 and v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and v['profile']=='Constrained Baseline'
    assert (v['width'],v['height'],v['r_frame_rate'])==(480,400,'24/1') and abs(float(info['format']['duration'])-dur)<.05
    assert p.stat().st_size<=150000 and poster.stat().st_size<=25000
    b=p.read_bytes();assert 0<=b.find(b'moov')<b.find(b'mdat')
    raw,ms=dec(p);n=len(raw)//(480*400*3);assert n==dur*24
    first,last=image(raw,0),image(raw,n-1);seam=diff(first,last);movement=max(diff(first,image(raw,i)) for i in range(0,n,4))
    assert seam<1.5 and movement>.3,(scene,seam,movement)
    with Image.open(poster) as im:assert im.size==(480,400) and im.format=='JPEG';im.verify()
    status='review_required' if scene in HOLD else 'qc_passed'
    r=dict(id=id,name=lookup[id]['name'],equipment=lookup[id]['equipment'],status=status,version=ver,
       video='phase23/media/'+p.name,poster='phase23/media/'+poster.name,format='video/mp4',poster_format='image/jpeg',codec='h264',profile=v['profile'],width=480,height=400,fps=24,duration_s=dur,video_bytes=p.stat().st_size,poster_bytes=poster.stat().st_size,video_sha256=sha(p),poster_sha256=sha(poster),camera=camera,loop=True,cue=cue,note=HOLD.get(scene,NOTES.get(scene)),decode_ms=ms,seam_mad=seam,movement_mad=movement,decoded_frames=n)
    assert r['note'],scene
    batch.append(r);recs[id]=r
    imgs.append((scene,[image(raw,int((n-1)*t)) for t in (0,.25,.52,.72,.95)]))
 # Independently verify all previous file hashes, including superseded v1 prototypes, while retaining latest per ID.
 for r in prior['assets']+json.loads((ROOT/'docs/qc-results-batch1.json').read_text())['assets']+json.loads((ROOT/'docs/qc-results-batch2.json').read_text())['assets']:
    if 'video' not in r:continue
    assert sha(ROOT.parent/r['video'])==r['video_sha256']
    assert sha(ROOT.parent/r['poster'])==r['poster_sha256']
 allrecs=list(recs.values());completed=[x for x in allrecs if 'video' in x]
 approved=[{k:v for k,v in x.items() if k not in ('decode_ms','seam_mad','movement_mad','decoded_frames')} for x in allrecs if x['status']=='qc_passed']
 assert len({x['id'] for x in approved})==len(approved)
 tracker=[{**x,**recs.get(x['id'],dict(status='pending',note='No original motion asset. Keep correct legacy still/text fallback.'))} for x in catalog]
 manifest={'schema':1,'release':'1.2.8','baseline':BASE,'gate':'QC-pass candidates only; independently review and explicitly approve D-007 before enabling. Exact ID + name + equipment validation against final candidate required.','assets':approved}
 (ROOT/'media-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 (ROOT/'production-tracker.json').write_text(json.dumps(tracker,separators=(',',':'))+'\n')
 stats={'definitions':len(catalog),'rendered':len(completed),'qc_passed':len(approved),'review_required':sum(x['status']=='review_required' for x in completed),'pending':len(catalog)-len(completed),'batch3_rendered':len(batch),'batch3_revisions':sum(x['version']>1 for x in batch),'batch3_new_ids':sum(x['version']==1 for x in batch),'batch3_qc_passed':sum(x['status']=='qc_passed' for x in batch),'batch3_review_required':sum(x['status']=='review_required' for x in batch),'superseded_render_count':prior['summary']['superseded_render_count']+sum(x['version']>1 for x in batch),'video_bytes':sum(x['video_bytes'] for x in completed),'poster_bytes':sum(x['poster_bytes'] for x in completed),'candidate_video_bytes':sum(x['video_bytes'] for x in approved),'candidate_poster_bytes':sum(x['poster_bytes'] for x in approved),'median_video_bytes':statistics.median(x['video_bytes'] for x in completed),'max_video_bytes':max(x['video_bytes'] for x in completed),'batch3_median_local_decode_ms':statistics.median(x['decode_ms'] for x in batch),'batch3_max_local_decode_ms':max(x['decode_ms'] for x in batch),'max_seam_mad':max(x['seam_mad'] for x in completed),'decoded_frames':sum(x['decoded_frames'] for x in completed),'batch3_decoded_frames':sum(x['decoded_frames'] for x in batch),'qc_wall_seconds':round(time.perf_counter()-t0,1)}
 (ROOT/'docs/qc-results.json').write_text(json.dumps({'summary':stats,'assets':allrecs},indent=2)+'\n')
 (ROOT/'docs/qc-results-batch3.json').write_text(json.dumps({'summary':stats,'assets':batch},indent=2)+'\n')
 for start in range(0,len(imgs),11):
    subset=imgs[start:start+11];sheet=Image.new('RGB',(900,125*len(subset)),'white');d=ImageDraw.Draw(sheet)
    for i,(scene,frames) in enumerate(subset):
      d.text((4,i*125+50),scene,fill='#27343e')
      for j,im in enumerate(frames):sheet.paste(im.resize((150,125)),(145+j*150,i*125))
    sheet.save(ROOT/'docs'/f'batch3-contact-{start//11+1}.jpg',quality=70,optimize=True)
 print(json.dumps(stats,indent=2))
if __name__=='__main__':main()
