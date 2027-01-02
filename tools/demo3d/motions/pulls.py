"""Deficit and Sumo Deadlift with the knees out of the way of the bar (owner's review of 2026-12-31: "Fix the knee problem"), made like the corrected conventional Deadlift (deadlift.py) with the
unmodified TalktoFit motion tools (MIT).  python3 tools/demo3d/motions/pulls.py /path/to/talktofit-3d-exercises [--only motion|deadlift] [--out FOLDER] [--check]
Body, bar, box, muscles, timing and camera stay TalktoFit's. The bar rises and sinks on one vertical line; place and bend of the knees and the lean of the trunk are given along the lift (way).
"Back rounds" is stronger than TalktoFit's, so that it is seen at a glance."""
import json,struct,sys
sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import deadlift as D                                             # noqa: E402
B,lib,ease,V=D.B,D.lib,D.ease,D.V
MEDIA=Path(__file__).resolve().parents[3]/'media/demo3d/v1-61230a8/clips'
def rounded(p,low,top,u):p['bend']=85*low;p['lean']-=38*low;p['nod']+=16*low
#     way: share of the lift, knee in front of the middle of the sole, bend of the knee (180 is straight), lean of the trunk
PULL={'deficit-deadlift':dict(bar=.040,lean=(46,76),way=[(0,.052,70,None),(.17,.022,86,60),(.35,-.022,107,58),(.50,-.044,128,53),(.66,-.054,147,40),(.83,-.062,160,19),(1,-.073,171,0)]),
      'sumo-deadlift':dict(bar=.040,lean=(20,60),way=[(0,.021,78,None),(.17,-.002,91,38),(.35,-.036,107,35),(.50,-.052,123,29),(.66,-.060,141,20),(.83,-.064,158,9),(1,-.064,172,0)])}
class Pull(D.Pull):
    def solve(s,i,p,off=0.):
        """As in deadlift.py, but the search starts from the hips of the last frame, or from several heights: these feet stand higher or wider."""
        b=s.b;half=p['gw']*b.h;reach=.9975*(b.arm+np.linalg.norm(b.grip['R']));old=s.P[i];s.P[i]=p;z=D.BAR_Z+s.mid+off;p.setdefault('bar',V(.5,z/s.S))
        def look(h):
            for _ in range(3):
                pose=s.pose(i,h);M,w=b.solve(pose)
                for k in 'LR':s.last[i,k]=(w['elbow'+k]-w['shoulder'+k])/b.upper
            a,c=w['hipR']-w['kneeR'],w['ankleR']-w['kneeR'];return np.array([w['kneeR'][2]-s.mid-p['knee'],(np.degrees(np.arccos(np.clip(a@c/np.linalg.norm(a)/np.linalg.norm(c),-1,1)))-p['angle'])/200]),pose,M,w
        best=None
        for hip in ([s.hip] if getattr(s,'hip',None) is not None else [])+[V(0,y,-.05-.35*(1-(y-.45)/.5)) for y in np.linspace(.95,.45,6)]:
            for it in range(40):
                e,pose,M,w=look(hip);sh=w['shoulderR'];y=sh[1]-np.sqrt(reach**2-(half-abs(sh[0]))**2-(z-sh[2])**2);far=abs(y-p['bar'][0]*s.S);p['bar']=V(y,z)/s.S
                if np.abs(e).max()<2e-4 and far<1e-4:break
                J=np.stack([(look(hip+d_)[0]-e)/1e-3 for d_ in (V(0,1e-3,0),V(0,0,1e-3))],1);st=np.linalg.lstsq(J,-e,rcond=.02)[0];st*=min(1,.04/max(1e-9,np.abs(st).max()));hip=hip+V(0,*st)
            m=float(np.abs(e).max())
            if best is None or m<best[0]:best=m,y,M,w,pose,hip
            if m<1e-3:break
        m,y,M,w,pose,s.hip=best;w['pose'],w['p'],w['miss']=pose,p,m;s.P[i]=old;return y,M,w
    def run(s):
        """As in deadlift.py, with this exercise's range for the lean at the start."""
        s.last,s.girdle,s.miss,s.high={}, {}, {}, [0.]*s.n;base=dict(s.P[0]);new=lambda u,l:s.stand(dict(base),u,l)
        keep,s.change=s.change,None;lo,hi=s.cfg['lean']
        for _ in range(16):
            m=(lo+hi)/2;lo,hi=(m,hi) if s.solve(0,new(0,m))[0]>D.FLOOR else (lo,m)
        U=np.linspace(0,1,41);Y=np.array([s.solve(0,new(u,m))[0] for u in U]);s.lean0,s.curve=m,Y;s.change=keep
        assert (np.diff(Y)>0).all(),'the bar does not rise all the way: %s'%Y.round(3)
        u=[float(np.interp(Y[0]+f*(Y[-1]-Y[0]),Y,U)) for f in s.at];r=[s.fitted(i,lambda:new(u[i],m),0.,float(np.interp(u[i],U,Y)),u[i]) for i in range(s.n)]
        Ms,Ws=[x[1] for x in r],[x[2] for x in r];return np.array(Ms),Ws,np.array([(w['gripL']+w['gripR'])/2 for w in Ws])
def form(b,ex,n,cfg,change=None,fit=None):
    f=Pull(b,ex,n,change,True,fit);f.cfg=cfg;Ms,Ws,bars=f.run();return np.concatenate([Ms,Ms[:1]]),Ws+Ws[:1],np.concatenate([bars,bars[:1]]),f
