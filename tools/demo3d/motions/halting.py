"""Halting Deadlift (D-056): the corrected Deadlift up to just below the knees, held there, and back to the floor.
  python3 tools/demo3d/motions/halting.py [OUTPUT.bin]
No new pose: every frame lies between two neighbouring frames of barbell-deadlift-tl1, chosen by the height of the bar. Its mistakes at the top of the lift ("over") have no place here."""
import json,struct,sys
from pathlib import Path
import numpy as np
DIR=Path(__file__).resolve().parents[3]/'media/demo3d/v1-61230a8/clips'
TOP,N=.455,82                                                     # height of the bar at the stop in metres, frames
TIME=[(0,0),(.05,0),(.36,1),(.70,1),(.95,0),(1,0)]                 # share of the rep, share of the way
def main():
    d=(DIR/'barbell-deadlift-tl1-male.bin').read_bytes();s=struct.unpack('<I',d[4:8])[0];h=json.loads(d[8:s]);lay=h.pop('layout');a={k:d[s+o:s+o+n] for k,(o,n) in lay.items()}
    y=np.frombuffer(a['goodBar'],'<f4').reshape(-1,3)[:,1];n=len(y);m=int(y.argmax());lo=y[0]
    ease=lambda x:x*x*(3-2*x);T,F=zip(*TIME);at=[]
    for i in range(N):
        t=i/(N-1);j=max(k for k in range(len(T)-1) if t>=T[k]);f=F[j]+(F[j+1]-F[j])*ease((t-T[j])/(T[j+1]-T[j]));w=lo+(TOP-lo)*f
        up=t<.5;k=np.arange(0,m+1) if up else np.arange(n-1,m-1,-1);at.append(float(np.interp(w,np.maximum.accumulate(y[k]),k)) if f>0 else float(k[0]))
    def take(x,*shape):
        x=np.frombuffer(x,'<f4').reshape(n,*shape);i=np.minimum(np.floor(at).astype(int),n-2);f=(np.array(at)-i).reshape(-1,*[1]*len(shape));z=x[i]*(1-f)+x[i+1]*f
        if len(shape)==3:                                           # a turn stays a turn
            u,_,v=np.linalg.svd(z[...,:3]);z=np.concatenate([u@v,z[...,3:]],-1)
        return z.astype('<f4').tobytes()
    drop=[k for k in a if k.startswith('over')];out={}
    for k,x in a.items():
        if k in drop:continue
        out[k]=take(x,len(x)//(48*n),3,4) if k in h['paths'] else take(x,3) if k.endswith('Bar') else x
    h['paths'].pop('over');h['guides'].pop('over');lay,data={},b''
    for k,x in out.items():lay[k]=[len(data),len(x)];data+=x;data+=b'\0'*(-len(data)%4)
    t=json.dumps({**h,'layout':lay},separators=(',',':')).encode();s=-(-(8+len(t))//16)*16
    to=Path(sys.argv[1]) if len(sys.argv)>1 else DIR/'barbell-halting-deadlift-tl1-male.bin';to.write_bytes(b'TTF1'+struct.pack('<I',s)+t.ljust(s-8)+data);print(to,to.stat().st_size)
if __name__=='__main__':main()
