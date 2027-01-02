"""1.6.0: an approval is pinned to what the person reads with the movement: the displayed name and the instructions (tools/demo3d/shown.py, embed.py identity/2).
Every case changes the real index.html in a copy, reads the changed app in a browser, and lets embed.py decide. Also: the carry-over from the earlier kind of approval (review/rebind.py) took nothing over that it should not."""
import copy,hashlib,json,re,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));sys.argv=sys.argv[:1]
from p20_common import *
sys.path[:0]=[str(ROOT/'tools/demo3d/review'),str(ROOT/'tools/demo3d')]
import rebind as R,apply as AP,shown as S
E=R.E;B=R.B;chk=Checks();J=lambda f:json.loads((E.HERE/f).read_text(encoding='utf-8'))
A=J('approvals.json');OK=A['approved'];BY={E.key(m):m for m in E.C['motions']};EV=J('review/rebind.json');HTML=(ROOT/'index.html').read_text(encoding='utf-8');T0=copy.deepcopy(E.SHOWN)
sha=lambda x:hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
now=S.read(ROOT,S.wanted());
srv,base=serve()
with sync_playwright() as p:
    b=p.chromium.launch();c,g,_=open_app(b,base,'client');cl={n:[d,hashlib.sha256(x.encode()).hexdigest() if x else ''] for n,d,x,_ in g.evaluate(S.JS,S.wanted())};b.close()
srv.shutdown()
chk('N1 shown.json is what the trainer app shows, and the client app shows the same: %d names, %d with instructions'%(len(now),sum(bool(x[1]) for x in now.values())),now==T0['names']==cl and T0['source']==E.source(E.APP),[n for n in now if not now[n]==T0['names'].get(n)==cl[n]][:5])
def holds(a):return a['identity']==E.identity(BY[(a['name'],a['variation'])])
chk('N2 all %d approvals are pinned to it'%len(OK),len(OK)==831 and all(map(holds,OK)) and all(a['identity']!=R.identity1(BY[(a['name'],a['variation'])]) for a in OK))
with tempfile.TemporaryDirectory() as t:
    t=Path(t);(t/'app.js').write_text((E.HERE/'app.js').read_text(encoding='utf-8'),encoding='utf-8');(t/'approvals.json').write_text(json.dumps(A),encoding='utf-8');H,AP0=E.HERE,E.APP
    def world(edits,reread=True):
        """(the exercises that lose their approval, does embed.py refuse) after a change of the app"""
        s=HTML
        for a,b in edits:
            assert s.count(a)>=1,a[:80];s=s.replace(a,b,1)
        (t/'index.html').write_text(s,encoding='utf-8',newline='');E._LAB.clear();E._SUM.clear();E.APP=t/'index.html'
        try:
            if reread:N={k:v for k,v in S.read(t,S.wanted()).items()};E.SHOWN.clear();E.SHOWN.update(source=E.source(E.APP),names=N)
            lost=sorted({a['name'] for a in OK if not holds(a)});E.HERE=t
            try:E.main([]);why=''
            except SystemExit as x:why=str(x.code or '')
            return lost,why
        finally:E.HERE,E.APP=H,AP0;E.SHOWN.clear();E.SHOWN.update(copy.deepcopy(T0));E._LAB.clear();E._SUM.clear()
    r=world([]);chk('N3 nothing changed: every approval holds',r==([],''),r)
    LH='"fedb:leverage-high-row":"Underhand Lat Pulldown Machine"'
    r=world([(LH,'"fedb:leverage-high-row":"Close Grip Row Machine"')]);chk('N4 an exercise shown under another name loses its approval, only that one',r[0]==['Leverage High Row'] and 'displayed name' in r[1] and 'Leverage High Row' in r[1],r)
    r=world([(LH+',','')]);chk('N5 the name the owner authorized belongs to it: taking it back needs a new approval too',r[0]==['Leverage High Row'] and r[1]!='',r)
    plain=next(a['name'] for a in OK if not a['variation'] and a['id'].startswith('fedb:') and '"%s"'%a['id'] not in HTML.split('const CDN=')[1].split('\n')[0] and T0['names'][a['name']][0]==a['name']);pid=BY[(plain,'')]['id']
    r=world([('const CDN={','const CDN={"%s":"Some Other Exercise",'%pid)]);chk('N6 a first display name for an exercise that had none (%s) does the same'%plain,plain in r[0] and len(r[0])<=3 and r[1]!='',r)
    r=world([('const CDN={','const CDN={"fedb:stomach-vacuum":"Belly Hold",')]);chk('N7 another name for an exercise without a motion touches no approval',r==([],''),r)
    LX=json.JSONDecoder().raw_decode(HTML[HTML.index('const LX=')+9:])[0];row=next(x for x in LX if E.IDS['definitions'].get(x[0])==BY[('Hack Squat','')]['id']);step=json.dumps(row[8],ensure_ascii=False)[1:-1].split('\\n')[1]
    r=world([(step,step.rstrip('.')+', then lean far forward.')]);chk('N8 another instruction next to the movement (%s) takes the approval away, from the exercises that show it only'%row[0],len(r[0])>=1 and len(r[0])<=4 and r[1]!='',r)
    r=world([('Hinge slightly forward and bend the working hip','Stay upright and bend the working hip')]);chk('N9 the same for the written steps of Cable Step Down',r[0]==['Cable Step Down'] and r[1]!='',r)
    add=next(a for a in OK if a['id'].startswith('tl:') and a['name'] in HTML and '"id":"%s","name":"%s"'%(a['id'],a['name']) in HTML and '"%s"'%a['id'] not in HTML.split('const CDN=')[1].split('\n')[0]);seg=HTML[HTML.index('"id":"%s","name"'%add['id']):];st=json.JSONDecoder().raw_decode(seg[seg.index('"steps":')+8:])[0][0]
    r=world([(json.dumps(st,ensure_ascii=False),json.dumps('Do it any way you like.'))]);chk('N10 and for an exercise added by Trainer Log (%s)'%add['name'],add['name'] in r[0] and len(r[0])<=3 and r[1]!='',r)
    al=next((m,n) for m in E.C['motions'] for n in E.names(m)[0] if T0['names'][n][0]==n and n!=m['name'] and E.exkey(n) not in {E.exkey(x['name']) for x in E.C['motions']})
    E_=copy.deepcopy(T0);E.SHOWN['names'][al[1]]=['Another Name',E.SHOWN['names'][al[1]][1]];lost=[a['name'] for a in OK if not holds(a)];E.SHOWN.clear();E.SHOWN.update(copy.deepcopy(T0));chk('N11 the displayed name of a second name that leads to the movement (%s for %s) counts as well'%(al[1],al[0]['name']),set(lost)=={al[0]['name']},lost)
    r=world([(LH,'"fedb:leverage-high-row":"Close Grip Row Machine"')],reread=False);chk('N12 a changed app with the old shown.json is refused before anything is written: a rename cannot slip past',r[0]==[] and 'shown.json' in r[1],r)
    x=copy.deepcopy(A);[a.update(identity=R.identity1(BY[(a['name'],a['variation'])])) for a in x['approved'] if a['name']=='Squat'];(t/'approvals.json').write_text(json.dumps(x),encoding='utf-8');r=world([]);chk('N13 an approval of the earlier kind, without the words, is not accepted any more',r[1]!='' and 'Squat' in r[1],r)
