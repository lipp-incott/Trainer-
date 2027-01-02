"""1.6.0 3D exercise demonstrations (tools/demo3d/), prototype. Real motion files, real WebGL (software), real touch input, coach and client apps.
Checks: nothing changes and nothing loads in the normal app; approvals refuse anything incomplete or changed; exact name, id and variation only;
rotation, pinch, play, pause, speed, muscles; the thumbnail when loading fails or WebGL is missing; memory freed; no stored data changes.
TL_SHOTS=<dir> also saves screenshots. TL_APP=coach, client or rest runs one part only."""
import sys,os,json,hashlib,re,tempfile,shutil,importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));sys.argv=sys.argv[:1]
from p20_common import *
chk=Checks();SHOTS=os.environ.get('TL_SHOTS');TD=ROOT/'tools/demo3d'
GL=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--ignore-gpu-blocklist']
spec=importlib.util.spec_from_file_location('embed',TD/'embed.py');E=importlib.util.module_from_spec(spec);spec.loader.exec_module(E)
C=E.C;REV=json.dumps(E.table(C['motions']),ensure_ascii=False);DIR=E.DIR
# ---- files and approvals ----
def refused(fn):
    try:fn();return False
    except SystemExit as e:return e.code not in(0,None)
idx=(ROOT/'index.html').read_text(encoding='utf-8');cli=(ROOT/'client/app.html').read_text(encoding='utf-8')
chk('F1 index.html is up to date with tools/demo3d',not refused(lambda:E.main(['--check'])))
OK=json.loads((TD/'approvals.json').read_text())['approved'];LIVE=[(r['name'],r['variation'],r['motion']) for r in OK]
T3=lambda h:json.loads(h.split('D3T=')[1].split(';const D3P=')[0].split(';\n')[0])
AP3={};IDS={}
for r in OK:
    m=next(m for m in C['motions'] if (m['name'],m['variation'])==(r['name'],r['variation']));
    for n in(m['name'],*m.get('also',[])):AP3.setdefault(n,{})[r['variation']]=(m['motion'],sorted(x['id'] for x in r['mistakes']));IDS[n]=m['id']
chk('F2 exactly the approved motions and mistakes are in the apps, with their ids; unapproved candidates stay off',len(LIVE)==len(set(LIVE))==len(OK) and set(LIVE)<={ (m['name'],m['variation'],m['motion']) for m in C['motions']} and all({n:{v:(a['m'],sorted(x[0] for x in a.get('mi',[]))) for v,a in x['v'].items()} for n,x in T3(t).items()}==AP3 and {n:x['id'] for n,x in T3(t).items()}==IDS and f'D3N={len(OK)},' in t and 'window.TL_D3_REVIEW=' not in t for t in(idx,cli)))
chk('F2b every approval names who checked it and quotes the owner; a movement the owner did not watch says so, and has only mistakes the owner did watch',all(r['coach'].strip() and re.match(r'20\d\d-\d\d-\d\d \d\d:\d\d UTC: ',r['owner']) for r in OK) and all(all('approved in the review page' in x['owner'] for x in r['mistakes']) and 'Claude is not a coach' in r['coach'] and 'has not watched' in r['scope'] for r in OK if 'approved in the review page' not in r['owner'] and r['motion']!='barbell-deadlift-tl1') and sum('Yes, approve on your check' in r['owner'] for r in OK)>150)
chk('F3 the client app reads the files one folder up',"'../media/demo3d/'" in cli)
used={'player.js','LICENSES.txt','timing.js'}|{f.relative_to(DIR).as_posix() for m in C['motions'] for f in E.files(m['motion'])[1]};have={f.relative_to(DIR).as_posix() for f in DIR.rglob('*') if f.is_file()}
chk('F4 every file is used by a motion and every motion has its files',used==have,sorted(used^have))
lic=(DIR/'LICENSES.txt').read_text();chk('F5 the three licence texts are with the files','Mustafa Cihat' in lic and 'devteamdrew' in lic and 'three.js authors' in lic and C['upstream']['commit'] in lic and lic.count('Permission is hereby granted')==3)
UP={'asset.ts':'','index.ts':'','paint.ts':'','skin.ts':''};SUM=json.loads((TD/'upstream/SHA256.json').read_text())
chk('F6 the upstream player is the unmodified pinned copy',all(hashlib.sha256((TD/'upstream'/f).read_bytes()).hexdigest()==SUM[f] for f in UP))
import copy
m0=C['motions'][0];good={'name':m0['name'],'id':m0['id'],'variation':m0['variation'],'motion':m0['motion'],'coach':'Test coach','owner':'Test approval','sha256':E.seal(m0),'identity':E.identity(m0)}
tmp=Path(tempfile.mkdtemp());(tmp/'app.js').write_text((TD/'app.js').read_text());E.HERE,E.APP=tmp,tmp/'index.html';shutil.copy(ROOT/'index.html',tmp/'index.html')
def appr(**k):(tmp/'approvals.json').write_text(json.dumps({'approved':[{**good,**k}]}));E.main([])
bad={k:refused(lambda:appr(**v)) for k,v in {'no coach':{'coach':''},'no owner':{'owner':' '},'other files':{'sha256':'0'*64},'no identity':{'identity':''},'identity of another exercise':{'identity':E.identity(C['motions'][1])},'files only, the old kind of hash':{'sha256':E.digest(m0['motion'])},'other variation':{'variation':'paused'},'other motion':{'motion':'pendlay-row'},'other id':{'id':'fedb:pushups'}}.items()}
chk('F7 an approval without coach, owner, exact files or exact exercise is refused',all(bad.values()),bad)
x0=next(x for x in m0['mistakes'] if x[0]=='back');mk={'id':x0[0],'words':x0[1],'coach':'Test coach','owner':'Test approval','sha256':E.seal(m0,x0)}
bm={k:refused(lambda:appr(mistakes=v)) for k,v in {'unknown':[{**mk,'id':'flare'}],'reworded':[{**mk,'words':'Back is round'}],'no coach':[{**mk,'coach':''}],'no owner':[{**mk,'owner':''}],'hash of the movement':[{**mk,'sha256':good['sha256']}],'twice':[mk,mk]}.items()}
appr(mistakes=[mk]);MISTAKE=(tmp/'index.html').read_text(encoding='utf-8');V0=lambda h:T3(h)[m0['name']]['v'][m0['variation']]
chk('F9 each mistake needs its own approval: one approved gives that one, everything else is refused',all(bm.values()) and V0(MISTAKE)['mi']==[x0],[bm,V0(MISTAKE)])
appr();APPROVED=(tmp/'index.html').read_text(encoding='utf-8');chk('F8 a complete approval puts exactly that one motion in','D3N=1' in APPROVED and list(T3(APPROVED))==[m0['name']])
chk('F10 approving a movement does not approve its mistakes','mi' not in V0(APPROVED),V0(APPROVED))
# the hash covers what is said about the files, not only the files
was=copy.deepcopy(m0);mi=[mk]
def moved(f,fit=1):
    f(m0);(tmp/'approvals.json').write_text(json.dumps({'approved':[{**good,**{k:m0[k] for k in('name','id','variation','motion')},**({'identity':E.identity(m0)} if fit else {}),'mistakes':mi}]}));r=refused(lambda:E.main([]));m0.clear();m0.update(copy.deepcopy(was));return r
