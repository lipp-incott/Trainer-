"""Makes the mistakes of the shoulders easy to see (owner's review of 2026-12-31): the same mistake, only more of it, built with the unmodified TalktoFit motion tools (MIT).
  python3 tools/demo3d/motions/shoulders.py /path/to/talktofit-3d-exercises [--only motion,motion] [--out FOLDER] [--check]
The correct form, every other mistake, the equipment and the header stay byte for byte; only the movement of the named mistake and its camera are new.
--check: builds each mistake as TalktoFit has it and compares it with their file, so that nothing else differs but the amount."""
import json,os,struct,sys
sys.dont_write_bytecode=True
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];SRC=Path(sys.argv[1]).resolve();sys.path.insert(0,str(SRC/'motions'))
import build as B,lib,mistakes as T                              # noqa: E402
import numpy as np                                               # noqa: E402
from inside import SHARES,excess,inside                          # noqa: E402
CLIPS=ROOT/'media/demo3d/v1-61230a8/clips'
def shrug(m):
    """Shoulders to the ears: further up and there from the beginning, the head sinks between them (sink) and pokes forward."""
    return (*m[:4],(T.add(1,.4,sh=(-.010,UP,.012),nod=12),))
UP=float(os.environ.get('UP','.085'));SINK=float(os.environ.get('SINK','.04'))
def sink(b,live,base,mark):
    """The head and neck go down with the rise of the shoulders, along the chest. base: the correct form, for how far the shoulders are up there already."""
    J=b.rig.joints;c,h=J.index('chest'),J.index('head')
    for M in live[0]:
        x=mark(M);M[h][:,3]-=M[c][:,:3]@np.array([0,SINK*np.clip(x/(UP*b.h/1.82),0,1),-.3*SINK*np.clip(x/(UP*b.h/1.82),0,1)])
def rise(b,M):
    """Mean height of the shoulder joints over their place at rest, in the axes of the chest."""
    J=b.rig.joints;c=M[J.index('chest')];q=[]
    for k in 'LR':p=b.p['shoulder'+k];U=M[J.index('upper'+k)];q.append((c[:,:3].T@(U[:,:3]@p+U[:,3]-c[:,:3]@p-c[:,3]))[1])
    return max(q)
