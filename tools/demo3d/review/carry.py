"""Decisions made just before a movement got new mistakes. carry.json binds both states of the file:
  from   the state the decision was made on (stamp of build.py)
  to     the one state that replaced it; any later change of files, words, numbers, ids or names ends the entry
  again  the mistakes that are new and have to be judged again
  kept   one hash over everything else, the same before and after: correct form, all other mistakes, body, equipment, player, words, muscles, ids and names
A decision is carried over only when all of it holds now. An entry without "to" and "kept" carries nothing.
Record entries after a planned change, with the last commit that still has the old state:
  python3 tools/demo3d/review/carry.py COMMIT motion [motion ...]     writes "to" and "kept", or refuses if anything but "again" differs
  python3 tools/demo3d/review/carry.py --check COMMIT motion [...]    only compares"""
import hashlib,json,re,shutil,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE),str(HERE.parent)]
import build as B
E=B.E
def kept(rows,again):
    """Everything of a movement except the mistakes in again, as one hash."""
    m=rows[0]['motion'];h,F=E.files(m);sha=lambda b:hashlib.sha256(b).hexdigest();d=F[0].read_bytes();n=int.from_bytes(d[4:8],'little')
    mine=lambda k:any(re.fullmatch(re.escape(i)+'([A-Z].*)?',k) for i in again)
    head={k:v for k,v in h.items() if k not in('layout','guides')};head['guides']={k:v for k,v in (h.get('guides') or {}).items() if k not in again}
    arrays={k:sha(d[n+a:n+a+z]) for k,(a,z) in h['layout'].items() if not mine(k)}
    with B.unconfirmed():who=[[{k:v for k,v in r.items() if k!='mistakes'},[x for x in r.get('mistakes',[]) if x[0] not in again],E.identity(r)] for r in rows]
    x=[E.C['snapshot'],E.SEX,who,head,arrays,[[f.relative_to(E.DIR).as_posix(),sha(f.read_bytes())] for f in F[1:]]]
    return sha(json.dumps(x,ensure_ascii=False,sort_keys=True).encode())
def state(L):
    G=B.groups();return {m:[B.stamp(G[m]),kept(G[m],a)] for m,a in L.items()}
if __name__=='__main__':
    if sys.argv[1]=='--state':print(json.dumps(state(json.loads(sys.argv[2]))));sys.exit()
    a=[x for x in sys.argv[1:] if x!='--check'];f=HERE/'carry.json';J=json.loads(f.read_text(encoding='utf-8'));L={m:J['movements'][m]['again'] for m in a[1:]}
    with tempfile.TemporaryDirectory() as t: # the old files, read by today's code
        g=subprocess.Popen(['git','-C',str(E.ROOT),'archive',a[0],'index.html','media/exercise-ids.json','media/demo3d','tools/demo3d'],stdout=subprocess.PIPE);subprocess.run(['tar','-x','-C',t],stdin=g.stdout,check=True)
        if g.wait():sys.exit('No such commit: '+a[0])
        for x in('embed.py','review/build.py','review/carry.py','review/carry.json'):shutil.copy(HERE.parent/x,Path(t,'tools/demo3d',x))
        r=subprocess.run([sys.executable,'-B',t+'/tools/demo3d/review/carry.py','--state',json.dumps(L)],capture_output=True,text=True)
        if r.returncode:sys.exit(r.stderr)
        old=json.loads(r.stdout)
    new=state(L);bad=0
    for m in L:
        c=J['movements'][m];why=[w for w,x in(('"from" is not the state of that commit',old[m][0]!=c['from']),('nothing changed',old[m][0]==new[m][0]),('something else than %s changed'%', '.join(L[m]),old[m][1]!=new[m][1])) if x]
        if '--check' in sys.argv and (c.get('to'),c.get('kept'))!=tuple(new[m]):why.append('the recorded state is not the present one')
        if why:bad+=1;print(m+':','; '.join(why))
        else:c['to'],c['kept']=new[m]
    print(len(L)-bad,'hold,',bad,'do not')
    if '--check' not in sys.argv and not bad:f.write_text(json.dumps(J,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    sys.exit(bool(bad))
