"""Validate and index original Phase 23 animations.
Run from repository root: python phase23/verify.py [catalog-snapshot.json]
Requires Python, ffmpeg, ffprobe. Does not mutate app or catalog.
"""
import json,hashlib,subprocess,pathlib,re,time,sys,statistics
from render import ASSETS,ROOT
from PIL import Image,ImageChops,ImageStat,ImageDraw
CAT=ROOT/'catalog-snapshot.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def probe(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
def dec(p):
 t=time.perf_counter()
 raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-f','rawvideo','-pix_fmt','rgb24','-'],stderr=subprocess.STDOUT)
 return raw,round((time.perf_counter()-t)*1000,1)
def image(raw,n):return Image.frombytes('RGB',(480,400),raw[n*480*400*3:(n+1)*480*400*3])
def diff(a,b):return round(sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3,4)
def main():
 if (ROOT/'docs/qc-results-batch2.json').exists():
    raise SystemExit('Batch 2 exists. Run verify_batch2.py; refusing to overwrite cumulative manifests.')
 catalog=json.loads(CAT.read_text());assert len(catalog)==924 and len({x['id'] for x in catalog})==924
 assert len({x[0] for x in ASSETS})==len(ASSETS)
 lookup={x['id']:x for x in catalog}
 # Review-gated assets have a visible concern; they cannot be selected by the app.
 rejected={'band':'Frontal foreshortening hides arm extension and band setup; alternate camera needed.',
 'clean-shrug':'Head/torso moves with shoulder elevation; scapular action needs isolated rig.',
 'bridge':'Side-view plate obscures hip and bar contact; hip-to-shoulder geometry needs refined rig.',
 'bird-dog':'Opposite limb distinction is insufficient in sagittal view; needs three-quarter camera.',
 'frontsquat':'Plate obscures front rack/elbow position; require a clearer clean-grip view.',
 'swing':'Simplified bell handle and wrist rotation; backswing/hip timing require coach review.'}
 omit={'plank':'Static hold; no useful moving repetition produced. Retain text/still.',
 'hang':'Static hold; no useful moving repetition produced. Retain text/still.'}
 qnotes={'squat':'Deep knee and hip flexion; heels planted; side view does not show knee tracking.',
 'backsquat':'Bar near midfoot, hip/knee descent; bar grip and stance depth are simplified.',
 'goblet':'Bell held in front of chest; depth and controlled return visible.',
 'rdl':'Soft knees, hinge, close bar; illustrated ROM is not individualized.',
 'dbrdl':'Same hinge with dumbbells; back-to-front pair is projected.',
 'deadlift':'Floor set-down and return; bar shaft is foreshortened; no bounced rep.',
 'pushup':'Hand support and straight trunk visible, controlled lowering.',
 'bench':'Bench, feet and bar path shown; grip width and scapular position not visible from side.',
 'dbbench':'Dumbbells shown distinctly; shoulder abduction is foreshortened.',
 'curl':'Upper arm stationary, elbow flexion/extension; forearm rotation not shown.',
 'lateral':'Frontal bilateral shoulder abduction; soft elbows illustrated.',
 'pushdown':'High pulley, fixed upper arm, cable tension and elbow extension.',
 'row':'Low seated cable path, handle to ribs; slight elbow bend at reach.',
 'legext':'Seat, pivot and shin roller shown; machine is generic, not brand-specific.',
 'calf':'Raised forefoot and heel motion; dumbbells at sides.',
 'jump':'Countermovement, flight, landing absorption and reset; abbreviated flight duration is illustrative.',
 'dbsquat':'Weights beside thighs, hip and knee descent; depth shown side-on.',
 'crunch':'Shoulder curl with pelvis grounded; cervical motion stylized.',
 'press':'Frontal bar and elbow extension; depth-plane bar path not visible.',
 'pulldown':'Wide bar and elbow direction; front plane cannot prove exact bar clearance.'}
 recs=[];imgs=[];started=time.perf_counter()
 for id,scene,dur,cue,camera in ASSETS:
    assert id in lookup,id
    stem=id.replace(':','--')+'-v1'
    if scene in omit:
      recs.append(dict(id=id,status='pending',note=omit[scene]));continue
    p=ROOT/'media'/(stem+'.mp4');poster=ROOT/'media'/(stem+'.jpg')
    info=probe(p);streams=info['streams'];v=streams[0]
    assert len(streams)==1 and v['codec_name']=='h264' and v['pix_fmt']=='yuv420p'
    assert v['profile']=='Constrained Baseline' and (v['width'],v['height'])==(480,400) and v['r_frame_rate']=='24/1'
    assert abs(float(info['format']['duration'])-dur)<.05
    assert p.stat().st_size<=150000 and poster.stat().st_size<=25000
    b=p.read_bytes();assert b.find(b'moov')<b.find(b'mdat')
    raw,ms=dec(p);n=len(raw)//(480*400*3);assert n==dur*24
    first,last=image(raw,0),image(raw,n-1);seam=diff(first,last)
    middle=max(diff(first,image(raw,i)) for i in range(0,n,4))
    assert seam<1.5 and middle>0.40,(scene,seam,middle)
    with Image.open(poster) as im:assert im.size==(480,400) and im.format=='JPEG';im.verify()
    status='review_required' if scene in rejected else 'qc_passed'
    recs.append(dict(id=id,name=lookup[id]['name'],equipment=lookup[id]['equipment'],status=status,version=1,
       video='phase23/media/'+p.name,poster='phase23/media/'+poster.name,format='video/mp4',poster_format='image/jpeg',codec='h264',profile=v['profile'],width=480,height=400,fps=24,duration_s=dur,
       video_bytes=p.stat().st_size,poster_bytes=poster.stat().st_size,video_sha256=sha(p),poster_sha256=sha(poster),camera=camera,loop=True,cue=cue,
       note=rejected.get(scene,qnotes.get(scene)),decode_ms=ms,seam_mad=seam,movement_mad=middle,decoded_frames=n))
    imgs.append((scene,[image(raw,int((n-1)*t)) for t in (0,.25,.52,.72,.95)]))
 # This is a full per-ID tracker, not a catalog replacement. No alias sharing.
 byid={x['id']:x for x in recs}
 tracker=[{**x,**byid.get(x['id'],dict(status='pending',note='No original motion asset. Keep safe legacy/text fallback.'))} for x in catalog]
 approved=[{k:v for k,v in x.items() if k not in ('decode_ms','seam_mad','movement_mad','decoded_frames')} for x in recs if x['status']=='qc_passed']
 manifest={'schema':1,'release':'1.2.8','baseline':'434b58aa310c6f90e75f11a9af54cd0fbfb353d9','gate':'QC-pass candidates only; independently review and explicitly approve D-007 before enabling. Exact ID + name + equipment validation against final candidate required.','assets':approved}
 (ROOT/'media-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 (ROOT/'production-tracker.json').write_text(json.dumps(tracker,separators=(',',':'))+'\n')
 completed=[x for x in recs if 'video' in x]
 stats={'definitions':len(catalog),'rendered':len(completed),'qc_passed':len(approved),'review_required':len(rejected),'pending':len(catalog)-len(completed),
 'video_bytes':sum(x['video_bytes'] for x in completed),'poster_bytes':sum(x['poster_bytes'] for x in completed),
 'candidate_video_bytes':sum(x['video_bytes'] for x in approved),'candidate_poster_bytes':sum(x['poster_bytes'] for x in approved),
 'median_video_bytes':statistics.median(x['video_bytes'] for x in completed),'max_video_bytes':max(x['video_bytes'] for x in completed),
 'median_local_decode_ms':statistics.median(x['decode_ms'] for x in completed),'max_local_decode_ms':max(x['decode_ms'] for x in completed),
 'max_seam_mad':max(x['seam_mad'] for x in completed),'decoded_frames':sum(x['decoded_frames'] for x in completed),'qc_wall_seconds':round(time.perf_counter()-started,1)}
 (ROOT/'docs'/'qc-results.json').write_text(json.dumps({'summary':stats,'assets':recs},indent=2)+'\n')
 sheet=Image.new('RGB',(900,125*len(imgs)), '#ffffff');d=ImageDraw.Draw(sheet)
 for i,(scene,frames) in enumerate(imgs):
    d.text((4,i*125+50),scene,fill='#27343e')
    for j,im in enumerate(frames):sheet.paste(im.resize((150,125)),(145+j*150,i*125))
 sheet.save(ROOT/'docs'/'motion-contact-sheet.jpg',quality=83,optimize=True)
 print(json.dumps(stats,indent=2))
if __name__=='__main__':main()