def view(b,ex,m,good,wrong,camera,room):
    """The camera of the mistake: near, from behind or from the front, where the line from neck to shoulder is seen and nothing stands before it."""
    if m[0]=='far' or ex['id']=='dumbbell-incline-row-elbows-in':m=(*m[:3],'high',*m[4:]) # seen from above: from behind, the arms hide it
    g=B.guide(b,ex,m,good,wrong,camera,room)
    if m[0]=='roll' or m[3]=='high':return g             # roll: from the side, as before
    J=b.rig.joints;ids=np.concatenate([B.spots(b.rig,b)['shoulders'+k] for k in 'LR'])[::5];t=np.array([b.rig.pose(M)[ids].mean(0) for Ms in (good,wrong) for M in Ms[::max(1,len(Ms)//9)]]);c=t.mean(0)
    f=np.mean([M[J.index('chest')][:,:3]@[0,0,1.] for M in good],0);f[1]=0;L=np.linalg.norm(f);home=np.array(camera['from']);best=None
    if L<.5:return g                                     # lying down: the camera of TalktoFit
    f/=L;r=np.cross([0,1,0],f);s=np.sign(home@r) or 1.
    def hidden(v):
        d=room-c;a=d@v;return int(((a>.10)&(np.linalg.norm(d-a[:,None]*v,axis=1)<.26)).sum()) if len(room) else 0
    V=[-f*np.cos(q)+s*o*r*np.sin(q)+np.array([0,.16,0]) for q in (.35,.8) for o in (1,-1)]+[f*np.cos(q)+s*o*r*np.sin(q)+np.array([0,.14,0]) for q in (.3,.7) for o in (1,-1)];V=[v/np.linalg.norm(v) for v in V];v=next((v for v in V if hidden(v)<4),min(V,key=hidden))
    side=np.cross([0,1,0],v);side/=np.linalg.norm(side);x,y=t@side,t@np.cross(v,side);h=float(max(.86,np.ptp(y)+.62));w=float(max(.82,np.ptp(x)+.62));return {**g,'center':(c-[0,.04,0]).round(3).tolist(),'from':v.round(4).tolist(),'height':round(h,3),'width':round(w,3)}
def roll(m):
    """A shrug with the shoulders pulled far forward, the upper back round and the head in front."""
    return (*m[:4],(T.add(1,.5,sh=(-.02,-.012,.075),bend=20,nod=14),))
def far(m):return (*m[:4],(T.share(1.4),))
def half(m):return (*m[:4],(T.share(.12),))
CHANGE={'shrug':shrug,'roll':roll,'far':far,'half':half}
def read(p):
    d=p.read_bytes();s=struct.unpack('<I',d[4:8])[0];h=json.loads(d[8:s]);return h,{k:d[s+o:s+o+n] for k,(o,n) in h['layout'].items()}
def write(p,h,a):
    lay,data={},b''
    for k,x in a.items():lay[k]=[len(data),len(x)];data+=x;data+=b'\0'*(-len(data)%4)
    t=json.dumps({**{k:v for k,v in h.items() if k!='layout'},'layout':lay},separators=(',',':')).encode();s=-(-(8+len(t))//16)*16;p.write_bytes(b'TTF1'+struct.pack('<I',s)+t.ljust(s-8)+data)
def one(job):
    motion,ids,out,check=job;ex=next(e for e in lib.ALL if e['id']==motion);b,sha,_=B.body(ex['rig'],'male');b.stands={};h,a=read(SRC/'data/clips'/f'{motion}-male.bin');J=len(b.rig.joints)
    if h['rigHash']!=sha:return motion+': another body'
    f4=lambda k:np.frombuffer(a[k],'<f4').reshape(-1,J,3,4).astype(float);old=f4('good');n0=round(ex['seconds']*B.FPS)//2;good=B.solve(b,ex,ex['spec'],n0);mid=(good[0][:,:,2,3]-old[:,:,2,3]).mean();far=np.abs(good[0][:,:,:,3]-old[:,:,:,3]-[0,0,mid]).max()
    if far>2e-4:return '%s: the correct form does not come out the same (%.1f mm)'%(motion,1000*far)
    gear=B.equip(b,ex,good);clean=inside(b.rig,good[0]);base=min(rise(b,M) for M in good[0]);res=dict(a);H=json.loads(json.dumps(h));say=[]
    for m in T.of(ex):
        if m[0] not in ids:continue
        want=m if check else CHANGE[m[0]](m);n=n0 if len(ex['spec']['keys'])>5 else max(18,round(n0*.6));tried=[]
        for amount in SHARES:
            live=B.solve(b,ex,T.spoil(b,ex,want,amount),n)
            if m[0]=='shrug' and not check:sink(b,live,good,lambda M:rise(b,M)-base)
            over=excess(clean,inside(b.rig,live[0]));tried.append((sum(over.values()),-amount,live,over))
            if not over:break
        else:amount,live,over=(lambda t:(-t[1],t[2],t[3]))(min(tried,key=lambda t:t[:2]))
        g=B.equip(b,ex,good,live,gear.good);live[0][:,:,2,3]-=mid;live[2][:,2]-=mid;g.shift(-mid);new={m[0]:live[0].astype('<f4').tobytes()}
        if m[0]+'Bar' in a:new[m[0]+'Bar']=live[2].astype('<f4').tobytes()
        for k,x in g.arrays()[1].items():new[m[0]+k[4:]]=x.tobytes()
        if set(new)!={k for k in a if k==m[0] or k.startswith(m[0]) and k[len(m[0]):] in('Bar','Parts','Rigid')}:return '%s: other parts %s'%(motion,sorted(new))
        if check:say.append('%s %.2f mm'%(m[0],1000*np.abs(np.frombuffer(new[m[0]],'<f4')-np.frombuffer(a[m[0]],'<f4')).max()));continue
        good_=good[0].copy();good_[:,:,2,3]-=mid;room=B.ground(gear);room=np.concatenate(room+([np.concatenate(gear.mesh.v)] if gear.mesh.v else []))[::2] if room or gear.mesh.v else np.zeros((0,3));room=room-[0,0,mid]
        H['guides'][m[0]]=view(b,ex,m,good_,live[0],h['camera'],room);res.update(new);w=live[1];say.append('%s amount %.2f slack %.0f mm%s'%(m[0],amount,1000*max(x['slack'] for x in w),' INTO '+str(over) if over else ''))
    if not check:write(out/f'{motion}-male.bin',H,res)
    return motion+': '+', '.join(say)
def main():
    o=lambda k:sys.argv[sys.argv.index(k)+1] if k in sys.argv else '';only=set(filter(None,o('--only').split(',')));out=Path(o('--out') or CLIPS);out.mkdir(exist_ok=True,parents=True);want={}
    for m in json.loads((ROOT/'tools/demo3d/candidates.json').read_text(encoding='utf-8'))['motions']:
        i={x[0] for x in m['mistakes'] if x[0] in CHANGE and x[2]=='shoulders'}
        if i and (not only or m['motion'] in only):want[m['motion']]=i
    with ProcessPoolExecutor(4) as p:
        for r in p.map(one,[(k,v,out,'--check' in sys.argv) for k,v in want.items()]):print(r,flush=True)
if __name__=='__main__':main()
