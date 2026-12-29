"""Trainer Log's own corrected Barbell Deadlift, made with the unmodified TalktoFit motion tools (MIT).
  python3 tools/demo3d/motions/deadlift.py /path/to/talktofit-3d-exercises [OUTPUT.bin]
Body, skin, bar, muscles, colours and timing are those of barbell-deadlift-male. Only the movement is new. The bar stays on one
vertical line over the middle of the foot, the arms are straight, and the place and bend of the knees and the lean of the trunk are given along the lift (WAY).
  floor to knees   the knees go back out of the way, the trunk keeps its lean: hips and shoulders rise together
  knees to lockout the shins stay almost still, the hips come forward
The way down is the same path backwards: hips back first, the knees bend when the bar is below them.
The movement of TalktoFit is kept, number for number, as the mistake "knees" of the new file."""
import json,struct,sys
sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np
SRC=Path(sys.argv[1]).resolve();sys.path.insert(0,str(SRC/'motions'))
import build as B,lib,mistakes                                   # noqa: E402
from body import V                                               # noqa: E402
from flow import Flow,frames,skin_part,ease                      # noqa: E402
OLD=SRC/'data/clips/barbell-deadlift-male.bin'
BAR_Z=.036                    # in front of the middle of the sole, metres
FLOOR=.225                    # middle of the bar when the plates stand on the floor
#      share of the lift: knee in front of the middle of the sole, bend of the knee (180 is straight), lean of the trunk
WAY=[(0,.045,80,None),(.17,.008,96,56.5),(.35,-.034,117,55),(.50,-.050,136,50),(.66,-.056,151,37),(.83,-.063,161,18),(1,-.073,171,0)]
def smooth(x,xs,ys):
    """Monotone cubic through the points: no overshoot, no corner."""
    xs,ys=np.array(xs,float),np.array(ys,float);h=np.diff(xs);d=np.diff(ys)/h;m=np.zeros(len(xs))
    for i in range(1,len(xs)-1):
        if d[i-1]*d[i]>0:w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1];m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    m[0],m[-1]=d[0],0;i=int(np.clip(np.searchsorted(xs,x)-1,0,len(h)-1));t=(np.clip(x,xs[0],xs[-1])-xs[i])/h[i]
    return (1+2*t)*(1-t)**2*ys[i]+t*(1-t)**2*h[i]*m[i]+t*t*(3-2*t)*ys[i+1]+t*t*(t-1)*h[i]*m[i+1]