bi=next(i for i,x in enumerate(m0['mistakes']) if x[0]=='back')
mv={'muscle name':lambda m:m['muscles'][0].__setitem__(0,'Calves'),'muscle strength':lambda m:m['muscles'][0].__setitem__(1,.5),'exercise name':lambda m:m.update(name='Squat'),'exercise id':lambda m:m.update(id='fedb:barbell-deadlift'),'variation':lambda m:m.update(variation='paused'),'body region of a mistake':lambda m:m['mistakes'][bi].__setitem__(2,'knees'),'words of a mistake':lambda m:m['mistakes'][bi].__setitem__(1,'Rounded')}
mr={k:moved(f) for k,f in mv.items()};snap0=C['snapshot'];h0=E.seal(m0);E.SEX='female'if E.SEX=='male'else'male'
try:sx=E.seal(m0)!=h0
except(OSError,SystemExit):sx=True
E.SEX=C['body'];C['snapshot']='other';sn=E.seal(m0)!=h0;C['snapshot']=snap0
chk('F12 a change of name, id, variation, muscles, strength, body, folder, words or region takes the approval away',all(mr.values()) and sx and sn and E.seal(m0)==h0,[mr,sx,sn])
# identity: who gets an approved motion. Every case changes the app's own tables or the list of confirmed names, not the approval
DLM=next(m for m in C['motions'] if m['motion']=='barbell-deadlift-tl1');PDM=next(m for m in C['motions'] if (m['name'],m['variation'])==('Lat Pulldown','close'));DLA=next(r for r in OK if r['motion']=='barbell-deadlift-tl1')
row=lambda m:{**{k:m[k] for k in('name','id','variation','motion')},'coach':'Test coach','owner':'Test approval','sha256':E.seal(m),'identity':E.identity(m)}
def parts(f):
    d=f.read_bytes();n=int.from_bytes(d[4:8],'little');return{k:hashlib.sha256(d[n+a:n+a+z]).hexdigest() for k,(a,z) in json.loads(d[8:n])['layout'].items()}
Q=[[k,v] for k,v in sorted(parts(DIR/'clips/barbell-deadlift-tl1-male.bin').items()) if k not in('back','backBar')]
chk('F13 the approval of the Deadlift has the content it was given for: correct form, bar and every mistake but "Back rounds" byte for byte those of the approved file b48e977b',hashlib.sha256(json.dumps(Q).encode()).hexdigest()=='5f624d7e7067e266ab231a703fa4047f0fbcffec347004e9f39292827d901506' and DLA['sha256']==E.seal(DLM)=='63d5d4610090660a3f7c88b8b8609fe784a184fcb28549385494c01bffe48a26' and 'b48e977b6a4e15b6df60d15796fb817b8bb7f70202d2940e7b0bc6305ef215a1' in DLA['shaNote'] and DLA['owner'].startswith('2026-12-30 04:45 UTC') and DLA['identity']==E.identity(DLM) and [x['id'] for x in DLA['mistakes']]==['knees','squat','over','back'])
SRC=E.source;E.source=lambda f:E.SHOWN['source'] # these cases change the tables only; that a changed app needs a new shown.json, and what it then does, is checked in approve160_test
AL0,ID0,HTML=copy.deepcopy(E.ALIAS),copy.deepcopy(E.IDS),(ROOT/'index.html').read_text(encoding='utf-8')
def world(rows,html=(),alias=None,ids=None):
    s=HTML
    for a,b in html:assert s.count(a)>=1,a;s=s.replace(a,b,1)
    (tmp/'index.html').write_text(s,encoding='utf-8');(tmp/'approvals.json').write_text(json.dumps({'approved':rows}));E.ALIAS.clear();E.ALIAS.update(copy.deepcopy(AL0));E._LAB.clear()
    if alias:alias(E.ALIAS)
    if ids:ids(E.IDS)
    try:return refused(lambda:E.main([]))
    finally:E.ALIAS.clear();E.ALIAS.update(copy.deepcopy(AL0));E.IDS.clear();E.IDS.update(copy.deepcopy(ID0));E._LAB.clear()
R=[DLA,row(PDM)];chk('F14 nothing changed: both approvals hold',not world(R))
ch={'a name added':dict(html=[("same:['Conv Deadlift'","same:['Trap Bar Deadlift','Conv Deadlift'")]),'a name removed':dict(html=[("'Conventional Deadlift',",'')]),'a variation name turned into the exercise':dict(html=[("same:['Conv Deadlift'","same:['Pause Deadlift','Conv Deadlift'"),("paused:['Pause Deadlift',","paused:[")]),
 'a confirmed name opened again':dict(alias=lambda a:a['open'].append('Conv Deadlift')),'permanent id of a name':dict(ids=lambda i:i['definitions'].update({'Conventional Deadlift':'fedb:trap-bar-deadlift'})),
 'a name moved into the variation':dict(html=[("close:['Lat Pulldown Close'","close:['V Bar Pulldown','Lat Pulldown Close'")]),'old id means another variation':dict(html=[("jv:{neutral:['close',","jv:{neutral:['wide',")]),'label of the variation':dict(html=[("lb:{close:'Close Grip'}","lb:{close:'Long bar'}")])}
