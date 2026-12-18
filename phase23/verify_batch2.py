"""Verify cumulative Phase 23 release candidates and retain versioned batch provenance.
Run: python phase23/verify_batch2.py. All current media decoded; previous hashes preserved.
No app, catalog, identity or synchronization edits.
"""
from verify import sha,probe,dec,image,diff
from render_batch2 import ASSETS2,ROOT
import json,time,statistics
from PIL import Image,ImageDraw
CAT=ROOT/'catalog-snapshot.json'
BASE='1c3e0f284851ed98028399b94b8e8042de8f4f4c'
# Individual, explicit QC decisions from the pose inspection. A candidate still requires owner/coach approval.
HOLD={
 'powerclean':'Prototype only. Turnover and bar/hand path during receiving and return need weightlifting coach verification; not for client display.',
 'powersnatch':'Prototype only. Turnover and overhead receiving/controlled return require a dedicated wrist/shoulder rig and expert review.',
 'halo':'Prototype retained because the behind-head bell path and wrist rotation are partly occluded; use text fallback.',
 'haloext':'Prototype retained because behind-head bell orientation and elbow extension transition need clearer camera/rig.',
 'bandpull':'Knee-loop position is partially occluded by the legs. Do not substitute for a conventional pull-up or enable until band routing visible.',
 'band2':'Improved horizontal arm arc, but initial hand positions overlap substantially in the oblique view. Keep held until a clearer camera proves the band setup.',
}
NOTES={
 'shrug2':'Fixed skull/torso; scapular elevation isolated with straight arms and bar rise. Modest amplitude intentional.',
 'bridge2':'Oblique view separates feet and plates; upper-back contact fixed and hip rise clear. Padded bar contact schematic.',
 'bird2':'Far leg reaches with near arm; supporting opposite contact points visible. No alternating side depicted.',
 'front2':'Oblique view shows bar on front shoulders, both plates and high elbows; clean rack fingers schematic.',
 'swing2':'Bell orientation follows arms; backswing, tall finish and return illustrated at slowed teaching tempo. Ballistic timing simplified.',
 'pullup':'Bar grip fixed; chin clears bar, body rises and lowers; palm orientation schematic.',
 'hipthrust':'Bench supports upper back; feet fixed, hip extension in an arc; padded bar and seat schematic.',
 'bulgarian':'Rear foot visibly on elevated bench; front knee bends and extends, loaded by two dumbbells.',
 'rearlunge':'Separate step-back, descent, ascent and return; rear foot movement distinct from stationary split squat.',
 'trap':'Hexagon frame visible with independent plates and side handles; no straight cross-shaft across torso. Bar returns to floor.',
 'barrow':'Hip hinge held while bar travels toward ribs and back.',
 'dbrow':'Opposite hand and knee on bench; near arm drives elbow toward hip; no torso rotation intended.',
 'incline':'Angled back pad, planted feet and pressing path visible. Far-side arm projection simplified.',
 'seatpress':'Seated upright against back support with two independent dumbbells, overhead elbow extension.',
 'hammer':'Both elbows held near sides; neutral-grip dumbbell orientation. No alternate-arm mapping.',
 'rope':'High-pulley rope branches separate; upper arm fixed and elbow extension shown.',
 'facepull':'High cable and two rope ends toward face, elbows out; exact wrist rotation stylized.',
 'cablepress':'Two pulleys behind torso; bilateral pressing path. Standing-specific, not seated Cable Chest Press.',
 'legpress':'Sled travels on angled rails; platform and feet move together; seated pelvis fixed. Generic sled, no safety mechanism represented.',
 'legcurl':'Prone torso stays on pad; roller rises with ankle as knee flexes, then returns.',
 'seatcalf':'Foot balls stay on platform; heel raises, thigh pad moves with knee; machine schematic.',
 'deadbug':'Opposite arm and leg reach from supine setup; pelvis and head anchored, no alternating side depicted.',
 'erband':'Elbow fixed at side, lateral forearm rotation against elbow-height band; depth foreshortened.',
 'kbext':'Both elbows overhead; kettlebell follows bend behind head and extension. Wrist orientation stylized.',
 'plyopush':'Distinct descent, explosive hand release, soft return and reset. Flight abbreviated for clarity.',
}
def main():
 t0=time.perf_counter();catalog=json.loads(CAT.read_text());lookup={x['id']:x for x in catalog};assert len(catalog)==len(lookup)==924
 assert len({x[0] for x in ASSETS2})==len(ASSETS2)
 prior=json.loads((ROOT/'docs/qc-results-batch1.json').read_text())
 recs={x['id']:x for x in prior['assets']}
 batch=[];imgs=[]
 for id,scene,ver,dur,camera,cue in ASSETS2:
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
 for r in prior['assets']:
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
 stats={'definitions':len(catalog),'rendered':len(completed),'qc_passed':len(approved),'review_required':sum(x['status']=='review_required' for x in completed),'pending':len(catalog)-len(completed),'batch2_rendered':len(batch),'batch2_revisions':sum(x['version']==2 for x in batch),'batch2_new_ids':sum(x['version']==1 for x in batch),'batch2_qc_passed':sum(x['status']=='qc_passed' for x in batch),'batch2_review_required':sum(x['status']=='review_required' for x in batch),'superseded_render_count':len([x for x in batch if x['version']==2]),'video_bytes':sum(x['video_bytes'] for x in completed),'poster_bytes':sum(x['poster_bytes'] for x in completed),'candidate_video_bytes':sum(x['video_bytes'] for x in approved),'candidate_poster_bytes':sum(x['poster_bytes'] for x in approved),'median_video_bytes':statistics.median(x['video_bytes'] for x in completed),'max_video_bytes':max(x['video_bytes'] for x in completed),'batch2_median_local_decode_ms':statistics.median(x['decode_ms'] for x in batch),'batch2_max_local_decode_ms':max(x['decode_ms'] for x in batch),'max_seam_mad':max(x['seam_mad'] for x in completed),'decoded_frames':sum(x['decoded_frames'] for x in completed),'batch2_decoded_frames':sum(x['decoded_frames'] for x in batch),'qc_wall_seconds':round(time.perf_counter()-t0,1)}
 (ROOT/'docs/qc-results.json').write_text(json.dumps({'summary':stats,'assets':allrecs},indent=2)+'\n')
 (ROOT/'docs/qc-results-batch2.json').write_text(json.dumps({'summary':stats,'assets':batch},indent=2)+'\n')
 for start in range(0,len(imgs),11):
    subset=imgs[start:start+11];sheet=Image.new('RGB',(900,125*len(subset)),'white');d=ImageDraw.Draw(sheet)
    for i,(scene,frames) in enumerate(subset):
      d.text((4,i*125+50),scene,fill='#27343e')
      for j,im in enumerate(frames):sheet.paste(im.resize((150,125)),(145+j*150,i*125))
    sheet.save(ROOT/'docs'/f'batch2-contact-{start//11+1}.jpg',quality=70,optimize=True)
 print(json.dumps(stats,indent=2))
if __name__=='__main__':main()
