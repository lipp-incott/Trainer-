"""Exercise merge in the real apps: CG Bench into Bench Press as Close Grip. Coach app with the mocked cloud (history, PRs, tested max,
programs, exact weeks, late and corrected client workouts, undo), then both apps driven by real touch input on two phone sizes."""
import sys,json,datetime
sys.argv=sys.argv[:1]
from p121_backend import *
import p20_common as K0
from p20_common import open_app
today=datetime.date.today();D=lambda n:(today-datetime.timedelta(days=n)).isoformat()
R=[]
def chk(n,c,i=''):
    R.append(bool(c));print(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+(i if isinstance(i,str) else json.dumps(i))[:900]),flush=True)
def X(n,w,r,**k):return {'n':n,'s':'2','r':str(r),'w':str(w),'note':k.pop('note',''),'sl':[{'w':str(w),'r':str(r),'d':True} for _ in range(2)],**k}
def S(i,d,ex,**k):return {'id':i,'date':D(d),'name':'W','fin':True,'ex':ex,**k}
def P(n,w,i):return {'id':i,'n':n,'s':'3','r':'5','w':str(w)}
DB={'clients':[{'id':'c1','name':'Ann','goal':'','inj':'','nt':'','bw':[],'gd':3,
 'tm':[{'id':'t1','n':'CG Bench','w':215,'d':D(40)},{'id':'t2','n':'Bench Press','w':265,'d':D(41)}],
 'sessions':[S('s1',60,[X('Bench Press',225,5,note='std one')]),S('s2',55,[X('CG Bench',185,5,note='pause at chest')]),S('s3',40,[X('Bench Press',235,5)]),
  S('s4',35,[X('CG Bench',195,5,note='felt strong',pv='')],pid='pg1',pdi='d1'),S('s5',20,[X('Bench Press',230,5),X('CG Bench',190,6)]),S('s6',10,[X('CG Bench',200,5)])],
 'prg':{'id':'pg1','name':'Block','start':D(38),'days':[{'id':'d1','name':'Push','ex':[P('Bench Press',230,'e1'),P('CG Bench',195,'e2')]}],
   'blk':{'weeks':2,'rnd':5,'ov':{},'wo':0,'phases':[]}},
 'pgh':[{'id':'pg0','name':'Old','start':D(90),'end':D(60),'days':[{'id':'q','name':'P','ex':[P('CG Bench',175,'e9')]}]}]},
 {'id':'c2','name':'Bob','goal':'','inj':'','nt':'','bw':[],'gd':3,'sessions':[S('b1',30,[X('Cg bench',135,8)]),S('b2',25,[X('Bench Press',155,5)])],
  'prg':{'id':'pgx','name':'Exact','start':D(5),'days':[{'id':'d1','name':'Mon','ex':[P('CG Bench',150,'x1')]}],'blk':{'weeks':2,'rnd':5,'ov':{},'wo':0,'phases':[],
    'wd':{'1':{'d1':{'name':'Mon','ex':[P('CG Bench',150,'x1')]}},'2':{'d1':{'name':'Mon','ex':[P('CG Bench',155,'x1'),P('Bench Press',185,'x2')]}}},'imp':{'refs':[]}}}}],
 'tpl':[{'id':'tp','name':'T','days':[{'id':'z','name':'A','ex':[P('CG Bench',165,'y')]}]}]}
