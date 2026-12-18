"""Verify cumulative Phase 23 release candidates and retain versioned batch provenance.
Run: python phase23/verify_batch6.py. All current media decoded; previous hashes preserved.
No app, catalog, identity or synchronization edits.
"""
from verify import sha,probe,dec,image,diff
from render_batch6 import ASSETS6,ROOT
import json,time,statistics
from PIL import Image,ImageDraw
CAT=ROOT/'catalog-snapshot.json'
BASE='1c3e0f284851ed98028399b94b8e8042de8f4f4c'
# Individual, explicit QC decisions from the pose inspection. A candidate still requires owner/coach approval.
HOLD={
 'toesbar':'Strict pike trajectory with bar and hand support visible; peak toe-to-bar contact, body lean and leg overlap are still too ambiguous in the camera for client demonstration.',
 'negativepull':'Dedicated 3+ second eccentric and separate box-assisted reset introduced; step clearance and setup during the reset need full-motion coach confirmation.',
}
NOTES={
 'wedgesquat':'Barbell variant of custom definition; distinct colored heel wedge remains under fixed feet throughout, knee travel forward.',
 'slthrust':'Upper back contact on bench, one heel planted and opposite leg lifted; distinguish from bilateral and floor bridge.',
 'dbthrust':'One transverse dumbbell across fixed hip contact and two feet on ground; bench supports upper back.',
 'neutralpull':'Parallel handles distinct from transverse pull-up bar, close neutral grip and controlled vertical ascent/return; grip schematic.',
 'sarope':'One cable handle, upper arm stationary and opposite arm unloaded; distinct from bilateral rope.',
 'ringrow':'Fixed suspension anchor, two independent suspended rings and straight body with heels on floor; handles pull toward chest.',
 'chairraise':'Forearm pads and fixed backrest; bent knees rise with small pelvic lift, hanging feet clear floor.',
 'slpress':'One centered platform foot, far foot resting off platform; matching sled/foot travel, restrained seated pelvis. Generic sled.',
 'barsplit':'Stationary staggered stance, rear knee descends, bar remains on back; not walking/jumping lunge.',
 'pendlay':'Near-horizontal torso and bar returns to floor; distinct from continuous bent-over row.',
 'assistdip':'Moving pad supports bent knees and follows descent/ascent; fixed parallel handles and tower indicate assistance.',
 'latpullover':'High cable and straight-arm sweep toward thighs with mild fixed hinge; exact separate custom ID.',
 'altcurl':'Two dumbbells move one after the other; each handle rotates to imply supination. Grip detail schematic.',
 'inclinecurl':'Supported incline back pad and upper arms hang while both elbows flex.',
 'onepreacher':'One dumbbell only, supported upper arm and fixed angled pad, non-working hand unloaded.',
 'cablecurl':'Single low pulley and bilateral straight bar, still upper arms.',
 'vpush':'Distinct rigid V attachment and elbow-only extension with high pulley.',
 'ropeoh':'Low pulley behind torso, separate rope ends, overhead upper arms fixed while elbows flex and extend.',
 'machcalf':'Shoulder restraint travels with body, stance forefeet on fixed raised block; machine-specific variant.',
 'pecdeck':'Seated back support and paired machine arms converge with handles held; generic equipment. Not cable crossover or dumbbell fly.',
 'inclinerow':'Chest supported on incline pad, independent neutral-grip dumbbells row to sides.',
 'dblunge':'Rear foot remains fixed during leading foot step and return, separate lowering/raising phase, two dumbbells.',
}
def geometry_checks():
 import render_batch6 as render
 original=render.joint3;report={}
 try:
    for row in ASSETS6:
      vals=[]
      def monitored(a,b,L,M,pole):
        d=render.vn(render.vsub(b,a));e=original(a,b,L,M,pole)
        vals.append(max(0,d-(L+M),abs(L-M)-d))
        return e
      render.joint3=monitored
      for i in range(row[3]*24):render.draw6(row[1],i/(row[3]*24))
      if vals:
        worst=max(vals);assert worst<1.5,(row[1],worst)
        report[row[1]]={'joint_solutions':len(vals),'max_endpoint_reach_excess_px':round(worst,4)}
      else:report[row[1]]={'joint_solutions':0,'note':'Analytic coordinate/angle path; 3D IK reach check not applicable.'}
 finally:render.joint3=original
 (ROOT/'docs/batch6-rig-checks.json').write_text(json.dumps(report,indent=2)+'\n')
 return report