# decisions and lists are pinned to it as well
ck=J('review/checked.json');G=B.groups();m=next(m for m,h in ck['movements'].items() if B.stamp(G[m])==h and len(G[m])==1);n=G[m][0]['name'];a0=B.stamp(G[m]);keep=E.SHOWN['names'][n];E.SHOWN['names'][n]=['Renamed',keep[1]]
st=B.stamp(G[m]);_,out=AP.checked({**ck,'movements':{m:ck['movements'][m]}},{'approved':[]});E.SHOWN['names'][n]=keep;chk('N14 a list approved earlier gives nothing for an exercise that was renamed since; the review page asks again',st!=a0 and len(out)==1 and 'changed since' in out[0] and B.stamp(G[m])==a0,out)
# the carry-over
W=copy.deepcopy(A);[a.update(identity=R.identity1(BY[(a['name'],a['variation'])])) for a in W['approved']];then=T0['names']
chk('N15 evidence: carried over from the reviewed commit, %d approvals and %d mistakes, nothing but the identity differs, and both apps showed the same words'%(EV['approvals'],EV['mistakes']),EV['reviewed'].startswith('c12273e') and EV['approvals']==831 and EV['mistakes']==sum(len(a['mistakes']) for a in OK) and EV['approvalsBefore']==sha(W) and EV['approvalsWithoutIdentity']==sha([{k:v for k,v in a.items() if k!='identity'} for a in OK]) and EV['shownThen']==EV['shownNow'],EV)
N,bad=R.run(W,W,then,now);chk('N16 doing it again from that state gives exactly today\'s approvals',not bad and N==A,bad[:3])
i=next(i for i,a in enumerate(W['approved']) if a['name']=='Squat' and not a['variation'])
def one(f=None,old=None,now_=None,cand=None):
    X=copy.deepcopy(W)
    if f:f(X['approved'][i])
    m=BY[('Squat','')];sv=copy.deepcopy(m)
    if cand:cand(m)
    try:N,bad=R.run(X,W,old or then,now_ or now)
    finally:m.clear();m.update(sv)
    return [b[0] for b in bad],N['approved'][i]['identity']==X['approved'][i]['identity']
sq=now['Squat'];C={'renamed since':dict(now_={**now,'Squat':['Other',sq[1]]}),'instructions changed since':dict(now_={**now,'Squat':[sq[0],'0'*64]}),'not known at the reviewed state':dict(old={k:v for k,v in then.items() if k!='Squat'}),'record changed after the review':dict(f=lambda a:a.update(owner='Someone')),'a mistake added to the record':dict(f=lambda a:a['mistakes'].append({'id':'x','words':'x','sha256':'0'})),'muscles changed':dict(cand=lambda m:m['muscles'][0].__setitem__(1,.31)),'another name added':dict(cand=lambda m:m.update(also=['Deadlift']))}
r={k:one(**v) for k,v in C.items()};chk('N17 what was not the same is not carried over and keeps its old, invalid identity; the others are',all(x[1] and 'Squat|' in x[0] and all(y.startswith('Squat') for y in x[0]) for x in r.values()),r)
# names and ids of the records
s=T0['names'];D=json.loads(HTML.split('D3T=')[1].split(';\n')[0]);chk('N18 the record keeps its name and id: Leverage High Row is only displayed as Underhand Lat Pulldown Machine',D['Leverage High Row']['id']=='fedb:leverage-high-row' and 'Underhand Lat Pulldown Machine' not in D and s['Leverage High Row'][0]=='Underhand Lat Pulldown Machine')
sys.exit(chk.done())