r={k:world(R,**v) for k,v in ch.items()};chk('F15 another name, a permanent id or a changed meaning of the variation takes the approval away',all(r.values()),r)
r=[world([DLA],html=[("{to:'Squat',vars","{to:'Squat',vars:['tempo'],same:['Trap Bar Deadlift']},{to:'Squat',vars")]),world([DLA],alias=lambda a:a['confirmed'].append({'name':'Back Squat','to':'Squat','variation':'','owner':'Test'}))];chk('F16 a change that does not touch the exercise leaves its approval alone',r==[False,False],r)
r=[world([DLA],alias=lambda a:a['confirmed'].append(x)) for x in({'name':'Trap Bar Deadlift','to':'Deadlift','variation':'','owner':'Test'},{'name':'Pause Squat','to':'Squat','variation':'','owner':'Test'})];chk('F17 a confirmed name that the table does not know, or knows with another meaning, is refused',r==[True,True],r)
SQ=next(m for m in C['motions'] if (m['name'],m['variation'])==('Squat',''));world([row(SQ)]);a=T3((tmp/'index.html').read_text(encoding='utf-8'));E.ALIAS['confirmed'].append({'name':'Back Squat','to':'Squat','variation':'','owner':'Test'});o=row(SQ);E.ALIAS['confirmed'].pop()
bk=lambda a:a['confirmed'].append({'name':'Back Squat','to':'Squat','variation':'','owner':'Test'});r=[a['Squat'].get('al'),world([row(SQ)],alias=bk),world([o],alias=bk),T3((tmp/'index.html').read_text(encoding='utf-8'))['Squat'].get('al')]
chk('F18 names nobody confirmed get nothing; confirming one needs a new approval and then gives exactly that name',r==[None,True,False,['Back Squat']],r)
E.HERE,E.APP=TD,ROOT/'index.html'
E.source=SRC
shutil.rmtree(tmp)
chk('F11 source candidates have two to four mistakes; new timing-only motions have none',all((2<=len(m['mistakes'])<=4 or (m.get('timing') and not m['mistakes'])) and len({x[0] for x in m['mistakes']})==len(m['mistakes']) for m in C['motions']))
# ---- the corrected conventional deadlift, measured in the file from the side ----
import struct,math
def clip(p):
    b=p.read_bytes();o=struct.unpack('<I',b[4:8])[0];h=json.loads(b[8:o]);return h,lambda k:(lambda a,n:struct.unpack('<%df'%(n//4),b[o+a:o+a+n]))(*h['layout'][k]),lambda k:b[o+h['layout'][k][0]:o+sum(h['layout'][k])]
def side(p,path='good'):
    """Per pose: height and depth of the bar, depth of the knee, bend of the knee, lean of the trunk, straightness of the arm (1 is straight), place of the foot. Joints of the rest pose of body-grip-male, right side."""
    h,f,_=clip(p);J=JOINTS;M=f(path);B=f(path+'Bar');N=len(J)*12;out=[]
    R=dict(hip=('thighR',(.092,.955,-.015)),knee=('thighR',(.126,.53,-.045)),ankle=('footR',(.145,.085,-.066)),sh=('chest',(.19292,1.42324,-.05278)),up=('upperR',(.19292,1.42324,-.05278)),el=('upperR',(.29484,1.16662,-.05824)),wr=('gripR',(.38584,.9464,-.00728)))
    for i in range(len(B)//3):
        q={}
        for k,(j,x) in R.items():m=M[i*N+J.index(j)*12:][:12];q[k]=[sum(m[r*4+c]*x[c] for c in range(3))+m[r*4+3] for r in range(3)]
        d=math.dist;a,b_,c=d(q['hip'],q['knee']),d(q['knee'],q['ankle']),d(q['hip'],q['ankle'])
        out.append((B[i*3+1],B[i*3+2],q['knee'][2],math.degrees(math.acos((a*a+b_*b_-c*c)/(2*a*b_))),math.degrees(math.atan2(q['sh'][2]-q['hip'][2],q['sh'][1]-q['hip'][1])),d(q['up'],q['wr'])/(d(q['up'],q['el'])+d(q['el'],q['wr'])),q['ankle']))
    return out
DL=DIR/'clips/barbell-deadlift-tl1-male.bin';JOINTS=json.loads((DIR/'rigs/body-grip-male.json').read_text())['joints'];JOINTS=[j if isinstance(j,str) else j['name'] for j in JOINTS];S=side(DL);top=max(range(len(S)),key=lambda i:S[i][0]);up,down=S[:top+1],S[top:]
chk('D1 deadlift: the bar moves on a vertical line (less than 5 mm forward and back)',max(x[1] for x in S)-min(x[1] for x in S)<.005 and max(x[0] for x in S)-min(x[0] for x in S)>.6)
chk('D2 on the way up the knees only open and only move back, on the way down the reverse',all(b[3]>a[3]-.05 and b[2]<a[2]+.0005 for a,b in zip(up,up[1:])) and all(b[3]<a[3]+.05 and b[2]>a[2]-.0005 for a,b in zip(down,down[1:])))
KN=.53;at=lambda L,y:min(L,key=lambda x:abs(x[0]-y));lo=at(up,KN)
chk('D3 floor to knees: the knees open while the trunk keeps its lean; knees to lockout: the trunk comes up',up[0][3]+40<lo[3] and up[0][4]-lo[4]<8 and lo[4]-S[top][4]>45 and S[top][3]>168,[up[0],lo,S[top]])
d0,d1=down[0],at(down,KN);chk('D4 on the way down the hip hinge comes first, most of the knee bend after the bar has passed the knees',d0[4]-d1[4]<-45 and d0[3]-d1[3]<48 and d1[3]-down[-1][3]>45 and at(down,.75)[4]-d0[4]>2*(d0[3]-at(down,.75)[3])*.8,[d0,at(down,.75),d1])
chk('D5 the arms stay straight and the feet stay still',min(x[5] for x in S)>.985 and max(math.dist(x[6],S[0][6]) for x in S)<.003,[min(x[5] for x in S)])
W=side(DL,'knees');chk('D6 the earlier movement is kept as the mistake "knees", number for number',hashlib.sha256(clip(DL)[2]('knees')+clip(DL)[2]('kneesBar')).hexdigest()=='29229c5b9aa6620bfbf1ea08ef9102bd0000783651540368a4dc7a64050b1e6a' and max(x[1] for x in W)-min(x[1] for x in W)>.1)
DD=next(m for m in C['motions'] if m['motion']=='barbell-deadlift-tl1');chk('D7 only the conventional barbell deadlift uses the new file; the owner approved the stronger "Back rounds" on its own','2026-12-31 19:03 UTC: approved in the review page' in [x['owner'] for x in next(r for r in OK if r['motion']=='barbell-deadlift-tl1')['mistakes']] and [m['motion'] for m in C['motions'] if not m.get('timing') and C['own'].get(m['motion'],'').startswith('motions/deadlift.py')]==['barbell-deadlift-tl1'] and DD['variation']=='' and ['knees','Knees too far forward, bar goes around them','knees'] in DD['mistakes'])
# ---- the apps ----
class Touch:
    def __init__(s,b):s.b=b
    def new_context(s,**k):k['device_scale_factor']=2 if SHOTS else 1;return s.b.new_context(has_touch=True,is_mobile=True,**k)
STORE="()=>JSON.stringify([db,pref,Object.entries(localStorage).filter(([k])=>!/^(tl_|tlc_)(snap|bh|tab)/.test(k)).sort()])"
MUS="()=>JSON.stringify([LX.map(x=>mus(x[0])),typeof recEst=='function'&&C()?(r=>{const m={};for(const k in r.m)m[k]=[r.m[k].st,r.m[k].d7];return m})(recEst(C())):0])"
ON="()=>D3&&(D3.st=='on'||D3.st=='err')"
def app(b,base,kind):
    P='K ' if kind=='coach' else 'C ';T=lambda s:P+s
    ctx,pg,errs=open_app(Touch(b),base,kind);cdp=ctx.new_cdp_session(pg);reqs=[];pg.on('request',lambda r:reqs.append(r.url) if 'demo3d' in r.url else None)
    # in date order, as the app keeps them: its own sync would otherwise sort the made-up workouts while the test runs
    pg.evaluate(SEED);pg.evaluate("()=>{OWN().sessions.sort((a,b)=>a.date<b.date?-1:a.date>b.date?1:0);sv()}");shot=lambda n:SHOTS and pg.screenshot(path=f'{SHOTS}/{kind}-{n}.png')
    ev=pg.evaluate;wait=pg.wait_for_timeout
    def st():return ev("()=>D3.demo.state")
    def tap(sel):pg.locator(sel).first.click()
    def shut():ev("()=>{while(SH.length)shClose()}");wait(330)
    def go(n,v=''):ev("([n,v])=>d3Open(n,v)",[n,v]);pg.wait_for_function(ON,timeout=60000);return ev("()=>D3.st")
    def touch(k,pts):cdp.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(pts)]})
    # normal app
    n=ev("L=>L.filter(([n,v])=>d3Find(n,v)).length",[[m['name'],m['variation']] for m in C['motions']]);chk(T('0 the normal app offers 3D for the approved motions only and loads no 3D file before a tap'),n==len(LIVE) and not reqs,[n,reqs]);ev(D3ONE)
    n=ev("L=>L.filter(([n,v])=>d3Find(n,v)).length",[[m['name'],m['variation']] for m in C['motions']])
    ev("()=>libS('Bench Press')");wait(400);lib=pg.locator('.d3pg,.d3v3').count();shut();how=ev("()=>exHowP('Bench Press','')")
    chk(T('1 with only the Deadlift approved nothing else offers 3D'),n==1 and lib==0 and 'd3i' not in how and 'There is no 3D demonstration' in how and not reqs,[n,lib,reqs])
    ev("()=>libS('Deadlift')");r=[pg.locator('.d3pg .d3').count(),pg.locator('.d3v3').count(),len(reqs)];pg.wait_for_function(ON,timeout=60000);wait(300);shot('0-released')
    r+=[ev("()=>D3.st") if {u.split(C['snapshot']+'/')[1] for u in reqs}=={f.relative_to(DIR).as_posix() for f in E.files('barbell-deadlift-tl1')[1]} else reqs[:],pg.locator('.d3r').count(),pg.locator('.d3f').count(),ev("()=>D3.a.m"),st()['frames'],pg.locator('.d3g .chip').all_inner_texts()]
    chk(T('1b released: the page of the Deadlift shows the corrected movement in place, without another tap, correct form only, no review note, no 3D on its variations'),r==[1,0,0,'on',0,0,'barbell-deadlift-tl1',126,['All','Glutes','Hamstrings','Lower Back','Quads','Upper Back','Traps','Forearms']],r)
    ev("()=>{window._gl=D3.demo.inner.renderer.getContext();go('home')}");wait(200);chk(T('1c going to another page frees the figure too'),ev("()=>D3===null&&_gl.isContextLost()&&!SH.length&&!document.querySelector('.d3')"));reqs.clear()
    # candidates
    ev("t=>{window.TL_D3_REVIEW=JSON.parse(t)}",REV)
    r=ev("L=>L.filter(([n,v,id])=>!d3Find(n,v)||!d3Find(n,v).rv||(exId(n)||'name:'+exKey(n))!==id||(v&&!vOpts(n).some(o=>o[0]===v)))",[[m['name'],m['variation'],m['id']] for m in C['motions']])
    chk(T('2 all %d candidates belong to a real exercise, id and variation, marked as review copy'%len(C['motions'])),r==[],r)
    no=[['SSB Box Squat',''],['Lat Pulldown','rope'],['Bench Press','toString'],['Lat Pulldown','unknown'],['Lat Pulldown Machine','unknown'],['Cable Row','close'],['Deltoid Press',''],['__proto__',''],['',''],['My Bench Press','']]
    r=ev("L=>L.filter(([n,v])=>d3Find(n,v))",no);chk(T('3 shared ids, other variations and similar names get nothing'),r==[],r)
    r=ev("()=>{const o={};const t=(k,v)=>{const b=pref[k];pref[k]={...(b||{}),...v};o[k]=!!d3Find('Barbell Curl','');if(b===undefined)delete pref[k];else pref[k]=b};t('gmap',{'Barbell Curl':'x'});t('exmap',{'Barbell Curl':5});t('alias',{'Barbell Curl':'Curl'});o.back=!!d3Find('Barbell Curl','');return o}")
    chk(T('4 an own picture, own match or own rename turns the 3D button off'),r=={'gmap':False,'exmap':False,'alias':False,'back':True},r)
    # nothing before the tap
    before=ev(STORE);mus0=ev(MUS);h=ev("()=>exHowP('Bench Press','close-grip')");wait(400);r0=reqs[:];ev("()=>libS('Bench Press')");shot('1-library')
    chk(T('5 places: in the exercise page, its variations and How-To of the chosen variation; nothing loads before the page is opened'),pg.locator('.d3pg .d3').count()==1 and pg.locator('.d3v3').count()==sum(m['name']=='Bench Press' and m['variation']!='' for m in C['motions']) and 'data-v="close-grip"' in h and 'd3i' in h and not r0,r0)
    pg.wait_for_function(ON,timeout=60000);wait(500);shot('2-player');s=st()
    chk(T('6 the page loads only the files of this motion, from this address'),ev("()=>D3.st")=='on' and all(u.startswith(base) for u in reqs) and {u.split(C['snapshot']+'/')[1] for u in reqs}|{'player.js','skins/male.jpg'}=={f.relative_to(DIR).as_posix() for f in E.files('barbell-bench-press')[1]},reqs)
    chk(T('7 the figure is drawn and the thumbnail is gone'),s['frames']==108 and s['memory']['geometries']>1 and not pg.locator('.d3p').is_visible())
    a=st()['frame'];wait(500);c=st()['frame'];tap('.d3pl');wait(120);d=st();wait(400);e=st()
    chk(T('8 it plays, and Pause holds the picture'),a!=c and not d['playing'] and d['frame']==e['frame'],[a,c,d['frame'],e['frame']]);tap('.d3pl');wait(150);chk(T('9 Play continues'),st()['playing'])
    adv=ev("""async()=>{const run=async s=>{d3Speed(s);let t=0,l=D3.demo.state.frame;const e=performance.now()+900;while(performance.now()<e){await new Promise(requestAnimationFrame);const f=D3.demo.state.frame;t+=(f-l+108)%108;l=f}return t};return[await run(.25),await run(1),await run(1.5)]}""")
    chk(T('10 the speed buttons change the speed'),0<adv[0]<adv[1]*.5 and adv[1]*1.15<adv[2] and ev("()=>D3.el.querySelector('.seg .on').dataset.s")=='1.5',adv)
    ev("()=>{d3Speed(1);if(D3.play)d3Play()}");bx=pg.locator('.d3v canvas').bounding_box();cx,cy=bx['x']+bx['width']/2,bx['y']+bx['height']/2;top=ev("()=>SH.at(-1).querySelector('.sb').scrollTop")
    ang=[st()['angle']];tot=0
    for _ in range(5):
        touch('touchStart',[(cx-120,cy)])
        for i in range(1,9):touch('touchMove',[(cx-120+30*i,cy)]);wait(8);ang.append(st()['angle']);dd=ang[-2]-ang[-1];tot+=(dd+3.14159265*3)%(2*3.14159265)-3.14159265
        touch('touchEnd',[])
    chk(T('11 dragging turns the figure all the way round'),abs(tot)>6.3,tot)
    d0=st()['distance'];touch('touchStart',[(cx-30,cy),(cx+30,cy)])
    for i in range(1,9):touch('touchMove',[(cx-30-9*i,cy),(cx+30+9*i,cy)]);wait(12)
    touch('touchEnd',[]);d1=st()['distance'];wait(200);shot('3-zoom')
    touch('touchStart',[(cx-140,cy),(cx+140,cy)])
    for i in range(1,13):touch('touchMove',[(cx-140+10*i,cy),(cx+140-10*i,cy)]);wait(12)
    touch('touchEnd',[]);d2=st()['distance']
    chk(T('12 pinching zooms in and out within limits'),d1<d0*.6 and d2>d1*1.8 and d0*.29<d1 and d2<d0*1.61,[d0,d1,d2])
    touch('touchStart',[(cx,cy-60)]);[touch('touchMove',[(cx,cy-60+20*i)]) for i in range(1,9)];touch('touchEnd',[]);wait(450)
    chk(T('13 touches on the figure do not scroll, zoom or close the page'),ev("()=>!!D3&&SH.length==1&&visualViewport.scale==1&&scrollY==0&&SH.at(-1).querySelector('.sb').scrollTop")==top)
    tap('.d3z');pg.wait_for_function("d=>Math.abs(D3.demo.state.distance-d)<.01&&!D3.demo.inner.move",arg=d0,timeout=15000);wait(150);z=st();chk(T('14 Reset view goes back to the start view'),abs(z['distance']-d0)<.3 and abs(z['angle']-ang[0])<.02,[z,d0,ang[0]])
    RED="()=>{const c=document.querySelector('.d3v canvas'),x=document.createElement('canvas');x.width=c.width;x.height=c.height;const k=x.getContext('2d');const i=D3.demo.inner;i.renderer.render(i.scene,i.camera);k.drawImage(c,0,0);const q=k.getImageData(0,0,x.width,x.height).data;let n=0;for(let j=0;j<q.length;j+=4)if(q[j+3]>200&&q[j]>q[j+2]+45)n++;return n}"
    allm=ev(RED);pg.locator('.d3g .chip').nth(3).click();wait(150);one=ev(RED);shot('4-triceps');lab=ev("()=>[D3.demo.state.muscle,D3.el.querySelector('.d3g .on').textContent]");pg.locator('.d3g .chip').nth(0).click();wait(100);back=ev(RED)
    chk(T('15 muscles: all are coloured, one can be shown alone, and back'),allm>150 and 0<one<allm*.8 and lab==[3,'Triceps'] and back==allm,[allm,one,back,lab])
    ev("()=>{window._cv=document.querySelector('.d3v canvas');shR();shR()}");chk(T('16 a redraw of the sheet keeps the running figure'),ev("()=>document.querySelector('.d3v canvas')===_cv&&_cv.isConnected&&D3.st=='on'"))
    pg.locator('.d3v canvas').focus();k0=st();pg.keyboard.press('ArrowRight');pg.keyboard.press('+');k1=st();chk(T('17 the keyboard turns and zooms'),abs(k1['angle']-k0['angle']-.2)<.01 and k1['distance']<k0['distance'],[k0,k1])
    # correct and incorrect form
    ev("()=>D3.demo.reset()");wait(700);tab=lambda i:pg.locator('.d3f button').nth(i).click();ws=lambda:pg.locator('.d3w').inner_text()
    settle=lambda:pg.wait_for_function("()=>!D3.demo.inner.change&&!D3.demo.inner.move",timeout=15000)
    # strong red and strong green on the figure; the accent of the muscles is more orange
    COL=RED.replace("let n=0;for(let j=0;j<q.length;j+=4)if(q[j+3]>200&&q[j]>q[j+2]+45)n++;return n","let r=0,g=0;for(let j=0;j<q.length;j+=4){if(q[j+3]<200)continue;if(q[j]>q[j+1]+70&&q[j]>q[j+2]+70)r++;if(q[j+1]>q[j]+40&&q[j+1]>q[j+2]+20)g++}return[r,g]")
    g=ev("()=>{const v=D3.el.querySelector('.d3v').getBoundingClientRect(),b=[...D3.el.querySelectorAll('.d3f button')].map(x=>[x.textContent.replace(/[^A-Za-z ]/g,'').trim(),x.getBoundingClientRect().top-v.bottom,x.getBoundingClientRect().height,x.getAttribute('aria-selected'),getComputedStyle(x).borderColor]);return[b,D3.el.querySelector('.d3v').nextElementSibling.className]}")
    chk(T('30 two tabs directly below the figure, Correct Form chosen first'),g[1]=='d3f' and [x[0] for x in g[0]]==['Correct Form','Incorrect Form'] and all(0<=x[1]<=16 and x[2]>=54 for x in g[0]) and [x[3] for x in g[0]]==['true','false'] and [x[4] for x in g[0]]==['rgb(3, 209, 115)','rgba(0, 0, 0, 0)'] and not pg.locator('.d3x').is_visible(),g)
    ev("()=>{if(D3.play)d3Play()}");tab(1);wait(120);n1=[pg.locator('.d3x .chip').all_inner_texts(),pg.locator('.d3g').is_visible(),st()['playing']];settle();s1=st();f0=s1['frame'];wait(300);shot('7-incorrect');f1=st()['frame'];c1=ev(COL)
    chk(T('31 Incorrect Form lists the mistakes and plays the first one'),n1==[['Elbows flare out','Only half of the way down','Hips come off the bench'],False,True] and s1['mistake']=='flare' and s1['wrong'] and s1['weights']=={'flare':1} and f0!=f1,[n1,s1,f1])
    chk(T('32 the body region is red and named'),c1[0]>60 and c1[1]<c1[0]*.2 and ev("()=>getComputedStyle(D3.el.querySelectorAll('.d3f button')[1]).borderColor")=='rgb(255, 90, 77)' and 'elbows' in ws() and 'Elbows flare out' in ws(),[c1,ws()])
    pg.locator('.d3x .chip').nth(2).click();settle();s2=st();t2=ws();ev("()=>{const h=D3.demo.inner;h.pause();h.seek(54)}");wait(80);bad=ev("()=>[...D3.demo.inner.loaded.skin.points]");tab(0);settle();s3=st();t3=ws();wait(60);good=ev("()=>[...D3.demo.inner.loaded.skin.points]");c3=ev(COL);shot('8-correct-same-place')
    chk(T('33 another mistake can be chosen'),s2['mistake']=='hips' and s2['weights']=={'hips':1} and 'hips' in t2,[s2,t2])
    chk(T('34 Correct Form shows the correct movement at the same place, marked green'),s3['mistake']=='hips' and not s3['wrong'] and s3['weights']=={'good':1} and c3[1]>60 and 'Green' in t3 and s3['frame']==54,[s3,c3,t3])
    dm=max(abs(a-b) for a,b in zip(bad,good));chk(T('35 the figure really moves differently at the same moment'),dm>.03,dm)
    tab(1);settle();chk(T('36 back to Incorrect Form keeps the chosen mistake'),st()['mistake']=='hips' and st()['wrong']);ev("()=>D3.demo.nudge(.6,0,1.3)");ev("()=>D3.demo.reset()");settle();y=ev("()=>{const i=D3.demo.inner,g=i.view(i.loaded.skin.clip.header.guides.hips);return Math.abs(i.controls.getDistance()-g.distance)}");chk(T('37 Reset view goes back to the marked place'),y<.02,y)
    ev("()=>d3Mus(2)");chk(T('38 tapping the figure does not leave Incorrect Form'),st()['mistake']=='hips' and ev("()=>D3.mu")==0)
    tab(0);settle();pg.locator('.d3g .chip').nth(2).click();settle();s4=st();chk(T('39 a muscle leaves the comparison and shows the whole movement'),s4['mistake']=='' and s4['muscle']==2 and ws()=='',[s4]);tab(1);tab(0);settle();tap('.d3z');settle();chk(T('40 Reset view in Correct Form shows the whole movement again'),st()['mistake']=='' and ws()=='',st());ev("()=>{d3Mus(0);if(!D3.play)d3Play()}")
    # loading races and cleanup
    shut()
    r=ev("""async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms)),F=window.fetch,out={},un=[];const h=e=>un.push(String(e.reason));addEventListener('unhandledrejection',h);
      const until=async f=>{for(let i=0;i<900&&!f();i++)await W(20);return f()};
      /* 1: the first try hangs, "Try again" works, then the first try comes back: with an answer, and with an error */
      for(const kind of['late answer','late error']){let free,n=0;window.fetch=(u,o)=>String(u).includes('/rigs/')&&String(u).endsWith('.bin')&&!n++?new Promise((ok,no)=>{free=()=>kind=='late error'?no(new Error('late')):F(u).then(ok,no)}):F(u,o);
        d3Open('Pendlay Row','');const d=D3;await until(()=>free);const first=d.demo,gl=first.inner.renderer.getContext();d.demo.canvas.dispatchEvent(new Event('webglcontextlost'));const err=d.st;d3Load();await until(()=>d.st=='on'||d.st=='err');const second=d.demo;free();await W(400);
        out[kind]=[err,d.st,d.demo===second,second!==first,second.state.frames>0,first.inner.loaded===null,gl.isContextLost()];shClose();await W(300)}
      /* 2: closed while loading, answer comes later: nothing starts */
      {let free;window.fetch=(u,o)=>String(u).includes('/equipment/')&&!free?new Promise(ok=>{free=()=>F(u).then(ok)}):F(u,o);d3Open('Pendlay Row','');const d=D3;await until(()=>free);const m=d.demo;shClose();free();await W(500);out.closed=[D3===null,d.demo===null,m.inner.loaded===null,m.inner.renderer.info.memory.geometries,m.inner.renderer.info.memory.textures];await W(100)}
      /* 3: another exercise is opened while the first still loads */
      {let free;window.fetch=(u,o)=>String(u).includes('/clips/pendlay')&&!free?new Promise(ok=>{free=()=>F(u).then(ok)}):F(u,o);d3Open('Pendlay Row','');const a=D3;await until(()=>free);d3Open('Squat','');const b=D3;await until(()=>b.st=='on');free();await W(400);out.other=[D3===b,b.demo.state.frames>0,b.a.m,a.demo===null,a.st];while(SH.length)shClose();await W(300)}
      window.fetch=F;
      /* 4: after closing everything is given back, and late calls do nothing */
      {d3Open('Squat','');const d=D3;await until(()=>d.st=='on');await W(200);const m=d.demo,i=m.inner,g=i.renderer.getContext(),busy=[i.renderer.info.memory.geometries>0,i.renderer.info.memory.textures>0];shClose();m.play();m.muscle(1);m.form(null,false);m.reset();m.nudge(1,0);m.dispose();await W(200);const f=i.renderer.info.render.frame;await W(200);
        out.clean=[...busy,i.renderer.info.memory.geometries,i.renderer.info.memory.textures,g.isContextLost(),i.scene.children.length,i.loaded===null,i.skins.size,i.library.shared.size,m.canvas.width,i.renderer.info.render.frame===f];await W(200)}
      /* 5: closed before the skin picture has arrived and it then fails: no unhandled error */
      {const I=window.Image,set=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');let fire;Object.defineProperty(HTMLImageElement.prototype,'src',{...set,set(v){String(v).includes('/skins/')?fire=()=>this.dispatchEvent(new Event('error')):set.set.call(this,v)}});d3Open('Squat','');await until(()=>fire);shClose();fire();await W(300);Object.defineProperty(HTMLImageElement.prototype,'src',set);out.skin=un.slice()}
      /* 6: two attempts wait for the player script: one script, one figure */
      {const K=window.TLDemo3D;window.TLDemo3D=undefined;D3SC=null;const p0=document.querySelectorAll('script[src*="player.js"]').length;d3Open('Squat','');shClose();d3Open('Barbell Curl','');const d=D3;await until(()=>d.st=='on'||d.st=='err');await W(300);out.script=[d.st,document.querySelectorAll('script[src*="player.js"]').length-p0,document.querySelectorAll('.d3v canvas').length];while(SH.length)shClose();await W(300);window.TLDemo3D=K}
      removeEventListener('unhandledrejection',h);return out}""")
    OKR=['err','on',True,True,True,True,True]
    chk(T('41 a first try that comes back after "Try again", with an answer or an error, does not disturb the second'),r['late answer']==OKR and r['late error']==OKR,r)
    chk(T('42 closed while loading: the late files start nothing and leave nothing'),r['closed']==[True,True,True,0,0],r['closed'])
    chk(T('43 another exercise opened while the first loads: the last one is shown, the first is gone'),r['other']==[True,True,'barbell-squat',True,'load'],r['other'])
    chk(T('44 closing gives back shapes, pictures, context and canvas, and stops drawing; later calls do nothing'),r['clean']==[True,True,0,0,True,0,True,0,0,1,True],r['clean'])
    chk(T('45 a skin picture that fails after closing causes no error'),r['skin']==[],r['skin'])
    chk(T('46 two openings during the first download use one player script and show one figure'),r['script']==['on',1,1],r['script'])
    ev("()=>libS('Bench Press')");go('Squat')
    # close and memory
    ev("()=>{window._gl=D3.demo.inner.renderer.getContext();shClose()}");wait(330);chk(T('18 closing the player frees its graphics memory; the exercise page below has its own figure back'),ev("()=>!!D3&&D3.n=='Bench Press'&&D3.box===SH[0]&&_gl.isContextLost()&&SH.length==1&&document.querySelectorAll('.d3').length==1"))
    shut();go('Squat');ev("()=>{window._gl=D3.demo.inner.renderer.getContext()}");pg.go_back();wait(400);chk(T('19 the phone Back closes it'),ev("()=>D3===null&&_gl.isContextLost()&&!SH.length"));shut()
    r=ev("""async()=>{const L=[];for(let i=0;i<12;i++){d3Open(i%2?'Squat':'Barbell Curl','');await new Promise(r=>setTimeout(r,i%4*25));shClose()}
      d3Open('Barbell Curl','');shClose();d3Open('Cossack Squat','');for(let i=0;i<600&&D3.st=='load';i++)await new Promise(r=>setTimeout(r,50));await new Promise(r=>setTimeout(r,330));return[D3.st,D3.demo.state.frames,document.querySelectorAll('.d3v canvas').length]}""")
    chk(T('20 quick opening and closing leaves only the last one running'),r==['on',192,1],r);shut()
    r=ev("""async()=>{const L=[];for(let i=0;i<18;i++){d3Open('Bodyweight Squat','');for(let j=0;j<600&&D3.st=='load';j++)await new Promise(r=>setTimeout(r,20));await new Promise(requestAnimationFrame);await new Promise(requestAnimationFrame);L.push([D3.st,D3.demo.state.memory.geometries]);shClose();await new Promise(r=>setTimeout(r,20))}return L}""")
    chk(T('21 18 openings in a row all work and use the same memory'),len({tuple(x) for x in r})==1 and r[0][0]=='on',r);shut()
    # hidden
    go('Squat');pg.wait_for_function('()=>D3.demo.state.playing');ev("()=>{Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))}");p1=st()['playing'];ev("()=>{delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))}");chk(T('22 it stops while the app is in the background and continues after'),not p1 and st()['playing']);shut()
    # failures
    ctx.route('**/clips/pendlay-row-male.bin',lambda r:r.abort());f=go('Pendlay Row');shot('5-failed')
    vis=pg.locator('.d3p').is_visible() and 'could not be loaded' in pg.locator('.d3s').inner_text();ctx.unroute('**/clips/pendlay-row-male.bin');tap('.d3s button');pg.wait_for_function(ON,timeout=60000)
    chk(T('23 a failed download shows the thumbnail, and Try again works'),f=='err' and vis and ev("()=>D3.st")=='on')
    ev("()=>d3Miss('swing')");ev("()=>D3.demo.inner.renderer.forceContextLoss()");wait(300);x=ev("()=>D3.st");tap('.d3s button');pg.wait_for_function(ON,timeout=60000);chk(T('24 lost graphics memory shows the thumbnail, and Try again works'),x=='err' and ev("()=>D3.st")=='on');chk(T('24b the chosen mistake is shown again after that'),st()['mistake']=='swing' and st()['wrong']);shut()
    pg.set_viewport_size({'width':320,'height':568});go('Deadlift');ev("()=>d3Form(1)");wait(300);shot('6-small');w=ev("()=>{const s=SH.at(-1).querySelector('.sb');return[s.scrollWidth-s.clientWidth,...[...D3.el.querySelectorAll('button')].filter(b=>b.offsetParent).map(b=>b.getBoundingClientRect()).filter(r=>r.height<44||r.right>320).map(r=>r.height)]}");chk(T('25 320 px wide: nothing is cut off, every button is at least 44 px high'),w==[0],w);pg.set_viewport_size({'width':390,'height':844});shut()
    chk(T('26 no workout, exercise, setting or stored value changed; muscles and recovery are the same'),ev(STORE)==before and ev(MUS)==mus0)
    chk(T('27 no page error'),errs==[],errs)
    ctx.close()
def other(b,base):
    ctx=b.new_context(viewport={'width':390,'height':844});ctx.add_init_script("{const g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t){return t=='webgl2'?null:g.apply(this,arguments)}}window.TL_D3_REVIEW="+REV)
    pg=ctx.new_page();pg.goto(base+'index.html');pg.wait_for_timeout(900);chk('G1 without WebGL 2 the picture stays and the page says why',pg.evaluate("()=>!d3Find('Squat','')&&!exHowP('Squat','').includes('d3i')&&d3Hero('Squat').includes('This browser cannot show the 3D demonstration.')&&d3Hero('Squat').includes('<img')"));ctx.close()
    ctx=b.new_context(viewport={'width':390,'height':844},reduced_motion='reduce');ctx.add_init_script("window.TL_D3_REVIEW="+REV)
    pg=ctx.new_page();pg.goto(base+'index.html');pg.wait_for_timeout(900);pg.evaluate("()=>d3Open('Squat','')");pg.wait_for_function(ON,timeout=60000);chk('G2 with reduced motion it starts paused',pg.evaluate("()=>!D3.demo.state.playing&&D3.el.querySelector('.d3pl').textContent=='Play'"));ctx.close()
    for name,html,want in(('G3 an approved motion shows without the review note, everything else stays off',APPROVED,True),('G4 the switch D3ON turns approved motions off',APPROVED.replace('const D3ON=1,','const D3ON=0,'),False)):
        ctx=b.new_context(viewport={'width':390,'height':844});ctx.route('**/index.html',(lambda h:lambda r:r.fulfill(status=200,content_type='text/html; charset=utf-8',body=h))(html));pg=ctx.new_page();pg.goto(base+'index.html');pg.wait_for_timeout(900)
        r=pg.evaluate("([n])=>{const a=d3Find(n,'');return[!!a,!!a&&!a.rv,!!d3Find('Squat','')]}",[m0['name']]);chk(name,r==[want,want,False],r);ctx.close()
    ctx=b.new_context(viewport={'width':390,'height':844});ctx.route('**/index.html',lambda r:r.fulfill(status=200,content_type='text/html; charset=utf-8',body=MISTAKE));pg=ctx.new_page();pg.goto(base+'index.html');pg.wait_for_timeout(900);pg.evaluate("n=>d3Open(n,'')",m0['name']);pg.wait_for_function(ON,timeout=60000)
    r=[pg.locator('.d3f button').count(),pg.locator('.d3x .chip').all_text_contents(),pg.locator('.d3r').count()];chk('G5 production with one approved mistake shows only that one',r==[2,['Back rounds'],0],r);ctx.close()
    ctx=b.new_context(viewport={'width':390,'height':844});ctx.route('**/index.html',lambda r:r.fulfill(status=200,content_type='text/html; charset=utf-8',body=APPROVED));pg=ctx.new_page();pg.goto(base+'index.html');pg.wait_for_timeout(900);pg.evaluate("n=>d3Open(n,'')",m0['name']);pg.wait_for_function(ON,timeout=60000)
    r=[pg.locator('.d3f').count(),pg.evaluate("()=>{d3Miss('back');d3Form(1);return D3.demo.state.wrong}")];chk('G6 production without an approved mistake shows the correct form only',r==[0,False],r);ctx.close()
def every(b,base):
    ctx,pg,errs=open_app(b,base,'coach');pg.evaluate("t=>{window.TL_D3_REVIEW=JSON.parse(t)}",REV)
    r=pg.evaluate("""async L=>{const bad=[];for(const[n,v]of L){d3Open(n,v);for(let j=0;j<600&&D3.st=='load';j++)await new Promise(r=>setTimeout(r,20));if(D3.st!='on'||!D3.demo.state.frames)bad.push([n,v,D3.st]);
      else{const k=D3.demo.inner,s=k.loaded.skin,N=k.frames;k.pause();if(D3.a.mi.length!=L.find(x=>x[0]==n&&x[1]==v)[2])bad.push([n,v,'mistakes missing']);
        for(const[id,,rg]of D3.a.mi){let d=0;for(let f=0;f<N;f+=4){s.pose(f,{good:1});const g=s.points.slice();s.pose(f,{[id]:1});for(let i=0;i<g.length;i++)d=Math.max(d,Math.abs(g[i]-s.points[i]))}
          const fast=id=='tempo'&&s.rushes;if(d<.015&&!fast)bad.push([n,v,id,d]);window._d=(window._d||[]);_d.push([n,v,id,+d.toFixed(3),fast]);d3Miss(id);const p=k.body||k.loaded.body;const a=p.getAttribute('paint').array;let m=0;for(const x of a)m=Math.max(m,x);if(m<.5||k.paint.tint.value.getHex()!=0xff2417)bad.push([n,v,id,'no mark',m])}}
      shClose();await new Promise(r=>setTimeout(r,20))}return bad}""",[[m['name'],m['variation'],len(m['mistakes'])] for m in C['motions']])
    D=pg.evaluate('()=>_d');print('mistakes played:',len(D),'smallest movement:',sorted((x for x in D if not x[4]),key=lambda x:x[3])[:4],'double speed only:',[x[:3] for x in D if x[4]])
    chk('A1 every candidate loads and draws, and each of its mistakes moves differently and is marked red',r==[] and errs==[],[r,errs]);ctx.close()
srv,base=serve();only=os.environ.get('TL_APP')
with sync_playwright() as p:
    exe=os.environ.get('TL_CHROMIUM');b=p.chromium.launch(args=GL,**({'executable_path':exe} if exe else {}))
    if only in(None,'coach'):app(b,base,'coach')
    if only in(None,'client'):app(b,base,'coached')
    if only in(None,'rest'):other(b,base);every(b,base)
    b.close()
sys.exit(chk.done())
