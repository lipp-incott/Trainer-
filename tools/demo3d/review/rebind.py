"""Carries approvals over when only the way they are recorded changes: from identity/1 to identity/2, which adds the displayed name and the instructions.
  python3 tools/demo3d/review/rebind.py COMMIT          COMMIT = the reviewed state. Writes approvals.json, checked.json, carry.json and the evidence rebind.json
  python3 tools/demo3d/review/rebind.py --check COMMIT  only says whether everything would hold
Nobody has to watch anything again, and nothing is approved here. An approval is carried over only if ALL of this is true; otherwise it stays as it is and embed.py refuses it:
  1 at COMMIT the whole set was valid under the old rules (its own embed.py --check)
  2 the record is word for word the one of COMMIT (who, when, which motion, which mistakes)
  3 the files and words of the approval give the same hash today (seal), and so does the old identity: names, permanent ids, variations
  4 the app of COMMIT and the app of today, both opened in a browser, display the same name and the same instructions for every name that leads to the movement"""
import hashlib,itertools,json,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE),str(HERE.parent)]
import build as B,carry as K,shown as S
E=B.E;NEW=E.identity
def identity1(m):
    """The identity as it was up to c12273e."""
    s,v=E.names(m);N=[m['name'],*m.get('also',[]),*s,*v];g=next((g for g in E.xc() if E.exkey(g['to'])==E.exkey(m['name'])),{})
    d={'schema':'trainer-log-demo3d-identity/1','name':m['name'],'id':m['id'],'variation':m['variation'],'label':E.label(m['name'],m['variation']),'also':m.get('also',[]),'same':s,'means':v,
       'ids':{n:[E.IDS['definitions'].get(n),E.IDS['names'].get(n.lower())] for n in N},'variations':{a:b[0] for a,b in g.get('jv',{}).items()}}
    return hashlib.sha256(json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def reads(m):
    s,v=E.names(m);return [m['name'],*m.get('also',[]),*s,*v]
def why(a,was,m,then,now):
    """Why an approval may not be carried over, or ''. a: the record today, was: the one of the reviewed state, then/now: what the apps show."""
    if a!=was:return 'the record is not the reviewed one'
    if not m or a['motion']!=m['motion'] or a['id']!=m['id']:return 'another exercise or motion'
    if a['sha256']!=E.seal(m):return 'files, words or muscles changed'
    have={x[0]:x for x in m.get('mistakes',[])}
    if any(x['id'] not in have or x['sha256']!=E.seal(m,have[x['id']]) for x in a['mistakes']):return 'a mistake changed'
    if a['identity']!=identity1(m):return 'a name, an id or the meaning of a variation changed'
    for n in reads(m):
        if n not in then or then[n]!=now.get(n):return 'the app shows another %s for "%s"'%('name' if n not in then or n not in now or then[n][0]!=now[n][0] else 'instruction',n)
    return ''
def run(A,W,then,now):
    """(approvals with new identities, [(exercise, reason)]). Nothing is written."""
    by={E.key(m):m for m in E.C['motions']};old={(a['name'],a['variation']):a for a in W['approved']};out=[];bad=[]
    for a in A['approved']:
        k=(a['name'],a['variation']);m=by.get(k);r=why(a,old.get(k),m,then,now)
        if r:bad.append(('%s|%s'%k,r))
        out.append(a if r else {**a,'identity':NEW(m)})
    return {**A,'approved':out},bad
def old_rules(f):
    E.identity=identity1
    try:return f()
    finally:E.identity=NEW
def about(rows,h):
    """The exercises a recorded state was about, if it is a state of today: all of a movement, or all but ones matched to it later (as in apply.py)."""
    return old_rules(lambda:next((L for n in range(len(rows)) for q in itertools.combinations(range(len(rows)),n) if B.stamp(L:=[x for i,x in enumerate(rows) if i not in q])==h),None))
if __name__=='__main__':
    c=[x for x in sys.argv[1:] if x!='--check'][0];c=subprocess.run(['git','-C',str(E.ROOT),'rev-parse',c],capture_output=True,text=True,check=True).stdout.strip()
    with tempfile.TemporaryDirectory() as t:
        g=subprocess.Popen(['git','-C',str(E.ROOT),'archive',c,'index.html','media/exercise-ids.json','media/demo3d','tools/demo3d'],stdout=subprocess.PIPE);subprocess.run(['tar','-x','-C',t],stdin=g.stdout,check=True)
        if g.wait():sys.exit('No such commit')
        r=subprocess.run([sys.executable,'-B',t+'/tools/demo3d/embed.py','--check'],capture_output=True,text=True)
        if r.returncode:sys.exit('The approvals did not hold at that commit: '+r.stderr)
        W=json.loads(Path(t,'tools/demo3d/approvals.json').read_text(encoding='utf-8'));js=S.JS
        S.JS=js.replace('csdIs(n)','csdRef(n)') # the same table under its name of that time
        then=S.read(t,S.wanted());S.JS=js
    now=S.read(E.ROOT,S.wanted())
    if now!=E.SHOWN['names'] or E.SHOWN['source']!=E.source(E.APP):sys.exit('shown.json is not what the app shows: run tools/demo3d/shown.py')
    f=E.HERE/'approvals.json';A=json.loads(f.read_text(encoding='utf-8'));N,bad=run(A,W,then,now)
    for x in bad:print(*x,sep=': ')
    G=B.groups();ck=json.loads((HERE/'checked.json').read_text(encoding='utf-8'));cj=json.loads((HERE/'carry.json').read_text(encoding='utf-8'))
    off={m for m,x in G.items() for q in x if '%s|%s'%E.key(q) in {b[0] for b in bad}};stale=[]
    for L in [ck,*ck.get('more',[])]: # only the states that are today's: an older one stays an older one
        for m,h in L['movements'].items():
            q=about(G[m],h) if m in G and m not in off else None
            if q:L['movements'][m]=B.stamp(q)
            else:stale.append(m)
    n=0
    for m,x in cj['movements'].items():
        q=about(G[m],x['to']) if m not in off else None
        if q and old_rules(lambda:K.kept(q,x['again']))==x['kept']:x['to'],x['kept']=B.stamp(q),K.kept(q,x['again']);n+=1
    print(len(A['approved'])-len(bad),'approvals hold,',len(bad),'do not;',n,'of',len(cj['movements']),'entries of carry.json;',len(stale),'older states in checked.json stay older')
    if '--check' in sys.argv or bad:sys.exit(bool(bad))
    f.write_text(json.dumps(N,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    (HERE/'checked.json').write_text(json.dumps(ck,ensure_ascii=False,indent=1)+'\n',encoding='utf-8');(HERE/'carry.json').write_text(json.dumps(cj,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    sha=lambda x:hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    (HERE/'rebind.json').write_text(json.dumps({'note':'Evidence of rebind.py: approvals carried from identity/1 to identity/2 after the checks named there. No approval was given here.','reviewed':c,'approvals':len(A['approved']),'mistakes':sum(len(a['mistakes']) for a in A['approved']),
      'approvalsBefore':sha(A),'approvalsWithoutIdentity':sha([{k:v for k,v in a.items() if k!='identity'} for a in A['approved']]),'shownThen':sha(then),'shownNow':sha(now),'names':len(now)},indent=1)+'\n',encoding='utf-8')