CAP="""()=>{const o={};db.clients.forEach(c=>{const X=pfExs(c,'Bench Press','');o[c.id]={x:X.sess.map(s=>[s.d,s.top,s.e1,s.vol]),tm:X.tm,pr:prAll(c).filter(p=>p.n=='Bench Press'&&!p.v),rows:hRows(c.id,'Bench Press','').map(r=>[r.s.id,r.W]),rec:pfRec(X,pfTrend(X)).text}});return JSON.stringify(o)}"""
CG="""([n,v])=>JSON.stringify(db.clients.map(c=>{const X=pfExs(c,n,v);return{x:X.sess.map(s=>[s.d,s.top,s.e1,s.vol]),pr:prAll(c).filter(p=>pfKey(p.n)==pfKey(n)&&(p.v||'')==(v||'')).map(p=>[p.k,p.w,p.r,p.prev,p.d,p.sid]),tm:X.tm.map(m=>[m.id,m.w,m.d])}}))"""
shot=lambda pg,n:(pg.wait_for_timeout(400),pg.screenshot(path=str(OUT/('merge-%s.png'%n))))
class Finger:
    def __init__(s,pg):s.pg=pg;s.c=pg.context.new_cdp_session(pg)
    def ev(s,t,*pts):s.c.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(pts)]})
    def swipe(s,x,y,dx,dy,steps=6,ms=16,hold=0,settle=330,end='touchEnd',arc=0):
        s.ev('touchStart',(x,y))
        if hold:s.pg.wait_for_timeout(hold)
        for i in range(1,steps+1):
            f=i/steps;s.ev('touchMove',(x+dx*f,y+dy*f+arc*f*f));s.pg.wait_for_timeout(ms)
        s.ev(end);s.pg.wait_for_timeout(settle)
    def tap(s,x,y,settle=300):s.ev('touchStart',(x,y));s.pg.wait_for_timeout(40);s.ev('touchEnd');s.pg.wait_for_timeout(settle)
