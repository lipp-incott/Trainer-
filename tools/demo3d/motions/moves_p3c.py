"""New movements for the owner's priority list, P3, third part (D-056): cables, dumbbells and bars for shoulders, back and arms."""
import copy
import numpy as np
import lib
from lib import *                                                # noqa: F401,F403
from gear import FRAME,STEEL,PAD,DARK,RUBBER,WOOD,BAND,STRAP,BLUE
from sets.a_squat import UP_,SIDES_,smith
from sets.f_bench import skull,fly,cables,db_press,on_floor,FM,over as over_,FLY
from sets.h_press import low_two,SITP,DBO,seat_back,REST
from sets.i_raise import SW,SEATB,bench_seat,raise_,PRONEI,PIK,LA,LB,FA,FB,UA,UB,UM,R1,one_arm,cross,side_bench,SB,SBK,prone_incline
from sets.j_arms import curl,c as C_,push,HI,ROPEP,pre,preacher,straight,wrist,WR,over,BK,OEB,KB as KICK,CAM
from sets.k_rows import KN,KNEEL,SR,SEAL,high_bench,crow,ropeh,dhandle,row_bench,ptower,prow,OV,down,ST,vhandle
from sets.l_pulls import pd,pd_seat,rack,pullup,LEGSP,H,UN
from sets.m_core import side_cable,floor,LEGF,P as PT
from moves_p3a import tools
INB=dict(lean=-50,hip=(0,.53,-.40),fw=.135,fo=18,fz=.0,kn=(.35,.8,.8),nod=14)
def head_tower(y,at,dz=-.75,back=None):
    """A pulley behind the head of a bench."""
    def g_(g):
        g.bench(False) if back is None else back(g);at(g,g.tower((g.at('shoulderL')[2]-.28)+dz,y))
    return g_
