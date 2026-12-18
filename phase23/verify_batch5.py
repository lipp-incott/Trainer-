"""Verify cumulative Phase 23 release candidates and retain versioned batch provenance.
Run: python phase23/verify_batch5.py. All current media decoded; previous hashes preserved.
No app, catalog, identity or synchronization edits.
"""
from verify import sha,probe,dec,image,diff
from render_batch5 import ASSETS5,ROOT
import json,time,statistics
from PIL import Image,ImageDraw
CAT=ROOT/'catalog-snapshot.json'
BASE='1c3e0f284851ed98028399b94b8e8042de8f4f4c'
# Individual, explicit QC decisions from the pose inspection. A candidate still requires owner/coach approval.
HOLD={
 'pclean2':'Floor/extension/receiving phases and rig reach corrected; front-rack wrist turnover and controlled lowering remain schematic, and must be manually verified by a weightlifting coach before client display.',
 'psnatch2':'Wide-grip turnover, catch and stand now explicit; wrist rotation, receiving foot placement and lowering need manual weightlifting coach verification. Excluded rather than claiming full technique accuracy.',
}
NOTES={
 'halo2':'Two hands remain on horns; bell starts inverted, travels past ears and behind head. Synchronized overhead inset exposes the naturally occluded rear path. Grip details remain schematic.',
 'haloext2':'Behind-head pause, separate overhead extension and lowering, then completion; same two grips and overhead inset. Check upper arm and wrist alignment in review.',
 'boxjump3':'Explicit take-off, arcing flight with foot clearance above front edge, bent-knee landing, stand and separate step-down. Slowed teaching sequence; coach must check landing mechanics.',
 'tuckjump2':'Fixed thigh/shin link lengths, countermovement, flight tuck and extension before landing with both feet. Slowed illustration, not measured ballistic timing.',
 'clam3':'Side-lying vertical hip stack, fixed touching feet and 3D upper-thigh rotation; elevated oblique camera exposes separation without rotating pelvis.',
 'cossack3':'3D knee bend plane advances loaded knee toward toe direction; extended leg remains nearly straight with toes raised; front oblique view.',
 'landmine2':'Fixed anchor and constant-radius sleeve arc; plate sits behind distinct grip, elbow below wrist at setup, hand stays attached. Generic landmine apparatus.',
 'pushpress2':'Vertical dip, leg drive before overhead finish; heels rise around forefeet and no second receiving dip. Front rack/overhead hand contact schematic; coach review still required.',
 'cleanpull2':'Narrower clean grip, near-constant first-pull back angle, close bar and straight arm reach, hip/knee/ankle extension and shrug; no turnover.',
 'snatchpull2':'Wider grip, straight arm reach and close bar, extension and shrug distinct from clean grip; no turnover.',
 'tke2':'Staggered stance and single knee band loop on near leg; fixed working foot and fixed anterior anchor, visible posterior loop. Coach to verify band setup.',
}
def geometry_checks():
 import render_batch5 as render
 original=render.joint3;report={}
 try:
    for row in ASSETS5:
      vals=[]
      def monitored(a,b,L,M,pole):
        d=render.vn(render.vsub(b,a));e=original(a,b,L,M,pole)
        vals.append(max(0,d-(L+M),abs(L-M)-d))
        return e
      render.joint3=monitored
      for i in range(row[3]*24):render.draw5(row[1],i/(row[3]*24))
      if vals:
        worst=max(vals);assert worst<1.5,(row[1],worst)
        report[row[1]]={'joint_solutions':len(vals),'max_endpoint_reach_excess_px':round(worst,4)}
      else:report[row[1]]={'joint_solutions':0,'note':'Analytic coordinate/angle path; 3D IK reach check not applicable.'}
 finally:render.joint3=original
 (ROOT/'docs/batch5-rig-checks.json').write_text(json.dumps(report,indent=2)+'\n')
 return report
def main():
 t0=time.perf_counter();geometry_checks();catalog=json.loads(CAT.read_text());lookup={x['id']:x for x in catalog};assert len(catalog)==len(lookup)==924
 assert len({x[0] for x in ASSETS5})==len(ASSETS5)
 prior=json.loads((ROOT/'docs/qc-results-through-batch4.json').read_text())
 recs={x['id']:x for x in prior['assets']}
 batch=[];imgs=[]
 for id,scene,ver,dur,camera,cue in ASSETS5:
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
 for r in prior['assets']+json.loads((ROOT/'docs/qc-results-batch1.json').read_text())['assets']+json.loads((ROOT/'docs/qc-results-batch2.json').read_text())['assets']+json.loads((ROOT/'docs/qc-results-batch3.json').read_text())['assets']+json.loads((ROOT/'docs/qc-results-batch4.json').read_text())['assets']:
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
 stats={'definitions':len(catalog),'rendered':len(completed),'qc_passed':len(approved),'review_required':sum(x['status']=='review_required' for x in completed),'pending':len(catalog)-len(completed),'batch5_rendered':len(batch),'batch5_revisions':sum(x['version']>1 for x in batch),'batch5_new_ids':sum(x['version']==1 for x in batch),'batch5_qc_passed':sum(x['status']=='qc_passed' for x in batch),'batch5_review_required':sum(x['status']=='review_required' for x in batch),'superseded_render_count':prior['summary']['superseded_render_count']+sum(x['version']>1 for x in batch),'video_bytes':sum(x['video_bytes'] for x in completed),'poster_bytes':sum(x['poster_bytes'] for x in completed),'candidate_video_bytes':sum(x['video_bytes'] for x in approved),'candidate_poster_bytes':sum(x['poster_bytes'] for x in approved),'median_video_bytes':statistics.median(x['video_bytes'] for x in completed),'max_video_bytes':max(x['video_bytes'] for x in completed),'batch5_median_local_decode_ms':statistics.median(x['decode_ms'] for x in batch),'batch5_max_local_decode_ms':max(x['decode_ms'] for x in batch),'max_seam_mad':max(x['seam_mad'] for x in completed),'decoded_frames':sum(x['decoded_frames'] for x in completed),'batch5_decoded_frames':sum(x['decoded_frames'] for x in batch),'qc_wall_seconds':round(time.perf_counter()-t0,1)}
 (ROOT/'docs/qc-results.json').write_text(json.dumps({'summary':stats,'assets':allrecs},indent=2)+'\n')
 (ROOT/'docs/qc-results-batch5.json').write_text(json.dumps({'summary':stats,'assets':batch},indent=2)+'\n')
 for start in range(0,len(imgs),11):
    subset=imgs[start:start+11];sheet=Image.new('RGB',(900,125*len(subset)),'white');d=ImageDraw.Draw(sheet)
    for i,(scene,frames) in enumerate(subset):
      d.text((4,i*125+50),scene,fill='#27343e')
      for j,im in enumerate(frames):sheet.paste(im.resize((150,125)),(145+j*150,i*125))
    sheet.save(ROOT/'docs'/f'batch5-contact-{start//11+1}.jpg',quality=70,optimize=True)
 print(json.dumps(stats,indent=2))
if __name__=='__main__':main()
