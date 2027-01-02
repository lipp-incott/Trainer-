"""Writes tools/demo3d/app.js and the table of approved 3D motions into index.html. Then run testkit/tests/build_client_app.py.
  python3 tools/demo3d/embed.py            write
  python3 tools/demo3d/embed.py --check    fail if index.html is not up to date
  python3 tools/demo3d/embed.py --hashes   the value a review of each candidate is pinned to
  python3 tools/demo3d/embed.py --review   print the table of ALL candidates, for a review copy (window.TL_D3_REVIEW). Never goes into index.html.
An approval counts only with a coach, the owner's approval and two hashes. sha256 covers what was reviewed: the files (motion, body, skin, equipment, player) and what the app says about them
(exercise name, other names of the same library entry, permanent id, variation, motion, body, muscles and their strength). identity covers who gets it: all other names that lead to the exercise,
the permanent ids behind them, the variation's label and the old variation ids that mean it, and what the person reads with it: the name the app displays for each of these names and the
written instructions (shown.json, read from the running app by shown.py). A change of any of it takes the approval away.
Names of the consolidation table that the owner has not confirmed (aliases.json) lead nowhere.
Common mistakes need their own approval in the same row, each with its own hash over all of the above plus its id, words and marked body region:
  "mistakes":[{"id":"flare","words":"Elbows flare out","coach":"...","owner":"...","sha256":"..."}]. Without it only the correct form is shown."""
import hashlib,json,re,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];APP=ROOT/'index.html'
C=json.loads((HERE/'candidates.json').read_text(encoding='utf-8'));DIR=ROOT/'media/demo3d'/C['snapshot'];SEX=C['body'];ON=1
ids=set(json.loads((ROOT/'media/exercise-ids.json').read_text(encoding='utf-8'))['definitions'].values())|set(re.findall(r"'(tl:[a-z0-9-]+)'",re.search(r'^const EXOWN=.*$',APP.read_text(encoding='utf-8'),re.M)[0]))
def exkey(n):
    """The same as exKey in index.html. testkit/tests/bulk3d160_test.py compares both."""
    n=re.sub(r'\s+',' ',re.sub(r'[-_/.,]+',' ',re.sub(r'[^\x20-\x7e]','',n or '').lower())).strip()
    for a,b in((r'\bdb\b','dumbbell'),(r'\bkb\b','kettlebell'),(r'\bbb\b','barbell'),(r'\brdl\b','romanian deadlift'),(r'\b(pull|push|chin|sit)ups?\b',r'\1 up'),(r'^ssb$','ssb squat'),
      (r'(squat|lunge|jump|curl|raise|row|fly|pull|up|hyper|dip|shell|extension|kickback|deadlift|hold|carry|walk|pushdown)s$',r'\1'),(r'(crunch|press)es$',r'\1')):n=re.sub(a,b,n)
    return n
def literal(name):
    """A constant of index.html that is written as a plain JavaScript table."""
    s=APP.read_text(encoding='utf-8');s=s[s.index('\nconst %s='%name)+len(name)+8:];out=[];d=0
    for t in re.findall(r"/\*.*?\*/|'(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\"|[A-Za-z_$][\w$]*|[^\s]",s,re.S):
        if t[:2]=='/*':continue
        if t[0]=="'":t=json.dumps(re.sub(r'\\(.)',r'\1',t[1:-1]))
        elif re.match(r'[A-Za-z_$]',t):t=json.dumps(t)
        d+=(t in '[{')-(t in ']}');out.append(t)
        if d==0:return json.loads(''.join(out))
_SUM={}
def once(f,what,make):
    """The result for a file, worked out again only when the file has changed."""
    q=f.stat();k=(str(f),what);t=(q.st_mtime_ns,q.st_size)
    if _SUM.get(k,(0,))[0]!=t:_SUM[k]=(t,make())
    return _SUM[k][1]
def sha(f):return once(f,'sha',lambda:hashlib.sha256(f.read_bytes()).digest())
def xc():return once(APP,'XC',lambda:literal('XC'))
ALIAS=json.loads((HERE/'aliases.json').read_text(encoding='utf-8'))
FLAGS=json.loads((HERE/'flags.json').read_text(encoding='utf-8'))
IDS=json.loads((ROOT/'media/exercise-ids.json').read_text(encoding='utf-8'))
_F=HERE/'shown.json';SHOWN=json.loads(_F.read_text(encoding='utf-8')) if _F.exists() else {'source':'','names':{}}
BLOCK=r'/\* ===== 1\.6\.0 3D exercise demonstrations\..*?/\* ===== end of 3D exercise demonstrations ===== \*/\n'
def source(app):
    """The state of the app that shown.json was read from: all of index.html but the block written here."""
    return once(app,'source',lambda:hashlib.sha256(re.sub(BLOCK,'',open(app,encoding='utf-8',newline='').read(),flags=re.S).encode()).hexdigest())
