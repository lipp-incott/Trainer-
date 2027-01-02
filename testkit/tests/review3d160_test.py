"""1.6.0 the owner's review page (tools/demo3d/review/): browse, watch, approve, reject, ask for a correction, resume; and apply.py, which takes the decisions over.
Real figures (software WebGL), a pretend online store. Checks above all that nothing counts as approved that was not watched and approved."""
import json,subprocess,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p20_common import *
import functools,http.server,threading
chk=Checks();R=ROOT/'tools/demo3d/review';sys.path.insert(0,str(R));import apply as AP
B=AP.B;E=AP.E;ALL=B.groups();_g=B.groups;read=lambda f:json.loads((E.HERE/f).read_text(encoding='utf-8'));A1_,N0=read('approvals.json'),{**read('aliases.json'),'confirmed':[]}
# exercises matched later to an existing movement (reused.json): that alone approves nothing (stamp), and the older names of the movement keep their approval. The decisions checked here were made without them
NEWER={(a,b) for a,b,_ in read('reused.json')['rows']}-{(x['name'],x['variation']) for x in A1_['approved'] if 'approved in the review page' in x['owner'] and x['owner']<'2027-01-01 18'};B.groups=lambda *a:{m:y for m,x in _g(*a).items() if (y:=[q for q in x if (q['name'],q['variation']) not in NEWER])}
G=B.groups()
# the checks start from the first approval only: the Deadlift in correct form
A0={**A1_,'approved':[{**a,'mistakes':[]} for a in A1_['approved'] if a['motion']=='barbell-deadlift-tl1']};NM=len(ALL);NR=sum(map(len,ALL.values()));NI=sum(len(x[0]['mistakes']) for x in ALL.values());ASK={'Assisted Pull Up|':{'question':'Machine or band?','why':'Two exercises.','answers':['Machine','Band'],'needs':'Band'}};AM='band-assisted-pull-up'
def doc(m,**k):
    M=[x[0] for x in G[m][0]['mistakes']];return {'m':m,'h':B.stamp(G[m]),'at':1798693200000,'g':'ok','mi':{i:'ok' for i in M},'seen':{'g':1,'mi':{i:1 for i in M}},'names':[],'off':[],'ans':{},'th':{},'note':'',**k}
def run(*d):
    try:return AP.apply(list(d),A0,N0)
    finally:E.ALIAS.clear();E.ALIAS.update(json.loads(json.dumps(N0)))
