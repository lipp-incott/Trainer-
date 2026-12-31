"""Bulk import of 3D demonstrations: writes candidates.json from mapping.json and the pinned TalktoFit snapshot, then assets.py brings the files in.
  python3 -I tools/demo3d/import_bulk.py /path/to/talktofit-3d-exercises [--target 200] [--priority /private/list.json] [--dry]
  python3 -I tools/demo3d/import_bulk.py --report
mapping.json holds the verified pairs, review-queue.json what a coach has to decide or what has no motion. Rows that are already in candidates.json stay as they are, so approvals keep their value.
--target: how many different movements (motions) at most. --priority: a private ranking of exercises. It must lie outside the repository; only its order is used here, and nothing of it is
written, not even the order. Every name of the ranking that is neither matched nor in the queue is printed, so that nobody is left out silently.
Each motion is checked: pinned commit, file, body, number of muscles, and every mistake must exist in the motion. Nothing is approved here: that is approvals.json, one by one."""
import hashlib,json,re,struct,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(HERE))
from embed import ids
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
def exkey(n):
    """The same as exKey in index.html. tests/bulk3d160_test.py compares both."""
    n=re.sub(r'\s+',' ',re.sub(r'[-_/.,]+',' ',re.sub(r'[^\x20-\x7e]','',n or '').lower())).strip()
    for a,b in((r'\bdb\b','dumbbell'),(r'\bkb\b','kettlebell'),(r'\bbb\b','barbell'),(r'\brdl\b','romanian deadlift'),(r'\b(pull|push|chin|sit)ups?\b',r'\1 up'),(r'^ssb$','ssb squat'),
      (r'(squat|lunge|jump|curl|raise|row|fly|pull|up|hyper|dip|shell|extension|kickback|deadlift|hold|carry|walk|pushdown)s$',r'\1'),(r'(crunch|press)es$',r'\1')):n=re.sub(a,b,n)
    return n
def same():
    """Names the owner confirmed as the same exercise or as a variation of it (XC in index.html)."""
    s=(ROOT/'index.html').read_text(encoding='utf-8');s=s[s.index('\nconst XC=[')+10:];s=re.sub(r'/\*.*?\*/','',s[:s.index('}];')+2],flags=re.S)
    s=re.sub(r"'((?:[^'\\]|\\.)*)'",lambda m:json.dumps(m[1]),s) if '"' not in s else re.sub(r"\"[^\"]*\"|'[^']*'",lambda m:m[0] if m[0][0]=='"' else json.dumps(m[0][1:-1]),s)
    s=re.sub(r'([{,]\s*)([A-Za-z]\w*):',r'\1"\2":',s);T={}
    for r in json.loads(s):
        for n in r.get('same',[]):T[exkey(n)]=(exkey(r['to']),'')
        for v,L in r.get('vr',{}).items():
            for n in L:T[exkey(n)]=(exkey(r['to']),v)
    return T
def who(n,v,S):
    k=exkey(n);t=S.get(k);return (t[0],v or t[1]) if t else (k,v or '')
def index(rows,S):
    T={}
    for r in rows:
        for n in [r['name'],*r.get('also',[])]:T.setdefault((exkey(n),r['variation']),r)
    return T
def report():
    C=read(HERE/'candidates.json')['motions'];M=read(HERE/'mapping.json')['rows'];Q=read(HERE/'review-queue.json')['rows'];A=read(HERE/'approvals.json')['approved']
    P={(n,v):a for n,v,a in read(ROOT/'tools/thumbnails/mapping.json')['map']};K={exkey(n):n for n,_ in P};S=same()
    s=(ROOT/'index.html').read_text(encoding='utf-8');i=s.index('\nconst CDN={')+11;D=json.JSONDecoder().raw_decode(s[i:])[0]
    def pic(m):
        """The same lookup as xtFile() in the app; bulk3d160_test C11 asks the app itself."""
        for n in(m['name'],D.get(m['id'],'')):
            k=exkey(n);t,v=S.get(k,(k,''));v=m['variation'] or v;b=K.get(k) or K.get(t) or next((K[a] for a,x in S.items() if x==(t,'') and a in K),None)
            if n and b and(P.get((b,v)) or P.get((b,''))):return True
        return False
    have={(m['name'],m['variation']) for m in C};al=have|{(m['name'],m['variation']) for m in M}
    return {'imported movements':len({m['motion'] for m in C}),'imported exercises and variations':len(C),'incorrect-form demonstrations':len({(m['motion'],x[0]) for m in C for x in m.get('mistakes',[])}),
      'matched exercises and variations':len(al),'matched, not imported':len(al-have),'questionable':sum(q['status']=='questionable' for q in Q),'unmatched':sum(q['status']=='unmatched' for q in Q),
      'with thumbnail':sum(map(pic,C)),'without thumbnail':[m['name']+(' / '+m['variation'] if m['variation'] else '') for m in C if not pic(m)],'approved, correct form':len(A),'approved mistakes':sum(len(a.get('mistakes') or []) for a in A)}
