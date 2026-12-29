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
chk('F2 no motion is approved and no candidate is in either app',json.loads((TD/'approvals.json').read_text())['approved']==[] and all('D3N=0,D3T={};' in t and 'window.TL_D3_REVIEW=' not in t and 'barbell-close-grip-bench-press' not in t for t in(idx,cli)))
chk('F3 the client app reads the files one folder up',"'../media/demo3d/'" in cli)
used={'player.js','LICENSES.txt'}|{f.relative_to(DIR).as_posix() for m in C['motions'] for f in E.files(m['motion'])[1]};have={f.relative_to(DIR).as_posix() for f in DIR.rglob('*') if f.is_file()}
chk('F4 every file is used by a motion and every motion has its files',used==have,sorted(used^have))
lic=(DIR/'LICENSES.txt').read_text();chk('F5 the three licence texts are with the files','Mustafa Cihat' in lic and 'devteamdrew' in lic and 'three.js authors' in lic and C['upstream']['commit'] in lic and lic.count('Permission is hereby granted')==3)
UP={'asset.ts':'','index.ts':'','paint.ts':'','skin.ts':''};SUM=json.loads((TD/'upstream/SHA256.json').read_text())
chk('F6 the upstream player is the unmodified pinned copy',all(hashlib.sha256((TD/'upstream'/f).read_bytes()).hexdigest()==SUM[f] for f in UP))
m0=C['motions'][0];good={'name':m0['name'],'id':m0['id'],'variation':m0['variation'],'motion':m0['motion'],'coach':'Test coach','owner':'Test approval','sha256':E.digest(m0['motion'])}
tmp=Path(tempfile.mkdtemp());(tmp/'app.js').write_text((TD/'app.js').read_text());E.HERE,E.APP=tmp,tmp/'index.html';shutil.copy(ROOT/'index.html',tmp/'index.html')
def appr(**k):(tmp/'approvals.json').write_text(json.dumps({'approved':[{**good,**k}]}));E.main([])
bad={k:refused(lambda:appr(**v)) for k,v in {'no coach':{'coach':''},'no owner':{'owner':' '},'other files':{'sha256':'0'*64},'other variation':{'variation':'paused'},'other motion':{'motion':'pendlay-row'},'other id':{'id':'fedb:pushups'}}.items()}
chk('F7 an approval without coach, owner, exact files or exact exercise is refused',all(bad.values()),bad)
l0=[x for x in m0['mistakes'] if x[0]=='back'];bm={k:refused(lambda:appr(mistakes=v)) for k,v in {'unknown':{'flare':'Elbows flare out'},'reworded':{'back':'Back is round'}}.items()}
T3=lambda h:json.loads(h.split('D3T=')[1].split(';')[0])[m0['name']]['v'][m0['variation']]
appr(mistakes={'back':l0[0][1]});MISTAKE=(tmp/'index.html').read_text(encoding='utf-8')
chk('F9 each mistake needs its own approval: one approved gives that one, unknown or reworded is refused',all(bm.values()) and T3(MISTAKE)['mi']==l0,[bm,T3(MISTAKE)])
appr();APPROVED=(tmp/'index.html').read_text(encoding='utf-8');chk('F8 a complete approval puts exactly that one motion in','D3N=1' in APPROVED and m0['motion'] in APPROVED and 'pendlay-row"' not in APPROVED.split('D3T=')[1].split(';')[0]);shutil.rmtree(tmp)
chk('F10 approving a movement does not approve its mistakes','mi' not in T3(APPROVED),T3(APPROVED))
chk('F11 every candidate has two to four mistakes with words and a body region',all(2<=len(m['mistakes'])<=4 and len({x[0] for x in m['mistakes']})==len(m['mistakes']) for m in C['motions']))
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
DD=next(m for m in C['motions'] if m['motion']=='barbell-deadlift-tl1');chk('D7 only the conventional barbell deadlift uses the new file, and it is not approved',[m['motion'] for m in C['motions'] if m['motion'] in C['own']]==['barbell-deadlift-tl1'] and DD['variation']=='' and ['knees','Knees too far forward, bar goes around them','knees'] in DD['mistakes'])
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
    pg.evaluate(SEED);shot=lambda n:SHOTS and pg.screenshot(path=f'{SHOTS}/{kind}-{n}.png')
    ev=pg.evaluate;wait=pg.wait_for_timeout
    def st():return ev("()=>D3.demo.state")
    def tap(sel):pg.locator(sel).first.click()
    def shut():ev("()=>{while(SH.length)shClose()}");wait(330)
    def go(n,v=''):ev("([n,v])=>d3Open(n,v)",[n,v]);pg.wait_for_function(ON,timeout=60000);return ev("()=>D3.st")
    def touch(k,pts):cdp.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(pts)]})
    # normal app
    n=ev("L=>L.filter(([n,v])=>d3Find(n,v)).length",[[m['name'],m['variation']] for m in C['motions']])
    ev("()=>libS('Bench Press')");wait(400);lib=pg.locator('.d3b,.d3v3').count();shut();how=ev("()=>exHowP('Bench Press','')")
    chk(T('1 the normal app shows no 3D button and loads no 3D file'),n==0 and lib==0 and 'd3b' not in how and not reqs,[n,lib,reqs])
    # candidates
    ev("t=>{window.TL_D3_REVIEW=JSON.parse(t)}",REV)
    r=ev("L=>L.filter(([n,v,id])=>!d3Find(n,v)||!d3Find(n,v).rv||exId(n)!==id||(v&&!vOpts(n).some(o=>o[0]===v)))",[[m['name'],m['variation'],m['id']] for m in C['motions']])
    chk(T('2 all %d candidates belong to a real exercise, id and variation, marked as review copy'%len(C['motions'])),r==[],r)
    no=[['SSB Squat',''],['Lat Pulldown Machine',''],['Bench Press','paused'],['Bench Press','tempo'],['Bench Press','toString'],['Squat','paused'],['Lat Pulldown','unknown'],['Lat Pulldown Machine','neutral'],['Lat Pulldown Machine','close'],['Cable Row',''],['Chest Press',''],['__proto__',''],['',''],['My Bench Press','']]
    r=ev("L=>L.filter(([n,v])=>d3Find(n,v))",no);chk(T('3 shared ids, other variations and similar names get nothing'),r==[],r)
    r=ev("()=>{const o={};const t=(k,v)=>{const b=pref[k];pref[k]={...(b||{}),...v};o[k]=!!d3Find('Barbell Curl','');if(b===undefined)delete pref[k];else pref[k]=b};t('gmap',{'Barbell Curl':'x'});t('exmap',{'Barbell Curl':5});t('alias',{'Barbell Curl':'Curl'});o.back=!!d3Find('Barbell Curl','');return o}")
    chk(T('4 an own picture, own match or own rename turns the 3D button off'),r=={'gmap':False,'exmap':False,'alias':False,'back':True},r)
    # nothing before the tap
    before=ev(STORE);mus0=ev(MUS);ev("()=>libS('Bench Press')");wait(400);shot('1-library');h=ev("()=>exHowP('Bench Press','close-grip')")
    chk(T('5 buttons: exercise page, its variations and How-To of the chosen variation; still nothing loaded'),pg.locator('.d3b').count()==1 and pg.locator('.d3v3').count()==2 and 'data-v="close-grip"' in h and not reqs,reqs)
    tap('.d3b');pg.wait_for_function(ON,timeout=60000);wait(500);shot('2-player');s=st()
    chk(T('6 a tap loads only the files of this motion, from this address'),ev("()=>D3.st")=='on' and all(u.startswith(base) for u in reqs) and {u.split(C['snapshot']+'/')[1] for u in reqs}=={f.relative_to(DIR).as_posix() for f in E.files('barbell-bench-press')[1]},reqs)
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
    chk(T('13 touches on the figure do not scroll, zoom or close the page'),ev("()=>!!D3&&SH.length==2&&visualViewport.scale==1&&scrollY==0&&SH.at(-1).querySelector('.sb').scrollTop")==top)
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
    # close and memory
    ev("()=>{window._gl=D3.demo.inner.renderer.getContext();shClose()}");wait(330);chk(T('18 closing returns to the exercise page and frees the graphics memory'),ev("()=>D3===null&&_gl.isContextLost()&&SH.length==1&&!document.querySelector('.d3')"))
    shut();go('Squat');ev("()=>{window._gl=D3.demo.inner.renderer.getContext()}");pg.go_back();wait(400);chk(T('19 the phone Back closes it'),ev("()=>D3===null&&_gl.isContextLost()&&!SH.length"));shut()
    r=ev("""async()=>{const L=[];for(let i=0;i<12;i++){d3Open(i%2?'Squat':'Barbell Curl','');await new Promise(r=>setTimeout(r,i%4*25));shClose()}
      d3Open('Barbell Curl','');shClose();d3Open('Cossack Squat','');for(let i=0;i<600&&D3.st=='load';i++)await new Promise(r=>setTimeout(r,50));await new Promise(r=>setTimeout(r,330));return[D3.st,D3.demo.state.frames,document.querySelectorAll('.d3v canvas').length]}""")
    chk(T('20 quick opening and closing leaves only the last one running'),r==['on',192,1],r);shut()
    r=ev("""async()=>{const L=[];for(let i=0;i<18;i++){d3Open('Bodyweight Squat','');for(let j=0;j<600&&D3.st=='load';j++)await new Promise(r=>setTimeout(r,20));await new Promise(requestAnimationFrame);await new Promise(requestAnimationFrame);L.push([D3.st,D3.demo.state.memory.geometries]);shClose();await new Promise(r=>setTimeout(r,20))}return L}""")
    chk(T('21 18 openings in a row all work and use the same memory'),len({tuple(x) for x in r})==1 and r[0][0]=='on',r);shut()
    # hidden
    go('Squat');ev("()=>{Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))}");p1=st()['playing'];ev("()=>{delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))}");chk(T('22 it stops while the app is in the background and continues after'),not p1 and st()['playing']);shut()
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
    pg=ctx.new_page();pg.goto(base+'index.html');pg.wait_for_timeout(900);chk('G1 without WebGL 2 the app stays as it is',pg.evaluate("()=>!d3Find('Squat','')&&!exHowP('Squat','').includes('d3b')"));ctx.close()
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
