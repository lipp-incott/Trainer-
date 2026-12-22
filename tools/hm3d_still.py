"""Generate a static model view and its muscle polygons from body-v2.glb.
Usage: python tools/hm3d_still.py index.html rear
Needs node, numpy, scipy, contourpy and Pillow; no browser or Blender required.
The perspective, texture and lights match the app's WebGL shader; the mask
uses the same per-texel muscle IDs, never hand-drawn regions.
"""
import json, math, re, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from scipy import ndimage
from contourpy import contour_generator
from PIL import Image

page = Path(sys.argv[1]).resolve()
rear = sys.argv[2] == 'rear'
root = page.parent
W, H = 1000, 1600
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    subprocess.run(['node', str(Path(__file__).with_suffix('.mjs')), str(root/'media/heatmap/body-v2.glb'), tmp], check=True)
    meta = json.loads((d/'model.json').read_text())
    q = np.fromfile(d/'v.bin', '<u2').reshape(-1, 8)
    p = q[:, :3].astype(float)/65535*meta['scale']+meta['translation']
    n = np.fromfile(d/'v.bin', 'i1').reshape(-1,16)[:,8:11].astype(float)/127
    uv = q[:,6:8]/65535
    tri = np.fromfile(d/'i.bin','<u2').reshape(-1,3)
    grey = np.asarray(Image.open(d/'grey.img').convert('L'))/255.
    ids = np.rint(np.asarray(Image.open(d/'mask.img').convert('L'))/meta['step']).astype('uint8')

r = np.hypot(p[:,0],p[:,2]).max()
ht = np.ptp(p[:,1]); p[:,1] -= (p[:,1].max()+p[:,1].min())/2
if rear:
    p[:,[0,2]] *= -1
    n[:,[0,2]] *= -1
F = 1/math.tan(math.radians(9)); D = ht*.5*F/.9+r
z = D-p[:,2]; iz = 1/z
xy = np.column_stack((W/2+p[:,0]*F*iz*H/2,H/2-p[:,1]*F*iz*H/2))
depth = np.zeros((H,W))
rgba = np.zeros((H,W,4),np.uint8)
mask = np.zeros((H,W),np.uint8)
def unit(x):
    return x/np.maximum(1e-8,np.linalg.norm(x,axis=-1,keepdims=True))
a,b=unit(np.array([.35,.55,.75])),unit(np.array([-.6,.2,.4]))
for t in tri:
    v=xy[t]
    lo=np.maximum(0,np.floor(v.min(axis=0)).astype(int)); hi=np.minimum([W-1,H-1],np.ceil(v.max(axis=0)).astype(int))
    x,y=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5)
    u,w=v[1]-v[0],v[2]-v[0]; den=u[0]*w[1]-u[1]*w[0]
    if abs(den)<1e-9: continue
    X,Y=x-v[0,0],y-v[0,1]
    j=(X*w[1]-Y*w[0])/den; k=(u[0]*Y-u[1]*X)/den; i=1-j-k
    zz=i*iz[t[0]]+j*iz[t[1]]+k*iz[t[2]]
    sl=np.s_[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
    good=(i>=0)&(j>=0)&(k>=0)&(zz>depth[sl])
    if not good.any():continue
    weights=np.column_stack((i[good],j[good],k[good]))*iz[t]/zz[good,None]
    tex=np.clip(weights@uv[t],0,1)
    ix=np.minimum(grey.shape[1]-1,(tex[:,0]*grey.shape[1]).astype(int))
    iy=np.minimum(grey.shape[0]-1,(tex[:,1]*grey.shape[0]).astype(int))
    nn=unit(weights@n[t])
    if den>0: nn=-nn
    light=.5+.48*np.maximum(nn@a,0)+.22*np.maximum(nn@b,0)
    color=np.clip(grey[iy,ix]*.92*light*255,0,255).astype('uint8')
    rgba[sl][good]=np.column_stack((color,color,color,np.full(len(color),255)))
    mask[sl][good]=ids[np.minimum(ids.shape[0]-1,(tex[:,1]*ids.shape[0]).astype(int)),np.minimum(ids.shape[1]-1,(tex[:,0]*ids.shape[1]).astype(int))]
    depth[sl][good]=zz[good]

out=root/'media/heatmap'/('back-v2.webp' if rear else 'front-v2.webp')
Image.fromarray(rgba).resize((600,960),Image.Resampling.LANCZOS).save(out,'WEBP',quality=82,method=6)
mask=ndimage.median_filter(mask, size=7)
def simplify(c,tol=2.2):
    if len(c)<3:return c
    start,end=c[0],c[-1]
    v=end-start; l=np.linalg.norm(v)
    dist=np.linalg.norm(c-start,axis=1) if l<1e-8 else np.abs(v[0]*(c[:,1]-start[1])-v[1]*(c[:,0]-start[0]))/l
    i=int(np.argmax(dist))
    if dist[i]<=tol:return c[[0,-1]]
    return np.concatenate((simplify(c[:i+1],tol)[:-1],simplify(c[i:],tol)))
regions={}
for i,k in enumerate(meta['muscles'],1):
    m=ndimage.binary_opening(mask==i,structure=np.ones((5,5)))
    polys=[]
    for c in contour_generator(z=m.astype(float)).lines(.5):
        area=abs(np.dot(c[:,0],np.roll(c[:,1],1))-np.dot(c[:,1],np.roll(c[:,0],1)))/2
        if area<=250: continue
        # Approximate boundary runs; remove straight intermediate vertices.
        q=np.rint(simplify(c)).astype(int)
        polys.append(' '.join('%d %d'%tuple(v) for v in q))
    if polys:regions[k]=polys
name='HMB' if rear else 'HMF'
data='const '+name+'='+json.dumps({'w':W,'h':H,'img':'media/heatmap/'+out.name,'regions':regions},separators=(',',':'))+';'
src=page.read_text()
if 'const '+name+'=' in src:
    src,n=re.subn(r'const '+name+r'=\{.*?\}\};',lambda m:data,src,count=1)
else:
    src,n=re.subn(r'(const HMF=\{.*?\}\};)',lambda m:m.group(1)+'\n'+data,src,count=1)
assert n==1
page.write_text(src)
print(out, out.stat().st_size, {k:len(v) for k,v in regions.items()})