def add(O):
    last,derive=tools(O)
    OV_='tr'
    L1=lambda d:{k+'L':v for k,v in d.items()}
    # --- biceps
    def dbp(s,e):
        for k in s['keys']:k.update(u=(.10,-1,k['u'][2]),tw=4)
    derive('spider-curl','dumbbell-prone-incline-curl-tl1','Dumbbell Prone Incline Curl',dbp,prop='dumbbell',held='LR')
    pre('Cable Preacher Curl',prop=None,gear=lambda g:(preacher(g),straight(g,g.tower(max(g.grip('L',i)[2] for i in range(g.n))+.55,.18,back=1))));last('cable-preacher-curl-tl1','Cable Preacher Curl','j_arms','ez-bar-preacher-curl')
    ex('Cable Overhead Curl','bi fa.4 rd.2',[dict(eb=10),dict(eb=124)],3.2,REP,{**SW,'u':(1,.04,.10),'el':(0,-1,.05),'tw':4},rig='grip',gear=lambda g:[(lambda p,k=k:g.cable(p,g.d_handle(k,p)))(g.side_tower(s*1.35,1.95,g.at('shoulderR')[2])) for s,k in SIDES_],camera=(.35,.2,1));last('cable-overhead-curl-tl1','Cable Overhead Curl','j_arms','cable-bar-curl')
    floor('Lying Cable Curl','bi fa.5',[dict(eb=8),dict(eb=118)],3.2,REP,{'hf':92,'kb':4,'ha':3,'ap':-4,'u':(.05,-1,.06),'el':(0,0,-1),'tw':4,'nod':2},gear=lambda g:(g.mat(-1.25,.75),straight(g,g.tower(g.sole('L',0)[2]+.18,.26,back=1))),rig='grip',**LEGF);last('cable-lying-curl-tl1','Cable Lying Curl','j_arms','cable-bar-curl')
    curl('Standing Concentration Curl',keys=[dict(uL=(.06,-1,.06),elL=(1,0,-.35),ebL=10,twL=20),dict(uL=(.06,-1,.10),elL=(1,0,-.15),ebL=124,twL=6)],base=dict(fw=.14,fo=14,kn=(.3,0,1),drop=.075,lean=58,nod=-4,uR=(-.02,-1,.46),elR=(.8,0,-.6),ebR=22,twR=110),prop='dumbbell',held='L',root='bal',camera=(-.5,.22,1));last('dumbbell-standing-concentration-curl-tl1','Dumbbell Standing Concentration Curl','j_arms','dumbbell-concentration-curl')
    curl('Dumbbell Reverse Curl','fa bi.7',C_(tw=(172,174),eb=(9,120)),prop='dumbbell',held='LR');last('dumbbell-reverse-curl-tl1','Dumbbell Reverse Curl','j_arms','reverse-grip-barbell-curl')
    curl('Inner-Biceps Curl',keys=[dict(u=(.14,-1,.0),el=(.1,0,-1),eb=9,tw=88),dict(u=(.14,-1,.06),el=(-.85,0,-1),eb=128,tw=2)],prop='dumbbell',held='LR',camera=(.55,.2,1));last('dumbbell-inner-biceps-curl-tl1','Dumbbell Inner-Biceps Curl','j_arms','dumbbell-hammer-curl')
    from sets.h_press import HIPS
    curl('Cable Single-Arm Curl',keys=[R1(k) for k in C_(tw=(4,4))],base={**SW,'uR':HIPS['u'],'elR':HIPS['el'],'ebR':92,'twR':120},prop=None,gear=lambda g:dhandle(g,g.tower(.78,.18,x=-.24,back=1)),camera=(-1,.22,.6));last('cable-single-arm-curl-tl1','Cable Single-Arm Curl','j_arms','cable-bar-curl')
    a,b=dict(eb=14),dict(eb=122);pre('Zottman Preacher Curl','bi fa.9',4,'dumbbell','LR',e=(-.16,0,0));e=last('dumbbell-zottman-preacher-curl-tl1','Dumbbell Zottman Preacher Curl','j_arms','zottman-curl');e['spec'].update(keys=[{**b,'tw':170},{**a,'tw':170},{**a,'tw':4},{**b,'tw':4}],times=[(0,0),(.03,0),(.36,1),(.40,1),(.49,2),(.53,2),(.84,3),(.87,3),(.98,0),(1,0)]);e['seconds']=5.2
    # --- triceps
    skull('Decline EZ Bar Skullcrusher',158,'ez',-18);last('ez-bar-decline-skullcrusher-tl1','EZ Bar Decline Skullcrusher','f_bench','ez-bar-skullcrusher')
    skull('Incline Barbell Triceps Extension',172,'bar-light',50,u=(.0,.95,.45),eb=112,nod=12) if 0 else ex('Incline Barbell Triceps Extension','tr',[dict(eb=8),dict(eb=112)],3.4,(.05,.47,.52,.93),{**INB,'u':(.0,1,.32),'el':(.10,-.3,1),'tw':172},prop='bar-light',gear=lambda g:g.bench(False),**LIE(40));last('barbell-incline-triceps-extension-tl1','Barbell Incline Triceps Extension','f_bench','barbell-skullcrusher')
    def cskull(name,motion,tw,at,y,keys=None,base=None,slope=0,like='barbell-skullcrusher',m='tr',**k):
        ex(name,m,keys or [dict(eb=108),dict(eb=8)],3.4,REP,{**(base or lying(slope)),'u':(.0,.20,1),'el':(.10,-1,.1),'tw':tw,**k},rig='grip',gear=head_tower(y,at),**LIE(slope));last(motion,name,'f_bench',like)
    cskull('Cable Lying Triceps Extension','cable-lying-triceps-extension-tl1',172,straight,.20)
    cskull('Cable Rope Lying Triceps Extension','cable-rope-lying-triceps-extension-tl1',92,ROPEP,.45,like='dumbbell-skullcrusher')
    cskull('Cable Incline Triceps Extension','cable-incline-triceps-extension-tl1',172,straight,1.95,keys=[dict(eb=116),dict(eb=10)],base=INB,slope=40,u=(.0,-.30,1),el=(.08,-1,-.2))
    push('Cable Single-Arm Underhand Pushdown',None,lambda g:dhandle(g,g.tower(.56,1.98,x=-.2,back=1)),keys=[dict(ebL=100,uL=(.04,-1,.10),twL=4),dict(ebL=8,uL=(.05,-1,.06),twL=4)],base={**REST,'tw':4});last('cable-single-arm-underhand-pushdown-tl1','Cable Single-Arm Underhand Pushdown','j_arms','reverse-grip-tricep-pushdown')
    # straight arms on an incline bench, from overhead to the thighs, the pulley high behind the bench
    ex('Cable Incline Pushdown','la tr.5 ch.4 co.3',[dict(u=(.03,.86,.62),el=(1,-.3,-.2)),dict(u=(.03,-.80,.60),el=(1,0,-.3))],3.6,REP,{**INB,'eb':10,'tw':176},rig='grip',gear=head_tower(2.0,straight),**LIE(40));last('cable-incline-straight-arm-pushdown-tl1','Cable Incline Straight-Arm Pushdown','l_pulls','straight-arm-lat-pulldown')
    ex('Dumbbell Standing Overhead Triceps Extension','tr',[dict(h=(-.135,.22,-.25)),dict(h=(-.135,.46,-.25)),dict(h=(-.135,.62,.0)),dict(h=(-.135,.46,-.25))],3.2,[0,.24,.5,.76],dict(fw=.085,fo=10,drop=.012,lean=-2,th=(-1,0,0),el=(.45,.5,1)),flow=True,prop='goblet-dumbbell',arm='ik',rig='overhead',root='high',camera=(1,.24,.5));last('dumbbell-standing-overhead-triceps-extension-tl1','Dumbbell Standing Overhead Triceps Extension','j_arms','dumbbell-seated-overhead-tricep-extension')
    over('Barbell Standing Overhead Triceps Extension',None,172,base={**SW,'lean':-1,'u':(.0,1,.10),'nod':0},keys=[dict(eb=118),dict(eb=8)],prop='bar-light');last('barbell-standing-overhead-triceps-extension-tl1','Barbell Standing Overhead Triceps Extension','j_arms','cable-overhead-straight-bar-extensions')
    ex('Dumbbell Single-Arm Kickback','tr rd.3',[dict(ebL=92),dict(ebL=6)],3.0,REP,{**SW,'lean':66,'drop':.05,'uL':(.10,-1,-.10),'elL':(0,0,-1),'twL':90,'uR':(.04,-.62,.80),'elR':(.8,0,-.6),'ebR':24,'twR':100},af='c',prop='dumbbell',held='L',camera=(-1,.24,.5));last('dumbbell-single-arm-kickback-tl1','Dumbbell Single-Arm Kickback','j_arms','dumbbell-tricep-kickback')
    def bandskull(g):
        b=g.bench(False);z=(g.at('shoulderL')[2]-.28)-.28;p=V(0,.06,z);g.box([0,.03,z],[.5,.06,.08]);[(g.stretch(p+X*s*.05,lambda i,k=k:g.grip(k,i),.022),g.handle(k,.05,BAND)) for s,k in SIDES_]
    ex('Band Skullcrusher','tr',[dict(eb=104),dict(eb=8)],3.2,REP,{**lying(0),'u':(.0,.16,1),'el':(.10,-1,.1),'tw':90},rig='grip',gear=bandskull,**LIE());last('band-skullcrusher-tl1','Band Skullcrusher','f_bench','dumbbell-skullcrusher')
    # --- forearms over a bench: kneeling beside it, the forearms on the pad, the hands past the edge
    def kb(g):
        g.mat(-.75,.10);w=(g.at('wristL')+g.at('wristR'))/2;e=(g.at('elbowL')+g.at('elbowR'))/2;y=min(w[1],e[1])-.050;z0,z1=w[2]-.035,e[2]-.02;zc=(z0+z1)/2;g.slab([0,y-.0,zc-.00],UP_,(1.20,abs(z0-z1)+.06,.08));[(g.beam([s*.42,.03,zc],[s*.42,y-.08,zc],.06),g.box([s*.42,.025,zc],[.07,.05,.44])) for s in(-1,1)]
    WB=dict(KN,hf=46,kb=103,lean=34,bend=4,u=(.0,-.62,.78),el=(0,-.78,-.62),eb=52,nod=10)
    for n,mo,m,tw,p,h,K,lk in(('Barbell Wrist Curl over a Bench','barbell-bench-wrist-curl-tl1','fa',2,'bar-empty',None,[dict(wr=-42),dict(wr=44)],'barbell-wrist-curl'),('Dumbbell Wrist Curl over a Bench','dumbbell-bench-wrist-curl-tl1','fa',2,'dumbbell','LR',[dict(wr=-42),dict(wr=44)],'dumbbell-wrist-curl'),('Barbell Reverse Wrist Curl over a Bench','barbell-bench-reverse-wrist-curl-tl1','fa',176,'bar-empty',None,[dict(wr=42),dict(wr=-40)],'dumbbell-wrist-extension'),('Dumbbell Reverse Wrist Curl over a Bench','dumbbell-bench-reverse-wrist-curl-tl1','fa',176,'dumbbell','LR',[dict(wr=42),dict(wr=-40)],'dumbbell-wrist-extension')):
        ex(n,m,K,2.6,REP,{**WB,'tw':tw},prop=p,held=h,rig='grip',gear=kb,camera=(1,.24,.7),**KNEEL);last(mo,n,'j_arms',lk)
    wrist('Barbell Seated Reverse Wrist Curl','fa',176,'bar-empty',None,keys=[dict(wr=42),dict(wr=-40)]);last('barbell-seated-reverse-wrist-curl-tl1','Barbell Seated Reverse Wrist Curl','j_arms','dumbbell-wrist-extension')
    W=[dict(wrL=30*s,wrR=-30*s) for s in(1,-1)]
    ex('Barbell Wrist Rotations','fa',W*2,4.0,None,{**SW,'u':(.02,-1,.10),'el':(0,0,-1),'eb':62,'tw':176},rig='grip',flow=True,gear=lambda g:g.rod(lambda i:g.mid(i)-X*.62,lambda i:g.mid(i)+X*.62,.014),camera=(.9,.22,1));last('barbell-wrist-rotation-tl1','Barbell Wrist Rotation','j_arms','wrist-roller')
    # --- shoulders
    ex('Dumbbell Scaption','fd sd.8 tp.4',[dict(u=(.10,-1,.10),el=(.4,0,-1),eb=7,tw=88),dict(u=(.52,.02,.90),el=(.6,-.5,-.35),eb=6,tw=92)],3.2,REP,SW,prop='dumbbell',held='LR',rig='grip',camera=(.7,.22,1));last('dumbbell-scaption-tl1','Dumbbell Scaption','i_raise','dumbbell-front-raise')
    derive('dumbbell-rear-delt-fly','cable-bent-over-single-arm-lateral-raise-tl1','Cable Bent-Over Single-Arm Lateral Raise',lambda s,e:(s.update(keys=[{**L1(dict(u=(-.18,-.10,1),el=(1,-.2,0),eb=12,tw=6))},L1(dict(u=(1,-.04,.05),el=(0,-.2,-1),eb=16,tw=6))]),s['base'].update(uR=(-.02,-.66,.76),elR=(.9,0,-.5),ebR=18,twR=100),e.update(gear=lambda g:dhandle(g,g.side_tower(1.0,.16,g.at('shoulderL')[2]-.02)))),prop=None,held=None,rig='grip',camera=(-.35,.22,1))
    raise_('Cable Seated Lateral Raise',base=SEATB,root='fix',prop=None,gear=lambda g:(bench_seat(g),crossed(g)),camera=(.4,.22,1));last('cable-seated-lateral-raise-tl1','Cable Seated Lateral Raise','i_raise','dumbbell-seated-lateral-raises')
    def crossed(g):
        for s,k in((-1,'R'),(1,'L')):p=g.side_tower(s*1.05,.20,g.at('kneeL')[2]+.0);g.cable(p,lambda i,k=k:g.grip(k,i));g.handle(k,.05)
    ex('Cable Seated Shoulder Press','fd sd.7 tr.7 tp.3',DBO,3.4,REP,{**SITP,'th':(-1,0,0)},root='fix',arm='ik',rig='overhead',gear=lambda g:(seat_back(g,high=.60),low_two(x=.95)(g)),camera=(.9,.24,.9));last('cable-seated-shoulder-press-tl1','Cable Seated Shoulder Press','h_press','cable-overhead-press')
    raise_('Barbell Front Raise Overhead','fd sd.5 tp.4 ch.3',keys=[dict(u=(-.02,-1,.20),el=(.6,0,-1),eb=10,tw=172),dict(u=(-.02,.02,1),el=(.9,-.4,0),eb=8,tw=172),dict(u=(-.02,1,.04),el=(1,0,.2),eb=8,tw=172),dict(u=(-.02,.02,1),el=(.9,-.4,0),eb=8,tw=172)],prop='bar-light',held=None,times=[0,.26,.5,.76],sec=4.2,flow=True,rig='overhead',camera=(1,.2,.6));last('barbell-front-raise-overhead-tl1','Barbell Front Raise Overhead','i_raise','barbell-front-raise')
    # the shoulder blades push a straight arm a little higher
    TOP=over_(50,.10,.59)
    ex('Dumbbell Incline Shoulder Raise','fd ch.4 tp.4',[dict(h=(.02,TOP[0],TOP[1]-.035),sh=(0,-.004,-.016)),dict(h=(.02,TOP[0]+.01,TOP[1]+.035),sh=(0,.012,.052))],2.8,REP,{**INB,'th':(-1,0,0),'el':(1,-.6,-.2)},prop='dumbbell',held='LR',arm='ik',rig='grip',gear=lambda g:g.bench(False),**LIE(40));last('dumbbell-incline-shoulder-raise-tl1','Dumbbell Incline Shoulder Raise','i_raise','dumbbell-shrug')
    # rotation with the upper arm at 90 degrees, face down on a high bench; and on the side
    PX=dict(SEAL,hR=(-.045,.27,.155),thR=(0,0,-1),elR=(1,0,.35))
    ex('Dumbbell Prone External Rotation','rd ub.6 tp.3',[L1(dict(u=(1,-.02,.0),el=(0,0,-1),eb=90,tw=92)),L1(dict(u=(1,-.02,.0),el=(0,-1,-.02),eb=90,tw=92))],3.2,REP,PX,held='L',prop='dumbbell-small',arm='fk',armR='ik',af='c',root='fix',leg='fk',rig='grip',gear=high_bench,camera=(-1,.24,.5));last('dumbbell-prone-external-rotation-tl1','Dumbbell Prone External Rotation','i_raise','cable-external-rotation')
    for n,mo in(('Dumbbell Side-Lying External Rotation','dumbbell-side-lying-external-rotation-tl1'),):
        ex(n,'rd ub.5',[dict(elR=(.35,0,-1)),dict(elR=(-.95,0,-.35))],3.2,REP,{**SB,'uR':(.10,-1,.02),'ebR':90,'twR':92},**SBK);last(mo,n,'i_raise','cable-external-rotation')
    derive('cable-external-rotation','cable-internal-rotation-tl1','Cable Internal Rotation',lambda s,e:(s.update(keys=s['keys'][::-1]),e.update(gear=lambda g:dhandle(g,g.side_tower(-.95,1.06,.22)))),'ch fd.5 la.4',camera=(-.3,.24,1))
    def bint(g):
        x=-1.05;y=g.grip('L',0)[1];z=.24;g.beam([x-.04,0,z],[x-.04,1.5,z],.07);g.box([x-.04,.02,z],[.4,.04,.5]);g.stretch(V(x,y,z),lambda i:g.grip('L',i),.024);g.handle('L',.05,BAND)
    derive('cable-internal-rotation-tl1','band-internal-rotation-tl1','Band Internal Rotation',lambda s,e:e.update(gear=bint)) if 0 else derive('cable-external-rotation','band-internal-rotation-tl1','Band Internal Rotation',lambda s,e:(s.update(keys=s['keys'][::-1]),e.update(gear=bint)),'ch fd.5 la.4',camera=(-.3,.24,1))
    # --- back
    dv=derive('chest-supported-dumbbell-row','dumbbell-incline-bench-pull-tl1','Dumbbell Incline Bench Pull',lambda s,e:(s['base'].update(th=OV,el=(1,-.05,-.8)),s['keys'][1].update(h=(.20,-.20,.03))),'ub rd.9 la.6 tp.5 bi.4')
    dn=down(56,.62);ex('Dumbbell Middle Back Shrug','ub tp.8 rd.4',[dict(sh=(.006,0,.030)),dict(sh=(-.018,0,-.040))],2.8,(.05,.38,.56,.92),{**PRONEI,'u':(.02,-.62,.80),'el':(1,0,-.3),'eb':6,'tw':92},prop='dumbbell',held='LR',rig='grip',**PIK);last('dumbbell-middle-back-shrug-tl1','Dumbbell Middle Back Shrug','i_raise','dumbbell-shrug')
    fc=lambda n,mo,a,b,y,lk,m='rd ub.9 tp.6 bi.5 sd.3',el=(1,.0,-.6):(crow(n,m,a,b,OV,el,ropeh,y=y),last(mo,n,'k_rows',lk))
    fc('Cable Rope Rear-Delt Row','cable-rope-rear-delt-row-tl1',(-.11,-.04,.60),(.07,-.02,.17),.95,'cable-seated-rope-face-pull')
    fc('Cable Rope Row to Neck','cable-rope-row-to-neck-tl1',(-.11,-.08,.60),(.02,.11,.17),.62,'cable-seated-rope-face-pull','rd ub.9 tp.7 sd.5 bi.5',(1,.35,-.5))
    def elev(g):
        row_bench(.62,at=vhandle)(g)
    RB=dict(SR,hip=(0,.56,0),fy=.12)
    def step(g):
        y=g.skin(('pelvis','thighL','thighR'),1,1);h=g.at('hips')[1];c=y[y[:,2]<.06][:,1].min()
        g.box([0,c-.058,.02],[.42,.11,.40],0x2B3038,.012);p=g.slab([0,c-.155,.14],UP_,(.34,.80,.08));g.feet(V(0,c-.20,.14),-.14,.42)
        for s,k in SIDES_:q=g.sole(k,0,.012,.05);F=g.M[0][g.J.index('foot'+k)][:,:3];g.slab(q-F@Y*.012,F@Y,(.15,.30,.02),DARK,x=X)
        zt=g.sole('L',0)[2]+.42;g.beam([0,.06,.1],[0,.06,zt],.06);t=g.tower(zt,.62,back=1,height=2.0);g.beam([-.2,g.sole('L',0)[1]-.06,zt-.36],[.2,g.sole('L',0)[1]-.06,zt-.36],.05);vhandle(g,t)
    crow('Cable Elevated Row','ub la rd.6 bi.6 lb.5',None,None,(0,1,0),(.35,-.6,-1),gear=step,base=RB,keys=[dict(h=(-.12,-.20,.58),lean=34,bend=6),dict(h=(-.115,-.30,.18),lean=-5)],sec=3.6);last('cable-elevated-row-tl1','Cable Elevated Row','k_rows','machine-seated-cable-row')
    pd('Close-Grip Front Lat Pulldown','la ub.8 bi.7 rd.4 fa.4',gw=.085,el=(.45,-1,.35),b=(-.04,.18),more=.34);last('close-overhand-lat-pulldown-tl1','Close Overhand-Grip Lat Pulldown','l_pulls','lat-pulldown')
    def high2(g):
        g.mat(-.65,.30)
        for s,k in((-1,'R'),(1,'L')):p=g.side_tower(s*.85,2.25,g.at('shoulderR')[2]+.10);g.cable(p,g.d_handle(k,p))
    ex('Cable Full-Range Lat Pulldown','la ub.8 bi.6 rd.5 tp.3',[dict(h=(-.33,.50,.16),el=(1,-.2,-.1),th=(-.5,0,-.9)),dict(h=(.04,.28,.18),el=(1,-.7,-.1),th=(-1,-.3,-.2)),dict(h=(.24,-.06,.12),el=(.5,-1,-.1),th=(-1,-.1,-.1)),dict(h=(.04,.28,.18),el=(1,-.7,-.1),th=(-1,-.3,-.2))],3.8,[0,.24,.5,.76],{**KN,'lean':-4},flow=True,arm='ik',rig='grip',gear=high2,camera=(.5,.2,1),**KNEEL);last('cable-crossed-lat-pulldown-tl1','Cable Crossed Lat Pulldown','l_pulls','lat-pulldown')
    ex('Cable Kneeling High Row','la ub.9 rd.5 bi.6',[dict(h=(-.11,.34,.50),el=(.6,-1,0),lean=6),dict(h=(.02,-.24,.10),el=(.35,-.8,-1),lean=-5)],3.4,REP,{**KN,'th':(0,.7,-.7)},arm='ik',rig='grip',gear=lambda g:(g.mat(-.65,.30),ptower(2.0,ropeh,1.0)(g)),camera=(1,.24,.7),**KNEEL);last('cable-kneeling-high-row-tl1','Cable Kneeling High Row','k_rows','cable-rope-kneeling-face-pull')
    from sets.l_pulls import sweep
    # body hanging level under a bar, knees to the chest, pull the chest to the bar
    pullup('Tucked Inverted Row','ub la.9 bi.6 rd.6 co.6 hf.4',gw=.20,keys=[dict(bar=(.74,.06),lean=-76,bend=10),dict(bar=(.30,.13),lean=-80,bend=6,sh=(0,-.01,-.02))],el=(1,-.55,-.5),base=dict(hf=122,kb=122,ha=2,ap=26,nod=14),sec=3.4);last('tucked-bar-row-tl1','Tucked Bar Row','k_rows','inverted-row')
    # --- lower body pull with two low pulleys
    derive('dumbbell-deadlift','cable-deadlift-tl1','Cable Deadlift',lambda s,e:e.update(gear=low_two(.14,.75)),prop=None,held=None,rig='grip')
    # --- chest
    fly('Cable Incline Fly',a=30,prop=None,held=None,rig='grip',gear=cables(.16));last('cable-incline-fly-tl1','Cable Incline Fly','f_bench','cable-bench-chest-fly')
    def fly1(s,e):s.update(keys=[L1(k) for k in s['keys']]);s['base'].update(uR=(.62,-1,.10),elR=(1,0,-.4),ebR=70,twR=100)
    derive('dumbbell-chest-fly','dumbbell-single-arm-chest-fly-tl1','Dumbbell Single-Arm Chest Fly',fly1,held='L')
    def clp(s,e):s.update(keys=[dict(h=(-.118,.0,.62),el=(1,-.5,-.1)),dict(h=(-.118,-.10,.27),el=(1,-.55,-.2))],times=rep((.05,.47,.52,.93)))
    derive('dumbbell-cross-bench-pullover-tl1','dumbbell-cross-bench-close-press-tl1','Dumbbell Cross-Bench Close Press',clp,'tr ch.8 fd.5',like='neutral-grip-dumbbell-bench-press')
    ex('Barbell Single-Arm Floor Press','tr ch.8 fd.6 co.5 fa.4',[L1(dict(h=(.02,-.02,.64),el=(.3,-1,-.2))),L1(dict(h=(.10,-.20,.27),el=(.35,-1,-.3)))],3.6,(.05,.47,.52,.93),{**lying(0),**on_floor(),'thL':(0,1,0),'uR':(.75,-.66,.0),'elR':(1,0,-.2),'ebR':10,'twR':170},prop=None,armL='ik',rig='grip',gear=lambda g:(FM(g),longbar(g)),**LIE());last('barbell-single-arm-floor-press-tl1','Barbell Single-Arm Floor Press','f_bench','kettlebell-floor-press')
    def longbar(g):
        h=lambda i:g.grip('L',i)
        g.rod(lambda i:h(i)-Z*.96,lambda i:h(i)+Z*.96,.014)
        for s in(-1,1):g.rod(lambda i,s=s:h(i)+Z*s*.66,lambda i,s=s:h(i)+Z*s*.96,.025);g.move(0,.28,.28,RUBBER,lambda i,s=s:h(i)+Z*s*.70,lambda i,s=s:h(i)+Z*s*.73)
    def platep(g):
        for s in(-1,1):g.move(0,.20,.20,RUBBER,lambda i,s=s:g.mid(i)+X*s*.003,lambda i,s=s:g.mid(i)+X*s*.022)
    ex('Plate Svend Press','ch fd.6 tr.5',[dict(h=(-.150,-.10,.20)),dict(h=(-.150,-.06,.52))],3.4,REP,{**SW,'th':(0,1,.25),'el':(1,-.35,-.2)},arm='ik',rig='palm',gear=platep,camera=(.7,.22,1));last('plate-svend-press-tl1','Plate Svend Press','f_bench','machine-chest-press')
    # --- trunk
    def sb(s,e):
        b=s['base'];[b.pop(k+x,None) for k in('hd','el','u','eb','tw') for x in 'LR'];b.update(back_bar(0,0,.24),fw=.11);s.update(keys=[dict(side=0),dict(side=20,pside=2),dict(side=-20,pside=-2)],times=ALT);s['modes'].update(arm='bar',barf='back');e['seconds']=5.4
    derive('dumbbell-side-bend','barbell-side-bend-tl1','Barbell Side Bend',sb,prop='bar-light',held=None)
    PF=[dict(h=(-.150,-.20,.20),twist=0),dict(h=(-.150,-.15,.60),twist=0),dict(h=(-.150,-.15,.60),twist=-42,pturn=-14,look=4)]
    ex('Cable Pallof Press with Rotation','ob co.9 fd.3',PF,6.0,[(0,0),(.04,0),(.22,1),(.27,1),(.46,2),(.54,2),(.73,1),(.78,1),(.96,0),(1,0)],{**SW,'fw':.13,'drop':.03,'th':(0,1,0),'el':(.8,-1,-.2)},arm='ik',rig='grip',root='high',gear=side_cable(1.22),camera=(-.35,.24,1));last('cable-pallof-press-rotation-tl1','Cable Pallof Press with Rotation','m_core','cable-pallof-press')
    def kto(s,e):
        a,b=s['keys'];s.update(keys=[a,{**b,'twist':24,'bend':48},{**b,'twist':-24,'bend':48}],times=ALT);e['seconds']=5.6
    derive('kneeling-cable-crunch','cable-kneeling-oblique-crunch-tl1','Cable Kneeling Oblique Crunch',kto,'ob co.9')
    RH=dict(u=(.44,-.50,.86),el=(.5,-1,.2),eb=134,tw=96)
    back=lambda y,z:lambda g:ROPEP2(g,g.tower(z,y))
    def ROPEP2(g,p):g.cable(p,g.rope(p,.50))
    ex('Cable Seated Crunch','co ob.3',[dict(lean=-4,bend=-2),dict(lean=12,bend=46,nod=14)],3.0,REP,{**SEATB,**RH,'hip':(0,.53,-.30)},af='c',root='fix',rig='grip',gear=lambda g:(short_seat(g),back(2.1,-.95)(g)),camera=(1,.22,.55));last('cable-seated-crunch-tl1','Cable Seated Crunch','m_core','kneeling-cable-crunch')
    ex('Cable Standing Crunch','co ob.3',[dict(lean=2,bend=0,drop=.01),dict(lean=10,bend=46,nod=14,drop=.03)],3.0,REP,{'fw':.10,'fo':8,'kn':(.2,0,1),**RH},af='c',root='high',rig='grip',gear=back(2.25,-.85),camera=(1,.22,.55));last('cable-standing-crunch-tl1','Cable Standing Crunch','m_core','kneeling-cable-crunch')
    def crc(s,e):
        old=e['gear']
        def g_(g):
            old(g);f=lambda i:(g.at('ankleL',i)+g.at('ankleR',i))/2;p=g.tower(max(f(i)[2] for i in range(g.n))+.75,.24,back=1);g.cable(p,f)
            for k in 'LR':g.move(0,.115,.115,STRAP,lambda i,k=k:g.at('ankle'+k,i)+unit(g.at('knee'+k,i)-g.at('ankle'+k,i))*.03,lambda i,k=k:g.at('ankle'+k,i)+unit(g.at('knee'+k,i)-g.at('ankle'+k,i))*.085)
        e['gear']=g_
    derive('reverse-crunch','cable-reverse-crunch-tl1','Cable Reverse Crunch',crc)
    # Barbell twist, sitting: the bar in front at the height of the chest turns from side to side
    ex('Barbell Seated Twist','ob co.8 fd.3',[dict(twist=34,look=-10),dict(twist=-34,look=10)],3.6,[(0,0),(.05,0),(.46,1),(.55,1),(.96,0),(1,0)],{**SEATB,**back_bar(0,0,.25),'lean':2,'fw':.15},prop='bar-light',arm='bar',barf='back',root='fix',gear=bench_seat,camera=(.6,.26,1)) if 0 else None
def short_seat(g):
    """A short bench across, so that nothing stands behind the trunk."""
    c=g.pad(('pelvis','thigh'),UP_,(.90,.34,.08),centre=g.at('hips')*V(0,1,1)+V(0,0,.05));[(g.beam([s*.32,.03,c[2]],[s*.32,c[1]-.07,c[2]],.05),g.box([s*.32,.025,c[2]],[.06,.05,.46])) for s in(-1,1)]