def reach():
    """Names that lead to an exercise. [exercise key, variation id or '', name, confirmed by the owner]. '' = the same exercise, any variation of it."""
    off={exkey(n) for n in ALIAS['open']};yes={(exkey(c['name']),exkey(c['to']),c.get('variation','')) for c in ALIAS['confirmed'] if c['owner'].strip()};L=[]
    for g in xc():
        k=exkey(g['to']);jv={a:b[0] for a,b in g.get('jv',{}).items()}
        for v,N in [('',g.get('same',[])),*g.get('vr',{}).items()]:
            v=jv.get(v,v)
            for n in N:
                if exkey(n)!=k:L.append((k,v,n,(exkey(n),k,v) in yes or bool(g.get('own') or g.get('ok')) and exkey(n) not in off))
    lost=yes-{(exkey(n),k,v) for k,v,n,_ in L}
    if lost:sys.exit('A confirmed name is no longer in the table XC, or means something else there: %s'%sorted(lost))
    return L
_LAB={}
def label(n,v):
    """What the app calls a variation."""
    if not _LAB:
        s=APP.read_text(encoding='utf-8');s=s[s.index('\nconst EXCAT=/*EXCAT*/')+22:];X=literal('XCV')
        for g in json.JSONDecoder().raw_decode(s)[0]['variations']:
            for k in g['keys']:_LAB.setdefault(exkey(k),{}).update(dict(g['opts']))
        for g in xc():
            for k in [g['to'],*g.get('same',[])]:_LAB.setdefault(exkey(k),{}).update({**{x:X[x] for x in g.get('vars',[]) if x not in _LAB.get(exkey(k),{})},**g.get('lb',{})})
    return _LAB.get(exkey(n),{}).get(v,'') if v else ''
def names(m,ok=True):
    """(same exercise, this variation): names that lead to a candidate, confirmed or (ok=False) still open."""
    k=exkey(m['name']);R=[x for x in reach() if x[0]==k and x[3]==ok];return sorted({n for _,v,n,_ in R if not v}),sorted({n for _,v,n,_ in R if v and v==m['variation']})