key=lambda A:{(a['name'],a['variation']):a for a in A['approved']};K0=set(key(A0))
A,N,o=run(doc('barbell-squat'));a=key(A)[('Squat','')];chk('A1 a watched and approved movement is taken over with its mistakes, pinned, the Deadlift untouched',set(key(A))==K0|{('Squat','')} and a['sha256']==E.seal(G['barbell-squat'][0]) and len(a['mistakes'])==len(G['barbell-squat'][0]['mistakes']) and key(A)[('Deadlift','')]==key(A0)[('Deadlift','')] and N==N0,o)
bad={'nobody watched it':doc('barbell-squat',seen={}),'rejected':doc('barbell-squat',g='no'),'correction':doc('barbell-squat',g='fix'),'no decision':doc('barbell-squat',g=''),'an older state':doc('barbell-squat',h='0'*20),'taken out by the owner':doc('barbell-squat',off=['Squat|'])}
r={k:set(key(run(d)[0]))==K0 for k,d in bad.items()};chk('A2 not watched, rejected, open, changed since or taken out: no approval',all(r.values()),r)
M=G['barbell-squat'][0]['mistakes'];A,N,o=run(doc('barbell-squat',mi={M[0][0]:'ok',M[1][0]:'no',M[2][0]:'ok'},seen={'g':1,'mi':{M[0][0]:1,M[1][0]:1}}));chk('A3 correct and incorrect form are separate: only the watched and approved mistake',[x['id'] for x in key(A)[('Squat','')]['mistakes']]==[M[0][0]] and any('rejected' in x for x in o),o)
f0=E.FLAGS['ask'];E.FLAGS['ask']=ASK;r=[('Assisted Pull Up','') in key(run(doc(AM,ans=x))[0]) for x in({},{'Assisted Pull Up|':'Machine'},{'Assisted Pull Up|':'Band'})];E.FLAGS['ask']=f0;chk('A4 an open question of an exercise (here Assisted Pull Up) needs the right answer first',r==[False,False,True] and 'Assisted Pull Up|' not in f0,r)
nm=lambda n,t='Squat',v='':{'name':n,'to':t,'variation':v}
A,N,o=run(doc('barbell-squat',names=[nm('Back Squat'),nm('Trap Bar Deadlift'),nm('Hb Squat')]),doc('pause-squat',names=[nm('Pause Squat','Squat','paused')]));c=[(x['name'],x['variation']) for x in N['confirmed']];chk('A5 confirmed names: only those the table proposes with this meaning',c==[('Back Squat',''),('Pause Squat','paused')],c)
with tempfile.TemporaryDirectory() as t:
    t=Path(t);W={f:(E.HERE/f).read_text(encoding='utf-8') for f in('approvals.json','aliases.json')}
    H,AA=E.HERE,E.APP;(t/'approvals.json').write_text(AP.text(A));(t/'app.js').write_text((H/'app.js').read_text());(t/'index.html').write_text(AA.read_text(encoding='utf-8'),encoding='utf-8');E.HERE,E.APP=t,t/'index.html';E.ALIAS.clear();E.ALIAS.update(N)
    try:E.main([]);e=''
    except SystemExit as x:e=x.code
    s=(t/'index.html').read_text(encoding='utf-8');T=json.loads(s.split('D3T=')[1].split(';\n')[0]);E.HERE,E.APP=H,AA;E.ALIAS.clear();E.ALIAS.update(json.loads(json.dumps(N0)))
