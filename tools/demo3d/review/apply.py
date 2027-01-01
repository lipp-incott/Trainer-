"""Takes the owner's decisions from the review page into approvals.json and aliases.json: python3 tools/demo3d/review/apply.py decisions.json [--dry]
decisions.json: the documents of the page's collection "reviews" (a list, or one per line). Then run embed.py, build_client_app.py and the tests.
Only what the owner watched and approved is taken over. Left out, each with its reason: decisions on an older state, a form nobody watched, exercises the owner took out, open questions.
Rejections, corrections and pictures to make again are printed; nothing is deleted.
checked.json is the other way in: movements the owner approved in one go without watching them, on the strength of Claude's check, each with the state it was in. It gives the correct form only, never a mistake:
  python3 tools/demo3d/review/apply.py --checked"""
import json,sys,datetime,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build as B
E=B.E;UNSEEN='Correct form only. The owner has not watched it.'
COACH='The product owner, a personal trainer, watched it in the review page'
def read(f):
    t=Path(f).read_text(encoding='utf-8').strip();L=json.loads(t) if t[0]=='[' else [json.loads(x) for x in t.splitlines() if x.strip()]
    return [x.get('data',x) for x in L]
def apply(docs,approvals,aliases):
    """Returns (approvals, aliases, report). Nothing is written."""
    G=B.groups();A=json.loads(json.dumps(approvals));N=json.loads(json.dumps(aliases));out=[];E.ALIAS.clear();E.ALIAS.update(json.loads(json.dumps(N)))
    byk={E.key(m):m for m in E.C['motions']};old={(a['name'],a['variation']):a for a in A['approved']}
    for k,a in old.items():
        if a['identity']!=E.identity(byk[k]) or a['sha256']!=E.seal(byk[k]):sys.exit('An existing approval does not hold, run embed.py first: %s %s'%k)
    take=[]
    for r in docs:
        r=B.carry(r);m=r.get('m')
        if m not in G:out.append('unknown movement: %s'%m);continue
        if r.get('h')!=B.stamp(G[m]):
            # exercises matched to the movement after the page was made: the decision holds for the ones the page showed, when those give exactly the state it was about
            late=next((q for n in range(1,len(G[m])) for q in itertools.combinations(G[m],n) if B.stamp([x for x in G[m] if x not in q])==r.get('h')),None)
            if not late:out.append('%s: changed since the decision, review again'%m);continue
            G[m]=[x for x in G[m] if x not in late];out+=['%s|%s: was not on the page, left out'%E.key(x) for x in late if E.key(x) not in old]
        for t,q in (r.get('th') or {}).items():
            if q=='fix':out.append('%s: make the picture %s again'%(m,t))
        day=datetime.datetime.fromtimestamp(r['at']/1000,datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC');seen=r.get('seen') or {};mi=r.get('mi') or {};note=(r.get('note') or '').strip()
        for x in G[m][0].get('mistakes',[]):
            if mi.get(x[0]) in('fix','no'):out.append('%s, mistake "%s": %s'%(m,x[1],{'fix':'correct it','no':'rejected'}[mi[x[0]]])+(' ('+note+')' if note else ''))
        if r.get('g') in('fix','no'):out.append('%s: %s'%(m,{'fix':'correct it','no':'rejected'}[r['g']])+(' ('+note+')' if note else ''))
        for q,z in (r.get('ans') or {}).items(): # the short page asks about a single name
            for c in G[m]:
                n=q[5:]
                if q.startswith('name|') and z=='Yes' and not c['variation'] and any(ok is False and nm==n and not v and t==E.exkey(c['name']) for t,v,nm,ok in E.reach()):
                    n={'name':n,'to':c['name'],'variation':'','owner':day+': "Yes" to "When you log this name, do you mean this movement?"'}
                    if not any((y['name'],y['to'],y['variation'])==(n['name'],n['to'],'') for y in N['confirmed']):N['confirmed'].append(n)
        for c in G[m]:
            k=E.key(c);id_='%s|%s'%k;a=old.get(k)
            if not a:
                q=E.FLAGS['ask'].get(id_);ans=(r.get('ans') or {}).get(id_)
                # a movement approved earlier for other exercises has no Approve button on the page: the answer about the name decides
                if r.get('g')!='ok' and not (not r.get('g') and q and ans==q['needs'] and any(E.key(x) in old for x in G[m])):continue
                if not seen.get('g'):out.append('%s: approved without being watched, left out'%m);continue
                if id_ in (r.get('off') or []):out.append('%s: does not fit %s, left out'%(m,id_));continue
                if q and ans!=q['needs']:out.append('%s: question answered with %s, left out'%(id_,ans));continue
                a={**{f:c[f] for f in('name','id','variation','motion')},'coach':COACH,'owner':day+': approved in the review page','mistakes':[],**({'answer':ans} if q else {})}
                for n in r.get('names') or []:
                    if any(ok is False and (nm,v)==(n['name'],n['variation']) and t==E.exkey(n['to'])==E.exkey(c['name']) for t,v,nm,ok in E.reach()):
                        n={'name':n['name'],'to':n['to'],'variation':n['variation'],'owner':day+': confirmed in the review page'}
                        if not any((y['name'],y['to'],y['variation'])==(n['name'],n['to'],n['variation']) for y in N['confirmed']):N['confirmed'].append(n)
            ms=[x for x in c.get('mistakes',[]) if mi.get(x[0])=='ok' and (seen.get('mi') or {}).get(x[0])]
            take.append((c,a,ms,day))
    E.ALIAS.clear();E.ALIAS.update(json.loads(json.dumps(N)))
    for c,a,ms,day in take:
        have={x['id'] for x in a['mistakes']};a['mistakes']+=[{'id':x[0],'words':x[1],'coach':COACH,'owner':day+': approved in the review page','sha256':E.seal(c,x)} for x in ms if x[0] not in have];a['sha256']=E.seal(c);old[E.key(c)]=a
        if a['mistakes'] and a.get('scope')==UNSEEN:a['scope']='The owner has not watched the correct form. The mistakes below were watched and approved one by one.'
    for k,a in old.items():a['identity']=E.identity(byk[k]) # names the owner confirmed just now belong to the exercise in every variation
    A['approved']=[old[E.key(m)] for m in E.C['motions'] if E.key(m) in old];return A,N,out
def checked(c,approvals):
    """The owner's approval of a list of movements they did not watch. Only on the state of the list; what is approved already stays as it is."""
    G=B.groups();A=json.loads(json.dumps(approvals));old={(a['name'],a['variation']):a for a in A['approved']};out=[]
    for m,h in c['movements'].items():
        if m not in G or B.stamp(G[m])!=h:out.append('%s: changed since the approval, left out'%m);continue
        if m in E.FLAGS['doubt']:out.append('%s: doubtful, left out'%m);continue
        for x in G[m]:
            if '%s|%s'%E.key(x) in c.get('without',[]):continue # was not on the list the owner approved
            if '%s|%s'%E.key(x) in E.FLAGS['ask']:out.append('%s|%s: open question, left out'%E.key(x));continue
            old.setdefault(E.key(x),{**{f:x[f] for f in('name','id','variation','motion')},'coach':c['coach'],'owner':c['owner'],'scope':UNSEEN,'mistakes':[],'sha256':E.seal(x),'identity':E.identity(x)})
    A['approved']=[old[E.key(m)] for m in E.C['motions'] if E.key(m) in old];return A,out
def text(a):
    s=json.dumps(a,ensure_ascii=False,indent=1);return s+'\n'
if __name__=='__main__':
    fa,fn=E.HERE/'approvals.json',E.HERE/'aliases.json'
    if '--checked' in sys.argv:
        c=json.loads((B.HERE/'checked.json').read_text(encoding='utf-8'));A=json.loads(fa.read_text(encoding='utf-8'));out=[]
        for x in [c,*c.get('more',[])]:A,o=checked(x,A);out+=o # each list with the owner's own words
        N=json.loads(fn.read_text(encoding='utf-8'))
    else:A,N,out=apply(read(sys.argv[1]),json.loads(fa.read_text(encoding='utf-8')),json.loads(fn.read_text(encoding='utf-8')))
    print(*out,sep='\n');print(len(A['approved']),'exercises and variations approved,',sum(len(a['mistakes']) for a in A['approved']),'mistakes,',len(N['confirmed']),'other names confirmed')
    if '--dry' not in sys.argv:fa.write_text(text(A),encoding='utf-8');fn.write_text(text(N),encoding='utf-8')