def main():
 t0=time.perf_counter();geometry_checks();catalog=json.loads(CAT.read_text());lookup={x['id']:x for x in catalog};assert len(catalog)==len(lookup)==924
 assert len({x[0] for x in ASSETS6})==len(ASSETS6)
 prior=json.loads((ROOT/'docs/qc-results-through-batch5.json').read_text())
 recs={x['id']:x for x in prior['assets']}
 batch=[];imgs=[]
 for id,scene,ver,dur,camera,cue in ASSETS6:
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
 for r in prior['assets']+json.loads((ROOT/'docs/qc-results-batch1.json').read_text())['assets']+json.loads((ROOT/'docs/qc-results-batch2.json').read_text())['assets']+json.loads((ROOT/'docs/qc-results-batch3.json').read_text())['assets']+json.loads((ROOT/'docs/qc-results-batch4.json').read_text())['assets']+json.loads((ROOT/'docs/qc-results-batch5.json').read_text())['assets']:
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
 stats={'definitions':len(catalog),'rendered':len(completed),'qc_passed':len(approved),'review_required':sum(x['status']=='review_required' for x in completed),'pending':len(catalog)-len(completed),'batch6_rendered':len(batch),'batch6_revisions':sum(x['version']>1 for x in batch),'batch6_new_ids':sum(x['version']==1 for x in batch),'batch6_qc_passed':sum(x['status']=='qc_passed' for x in batch),'batch6_review_required':sum(x['status']=='review_required' for x in batch),'superseded_render_count':prior['summary']['superseded_render_count']+sum(x['version']>1 for x in batch),'video_bytes':sum(x['video_bytes'] for x in completed),'poster_bytes':sum(x['poster_bytes'] for x in completed),'candidate_video_bytes':sum(x['video_bytes'] for x in approved),'candidate_poster_bytes':sum(x['poster_bytes'] for x in approved),'median_video_bytes':statistics.median(x['video_bytes'] for x in completed),'max_video_bytes':max(x['video_bytes'] for x in completed),'batch6_median_local_decode_ms':statistics.median(x['decode_ms'] for x in batch),'batch6_max_local_decode_ms':max(x['decode_ms'] for x in batch),'max_seam_mad':max(x['seam_mad'] for x in completed),'decoded_frames':sum(x['decoded_frames'] for x in completed),'batch6_decoded_frames':sum(x['decoded_frames'] for x in batch),'qc_wall_seconds':round(time.perf_counter()-t0,1)}
 (ROOT/'docs/qc-results.json').write_text(json.dumps({'summary':stats,'assets':allrecs},indent=2)+'\n')
 (ROOT/'docs/qc-results-batch6.json').write_text(json.dumps({'summary':stats,'assets':batch},indent=2)+'\n')
 for start in range(0,len(imgs),11):
    subset=imgs[start:start+11];sheet=Image.new('RGB',(900,125*len(subset)),'white');d=ImageDraw.Draw(sheet)
    for i,(scene,frames) in enumerate(subset):
      d.text((4,i*125+50),scene,fill='#27343e')
      for j,im in enumerate(frames):sheet.paste(im.resize((150,125)),(145+j*150,i*125))
    sheet.save(ROOT/'docs'/f'batch6-contact-{start//11+1}.jpg',quality=70,optimize=True)
 print(json.dumps(stats,indent=2))
if __name__=='__main__':main()