def make(motion,out):
    cfg=PULL[motion];D.WAY,D.BAR_Z=cfg['way'],cfg['bar'];ex=next(e for e in lib.ALL if e['id']==motion);b,sha,_=B.body(ex['rig'],'male');b.stands={};n=round(ex['seconds']*B.FPS)//2;J=len(b.rig.joints)
    h,a=D.read(D.SRC/'data/clips'/(motion+'-male.bin'))
    if h['rigHash']!=sha:sys.exit('Another body')
    f4=lambda k,*s:np.frombuffer(a[k],'<f4').reshape(-1,*s).astype(float);old=f4('good',J,3,4);foot=b.rig.joints.index('footR')
    good=form(b,ex,n,cfg);wrong={k:form(b,ex,n,cfg,*v) for k,v in dict(back=(rounded,'lean'),squat=(D.deep,'angle'),over=(D.back,None)).items()}
    mid=good[0][0][foot][2,3]-old[0][foot][2,3];res=dict(a);G=None;H={k:v for k,v in h.items() if k!='layout'};H['guides']=dict(h['guides'])
    for k,w in [('good',good)]+list(wrong.items()):
        x=w[0].copy();x[:,:,2,3]-=mid;bar=w[2].copy();bar[:,2]-=mid;assert k in a and k+'Bar' in a;res[k]=x.astype('<f4').tobytes();res[k+'Bar']=bar.astype('<f4').tobytes()
        if k=='good':G=x
        else:H['guides'][k]=B.guide(b,ex,(k,'',dict(back='back',squat='hips',over='back')[k],'side',[]),G,x,h['camera'],np.zeros((0,3)))
        q=D.skin_part(b,('thigh','shin','pelvis'),1);gap=min(np.linalg.norm((q.pose(M)-c)[:,1:],axis=1)[np.abs(q.pose(M)[:,0])<.6].min() for M,c in zip(x[::4],bar[::4]))
        ws=w[1];kn=[y['kneeR']-V(0,0,mid) for y in ws];print(motion,k,'unsolved %.1f mm, arm slack %.1f mm, bar z %.0f..%.0f mm, height %.0f..%.0f, legs to middle of the bar %.0f mm, knee ahead of bar %.0f mm'%(1000*max(y.get('miss',0) for y in ws),1000*max(y['slack'] for y in ws),*(1000*np.array([bar[:,2].min(),bar[:,2].max(),bar[:,1].min(),bar[:,1].max()])),1000*gap,1000*max(c[2]-t[2] for c,t in zip(kn,bar))))
    print('  lean at the start %.0f, TalktoFit bar z %.0f..%.0f'%(good[3].lean0,*(1000*np.array([f4('goodBar',3)[:,2].min(),f4('goodBar',3)[:,2].max()]))))
    write(out/(motion+'-male.bin'),H,res)
def deadlift(out,check=False):
    """The approved conventional Deadlift: only its mistake "Back rounds" gets stronger (owner's note of 2026-12-31). Every other byte of the movement data stays. check: rebuild the old one and compare."""
    name='barbell-deadlift-tl1-male.bin';ex=next(e for e in lib.ALL if e['id']=='barbell-deadlift');b,_,_=B.body(ex['rig'],'male');b.stands={};n=round(ex['seconds']*B.FPS)//2;h,a=D.read(MEDIA/name);J=len(b.rig.joints);foot=b.rig.joints.index('footR')
    G=np.frombuffer(a['good'],'<f4').reshape(-1,J,3,4).astype(float);w=D.form(b,ex,n,D.rounded if check else rounded,False,'lean');mid=D.form(b,ex,2)[0][0][foot][2,3]-G[0][foot][2,3];x=w[0].copy();x[:,:,2,3]-=mid;bar=w[2].copy();bar[:,2]-=mid
    if check:return print('back, compared with the file: %.2f mm'%(1000*np.abs(x-np.frombuffer(a['back'],'<f4').reshape(x.shape)).max()))
    res={**a,'back':x.astype('<f4').tobytes(),'backBar':bar.astype('<f4').tobytes()};H={k:v for k,v in h.items() if k!='layout'};H['guides']={**h['guides'],'back':B.guide(b,ex,('back','','back','side',[]),G,x,h['camera'],np.zeros((0,3)))}
    write(out/name,H,res);print(name,'arm slack %.1f mm'%(1000*max(y['slack'] for y in w[1])),'the rest is byte for byte the same:',all(res[k]==a[k] for k in a if k not in('back','backBar')))
def write(p,H,res):
    lay,data={},b''
    for k,x in res.items():lay[k]=[len(data),len(x)];data+=x;data+=b'\0'*(-len(data)%4)
    t=json.dumps({**H,'layout':lay},separators=(',',':')).encode();s=-(-(8+len(t))//16)*16;p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(b'TTF1'+struct.pack('<I',s)+t.ljust(s-8)+data)
if __name__=='__main__':
    o=lambda k:sys.argv[sys.argv.index(k)+1] if k in sys.argv else ''
    for m in PULL:
        if o('--only') in('',m) and '--check' not in sys.argv:make(m,Path(o('--out') or MEDIA))
    if o('--only') in('','deadlift'):deadlift(Path(o('--out') or MEDIA),'--check' in sys.argv)