chk('A6 embed.py accepts the result, and the app gets exactly these',not e and T['Squat'].get('al')==['Back Squat'] and set(T['Squat']['v'])=={'','paused'} and set(T)=={'Deadlift','Squat'},[e,list(T)])
A,N,o=run({**doc('barbell-deadlift-tl1',g='',names=[]),'mi':{'back':'ok'}});d=key(A)[('Deadlift','')];chk('A7 a mistake of the approved Deadlift can be added, its own approval stays word for word',[x['id'] for x in d['mistakes']]==['back'] and {**d,'mistakes':[]}==key(A0)[('Deadlift','')])
C=B.CARRY;m='cable-rope-face-pulls';A,N,o=run(doc(m,h=C[m]['from']));a=key(A)[('Face Pull','')];chk('A9 a movement with a new mistake: the correct form and the other mistakes stay decided, the new one is open',{x['id'] for x in a['mistakes']}=={x[0] for x in G[m][0]['mistakes']}-{'shrug'} and a['sha256']==E.seal(G[m][0]),o)
def far(m,k):
    """The furthest a joint is from the correct form at the end of the movement, in metres."""
    import array;d=(E.DIR/'clips'/(m+'-male.bin')).read_bytes();n=int.from_bytes(d[4:8],'little');h=json.loads(d[8:n]);a=lambda k:array.array('f',d[n+h['layout'][k][0]:n+sum(h['layout'][k])]);J=json.loads((E.DIR/'rigs'/(h['rig']+'.json')).read_text())['joints'];J=[j if isinstance(j,str) else j['name'] for j in J];z=len(J)*12
    g,w=a('good'),a(k);mid=lambda q:(len(q)//z-1)//2*z;c=[mid(q)+J.index('head')*12+7 for q in(g,w)];u=[mid(q)+J.index('upperR')*12+7 for q in(g,w)];return abs((g[c[0]]-g[u[0]])-(w[c[1]]-w[u[1]]))
S=[m for m,c in C.items() if 'shrug' in c['again']];chk('A10 32 movements have stronger shoulder mistakes, each listed as made by Trainer Log and still a mistake of the movement',len(C)==32 and len(S)==28 and all(m in E.C['own'] and set(c['again'])<={x[0] for x in G[m][0]['mistakes']} for m,c in C.items()) and all(far(m,'shrug')>.05 for m in('cable-rope-face-pulls','lat-pulldown','dumbbell-farmer-carry')),[round(far(m,'shrug'),3) for m in S])
LATER={m for m,n in json.loads((ROOT/'tools/demo3d/candidates.json').read_text())['own'].items() if 'moves.py' in n} # corrected later after the owner's notes: open again
_f=B.groups;B.groups=_g;grown={x.split(':')[0] for x in AP.checked(read('review/checked.json'),{'approved':[]})[1]}-LATER;B.groups=_f;joined={c for a,b,c in read('reused.json')['rows'] if (a,b) in NEWER}
ck=read('review/checked.json');TAP={x['owner'] for x in ck['more'][1:]};A,o=AP.checked(ck,A0);A,o3=AP.checked(ck['more'][0],A);o+=o3;k=key(A);chk('A12 the lists the owner approved without watching (190, and 11 squats with the Squat): with the reviewed ones exactly today\'s approvals, the correct form only, saying so; only what was corrected later is open again; the Deadlift as it was; a later match to a listed movement is not approved by the list','dumbbell-lateral-raise' in grown and grown<=joined and not NEWER&{(x['name'],x['variation']) for x in A1_['approved'] if x['owner'] not in TAP and 'approved in the review page' not in x['owner']} and all(x.split(':')[0] in LATER and 'changed since' in x for x in o) and {(x['name'],x['variation']) for x in A1_['approved'] if x['owner'] not in TAP}==set(k)|{(x['name'],x['variation']) for x in A1_['approved'] if 'approved in the review page' in x['owner']} and all(x['mistakes']==[] for x in A['approved']) and all('has not watched' in x['scope'] for q,x in k.items() if q not in K0) and k[('Deadlift','')]==key(A0)[('Deadlift','')],o[:3])
_f=B.groups;B.groups=_g;own=ck['more'][1]['owner'];mine={(x['name'],x['variation']):x for x in A1_['approved'] if x['owner']==own};A,o=AP.checked(ck['more'][1],{'approved':[x for x in A1_['approved'] if x['owner']!=own]});B.groups=_f
chk('A16 the list of 2027-01-01 (the other new exercises, except the doubtful ones): it gives exactly these approvals, the correct form only, and says that the owner has not watched them; nothing doubtful, no open question, no exercise name that was added later',len(mine)==452 and {k:v for k,v in key(A).items() if k in mine}==mine and len(A['approved'])==len(A1_['approved']) and all(not x['mistakes'] and 'has not watched' in x['scope'] and x['motion'] not in E.FLAGS['doubt'] and '%s|%s'%k not in E.FLAGS['ask'] and '%s|%s'%k not in ck['more'][1]['without'] for k,x in mine.items()) and all('open question' in x for x in o),o[:5])
_f=B.groups;B.groups=_g;own=ck['more'][2]['owner'];mine={(x['name'],x['variation']):x for x in A1_['approved'] if x['owner']==own};A,o=AP.checked(ck['more'][2],{'approved':[x for x in A1_['approved'] if x['owner']!=own]});B.groups=_f
chk('A20 the 24 exercise names approved on 2027-01-01: exactly these (one was approved in the page before), correct form only, not watched; the four answered one by one are approved by those answers',len(mine)==23 and {k:v for k,v in key(A).items() if k in mine}==mine and len(A['approved'])==len(A1_['approved']) and all(not x['mistakes'] and 'has not watched' in x['scope'] for x in mine.values()) and key(A1_)[('Split Squats','')]['motion']=='dumbbell-bulgarian-split-squat' and {k for k,x in key(A1_).items() if x['owner']==ck['more'][3]['owner']}=={('Bench Block',''),('T Bar Shoulder Press',''),('Single Leg Elevated Squat','')},o[:5])
m0,m1_=list(ck['movements'])[:2];A,o=AP.checked({**ck,'movements':{m0:'0'*20,m1_:ck['movements'][m1_],'no-such-movement':'x'}},A0);f0=E.FLAGS['doubt'];E.FLAGS['doubt']={m1_:'x'};B_,o2=AP.checked({**ck,'movements':{m1_:ck['movements'][m1_]}},A0);E.FLAGS['doubt']=f0;chk('A13 a movement that changed since, is unknown or doubtful is left out of it',{x['motion'] for x in A['approved']}=={m1_,'barbell-deadlift-tl1'} and len(o)==2 and set(key(B_))==K0 and 'doubtful' in o2[0],[o,o2])
n1={'name|Curl':'Yes','name|Trap Bar Deadlift':'Yes'};mc=next(x for x in G if any(E.key(y)==('Bicep Curl','') for y in G[x]));A,N,o=run(doc(mc,g='',mi={},ans=n1));A,N2,o=run(doc(mc,g='',mi={},ans={'name|Curl':'No'}));chk('A14 "Yes" to a single name confirms that name only, "No" and names the table does not know nothing',[(x['name'],x['to']) for x in N['confirmed']]==[('Curl','Bicep Curl')] and N2['confirmed']==[] and set(key(A))==K0,[N['confirmed'],N2['confirmed']])
L_=E.FLAGS['look'] or {'barbell-deadlift-tl1':'New.','barbell-squat':'New.','wall-sit':'New.'};chk('A11 the short list names known movements, each with a reason, a question or a doubt',all(m in G and (t or m in E.FLAGS['doubt']) for m,t in L_.items()) and all(i in {x[0] for x in G[m][0]['mistakes']} for m,d in E.FLAGS['doubtMistake'].items() for i in d))
# A15: ChatGPT's finding of 2026-12-31. A decision on the state before a planned change must not cover a later, different change.
import shutil,copy
def was_carry(q): # the function as it was at c535a76
    c=B.CARRY.get(q.get('m'))
    if not c or q.get('h')!=c['from']:return q
    q=json.loads(json.dumps(q));q['h']=B.stamp(B.groups()[q['m']])
    for i in c['again']:(q.get('mi') or {}).pop(i,None);((q.get('seen') or {}).get('mi') or {}).pop(i,None)
    return q
m='cable-rope-face-pulls';row=G[m][0];ent=B.CARRY[m];one=doc(m,h=ent['from'],mi={x[0]:'ok' for x in row['mistakes']});D0=E.DIR;FF=('Face Pull','')
def got():
    out=[]
    for f in(B.carry,was_carry):
        b=B.carry;B.carry=f
        try:out.append(FF in key(run(one)[0]))
        finally:B.carry=b
    return out # [now, before the fix]
def flip(p,k=None): # one byte of a file, in the array k of a clip
    d=bytearray(p.read_bytes());n=int.from_bytes(d[4:8],'little')
    i=len(d)-1 if k is None else n+json.loads(bytes(d[8:n]))['layout'][k][0]+40
    d[i]^=1;p.write_bytes(bytes(d))
others=[x[0] for x in row['mistakes'] if x[0] not in ent['again']]
def meta(k,v):
    b=copy.deepcopy(row);row[k]=v;n0=E.SHOWN['names'];E.SHOWN['names']={'Some Other Pull':['Some Other Pull',''],**n0}  # the words of the added name are known: the approval falls by the name itself
    try:return got()
    finally:row.clear();row.update(b);E.SHOWN['names']=n0
X=json.loads(json.dumps(row));low=next(i for i,x in enumerate(X['mistakes']) if x[0]==others[0]);W1=json.loads(json.dumps(X['mistakes']));W1[low][1]+=' again';W2=json.loads(json.dumps(X['mistakes']));W2[low][2]='head' if W2[low][2]!='head' else 'back'
case={'muscle shares':meta('muscles',[[a,b*.5] for a,b in X['muscles']]),'words of a mistake':meta('mistakes',W1),'marked region of a mistake':meta('mistakes',W2),'a mistake taken out':meta('mistakes',[x for x in X['mistakes'] if x[0]!=others[0]]),'other names':meta('also',['Some Other Pull'])}
lab=E.identity;E.identity=lambda x:'0'*64 if x is row else lab(x);case['meaning of the variation or a permanent id']=got();E.identity=lab
clip='clips/%s-male.bin'%m
with tempfile.TemporaryDirectory() as t:
    for q in {f for z in(m,'barbell-deadlift-tl1') for f in E.files(z)[1]}|{f.with_suffix('.json') for f in E.files(m)[1] if f.parent.name=='rigs'}:o=Path(t,q.relative_to(D0));o.parent.mkdir(parents=True,exist_ok=True);shutil.copy(q,o)
    shutil.copy(D0/'timing.js',t)
    eq=[f.relative_to(D0).as_posix() for f in E.files(m)[1] if f.parent.name=='equipment' and f.suffix=='.bin'][0];E.DIR=Path(t);same=got()
    for w,p,k in(('correct form',clip,'good'),('another incorrect form',clip,others[0]),('the new incorrect form changed once more',clip,ent['again'][0]),('the equipment',eq,None)):
        z=Path(t,p);b=z.read_bytes();flip(z,k);case[w]=got();z.write_bytes(b)
    back=got();E.DIR=D0
chk('A15 a decision on the earlier state counts for the recorded replacement',same==back==[True,True],[same,back])
for w,x in case.items():chk('A16 changed afterwards: %s. The earlier decision approves nothing (before the fix it did)'%w,x==[False,True],x)
sv=dict(ent);bad={}
for w,z in(('no replacement recorded',{'to':None}),('no proof of the rest',{'kept':None}),('another replacement',{'to':'0'*20}),('the rest differs',{'kept':'0'*64}),('the new mistake left off the list',{'again':[others[0]]}),('nothing listed as new',{'again':[]}),('another earlier state',{'from':'0'*20})):
    ent.update(z);bad[w]=got()[0];ent.clear();ent.update(sv)
chk('A17 an incomplete or wrong entry carries nothing',not any(bad.values()) and got()[0],bad)
chk('A18 all 32 entries hold: each movement is the recorded replacement and everything outside the new mistakes has the recorded hash',len(C)==32 and all(B.carried(q) for q in C) and all(set(c)=={'from','to','again','kept'} and c['from']!=c['to'] for c in C.values()),[q for q in C if not B.carried(q)])
k=key(run(one)[0])[FF];chk('A19 what is carried is the correct form and the unchanged mistakes, pinned to the replacement; the new mistake stays open',{x['id'] for x in k['mistakes']}==set(others) and k['sha256']==E.seal(row))
chk('A8 trying it out wrote nothing',all((E.HERE/f).read_text(encoding='utf-8')==x for f,x in W.items()))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
STORE="""(()=>{const K='cloud',g=()=>JSON.parse(localStorage.getItem(K)||'{}');window.claude={use:async n=>n!='db'||localStorage.nodb?null:{doc:p=>({set:async v=>{if(window.offline)throw{code:'unavailable'};const s=g();s[p]=JSON.parse(JSON.stringify(v));localStorage.setItem(K,JSON.stringify(s))}}),collection:c=>{const q={limit:()=>q,onSnapshot:f=>{setTimeout(()=>f({metadata:{fromCache:false},docs:Object.entries(g()).map(([k,v])=>({id:k.split('/')[1],data:()=>v}))}),50);return()=>{}}};return q}}}})()"""
with tempfile.TemporaryDirectory() as t:
    # two builds at a time: the whole page and the short one
    r=subprocess.run([sys.executable,str(R/'build.py'),t+'/o'],capture_output=True,text=True);D=json.loads(Path(t,'o/data.json').read_text());chk('B1 the page holds every movement, exercise and mistake',r.returncode==0 and len(D['list'])==NM and sum(len(x['rows']) for x in D['list'])==NR and sum(len(x['mi']) for x in D['list'])==NI and all(p.stat().st_size<8e6 for p in Path(t,'o/packs').iterdir()),r.stdout+r.stderr[-300:])
    r=subprocess.run([sys.executable,str(R/'build.py'),str(ROOT/'x')],capture_output=True,text=True);chk('B2 it is never built into the repository',r.returncode!=0 and not (ROOT/'x').exists())
    fl=list(E.FLAGS['look']);chk('B3 the short list comes first, in its order; nothing else is on it',[x['m'] for x in D['list'] if 'look' in x]==[x['m'] for x in D['list'][:len(fl)]]==fl)
    D['list'].sort(key=lambda x:list(L_).index(x['m']) if x['m'] in L_ else len(L_));[x.update(look=L_[x['m']]) for x in D['list'] if x['m'] in L_];[y.update(done=y['n']=='Deadlift' and not y['v'],doneMi=[]) for x in D['list'] for y in x['rows']] # the page with a short list of three and only the Deadlift approved
    FULL=json.dumps(D);old=list(ALL);D['list'].sort(key=lambda x:old.index(x['m']));[x.pop('look',None) for x in D['list']];[y.update(ask=ASK['Assisted Pull Up|']) for x in D['list'] for y in x['rows'] if y['n']=='Assisted Pull Up'];[y.update(done=y['n']=='Deadlift' and not y['v'],doneMi=[]) for x in D['list'] for y in x['rows']];Path(t,'o/data.json').write_text(json.dumps(D)) # first the page without a short list
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=t+'/o'));threading.Thread(target=srv.serve_forever,daemon=True).start();u='http://127.0.0.1:%d/'%srv.server_address[1]
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--ignore-gpu-blocklist']);ctx=b.new_context(viewport={'width':390,'height':780},has_touch=True);ctx.add_init_script(STORE);pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));ev=pg.evaluate;w=pg.wait_for_timeout;L=pg.locator
        on=lambda:pg.wait_for_function("()=>document.querySelector('#v canvas')&&!document.getElementById('ld').textContent",timeout=30000);cloud=lambda:json.loads(ev("()=>localStorage.getItem('cloud')||'{}'"));pt=lambda:L('#pt').inner_text()
        pg.goto(u);on();m1=D['list'][0]['m'];n1=len(D['list'][0]['mi']);chk('C1 it starts with the first open movement, nothing decided',pt().startswith(f'0 of {NM}') and L('#fc [data-q=ok]').is_enabled() and cloud()=={},pt())
        L('#sp').click();L('.tabs [data-f="1"]').click();chk('C2 a mistake cannot be judged before it was watched',L('#bd .row .q').count()==3*n1 and L('#bd .row .q:enabled').count()==0 and L('#fc [data-act=allmi]').is_disabled())
        pg.wait_for_function("()=>!document.querySelector('#bd .row .q:disabled')",timeout=60000);chk('C3 incorrect form plays every mistake once by itself, then all can be approved together',L('#fc [data-act=allmi]').inner_text()=='Approve all %d mistakes'%n1);L('#fc [data-act=allmi]').click();w(200)
        c=cloud()['reviews/'+m1];chk('C4 approving the mistakes does not approve the correct form',c['g']=='' and set(c['mi'].values())=={'ok'} and pt().startswith(f'0 of {NM}'),c)
        L('.tabs [data-f="0"]').click();L('#fc [data-q=ok]').click();on();chk('C5 both done: counted, saved, next movement',pt().startswith(f'1 of {NM}') and cloud()['reviews/'+m1]['g']=='ok' and f' / {NM}' in L('#fc').inner_text() and L('#fc .nav span').inner_text()==f'2 / {NM}',[pt()])
        L('#fc [data-q=fix]').click();L('#nt').fill('Knees <b>out</b>');w(900);m2=D['list'][1]['m'];chk('C6 a correction with a note',cloud()['reviews/'+m2]['g']=='fix' and cloud()['reviews/'+m2]['note']=='Knees <b>out</b>');L('#fc [data-act=next]').click();on();L('#fc [data-q=no]').click();on();chk('C7 a rejection goes on to the next',cloud()['reviews/'+D['list'][2]['m']]['g']=='no' and pt().startswith(f'3 of {NM}'),pt())
        pg.goto(u);on();chk('C8 opened again: it continues at the first open movement',L('#fc .nav span').inner_text()==f'4 / {NM}' and pt().startswith(f'3 of {NM}'),L('#fc .nav span').inner_text())
        pg.wait_for_function("()=>JSON.parse(localStorage.cloud)['reviews/%s']?.seen.g"%D['list'][3]['m'],timeout=60000);L('#t1').click();w(300);chk('C9 list: only the watched movement can be ticked',L('#ll input:enabled').count()==1 and L('#ll .li').count()==NM-3,[L('#ll input:enabled').count(),L('#ll .li').count()])
        L('#fc [data-act=tick]').click();L('#fc [data-act=batch]').click();w(200);c=cloud();chk('C10 batch approval takes the watched form only, no mistake nobody watched',c['reviews/'+D['list'][3]['m']]['g']=='ok' and not c['reviews/'+D['list'][3]['m']]['mi'] and sum(x['g']=='ok' for x in c.values())==2,c.keys())
        L('#q').fill('deadlift');w(200);n=L('#ll .li').count();L('#q').fill('');L('[data-k=doubt]').click();w(200);chk('C11 search and the list of doubtful ones',4<=n<30 and L('#ll .li').count()==len(set(E.FLAGS['doubt'])|set(E.FLAGS['doubtMistake'])|{B.E.review_key(x) for x in E.C['motions'] if '%s|%s'%E.key(x) in E.FLAGS['ask']}),[n,L('#ll .li').count()])
        L('#t2').click();w(600);n=L('#pg button').count();L('#pg button').nth(1).click();L('[data-act=okpics]').click();w(200);q=[x for d in cloud().values() for x in d['th'].values()];chk('C12 pictures: 12 on a page, the marked one is to be made again',n==12 and q.count('ok')==11 and q.count('fix')==1 and L('#pf [data-k=todo]').inner_text()==f'To review {sum(len({r["t"] for r in x["rows"] if r["t"].startswith("m3d-")}) for x in D["list"])-12}',[n,q])
        i=next(i for i,d in enumerate(D['list']) if d['m']==AM);ev("m=>localStorage.setItem('rv_at',JSON.stringify(m))",AM);pg.goto(u);on();x=L('#fc [data-q=ok]').is_disabled();L('[data-act=ans]').nth(1).click();chk('C13 Assisted Pull Up asks machine or band before it can be approved',x and L('#fc [data-q=ok]').is_enabled())
        ev("()=>{window.offline=1}");L('#fc [data-q=ok]').click();w(200);s=L('#sv').inner_text();ev("()=>{window.offline=0}");w(7500);chk('C14 no connection: the decision stays on the device and is sent later',s=='Saving…' and cloud()['reviews/'+AM]['g']=='ok' and L('#sv').inner_text()=='Saved',s)
        docs=list(cloud().values());A,N,o=run(*docs);chk('C15 what the page saved goes through apply.py: exactly the approved ones',{a['motion'] for a in A['approved']}=={m1,D['list'][3]['m'],AM,'barbell-deadlift-tl1'},[{a['motion'] for a in A['approved']},o])
        ev("()=>{const k='rv_'+%s,r=JSON.parse(localStorage[k]);r.h='old';r.at++;localStorage[k]=JSON.stringify(r);const s=JSON.parse(localStorage.cloud);s['reviews/'+r.m]=r;localStorage.cloud=JSON.stringify(s)}"%json.dumps(m1));pg.goto(u);on();chk('C16 a movement that changed after the decision is open again',pt().startswith(f'2 of {NM}'),pt())
        g=[ev("()=>document.documentElement.scrollWidth-innerWidth")];pg.set_viewport_size({'width':320,'height':568});w(200);g.append(ev("()=>document.documentElement.scrollWidth-innerWidth"));chk('C17 nothing is cut off at 390 and 320 px',g==[0,0],g)
        for _ in range(14):ev("()=>document.querySelector('[data-act=next]').click()");on()
        chk('C18 many movements in a row: one figure, one canvas',L('#v canvas').count()==1 and not errs,errs)
        m='barbell-deadlift-tl1';F=json.loads(FULL);SL=[m,'barbell-squat','wall-sit'];F['list'].sort(key=lambda x:SL.index(x['m']) if x['m'] in SL else 9);[x.pop('look',0) for x in F['list']];[x.update(look='New.') for x in F['list'][:3]];[y.update(doneMi=[]) for x in F['list'] for y in x['rows']];Path(t,'o/data.json').write_text(json.dumps(F));ev("()=>{localStorage.clear()}");ev("d=>localStorage.setItem('cloud',JSON.stringify({['reviews/'+d.m]:d}))",doc(m,h=C[m]['from']));pg.goto(u);on();n=len(SL)
        chk('D1 the short list starts with the new mistake, only that one is open',pt().startswith('Short list: 0 of %d done'%n) and L('.tabs [data-f="1"]').get_attribute('aria-selected')=='true' and ev("()=>[...document.querySelectorAll('#bd .q.ok')].length")==len(G[m][0]['mistakes'])-1,pt())
        pg.wait_for_function("()=>!document.querySelector('#bd .row .q:disabled')",timeout=60000);L('#fc [data-act=allmi]').click();on();c=cloud()['reviews/'+m];chk('D2 decided: next on the short list, the earlier decisions are kept',pt().startswith('Short list: 1 of %d done'%n) and c['h']==B.stamp(G[m]) and c['g']=='ok' and set(c['mi'].values())=={'ok'} and len(c['mi'])==len(G[m][0]['mistakes']) and L('#nm').inner_text()=='Squat',[pt(),L('#nm').inner_text()])
        L('#t1').click();w(300);chk('D3 the list opens with the short list',L('#ll .li').count()==n-1,L('#ll .li').count());F['list'][0]['was']['to']='other';Path(t,'o/data.json').write_text(json.dumps(F));ev("()=>{localStorage.clear()}");ev("d=>localStorage.setItem('cloud',JSON.stringify({['reviews/'+d.m]:d}))",doc(m,h=C[m]['from']));pg.goto(u);on();z=[L('#nm').inner_text(),'changed after your last decision' in L('#wa').inner_text()];L('.tabs [data-f="1"]').click();w(200);z.append(L('#bd .q.ok').count());chk('D4 the page keeps an earlier decision only for the recorded replacement; for any other it asks again',z==['Deadlift',True,0],z);ctx.close()
        # the short page: only what is still open
        Path(t,'s.json').write_text(json.dumps({'title':'Still to check','movements':['wall-sit',m],'questions':{'machine-leg-press':{'k':'name|My Press','question':'Do you mean this movement?','why':'','answers':['Yes','No']}}}));r=subprocess.run([sys.executable,str(R/'build.py'),t+'/s','--small',t+'/s.json'],capture_output=True,text=True);S_=json.loads(Path(t,'s/data.json').read_text());[y.update(done=y['n']=='Deadlift',doneMi=[]) for x in S_['list'] for y in x['rows']];Path(t,'s/data.json').write_text(json.dumps(S_))
        chk('E1 the short page holds only what it was given, with the same stamps',r.returncode==0 and S_['small']==1 and [x['m'] for x in S_['list']]==['wall-sit',m,'machine-leg-press'] and all(x['h']==B.stamp(G[x['m']]) for x in S_['list']) and 'Still to check' in Path(t,'s/index.html').read_text(encoding='utf-8'),r.stderr[-300:])
        s2=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=t+'/s'));threading.Thread(target=s2.serve_forever,daemon=True).start();ctx=b.new_context(viewport={'width':390,'height':780},has_touch=True);ctx.add_init_script(STORE);pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));ev=pg.evaluate;w=pg.wait_for_timeout;L=pg.locator
        pg.goto('http://127.0.0.1:%d/'%s2.server_address[1]);on();a=pt();L('#fc [data-q=ok]').click();on();b1=pt();pg.wait_for_function("()=>!document.querySelector('.row [data-k=back][data-q=ok]').disabled",timeout=60000);L('.row [data-k=back][data-q=ok]').click();c1=pt();L('#fc [data-act=next]').click();on();L('[data-act=ans][data-v=Yes]').click();w(300)
        chk('E2 it counts down to nothing: a movement, a single mistake of an approved one, a name',[a,b1,c1,pt()]==['3 left to check','2 left to check','1 left to check','All done, thank you'] and not errs,[a,b1,c1,pt(),errs])
        A,N,o=run(*cloud().values());k=key(A);chk('E3 apply.py takes exactly that: Wall Sit, the one mistake, no name the table does not know',set(k)==K0|{('Wall Sit','')} and [x['id'] for x in k[('Deadlift','')]['mistakes']]==['back'] and N['confirmed']==[],[set(k)^K0,o]);b.close()
sys.exit(chk.done())
