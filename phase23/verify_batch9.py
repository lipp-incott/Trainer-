"""Verify cumulative Phase 23 release candidates and retain versioned batch provenance.
Run: python phase23/verify_batch9.py. All current media decoded; previous hashes preserved.
No app, catalog, identity or synchronization edits.
"""
from verify import sha,probe,dec,image,diff
from render_batch9 import ASSETS9,ROOT,NONLOOP9
import json,time,statistics
from PIL import Image,ImageDraw
CAT=ROOT/'catalog-snapshot.json'
BASE='1c3e0f284851ed98028399b94b8e8042de8f4f4c'
# Individual, explicit QC decisions from the pose inspection. A candidate still requires owner/coach approval.
HOLD={
 'sissy':'Weighted support-assisted sissy squat depicted with heels rising and plate at chest; catalog cue on toe elevation conflicts with standard variant. Confirm intended foot/support setup before enabling.',
 'dbsnatch':'One-arm floor-to-overhead trajectory is rendered; turnover and explosive transfer require independent weightlifting technique confirmation before client demonstration.',
}
NOTES={
 'shrugdual':'Generic custom definition permits barbell or dumbbell. Synchronized two panels show both methods, not a single substituted asset.',
 'barshrug':'Pronated barbell in front; straight arms and shoulder elevation.',
 'sissy':'Rack support, weighted plate held against chest, knees move forward while hips and trunk stay aligned.',
 'toetouch':'Nonloop standing hinge/relaxed arm hang, then return; held pose poster; duration is not prescription.',
 'shstretch':'Nonloop cross-body shoulder stretch and release; held pose poster, not a timer.',
 'ohlunge':'Barbell overhead, forward step, lower, return; plate/walking option not implied.',
 'rustwist':'Anchored bent legs and rotated ribcage/shoulder line; alternating sides and clasped hands.',
 'sledpush':'Loaded sled translates with the athlete, hands remain on handles, alternating gait; nonloop.',
 'ohsquat':'Wide grip stays overhead as knees and hips flex/extend.',
 'copenh':'Top leg supported on bench, lower forearm support; bottom leg moves toward top leg. Hold/setup/exit, nonloop.',
 'bosupush':'Dome-up BOSU visible and fixed; controlled inclined push-up. Flat-side-up variant not depicted.',
 'dbexternal':'Side-lying upper arm remains stationary along trunk; dumbbell rotates with forearm.',
 'chestdip':'Paired fixed bars, torso leans forward as arms flex; distinct from upright triceps dips.',
 'lowcross':'Opposite low cable anchors; hands sweep upward to chest midline.',
 'snatchdl':'Wide grip and long arms, floor to standing without turnover; distinct from snatch pull.',
 'cleanfull':'Full-depth front squat catch, turnover and stand. Synchronized side inset omits plates only to expose the elbow path. Nonloop.',
 'cleanpress':'Clean to front rack, stand, distinct strict press and controlled lowering to rack; nonloop. Side inset exposes elbows.',
 'powerclean3':'Revised shallow catch, high elbows/rack and recovery, side inset shows elbow path with plates omitted. Nonloop; no artificial lowering/reset.',
 'powersnatch3':'Revised first/second pull, wide grip, pull-under, partial squat overhead lockout and stand. Nonloop.',
 'negative2':'Revised top-position support, step off then controlled eccentric to dead hang; nonloop eliminates unclear assisted reset.',
 'toesbar2':'Revised oblique fixed bar, explicit planted grip and ankle/toe position toward bar at peak; pike without swing.',
 'crosscrunch2':'Revised moving opposite knee and shoulder rotation, alternating sides; matches catalog instructions rather than planted-knee-only version.',
 'splitjump':'Starting split stance, bring feet together while airborne and return to same split to land. Not alternating lunge jump.',
 'dbsnatch':'One dumbbell, pull and catch overhead, lower to start.',
 'wallball':'Squat, extend, explicit airborne ball/wall contact and receive; illustrative flight path.',
 'cablekick':'One cuffed ankle, cable tracks it to low pulley, other foot fixed and hands brace tower.',
 'closepron':'Close pronated grip on long straight bar, supported seated pull; grip schematic.',
 'singletri':'One overhead dumbbell, upper arm fixed, elbow flexes behind head and extends. Standing option.',
}
def geometry_checks():
 import render_batch9 as render
 import render_batch6 as shared
 import render_batch5 as shared5
 import render_batch8 as shared8
 original=render.joint3;report={}
 try:
    for row in ASSETS9:
      vals=[]
      def monitored(a,b,L,M,pole):
        d=render.vn(render.vsub(b,a));e=original(a,b,L,M,pole)
        vals.append(max(0,d-(L+M),abs(L-M)-d))
        return e
      render.joint3=shared.joint3=shared5.joint3=shared8.joint3=monitored
      for i in range(row[3]*24):render.draw9(row[1],i/(row[3]*24))
      if vals:
        worst=max(vals);assert worst<1.5,(row[1],worst)
        report[row[1]]={'joint_solutions':len(vals),'max_endpoint_reach_excess_px':round(worst,4)}
      else:report[row[1]]={'joint_solutions':0,'note':'Analytic coordinate/angle path; 3D IK reach check not applicable.'}
 finally:render.joint3=shared.joint3=shared5.joint3=shared8.joint3=original
 (ROOT/'docs/batch9-rig-checks.json').write_text(json.dumps(report,indent=2)+'\n')
 return report