SEEDX="""()=>{const c=OWN(),D=n=>ymd(new Date(Date.now()-n*864e5)),X=(n,w,r,o)=>({n,s:'2',r:String(r),w:String(w),note:'k'+w,sl:[{w:String(w),r:String(r),d:true},{w:String(w),r:String(r),d:true}],...(o||{})});
c.sessions=[{id:'s1',date:D(30),name:'W',fin:true,ex:[X('Bench Press',225,5)]},{id:'s2',date:D(20),name:'W',fin:true,ex:[X('CG Bench',185,5,{pv:''})]},{id:'s3',date:D(10),name:'W',fin:true,ex:[X('CG Bench',195,5),X('Bench Press',235,5)]},{id:'s4',date:D(5),name:'W',fin:true,ex:[X('Close-Grip Bench Press',200,3)]}];c.tm=[{id:'t1',n:'CG Bench',w:215,d:D(9)}];
c.prg={id:'pg1',name:'Mine',start:D(3),days:[{id:'d1',name:'A',ex:[{id:'e1',n:'CG Bench',s:'2',r:'5',w:'190'},{id:'e2',n:'Bench Press',s:'2',r:'5',w:'230'}]}]};sv();R()}"""
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    ctx=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler)
    M.pws['coach@x.com']='x';sc=sess('coach@x.com');M.coach.add('uid-1');M.revdb=1
    M.links['k']={'id':'L1','coach':'uid-1','local':'c1','name':'Ann','auth':'uid-9','status':'active'}
    A=ctx.new_page();A.on('pageerror',lambda e:errs.append(str(e)));A.on('dialog',lambda d:d.accept());A.goto(B+'index.html')
    A.evaluate('([d,s,pf])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify(pf));localStorage.setItem("tl_sb",JSON.stringify({at:s.access_token,rt:s.refresh_token,exp:Date.now()+3600000,uid:"uid-1",email:"coach@x.com"}))}',[DB,sc,{'mig1':1,'s':'name','v':'list','rest':{'CG Bench':150}}]);A.reload();A.wait_for_timeout(1500);ev=A.evaluate
    
    db0=json.loads(ev("JSON.stringify(db)"));pf0=json.loads(ev("JSON.stringify(pref)"));cap0=json.loads(ev(CAP));cg0=json.loads(ev(CG,['CG Bench','']))
    heat0=ev("JSON.stringify(heat(db.clients[0].sessions))")
    tg0=ev("JSON.stringify((()=>{const c=db.clients[0],s=c.sessions.find(x=>x.id=='s4');return pfTgt(c,s,s.ex[0])})())")
    ev("go('lib')");A.wait_for_timeout(500);ev("libTools()");shot(A,'01-library-tools')
    A.tap("button:has-text('Merge an exercise')");shot(A,'02-choose-source')
    A.locator('.em-result',has_text='CG Bench').first.tap();shot(A,'03-choose-destination')
    A.fill('.em-head input','bench press');A.wait_for_timeout(200);A.locator('.em-result').filter(has=A.get_by_text('Bench Press',exact=True)).first.tap();shot(A,'04-how-to-merge')
    A.tap("button:has-text('As a variation')");shot(A,'05-variation');A.tap(".em-chips button:has-text('Close Grip')");shot(A,'06-variation-selected')
    A.tap('#em-next');shot(A,'07-review');chk('0 the review step counts 5 workouts, 10 sets, 6 program entries, 1 tested max',A.locator('.em-metrics b').all_inner_texts()==['5','10','6','1'],A.locator('.em-metrics b').all_inner_texts())
    A.tap("button.p:has-text('Merge exercise')");A.wait_for_timeout(300);shot(A,'08-done')
    db1=json.loads(ev("JSON.stringify(db)"));cap1=json.loads(ev(CAP));cg1=json.loads(ev(CG,['Bench Press','close-grip']))
    chk('1 standard Bench Press sessions, PRs, tested max, rows and advice identical after the merge (both clients)',cap0==cap1,[cap0,cap1])
    chk('2 Close Grip stream has exactly the old CG Bench sessions, PRs and tested max',cg0==cg1,[cg0,cg1])
    # raw diff
    def norm(o):
        if isinstance(o,list):return [norm(x) for x in o]
        if isinstance(o,dict):
            o={k:norm(v) for k,v in o.items()}
            if 'mg' in o:o.pop('mg');o.pop('v',None);o['n']='CG Bench'
            return o
        return o
    d1=norm(db1)
    for c in d1['clients']:
        for m in c.get('tm',[]):
            if m.get('v')=='close-grip':m.pop('v');m['n']='CG Bench'
    d0=json.loads(json.dumps(db0).replace('Cg bench','CG Bench').replace('Cg Bench','CG Bench'));
    d1=json.loads(json.dumps(d1))
    chk('3 raw data: apart from name, variation and stamp nothing changed in any session, program, past program, exact week, template or tested max',d0==d1,[json.dumps(d0)[:1500],json.dumps(d1)[:1500]])
    left=ev("(()=>{let n=0;const k=exKey('CG Bench');db.clients.forEach(c=>{c.sessions.forEach(s=>s.ex.forEach(e=>{if(exKey(e.n)==k)n++}));(c.tm||[]).forEach(m=>{if(exKey(m.n)==k)n++})});exRoots(e=>{if(exKey(e.n)==k)n++});return n})()")
    chk('4 no CG Bench record left anywhere',left==0,left)
    chk('5 muscles worked unchanged by the merge',ev("JSON.stringify(heat(db.clients[0].sessions))")==heat0,[heat0,ev("JSON.stringify(heat(db.clients[0].sessions))")])
    tg1=ev("JSON.stringify((()=>{const c=db.clients[0],s=c.sessions.find(x=>x.id=='s4');return pfTgt(c,s,s.ex[0])})())")
    chk('6 client workout with explicit empty prescription (pv="") still compared with its plan as before',(json.loads(tg0) or {}).get('diff')==(json.loads(tg1) or {}).get('diff') and bool(json.loads(tg1)),[tg0,tg1])
    snap=ev("JSON.stringify(snaps()[0].why)");chk('7 backup saved first','Before merging CG Bench' in snap or 'Before merging' in ev("snaps().map(x=>x.why).join('|')"),snap)
    ev("exH('c1','Bench Press')");A.wait_for_timeout(400);ev("HX.v='*';shR()");shot(A,'09-history-separate');ev("while(SH.length)shClose()")
    ev("go('client','c1')");
    # late client import with old name
    NOW=datetime.datetime.now(datetime.UTC).isoformat().replace('+00:00','Z')
    def log(lid,ex,d=3):M.logs[('L1',lid)]={'client_id':'L1','id':lid,'status':'finished','log_date':D(d),'source':'client','prescription_key':None,'data':{'v':2,'s':{'id':lid,'date':D(d),'name':'W','fin':True,'ex':ex}},'imported_at':None,'finished_at':NOW,'updated_at':datetime.datetime.now(datetime.UTC).isoformat().replace('+00:00','Z'),'rev':M.logs.get(('L1',lid),{}).get('rev',0)+1,'imported_rev':None}
    def fetch():ev("clgFetch()");A.wait_for_timeout(2300)
    G=lambda lid:ev("db.clients[0].sessions.find(x=>x.id=='cl_%s')||null"%lid)
    log('w1',[X('CG Bench',205,5,pv=''),X('Bench Press',240,5,pv='')]);fetch();g=G('w1')
    chk('8 late client workout still saying CG Bench lands in Close Grip; its standard Bench Press set stays standard',g and [(e['n'],e.get('v')) for e in g['ex']]==[('Bench Press','close-grip'),('Bench Press',None)],g)
    log('w2',[X('CG Bench',205,5,pv='')],2);fetch();log('w2',[X('CG Bench',210,5,pv='')],2);fetch();g=G('w2')
    chk('9 the client corrects a late workout: new weight applied, still Close Grip, no false conflict',g and g['ex'][0]['w']=='210' and g['ex'][0].get('v')=='close-grip' and ev("(db.clients[0].imc||[]).length")==0,[g,ev("db.clients[0].imc")])
    log('w1',[X('CG Bench',210,5,pv=''),X('Bench Press',240,5,pv='')]);fetch();g=G('w1')
    chk('9b a correction to a workout holding both exercises is never guessed: nothing overwritten, it waits for review',g['ex'][0]['w']=='205' and ev("(db.clients[0].imc||[]).length")==1);ev("db.clients[0].imc=[]")
    fetch();chk('10 fetching again duplicates nothing',ev("db.clients[0].sessions.filter(s=>s.id=='cl_w1').length")==1)
    A.reload();A.wait_for_timeout(1500);chk('11 after closing and reopening the app the merge holds',json.loads(ev(CG,['Bench Press','close-grip']))[1]==cg0[1] and ev("emHidden('CG Bench')"))
    # start planned workout
    ev("go('client','c1');startP(0)");A.wait_for_timeout(500);t=ev("(()=>{const s=db.clients[0].sessions.find(x=>x.date==td());return s&&s.ex.map(e=>[e.n,e.v||'',e.pv,e.w])})()")
    chk('12 starting the existing program gives standard 230 and Close Grip 195, separately',t and [x[0:2]+[x[3]] for x in t]==[['Bench Press','','230'],['Bench Press','close-grip','195']],t)
    ev("while(SH.length)shClose();db.clients[0].sessions=db.clients[0].sessions.filter(s=>s.date!=td());sv();R()")
    # rollback through UI
    ev("go('lib');libTools()");A.wait_for_timeout(300);A.tap("button:has-text('Merge history')");shot(A,'10-merge-history');A.tap("button:has-text('Undo merge')");shot(A,'11-undo-confirm');A.locator('.dlgb button',has_text='Roll back').tap();A.wait_for_timeout(500);shot(A,'12-rolled-back');ev("while(SH.length)shClose()")
    db2=json.loads(ev("JSON.stringify(db)"));w=[s for s in db2['clients'][0]['sessions'] if s['id']=='cl_w1']
    chk('13 undo also returns the workout that arrived after the merge to CG Bench',w and w[0]['ex'][0]['n']=='CG Bench' and 'v' not in w[0]['ex'][0],w)
    f=lambda d:[[ [s for s in c['sessions'] if s['id'] not in('cl_w1','cl_w2')],c.get('prg'),c.get('pgh'),c.get('tm')] for c in d['clients']]+[d['tpl']]
    chk('14 undo restores every session, program, exact week, template and tested max exactly',f(db2)==f(db0),[json.dumps(f(db0))[:900],json.dumps(f(db2))[:900]])
    pf2=json.loads(ev("JSON.stringify(pref)"));dk={k:(pf0.get(k),pf2.get(k)) for k in set(pf0)|set(pf2) if pf0.get(k)!=pf2.get(k) and k!='exmig'}
    chk('15 undo restores the settings',not [k for k,(a,c) in dk.items() if (a or None)!=(c or None)],dk)
    fetch();chk('16 the workout is not pulled back into the merged name after undo',G('w1')['ex'][0]['n']=='CG Bench')
    chk('17 no page errors',not errs,errs);ctx.close()
    # ===== several changes in a row (coach app, no cloud) =====
    ctx,pg,errs=open_app(b,B,'coach');ev=pg.evaluate
    base="""()=>{const D=n=>ymd(new Date(Date.now()-n*864e5)),e=(n,w)=>({n,s:'1',r:'5',w:String(w),sl:[{w:String(w),r:'5',d:true}]});db.clients=[{id:'A',name:'Ann',goal:'',inj:'',bw:[],gd:3,sessions:[{id:'a',date:D(30),name:'W',fin:true,ex:[e('Hb Squat',250),e('Squat',200)]},{id:'b',date:D(20),name:'W',fin:true,ex:[e('CG Bench',185),e('Bench Press',225)]}]}];db.tpl=[];['alias','aliasMerge','exmig','vx','log'].forEach(k=>delete pref[k]);sv();R()}"""
    MG="exMigApply(null,{a:'CG Bench',b:'Bench Press',v:'close-grip',label:'',plan:emPlan('CG Bench','Bench Press','close-grip','')}).ok"
    NM="db.clients[0].sessions.map(s=>s.ex.map(e=>e.n+'/'+(e.v||'')+(e.mg?'*':'')))"
    ev(base);o=ev(NM);ev("exMigOpen();shClose();exMigApply(EXSEL)");ev(MG)
    ev("db.clients[0].sessions.push({id:'l',date:td(),fin:true,name:'L',ex:[{n:'Hb Squat',s:'1',r:'5',w:'260',sl:[{w:'260',r:'5',d:true}]}]});applyAlias()")
    chk('18 library update, then a merge: a late Hb Squat workout still becomes Squat High bar (does not mix into standard Squat)',ev(NM)[2]==['Squat/high-bar*'],ev(NM))
    chk('19 undoing both, newest first, brings every name back, the late workout included',ev("[exMigUndo().ok,exMigUndo().ok]")==[True,True] and ev(NM)==o+[['Hb Squat/']],ev(NM))
    ev(base);ev("exApply('Hb Squat','High Squat')");ev(MG);ev("libTools()");t=pg.locator("button:has-text('Undo last')").all_inner_texts()
    chk('20 the rename undo says what it undoes and cannot be taken for the merge undo',len(t)==1 and 'rename' in t[0] and 'High Squat' in t[0],t);ev("shClose()")
    ev(base);ev("exApply('CG Bench','Narrow Bench')");ev("exMigApply(null,{a:'Narrow Bench',b:'Bench Press',v:'close-grip',label:'',plan:emPlan('Narrow Bench','Bench Press','close-grip','')})");k=ev(NM);ev("exUndo()")
    chk('21 a rename cannot be undone underneath a newer merge; undoing the merge first works',ev(NM)==k and ev("(exMigUndo(),exUndo(),%s)"%NM)[1][0]=='CG Bench/',ev(NM))
    ev(base);ev("emChoose('CG Bench','Bench Press');emMode('var');emVar('__new');emLabel('窄握');emReview()");k=ev("EM.review");ev("emConfirm()")
    chk('22 a new variation name in another script works',k and ev("vLab('Bench Press',db.clients[0].sessions[1].ex[0].v)")=='窄握',ev(NM));ctx.close()
    # ===== both apps by touch, two phone sizes =====
    nc=b.new_context
    def ncx(*a,**k):k.update(has_touch=True,is_mobile=True);return nc(*a,**k)
    class BB:new_context=staticmethod(ncx)
    for kind in('coach','client'):
      for w,h in((390,844),(320,568)):
        ctx,pg,errs=open_app(BB,B,kind,w,h);ev=pg.evaluate;ev(SEEDX);F=Finger(pg);t='%s %dx%d: '%(kind,w,h)
        top="SH.length?SH.at(-1).querySelector('.sh').getAttribute('aria-label'):''"
        over="(()=>{const s=SH.at(-1).querySelector('.sh');return[document.documentElement.scrollWidth-innerWidth,s.scrollWidth-s.clientWidth,s.querySelector('.sb').scrollWidth-s.querySelector('.sb').clientWidth]})()"
        small="[...SH.at(-1).querySelectorAll('.em-wrap button,.em-tools button')].filter(b=>b.offsetParent&&b.getBoundingClientRect().height<44).map(b=>b.className+':'+b.innerText.slice(0,20)+':'+Math.round(b.getBoundingClientRect().height))"
        clip="[...SH.at(-1).querySelectorAll('.em-wrap b,.em-wrap small,.em-wrap button')].filter(e=>e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!='inline').map(e=>e.innerText.slice(0,30))"
        d0=ev("JSON.stringify(db)")
        ev("emSource()");pg.wait_for_timeout(400);ov=[ev(over)]
        ev("shClose();emChoose('CG Bench')");pg.wait_for_timeout(450);ov.append(ev(over));sm=[ev(small)];cl=[ev(clip)]
        pg.fill('.em-head input','press');pg.wait_for_timeout(150);chk(t+'typing in search keeps focus',ev("document.activeElement.value")=='press');ev("document.activeElement.blur()")
        y0=ev("SH.at(-1).querySelector('.sb').scrollTop");F.swipe(w/2,h*.75,0,-260,steps=8);y1=ev("SH.at(-1).querySelector('.sb').scrollTop")
        chk(t+'a finger scroll moves the destination list and picks nothing',y1>y0+100 and not ev("EM.b"),[y0,y1,ev("EM.b")])
        F.swipe(w/2,h*.6,0,160,steps=8);chk(t+'pulling down inside a scrolled list scrolls back, does not close',ev(top)=='Merge exercise',ev(top))
        ev("SH.at(-1).querySelector('.sb').scrollTop=0");F.swipe(w/2,h*.4,0,300,steps=8);chk(t+'swipe down at the top closes the sheet, nothing merged',ev("SH.length")==0 and ev("JSON.stringify(db)")==d0,ev("SH.length"))
        ev("emChoose('CG Bench','Bench Press')");pg.wait_for_timeout(450);T=lambda s:(pg.locator(s).first.scroll_into_view_if_needed(),F.tap(*(lambda r:(r['x']+r['width']/2,r['y']+r['height']/2))(pg.locator(s).first.bounding_box())))
        T(".em-choice:nth-of-type(2)");T(".em-chips button[data-v='close-grip']");ov.append(ev(over));sm.append(ev(small));cl.append(ev(clip))
        F.swipe(w*.7,h*.5,-150,4);chk(t+'a sideways swipe over the merge sheet changes no choice',ev("EM&&EM.v")=='close-grip' and ev(top)=='Merge exercise',ev("EM"))
        T('#em-next');chk(t+'real taps reach the review step',ev("EM.review"));chk(t+'the review step opens at the top, both exercises named first',ev("SH.at(-1).querySelector('.sb').scrollTop")==0);ov.append(ev(over));sm.append(ev(small));cl.append(ev(clip));
        F.swipe(5,h*.5,220,0);k=ev("[SH.length,!!(EM&&EM.review)]");chk(t+'edge swipe back from review never merges',ev("JSON.stringify(db)")==d0,k)
        ev("while(SH.length)shClose();emChoose('CG Bench','Bench Press');emMode('var');emVar('close-grip');emReview()");pg.wait_for_timeout(450);T(".em-actions .p");pg.wait_for_timeout(400)
        chk(t+'tap on Merge exercise merges once',ev("pref.exmig.length")==1 and ev("SH.length")==0,[ev("pref.exmig.length"),ev("SH.length")])
        ev("emHistory()");pg.wait_for_timeout(400);T("button:has-text('Undo merge')");T(".dlgb button:has-text('Roll back')");pg.wait_for_timeout(300);
        chk(t+'undo by touch restores the data',ev("JSON.stringify(db)")==d0)
        chk(t+'no sideways overflow',all(max(o)<=1 for o in ov),ov);chk(t+'tap targets at least 44 px',not sum(sm,[]),sm);chk(t+'no clipped text',not sum(cl,[]),cl);chk(t+'no page errors',not errs,errs);ctx.close()
    b.close()
print('%d checks, %d failed'%(len(R),len(R)-sum(R)));print('ALL PASS' if all(R) else 'SOME FAILED');sys.exit(0 if all(R) else 1)