def main(a):
    if '--report' in a:
        for k,v in report().items():print('%-36s %s'%(k,v))
        return
    opt=lambda k,d:a[a.index(k)+1] if k in a else d
    U=Path(a[0]).resolve();target=int(opt('--target','200'));C=read(HERE/'candidates.json');M=read(HERE/'mapping.json')['rows'];Q=read(HERE/'review-queue.json')['rows'];S=same()
    if subprocess.run(['git','-C',str(U),'rev-parse','HEAD'],capture_output=True,text=True).stdout.strip()!=C['upstream']['commit']:sys.exit('Not the pinned upstream commit')
    cat={x['id']:x for x in read(U/'data/catalog.json')};no={(r['name'],r['variation'],r['motion']) for r in C.get('rejected',[])}
    old=C['motions'];seen={(m['name'],m['variation']) for m in old};new=[]
    for r in M:
        w='%s / %s: '%(r['name'],r['variation'] or '-');m=cat.get(r['motion'])
        if (r['name'],r['variation']) in {(x['name'],x['variation']) for x in new}|{(q['name'],q['variation']) for q in Q}:sys.exit(w+'listed twice, or also in the review queue')
        if (r['name'],r['variation'],r['motion']) in no:sys.exit(w+'rejected by the owner')
        if r['id'] not in ids and r['id']!='name:'+exkey(r['name']):sys.exit(w+'unknown exercise id')
        if not m:sys.exit(w+'no such motion')
        b=(U/'data/clips'/f"{r['motion']}-{C['body']}.bin").read_bytes();h=json.loads(b[8:struct.unpack('<I',b[4:8])[0]])
        if hashlib.sha256((U/'data/rigs'/(h['rig']+'.bin')).read_bytes()).hexdigest()!=h['rigHash']:sys.exit(w+'the body does not belong to the motion')
        if len(h['counts'])!=len(m['muscles'])+1:sys.exit(w+'the muscles do not fit the motion')
        mi=[[x['id'],x['label'],x['region']] for x in m['mistakes']]
        if not mi or any(x[0] not in h.get('guides',{}) or not re.fullmatch('[a-z]+',x[0]+x[2]) for x in mi):sys.exit(w+'a mistake is missing in the motion')
        new.append({k:v for k,v in {'name':r['name'],'id':r['id'],'variation':r['variation'],'also':r.get('also'),'motion':r['motion'],'pilot':False,'muscles':[[x['name'],x['share']] for x in m['muscles']],'mistakes':mi}.items() if v is not None})
    byk=index(old+new,S);queue=index(Q,S);order=[]
    if '--priority' in a:
        f=Path(opt('--priority','')).resolve()
        if ROOT in f.parents:sys.exit('The priority list is private: keep it outside the repository')
        L=read(f);L=L if isinstance(L,list) else next(v for k,v in L.items() if isinstance(v,list) and v and isinstance(v[0],(dict,str)));n=lambda x,*K:next((x[k] for k in K if isinstance(x.get(k),str)),'')
        got=[0,0,[]]
        for x in L:
            x={'name':x} if isinstance(x,str) else x;t=who(n(x,'name','target_name','movement','exercise','trainerName','canonicalName'),n(x,'variation','variationId','variant'),S);r=byk.get(t)
            if r:order.append(r);got[0]+=1
            elif t in queue:got[1]+=1
            else:got[2].append('%s / %s'%t)
        print('Priority list:',len(L),'rows,',got[0],'matched,',got[1],'in the review queue,',len(got[2]),'unknown:',*got[2],sep='\n  ' if got[2] else ' ')
    take={m['motion'] for m in old}
    for r in order+new:
        if len(take)<target or r['motion'] in take:take.add(r['motion'])
    C['motions']=old+[r for r in new if r['motion'] in take and (r['name'],r['variation']) not in seen]
    C['note']='Written by import_bulk.py from mapping.json. The first 23 rows come from docs/1.6.0-3d-motion/review-queue.json (PR 48). Nothing here is approved. Approvals go into approvals.json.'
    print(len(take),'movements,',len(C['motions']),'exercises and variations,',len({r['motion'] for r in old+new})-len(take),'verified movements kept in reserve')
    if '--dry' in a:return
    d=lambda x:json.dumps(x,ensure_ascii=False)
    (HERE/'candidates.json').write_text('{\n'+''.join(' %s: %s,\n'%(d(k),d(v)) for k,v in C.items() if k!='motions')+' "motions": [\n'+',\n'.join('  '+d(m) for m in C['motions'])+'\n ]\n}\n',encoding='utf-8')
    subprocess.run([sys.executable,'-I',str(HERE/'assets.py'),str(U)],check=True)
if __name__=='__main__':main(sys.argv[1:])
