"""Verify cumulative Phase 23 release candidates and retain versioned batch provenance.
Run: python phase23/verify_batch4.py. All current media decoded; previous hashes preserved.
No app, catalog, identity or synchronization edits.
"""
from verify import sha,probe,dec,image,diff
from render_batch4 import ASSETS4,ROOT
import json,time,statistics
from PIL import Image,ImageDraw
CAT=ROOT/'catalog-snapshot.json'
BASE='1c3e0f284851ed98028399b94b8e8042de8f4f4c'
# Individual, explicit QC decisions from the pose inspection. A candidate still requires owner/coach approval.
HOLD={
 'clam2':'Revised side oblique view still does not clearly separate stacked hips and rotating upper thigh; hold for camera/rig revision.',
 'cossack2':'Knee tracks too far inward in projection on the loaded side; extended-leg and toe alignment still need refinement.',
 'boxjump2':'Individual step-off sequence added, but flight/landing phase and arm timing remain schematic; hold for sport technique review.',
 'tke':'Single working leg indicated, but band wrap and near/far knee relationship need clearer camera to confirm safe setup.',
}
NOTES={
 'preacher2':'Pad and elbow contact clarified; EZ bar is explicitly prescribed in pinned catalog instruction despite broad barbell equipment label. No identity or metadata edit.',
 'seatedcurl2':'Lap restraint above knees, pivot and rear lower-leg roller shown; flexion and return, generic schematic machine.',
 'hack2':'Moving back pad/shoulder blocks and stationary inclined foot platform clarified; knee and hip flex with sled. Generic machine, coach review foot contact.',
 'stepup2':'Leading foot placed before rise; distinct trailing foot ascent and step-down, then leading foot returns. Lower box keeps head in frame; verify platform clearance in motion.',
 'slbridge2':'Planted heel fixed, free knee raised without mat contact, arms resting on floor; revised clear camera separates legs.',
 'barcurl':'Shoulder-width straight bar; elbows fixed and bilateral curl. Grip orientation schematic.',
 'seatbarpress':'Seated bench with backrest as catalog instructions specify; bar travels in front of face to overhead.',
 'twodbrow':'Two independent dumbbells, stationary hip hinge and elbows retract toward ribs; separate from neutral-grip or single-arm rows.',
 'kickback':'Bilateral dumbbell kickback specified by catalog instruction; upper arms held near torso, elbows extend.',
 'seatlateral':'Seated variant with bench and fixed torso, two dumbbells follow lateral arc.',
 'bandlateral':'Band under feet and both handles rise laterally, distinct from dumbbell exercise.',
 'sllegext':'Stationary opposite leg; near shin drives lever against roller, pivot at knee. Generic schematic machine.',
 'abductor':'Outer thigh pads move away together; seated upper body stationary. Generic machine and pad positions schematic.',
 'adductor':'Inner thigh pads move together, opposite direction from abductor; seated upper body stationary.',
 'invrow':'Fixed rack bar, straight body and heels at floor; chest rises toward bar with elbows flexing. Exact grip schematic.',
 'glutekick':'Quadruped knee flexion retained as the thigh rises toward torso alignment; opposite knee/arms support.',
 'ham90':'Raised thigh remains fixed while knee extends toward ceiling, opposite leg grounded; dynamic mobility not timed hold.',
 'jerkdip':'Shallow vertical dip, bar remains at front shoulder shelf; no overhead jerk or receiving phase.',
 'revnordic':'Knees grounded and straight hip-to-shoulder line leans backward; range limited for teaching clarity.',
 'standrow':'Stationary stance, cable attached to close handle, elbow retracts; standing version distinct from seated.',
}
def main():
 t0=time.perf_counter();catalog=json.loads(CAT.read_text());lookup={x['id']:x for x in catalog};assert len(catalog)==len(lookup)==924
 assert len({x[0] for x in ASSETS4})==len(ASSETS4)
 prior=json.loads((ROOT/'docs/qc-results-through-batch3.json').read_text())
 recs={x['id']:x for x in prior['assets']}
 batch=[];imgs=[]
 for id,scene,ver,dur,camera,cue in ASSETS4:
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
 for r in prior['assets']+json.loads((ROOT/'docs/qc-results-batch1.json').read_text())['assets']+json.loads((ROOT/'docs/qc-results-batch2.json').read_text())['assets']+json.loads((ROOT/'docs/qc-results-batch3.json').read_text())['assets']:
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
 stats={'definitions':len(catalog),'rendered':len(completed),'qc_passed':len(approved),'review_required':sum(x['status']=='review_required' for x in completed),'pending':len(catalog)-len(completed),'batch4_rendered':len(batch),'batch4_revisions':sum(x['version']>1 for x in batch),'batch4_new_ids':sum(x['version']==1 for x in batch),'batch4_qc_passed':sum(x['status']=='qc_passed' for x in batch),'batch4_review_required':sum(x['status']=='review_required' for x in batch),'superseded_render_count':prior['summary']['superseded_render_count']+sum(x['version']>1 for x in batch),'video_bytes':sum(x['video_bytes'] for x in completed),'poster_bytes':sum(x['poster_bytes'] for x in completed),'candidate_video_bytes':sum(x['video_bytes'] for x in approved),'candidate_poster_bytes':sum(x['poster_bytes'] for x in approved),'median_video_bytes':statistics.median(x['video_bytes'] for x in completed),'max_video_bytes':max(x['video_bytes'] for x in completed),'batch4_median_local_decode_ms':statistics.median(x['decode_ms'] for x in batch),'batch4_max_local_decode_ms':max(x['decode_ms'] for x in batch),'max_seam_mad':max(x['seam_mad'] for x in completed),'decoded_frames':sum(x['decoded_frames'] for x in completed),'batch4_decoded_frames':sum(x['decoded_frames'] for x in batch),'qc_wall_seconds':round(time.perf_counter()-t0,1)}
 (ROOT/'docs/qc-results.json').write_text(json.dumps({'summary':stats,'assets':allrecs},indent=2)+'\n')
 (ROOT/'docs/qc-results-batch4.json').write_text(json.dumps({'summary':stats,'assets':batch},indent=2)+'\n')
 for start in range(0,len(imgs),11):
    subset=imgs[start:start+11];sheet=Image.new('RGB',(900,125*len(subset)),'white');d=ImageDraw.Draw(sheet)
    for i,(scene,frames) in enumerate(subset):
      d.text((4,i*125+50),scene,fill='#27343e')
      for j,im in enumerate(frames):sheet.paste(im.resize((150,125)),(145+j*150,i*125))
    sheet.save(ROOT/'docs'/f'batch4-contact-{start//11+1}.jpg',quality=70,optimize=True)
 print(json.dumps(stats,indent=2))
if __name__=='__main__':main()