def identity(m):
    """The second half of an approval: who gets the motion. Every other name, the permanent ids behind all of them, and what the variation means, and the words shown with them."""
    s,v=names(m);N=[m['name'],*m.get('also',[]),*s,*v];g=next((g for g in xc() if exkey(g['to'])==exkey(m['name'])),{})
    lost=[n for n in N if n not in SHOWN['names']]
    if lost:sys.exit('Not in shown.json, run tools/demo3d/shown.py: %s'%lost)
    d={'schema':'trainer-log-demo3d-identity/2','shown':{n:SHOWN['names'][n] for n in N},'name':m['name'],'id':m['id'],'variation':m['variation'],'label':label(m['name'],m['variation']),'also':m.get('also',[]),'same':s,'means':v,
       'ids':{n:[IDS['definitions'].get(n),IDS['names'].get(n.lower())] for n in N},'variations':{a:b[0] for a,b in g.get('jv',{}).items()}}
    return hashlib.sha256(json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def files(motion):
    clip=DIR/'clips'/f'{motion}-{SEX}.bin';b=clip.read_bytes();h=json.loads(b[8:struct.unpack('<I',b[4:8])[0]])
    if sha(DIR/'rigs'/(h['rig']+'.bin')).hex()!=h['rigHash']:sys.exit('Body does not belong to the motion: '+motion)
    eq=sorted({x for x in [h.get('prop'),h.get('stationary'),*[p[0] for p in h.get('pieces',[])],*h.get('rigid',[])] if x})
    return h,[clip,DIR/'skins'/f'{SEX}.jpg',DIR/'player.js']+[DIR/d/(n+x) for d,L in(('rigs',[h['rig']]),('equipment',eq)) for n in L for x in('.bin','.json')]
def digest(motion):
    d=hashlib.sha256()
    for f in files(motion)[1]:d.update(f.relative_to(DIR).as_posix().encode()+sha(f))
    return d.hexdigest()
def review_key(m):return m.get('review',m['motion'])
def seal(m,mistake=None):
    """What an approval is pinned to: the files and the words, numbers and identity shown with them."""
    d={'schema':'trainer-log-demo3d-approval/2','snapshot':C['snapshot'],'body':SEX,**{k:m[k] for k in('name','id','variation','motion','muscles','also') if k in m},'files':digest(m['motion'])}
    if m.get('timing') is not None:d['timing']=m['timing'];d['timingScript']=hashlib.sha256((DIR/'timing.js').read_bytes()).hexdigest()
    if mistake is not None:d['mistake']=mistake
    return hashlib.sha256(json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def key(m):return m['name'],m['variation']
NO={(r['name'],r['variation'],r['motion']) for r in C.get('rejected',[])}
def table(rows):
    T={}
    for m in rows:
        if (*key(m),m['motion']) in NO:sys.exit('Rejected by the owner: %s %s'%key(m))
        if m['id'] not in ids and not (m['id'].startswith('name:') and not m.get('also')):sys.exit('Unknown exercise id: '+m['id'])
        if len(files(m['motion'])[0]['counts'])!=len(m['muscles'])+1:sys.exit('Muscles do not fit the motion: '+m['motion'])
        g=files(m['motion'])[0].get('guides') or {}
        for i,l,w in m.get('mistakes',[]):
            if i not in g or not l.strip() or not re.fullmatch('[a-z]+',i+w):sys.exit('Mistake does not fit the motion: %s %s'%(m['motion'],i))
        for n in [m['name'],*m.get('also',[])]:
            x=T.setdefault(n,{'id':m['id'],'v':{}})
            if x['id']!=m['id'] or m['variation'] in x['v']:sys.exit('Listed twice: %s %s'%(n,m['variation']))
            s,w=names(m) if n==m['name'] else ([],[])
            if s:x['al']=s
            x['v'][m['variation']]={'m':m['motion'],'mu':m['muscles'],**({'mi':m['mistakes']} if m.get('mistakes') else {}),**({'tp':m['timing']} if m.get('timing') else {}),**({'al':w} if w else {})}
    return T
def main(a):
    if '--hashes' in a:
        for m in C['motions']:
            print(seal(m),identity(m),m['motion'],'|',*key(m),sep=' ')
            for x in m.get('mistakes',[]):print('  ',seal(m,x),x[0],'|',x[1],'|',x[2])
        return
    if '--review' in a:return print(json.dumps(table(C['motions']),ensure_ascii=False,separators=(',',':')))
    if SHOWN['source']!=source(APP):sys.exit('index.html changed since shown.json was written: run tools/demo3d/shown.py, then this again')
    signed=lambda r:all(str(r.get(k) or '').strip() for k in('coach','owner'))
    by={(*key(m),m['id'],m['motion']):m for m in C['motions']};ok=[]
    for r in json.loads((HERE/'approvals.json').read_text(encoding='utf-8'))['approved']:
        m=by.get((r.get('name'),r.get('variation',''),r.get('id'),r.get('motion')))
        if not m:sys.exit('Approval without a candidate: %s'%r)
        if not signed(r):sys.exit('Approval without coach and owner: %s'%r)
        if r.get('sha256')!=seal(m):sys.exit('The files, name, id, variation or muscles changed after the review: '+m['motion'])
        q=FLAGS['ask'].get('%s|%s'%key(m))
        if q and r.get('answer')!=q['needs']:sys.exit('An open question has to be answered first: %s %s'%key(m))
        if r.get('identity')!=identity(m):sys.exit('Another name, the displayed name, the instructions, a permanent id or the meaning of a variation changed after the review: %s %s'%key(m))
        # Every mistake is approved on its own. None listed: the correct form only.
        have={x[0]:x for x in m.get('mistakes',[])};yes=set()
        for x in r.get('mistakes') or []:
            i=x.get('id');h=have.get(i)
            if not h or i in yes or x.get('words')!=h[1]:sys.exit('Approval of an unknown, repeated or reworded mistake: %s %s'%(m['motion'],i))
            if not signed(x):sys.exit('Mistake approved without coach and owner: %s %s'%(m['motion'],i))
            if x.get('sha256')!=seal(m,h):sys.exit('The files, words or body region changed after the review: %s %s'%(m['motion'],i))
            yes.add(i)
        ok.append({**m,'mistakes':[x for x in m.get('mistakes',[]) if x[0] in yes]})
    line='const D3ON=%d,D3V=%s,D3B=%s,D3AC=\'#f2503a\',D3N=%d,D3T=%s;'%(ON,json.dumps(C['snapshot']),json.dumps(SEX),len(ok),json.dumps(table(ok),ensure_ascii=False,separators=(',',':')))
    block=(HERE/'app.js').read_text(encoding='utf-8').replace('/*D3T*/',line,1)
    s=open(APP,encoding='utf-8',newline='').read()
    new,n=re.subn(BLOCK,lambda m:block,s,flags=re.S)
    if n!=1:sys.exit('Block for the 3D demonstrations not found in index.html')
    if '--check' in a:sys.exit(0 if new==s else 'index.html is not up to date: run tools/demo3d/embed.py')
    open(APP,'w',encoding='utf-8',newline='').write(new);print(len(ok),'approved motions,',len(C['motions']),'candidates')
if __name__=='__main__':main(sys.argv[1:])