class Pull(Flow):
    """One frame after the other: hips from knee and straight arms, hands on the bar. change(p, low, top) makes a mistake of a frame."""
    def __init__(s,b,ex,n,change=None,keep=True,fit=None):
        spec={**ex['spec'],'modes':{**{k:v for k,v in ex['spec']['modes'].items() if k!='fit'},'root':'fix','arm':'bar','barf':'w'}}
        super().__init__(b,spec,n);s.keep,s.fit=keep,fit;s.mid=(b.toe+b.heel)/2;T=ex['spec']['times'];s.at=[]
        for i,p in enumerate(s.P):
            t=i/n
            for (t0,k0),(t1,k1) in zip(T,T[1:]):
                if t0<=t<=t1:f=k0+(k1-k0)*float(ease((t-t0)/(t1-t0)));break
            s.at.append(f)
        s.change=change
    def legs(s,M,y):
        q=skin_part(s.b,('thigh','shin','pelvis'),1).pose(M);m=np.abs(q[:,1]-y)<.03;return q[m,2].max() if m.any() else -9
    def stand(s,p,u,lean0):
        X,K,A,L=zip(*WAY);L=(lean0,)+L[1:];p.pop('el',0);p.update(knee=smooth(u,X,K),angle=smooth(u,X,A),lean=smooth(u,X,L),bend=0.,nod=-6*(1-u));low=float(np.clip(p['lean']/56,0,1))
        if s.change:s.change(p,low,(1-low)**2,u)
        return p
    def solve(s,i,p,off=0.):
        """Hips so that the knee is at its place with its bend, then the height at which straight arms hold the bar."""
        b=s.b;P=b.p;half=p['gw']*b.h;reach=.9975*(b.arm+np.linalg.norm(b.grip['R']));old=s.P[i];s.P[i]=p;z=BAR_Z+s.mid+off
        def look(h):
            for _ in range(3):
                pose=s.pose(i,h);M,w=b.solve(pose)
                for k in 'LR':s.last[i,k]=(w['elbow'+k]-w['shoulder'+k])/b.upper
            a,c=w['hipR']-w['kneeR'],w['ankleR']-w['kneeR'];return np.array([w['kneeR'][2]-s.mid-p['knee'],(np.degrees(np.arccos(np.clip(a@c/np.linalg.norm(a)/np.linalg.norm(c),-1,1)))-p['angle'])/200]),pose,M,w
        p.setdefault('bar',V(.5,z/s.S));shin=np.arcsin(np.clip((p['knee']+s.mid-P['ankleR'][2])/b.shin,-1,1));t=np.radians(180-p['angle'])-shin
        hip=V(0,P['ankleR'][1]+b.shin*np.cos(shin)+b.thigh*np.cos(t),P['ankleR'][2]+b.shin*np.sin(shin)-b.thigh*np.sin(t))
        for it in range(25):
            e,pose,M,w=look(hip);sh=(w['shoulderR'][0],w['shoulderR'][1],w['shoulderR'][2]);d=half-abs(sh[0]);y=sh[1]-np.sqrt(reach**2-d**2-(z-sh[2])**2);far=abs(y-p['bar'][0]*s.S);p['bar']=V(y,z)/s.S
            if np.abs(e).max()<2e-4 and far<1e-4:break
            J=np.stack([(look(hip+d_)[0]-e)/1e-3 for d_ in (V(0,1e-3,0),V(0,0,1e-3))],1);st=np.linalg.lstsq(J,-e,rcond=.02)[0];st*=min(1,.04/max(1e-9,np.abs(st).max()));hip=hip+V(0,*st)
        w['pose'],w['p'],w['miss']=pose,p,float(np.abs(e).max());s.P[i]=old;return y,M,w
    def fitted(s,i,make,off,y,u):
        """A mistake at the height the bar has in the correct lift, so the plates still start on the floor: more or less of `fit` (lean of the trunk or bend of the knee)."""
        def go(x):
            p=make()
            if s.fit:p[s.fit]+=x
            return s.solve(i,p,off)
        r=go(0)
        if not s.fit or s.fit=='angle' and u>=.4:return r     # near straight legs the knee changes nothing; there is no mistake left either
        x0,x1,e0=0.,3.,r[0]-y
        for _ in range(8):
            if abs(e0)<3e-4:break
            q=go(x1);e1=q[0]-y;r=q
            if abs(e1)<3e-4 or e1==e0:break
            x0,x1,e0=x1,x1-float(np.clip(e1*(x1-x0)/(e1-e0),-8,8)),e1
        return r
    def run(s):
        s.last,s.girdle,s.miss,s.high={}, {}, {}, [0.]*s.n;base=dict(s.P[0]);new=lambda u,l:s.stand({k:v for k,v in base.items()},u,l)
        keep,s.change=s.change,None;lo,hi=50.,66.                  # the lean at the start puts the plates on the floor
        for _ in range(16):
            m=(lo+hi)/2;lo,hi=(m,hi) if s.solve(0,new(0,m))[0]>FLOOR else (lo,m)
        U=np.linspace(0,1,41);Y=np.array([s.solve(0,new(u,m))[0] for u in U]);s.lean0,s.curve=m,Y;s.change=keep
        assert (np.diff(Y)>0).all(),'the bar does not rise all the way: %s'%Y.round(3)
        u=[float(np.interp(Y[0]+f*(Y[-1]-Y[0]),Y,U)) for f in s.at];off=np.zeros(s.n)
        for go in range(1 if s.keep else 4):
            r=[s.fitted(i,lambda:new(u[i],m),off[i],float(np.interp(u[i],U,Y)),u[i]) for i in range(s.n)];Ms=[x[1] for x in r];Ws=[x[2] for x in r];bars=[(w['gripL']+w['gripR'])/2 for w in Ws]
            if s.keep:break
            need=np.array([s.legs(M,q[1])+.017 for M,q in zip(Ms,bars)])-np.array([q[2] for q in bars])
            if need.max()<.002:break
            r_=max(2,s.n//14);k=np.hanning(2*r_+3)[1:-1];k/=k.sum();t=np.max([np.roll(np.maximum(need,0),j) for j in range(-r_,r_+1)],0);off=off+sum(k[j+r_]*np.roll(t,j) for j in range(-r_,r_+1))
        return np.array(Ms),Ws,np.array(bars)
def form(b,ex,n,change=None,keep=True,fit=None):
    f=Pull(b,ex,n,change,keep,fit);Ms,Ws,bars=f.run();return np.concatenate([Ms,Ms[:1]]),Ws+Ws[:1],np.concatenate([bars,bars[:1]]),f
# The three mistakes of TalktoFit, made from the corrected movement
def rounded(p,low,top,u):p['bend']=32*low;p['lean']-=13*low;p['nod']-=9*low
def deep(p,low,top,u):x=float(ease(np.clip(1-u/.40,0,1)));p['lean']-=12*x;p['angle']-=10*x;p['knee']+=.055*x
def back(p,low,top,u):x=float(ease(np.clip((u-.55)/.45,0,1)));p['lean']-=9*x;p['bend']=-13*x;p['knee']+=.03*x
WRONG=dict(back=(rounded,False,'lean'),squat=(deep,False,'angle'),over=(back,False))
def read(p):
    d=p.read_bytes();s=struct.unpack('<I',d[4:8])[0];h=json.loads(d[8:s]);return h,{k:d[s+o:s+o+n] for k,(o,n) in h['layout'].items()}
def main():
    ex=next(e for e in lib.ALL if e['id']=='barbell-deadlift');b,sha,_=B.body(ex['rig'],'male');b.stands={};n=round(ex['seconds']*B.FPS)//2;h,a=read(OLD);J=len(b.rig.joints)
    if h['rigHash']!=sha:sys.exit('Another body')
    f4=lambda k,*s:np.frombuffer(a[k],'<f4').reshape(-1,*s).astype(float);old,oldbar=f4('good',J,3,4),f4('goodBar',3)
    good=form(b,ex,n);wrong={k:form(b,ex,n,*v) for k,v in WRONG.items()};foot=b.rig.joints.index('footR')
    mid=good[0][0][foot][2,3]-old[0][foot][2,3]                    # the feet stand where they stood
    out=dict(a);M=np.concatenate([good[0]]+[w[0] for w in wrong.values()])
    def put(k,x,bar):x=x.copy();x[:,:,2,3]-=mid;bar=bar.copy();bar[:,2]-=mid;out[k]=x.astype('<f4').tobytes();out[('good' if k=='good' else k)+'Bar']=bar.astype('<f4').tobytes();return x
    G=put('good',good[0],good[2]);W={k:put(k,w[0],w[2]) for k,w in wrong.items()}
    out['knees'],out['kneesBar']=a['good'],a['goodBar']            # number for number
    seeds=B.spots(b.rig,b);[out.update({'knees'+k:seeds['knees'+k].astype('<u2').tobytes()}) for k in 'LR']
    solid=np.zeros((0,3));H={k:v for k,v in h.items() if k!='layout'};H['paths']={'good':'good','knees':'knees',**{k:k for k in WRONG}}
    m=lambda i,r:(i,'',r,'side',[]);H['guides']={'knees':B.guide(b,ex,m('knees','knees'),G,old,h['camera'],solid),**{k:B.guide(b,ex,m(k,dict(back='back',squat='hips',over='back')[k]),G,W[k],h['camera'],solid) for k in WRONG}}
    lay,data={},b''
    for k,x in out.items():lay[k]=[len(data),len(x)];data+=x;data+=b'\0'*(-len(data)%4)
    t=json.dumps({**H,'layout':lay},separators=(',',':')).encode();s=-(-(8+len(t))//16)*16
    to=Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).resolve().parents[3]/'media/demo3d/v1-61230a8/clips/barbell-deadlift-tl1-male.bin';to.write_bytes(b'TTF1'+struct.pack('<I',s)+t.ljust(s-8)+data)
    for k,w in [('good',good)]+list(wrong.items()):print(k,'unsolved mm %.1f'%(1000*max(x['miss'] for x in w[1])),'arm slack mm %.1f'%(1000*max(x['slack'] for x in w[1])))
    print(to,to.stat().st_size)
if __name__=='__main__':main()