def main():
 t0=time.perf_counter();geometry_checks();catalog=json.loads(CAT.read_text());lookup={x['id']:x for x in catalog};assert len(catalog)==len(lookup)==924
 assert len({x[0] for x in ASSETS9})==len(ASSETS9)
 prior=json.loads((ROOT/'docs/qc-results-through-batch8.json').read_text())
 recs={x['id']:x for x in prior['assets']}
 batch=[];imgs=[]
 for id,scene,ver,dur,camera,cue in ASSETS9:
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
    assert (scene in NONLOOP9 or seam<1.5) and movement>.3,(scene,seam,movement)
    with Image.open(poster) as im:assert im.size==(480,400) and im.format=='JPEG';im.verify()
    status='review_required' if scene in HOLD else 'qc_passed'
    r=dict(id=id,name=lookup[id]['name'],equipment=lookup[id]['equipment'],status=status,version=ver,
       video='phase23/media/'+p.name,poster='phase23/media/'+poster.name,format='video/mp4',poster_format='image/jpeg',codec='h264',profile=v['profile'],width=480,height=400,fps=24,duration_s=dur,video_bytes=p.stat().st_size,poster_bytes=poster.stat().st_size,video_sha256=sha(p),poster_sha256=sha(poster),camera=camera,loop=scene not in NONLOOP9,cue=cue,note=HOLD.get(scene,NOTES.get(scene)),decode_ms=ms,seam_mad=seam,movement_mad=movement,decoded_frames=n)
    assert r['note'],scene
    batch.append(r);recs[id]=r
    imgs.append((scene,[image(raw,int((n-1)*t)) for t in (0,.25,.52,.72,.95)]))
 # Independently verify all previous file hashes, including superseded v1 prototypes, while retaining latest per ID.
 for r in prior['assets']+json.loads((ROOT/'docs/qc-results-batch1.json').read_text())['assets']+json.loads((ROOT/'docs/qc-results-batch2.json').read_text())['assets']+json.loads((ROOT/'docs/qc-results-batch3.json').read_text())['assets']+json.loads((ROOT/'docs/qc-results-batch4.json').read_text())['assets']+json.loads((ROOT/'docs/qc-results-batch5.json').read_text())['assets']+json.loads((ROOT/'docs/qc-results-batch6.json').read_text())['assets']+json.loads((ROOT/'docs/qc-results-batch7.json').read_text())['assets']+json.loads((ROOT/'docs/qc-results-batch8.json').read_text())['assets']:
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
 stats={'definitions':len(catalog),'rendered':len(completed),'qc_passed':len(approved),'review_required':sum(x['status']=='review_required' for x in completed),'pending':len(catalog)-len(completed),'batch9_rendered':len(batch),'batch9_revisions':sum(x['version']>1 for x in batch),'batch9_new_ids':sum(x['version']==1 for x in batch),'batch9_qc_passed':sum(x['status']=='qc_passed' for x in batch),'batch9_review_required':sum(x['status']=='review_required' for x in batch),'superseded_render_count':prior['summary']['superseded_render_count']+sum(x['version']>1 for x in batch),'video_bytes':sum(x['video_bytes'] for x in completed),'poster_bytes':sum(x['poster_bytes'] for x in completed),'candidate_video_bytes':sum(x['video_bytes'] for x in approved),'candidate_poster_bytes':sum(x['poster_bytes'] for x in approved),'median_video_bytes':statistics.median(x['video_bytes'] for x in completed),'max_video_bytes':max(x['video_bytes'] for x in completed),'batch9_median_local_decode_ms':statistics.median(x['decode_ms'] for x in batch),'batch9_max_local_decode_ms':max(x['decode_ms'] for x in batch),'max_seam_mad':max(x['seam_mad'] for x in completed if x.get('loop',True)),'decoded_frames':sum(x['decoded_frames'] for x in completed),'batch9_decoded_frames':sum(x['decoded_frames'] for x in batch),'qc_wall_seconds':round(time.perf_counter()-t0,1)}
 (ROOT/'docs/qc-results.json').write_text(json.dumps({'summary':stats,'assets':allrecs},indent=2)+'\n')
 (ROOT/'docs/qc-results-batch9.json').write_text(json.dumps({'summary':stats,'assets':batch},indent=2)+'\n')
 for start in range(0,len(imgs),11):
    subset=imgs[start:start+11];sheet=Image.new('RGB',(900,125*len(subset)),'white');d=ImageDraw.Draw(sheet)
    for i,(scene,frames) in enumerate(subset):
      d.text((4,i*125+50),scene,fill='#27343e')
      for j,im in enumerate(frames):sheet.paste(im.resize((150,125)),(145+j*150,i*125))
    sheet.save(ROOT/'docs'/f'batch9-contact-{start//11+1}.jpg',quality=70,optimize=True)
 print(json.dumps(stats,indent=2))
if __name__=='__main__':main()
