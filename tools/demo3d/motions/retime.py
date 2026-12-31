"""Trainer Log correct-form timing variants of existing approved motion paths.

Run from any directory: python tools/demo3d/motions/retime.py
Only the frame-to-path timing changes; correct-form joint poses, equipment,
rig, muscles and camera are byte-for-byte unchanged. No incorrect-form clips
are copied/approved: an independently reviewed timing variant needs its own
mistakes if those are provided later.
"""
import json, struct
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent.parent
CFILE=HERE/'candidates.json'
QFILE=HERE/'review-queue.json'
C=json.loads(CFILE.read_text()); Q=json.loads(QFILE.read_text())
MEDIA=HERE.parents[1]/'media/demo3d'/C['snapshot']
# (canonical name, variation, original clip, new slug, timing, description)
SPECS=[
 ('Bench Press','paused','barbell-bench-press','tl-paused-barbell-bench-press','pause-bottom','2-second pause at the bottom'),
 ('Bench Press','tempo','barbell-bench-press','tl-tempo-barbell-bench-press','tempo-down','3-second lowering phase'),
 ('Dumbbell Bench Press','paused','dumbbell-bench-press','tl-paused-dumbbell-bench-press','pause-bottom','2-second pause at the bottom'),
 ('Deadlift','paused','barbell-deadlift-tl1','tl-paused-deadlift','pause-pull','2-second pause on ascent with bar around mid-shin/below knee; confirm position'),
 ('Deadlift','tempo','barbell-deadlift-tl1','tl-tempo-deadlift','tempo-return','3-second controlled descent'),
 ('Squat','tempo','barbell-squat','tl-tempo-squat','tempo-down','3-second lowering phase'),
 ('Abductor Machine','c-isometric-hold','machine-hip-abduction','tl-hip-abduction-hold','hold','3-second hold at contracted end range'),
 ('Adductor Machine','c-isometric-hold','machine-hip-adduction','tl-hip-adduction-hold','hold','3-second hold at contracted end range'),
]
def read(path):
    raw=path.read_bytes(); start=struct.unpack('<I',raw[4:8])[0]; h=json.loads(raw[8:start]); assert raw[:4]==b'TTF1'
    return h,{k:raw[start+o:start+o+n] for k,(o,n) in h['layout'].items()}
def write(path,h,arrays):
    data=bytearray(); layout={}
    for k,a in arrays.items():
        layout[k]=[len(data),len(a)];data.extend(a);data.extend(b'\0'*(-len(data)%4))
    t=json.dumps({**h,'layout':layout},separators=(',',':')).encode();start=(8+len(t)+15)//16*16
    path.write_bytes(b'TTF1'+struct.pack('<I',start)+t.ljust(start-8)+data)
def timing(h,a,kind):
    fps=h['fps']; src=np.frombuffer(a['depth'],'<f4'); assert h['steps']==[[0]] and len(src)>0
    assert np.all(np.diff(src)>=0), 'Expected a monotone single-cycle path'
    # Source path is the complete cycle, including its return to the start.
    # Insert a stationary segment at mid-cycle for bench/machine, or on the
    # ascending deadlift at the first bar height nearest 0.45m from the floor.
    if kind=='hold': return np.full(3*fps,.5,dtype='<f4')
    if kind.startswith('pause'):
        if kind=='pause-bottom': at=.5
        else:
            bar=np.frombuffer(a['goodBar'],'<f4').reshape(-1,3); top=int(np.argmax(bar[:,1]));
            at=int(np.argmin(np.abs(bar[:top+1,1]-.45)))/(len(bar)-1)
        i=int(np.searchsorted(src,at)); return np.concatenate((src[:i],np.full(2*fps,at),src[i:])).astype('<f4')
    # Keep the concentric half at the original timing; stretch only the
    # lowering half to 3 seconds. Existing short holds within it are retained.
    split=int(np.searchsorted(src,.5)); a0,a1=src[:split],src[split:]
    def stretch(seq,end):return np.interp(np.arange(3*fps)/(3*fps),np.linspace(0,1,len(seq)+1),np.r_[seq,end])
    return np.concatenate((stretch(a0,.5),a1) if kind=='tempo-down' else (a0,stretch(a1,1))).astype('<f4')
def main():
    for name,var,source,new,kind,desc in SPECS:
        base=next(x for x in C['motions'] if x['name']==name and not x['variation'] and x['motion']==source)
        h,a=read(MEDIA/'clips'/f'{source}-{C["body"]}.bin'); d=timing(h,a,kind)
        # Discard all unreviewed mistake-specific data; keep every good path
        # array, including moving rigid machine parts and bar positions.
        arrays={k:v for k,v in a.items() if k=='faces' or k.startswith('good')};arrays['depth']=d.tobytes()
        h={k:v for k,v in h.items() if k not in ('layout','guides','timings','offsets','overheadSwitch')};h['paths']={'good':'good'}
        write(MEDIA/'clips'/f'{new}-{C["body"]}.bin',h,arrays)
        row={k:v for k,v in base.items() if k not in ('also','mistakes')};row.update(variation=var,motion=new,pilot=False,mistakes=[])
        before=[x for x in C['motions'] if (x['name'],x['variation'])==(name,var)];assert not before or before==[row],(name,var,before)
        if not before:C['motions'].append(row)
        C['own'][new]=f'motions/retime.py: {desc}; derived from {source}; correct-form path unchanged, pending owner review'
        Q['rows']=[x for x in Q['rows'] if (x['name'],x['variation'])!=(name,var)]
        print(new,len(d),'frames')
    def dump(path, obj, key):
        f=lambda x:json.dumps(x,ensure_ascii=False)
        path.write_text('{\n'+''.join(' %s: %s,\n'%(f(k),f(v)) for k,v in obj.items() if k!=key)+' '+f(key)+': [\n'+',\n'.join('  '+f(x) for x in obj[key])+'\n ]\n}\n')
    dump(CFILE,C,'motions');dump(QFILE,Q,'rows')
if __name__=='__main__':main()
