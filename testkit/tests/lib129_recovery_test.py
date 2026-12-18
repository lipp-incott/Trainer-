"""Library 1.2.9 sections 3 + 5: recovery engine and training volume (pure functions) in the real coach and client apps.
Mocked Supabase; synthetic clients passed straight to the functions."""
import sys,json
sys.argv=sys.argv[:1]
from p121_backend import *
import p121_backend as H
def chk(n,c,i=''):
    H.ok&=bool(c);H.res.append(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:600]));print(H.res[-1],flush=True)
NOW="Date.parse('2026-12-18T12:00:00')"
def S(sid,date,ex,fin=True,t1=None):
    s={'id':sid,'date':date,'name':'W','fin':fin,'ex':ex}
    if t1:s['t1']=t1
    return s
def E(n,sets,rpe=''):return{'n':n,'s':str(len(sets)),'r':'','w':'','rpe':rpe,'sl':[dict(r=str(r),w=str(w),d=d,**({'wu':True} if wu else {}),**({'rir':rir} if rir is not None else {})) for (r,w,d,wu,rir) in sets]}
def ws(n,r=8,w=60,rir=None):return [(r,w,True,False,rir)]*n
BENCH='Barbell Bench Press - Medium Grip'
C1={'id':'c1','name':'A','sessions':[
  S('s1','2026-12-17',[E(BENCH,ws(3)+[(10,20,True,True,None),(8,60,False,False,None)]),E('Pushups',ws(2,15,0))]),
  S('s2','2026-12-10',[E('Barbell Squat',ws(4,5,100))]),
  S('s3','2026-12-20',[E('Barbell Squat',ws(4,5,100))]),             # future date: planned
  S('s4','2026-12-16',[{'n':'Barbell Curl','s':'3','r':'10','w':'30','rpe':''}],fin=False)]}  # unfinished old-style rows
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    def page(url='index.html'):
        ctx=b.new_context();ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler);pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto(B+url)
        if url.startswith('client'):
            sc=sess('cl@x.com');pg.evaluate("([s])=>{localStorage.clear();localStorage.setItem('tlc_sb',JSON.stringify({at:s.access_token,rt:s.refresh_token,exp:Date.now()+3600000,uid:s.user.id,email:'cl@x.com'}));localStorage.setItem('tlc_link',JSON.stringify({id:'S1',coach:false,name:'Sam'}))}",[sc]);pg.goto(B+url);pg.wait_for_timeout(2500)
        else:
            pg.evaluate('()=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify({clients:[],tpl:[]}));localStorage.setItem("tlp",JSON.stringify({s:"name",v:"list",mig1:1}))}');pg.reload();pg.wait_for_timeout(1200)
        return pg
    T=page()
    ev=lambda js,*a:T.evaluate(js,*a)
    sets=ev("c=>rcSets(c,{now:%s}).map(x=>x.sid+':'+x.n)"%NOW,C1)
    chk('R1 only completed working sets count: warm-ups, unchecked sets, future (planned) and unfinished old-style rows excluded',sorted(set(sets))==sorted({'s1:'+BENCH,'s1:Pushups','s2:Barbell Squat'}) and sets.count('s1:'+BENCH)==3,sets)
    m=ev("n=>mus(n)",BENCH);v=ev("c=>rcVolume(c,{range:7,now:%s}).muscles"%NOW,C1)
    direct=[k for k,x in m.items() if x>=1];ind=[k for k,x in m.items() if 0<x<1]
    chk('R2 direct vs indirect follow the exercise library mapping (main = direct, secondary/minimal = indirect)',all(v[k]['direct']>=3 for k in direct) and all(v[k]['indirect']>=3 for k in ind) and v['chest']['direct']==5,(m,{k:v[k] for k in m}))
    pu=ev("c=>rcSets(c,{now:%s}).filter(x=>x.n=='Pushups')"%NOW,C1)
    chk('R3 bodyweight sets (no weight) count, with neutral intensity',len(pu)==2 and all(x['int']==1 and x['load']>0 for x in pu),pu)
    eff=ev("""()=>{const C=rcCfg();return[rcEff(rcRir(''),C),rcEff(rcRir('0'),C),rcEff(rcRir('4+'),C),rcRir('9'),rcRir('7.5'),rcRir('2')]}""")
    chk('R4 missing RIR/RPE is neutral (no extra logging needed); RIR 0 weighs more, 4+ less; RPE 9 read as RIR 1',eff[0]==1 and eff[1]>1 and eff[2]<1 and eff[3]==1 and eff[4]==2.5 and eff[5]==2,eff)
    one={'id':'x','sessions':[S('a','2026-12-18',[E(BENCH,ws(10))],t1=None)]}
    st=[ev("([c,h])=>rcRecovery(c,{now:Date.parse('2026-12-18T12:00:00')+h*36e5}).muscles.chest",[one,h]) for h in(0,48,96,240)]
    chk('R5 time decay: same workout fades red/orange -> green; fatigue halves per half-life (chest 48 h)',st[0]['status'] in('red','orange') and st[-1]['status']=='green' and abs(st[1]['fatigue']-st[0]['fatigue']/2)<0.02 and st[0]['hoursToGreen']>0 and st[-1]['hoursToGreen']==0,[(x['status'],x['fatigue']) for x in st])
    dup={'id':'d','sessions':one['sessions']*2}
    chk('R6 the same session listed twice counts once',ev("([a,b])=>JSON.stringify(rcRecovery(a,{now:%s}))===JSON.stringify(rcRecovery(b,{now:%s}))"%(NOW,NOW),[one,dup]))
    r0=ev("c=>rcRecovery(c,{now:%s}).muscles.chest.fatigue"%NOW,C1)
    e1=json.loads(json.dumps(C1));e1['sessions'][0]['ex'][0]['sl'][0]['d']=False
    e2=json.loads(json.dumps(C1));e2['sessions']=e2['sessions'][1:]
    r1=ev("c=>rcRecovery(c,{now:%s}).muscles.chest.fatigue"%NOW,e1);r2=ev("c=>rcRecovery(c,{now:%s}).muscles.chest"%NOW,e2)
    chk('R7 edits and deletions recalculate: unchecking a set lowers fatigue, deleting the workout clears it',r1<r0 and r2['status']=='none' and r2['fatigue']==0,(r0,r1,r2['status']))
    C2={'id':'c2','sessions':[S('z','2026-12-17',[E(BENCH,ws(12))])]}
    iso=ev("([a,b])=>{db.clients=[a,b];const x=rcRecovery(a,{now:%s}).muscles.chest.fatigue;db.clients=[];return x}"%NOW,[C1,C2])
    chk('R8 client isolation: one client\'s result ignores every other client (functions read only the client passed in)',iso==r0)
    hl=ev("c=>{pref.rcCfg={halfLife:{chest:24}};const a=rcRecovery(c,{now:%s}).muscles.chest.fatigue;delete pref.rcCfg;return a}"%NOW,C1)
    cap=ev("c=>rcRecovery(c,{now:%s,cfg:{...rcCfg(),capacity:100}}).muscles.chest.status"%NOW,C1)
    chk('R9 parameters adjustable: pref.rcCfg or opt.cfg change the result (half-life, capacity)',hl<r0 and cap=='green',(hl,r0,cap))
    rv=ev("c=>[rcRecovery(c,{now:%s}),rcVolume(c,{range:30,now:%s}),recEst(c,%s),volEst(c,{range:7,now:%s})]"%(NOW,NOW,NOW,NOW),C1)
    chk('R10 every result is marked as an estimate with the plain-language note',all(x['estimate'] is True and x['note'] for x in rv) and 'not a measurement' in rv[0]['note'])
    vr={d:ev("([c,d])=>rcVolume(c,{range:d,now:%s}).muscles.quads.direct"%NOW,[C1,d]) for d in(7,14,30)}
    cur=json.loads(json.dumps(C1));cur['sessions'].append(S('live','2026-12-18',[E('Barbell Squat',ws(2,5,100)+[(5,100,False,False,None)])],fin=False))
    cv=ev("c=>rcVolume(c,{range:'current',now:%s}).muscles.quads.direct"%NOW,cur)
    chk('R11 volume windows: 7 days excludes the 10 Dec squats, 14/30 include them; current workout = its done sets only',vr[7]==0 and vr[14]==4 and vr[30]==4 and cv==2,(vr,cv))
    a=rv[2]['m']['chest'];vb=rv[3]['m']['chest']
    chk('R12 adapter for the heatmap UI: recEst / volEst shapes (st, f, last, d7, i7, trend, contrib, hist; d, i, pts, contrib, max)',set(rv[2]['m'])==set(ev("MORD")) and a['st'] in('none','low','mild','mod','high') and 0<=a['f']<=1 and a['last']=='2026-12-17' and a['trend'] in('up','down','flat') and a['contrib'][0]['n']==BENCH and len(a['hist'])<=10 and vb['d']==5 and 'pts' in vb and rv[3]['max']>0,(a,vb))
    before=ev("()=>localStorage.getItem('trainerlog1')+localStorage.getItem('tlp')");cc=json.loads(json.dumps(C1))
    after=ev("c=>{rcRecovery(c);rcVolume(c,{range:30});recEst(c);volEst(c,{range:14});rcHistory(c,'chest');return[JSON.stringify(c),localStorage.getItem('trainerlog1')+localStorage.getItem('tlp')]}",cc)
    chk('R13 read-only: the client object and stored data are unchanged after every function',json.loads(after[0])==C1 and after[1]==before)
    fb=ev("c=>{const n=%s;return[rcRecovery(c,{now:n}).muscles.chest.fatigue,rcRecovery(c,{now:n,fb:[{muscle:'chest',level:3,t:n-36e5}]}).muscles.chest.fatigue,rcRecovery(c,{now:n,fb:[{muscle:'chest',level:3,t:n-100*36e5}]}).muscles.chest.fatigue]}"%NOW,C1)
    chk('R14 optional soreness feedback raises the estimate only for recent ratings (72 h)',fb[1]>fb[0] and fb[2]==fb[0],fb)
    hi=ev("c=>rcHistory(c,'quads',{now:%s,days:30}).map(x=>x.sid)"%NOW,cur)
    chk('R15 history for one muscle, newest first, planned workouts excluded',hi==['live','s2'],hi)
    nod=ev("c=>rcRecovery({sessions:[]},{now:%s}).muscles.chest.status"%NOW,C1)
    chk('R16 no data -> "none" (gray) for every muscle; colours defined for all statuses',nod=='none' and set(ev("Object.keys(RC_COLORS)"))=={'none','green','yellow','orange','red'})
    Cl=page('client/app.html')
    chk('R17 client app has the same engine (built from index.html) and gives the same result',Cl.evaluate("c=>JSON.stringify(rcRecovery(c,{now:%s}))"%NOW,C1)==T.evaluate("c=>JSON.stringify(rcRecovery(c,{now:%s}))"%NOW,C1))
    chk('R18 no page errors',not errs,errs)
    b.close()
print('%d checks, %d failed'%(len(H.res),sum(r.startswith('FAIL') for r in H.res)));print('ALL PASS' if H.ok else 'SOME FAILED')
sys.exit(0 if H.ok else 1)
