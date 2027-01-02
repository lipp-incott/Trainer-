"""New movements for the owner's priority list, P3, second part (D-056): kettlebells and dumbbells, lifted explosively or held."""
import copy
import numpy as np
import lib
from lib import *                                                # noqa: F401,F403
from gear import FRAME,STEEL,PAD,DARK,RUBBER,WOOD
from sets.a_squat import touch_box,UP_
from sets.b_lunge import HANG
from sets.h_press import KBO,REST,NEU
from sets.d_hinge import carry
from sets.n_power import seq,KR,KS,OA,DS,CAM
from moves_p3a import tools
OHK=dict(h=(.0,.63,.0),el=(1,-.4,.3),th=(-.9,0,-.45),sh=(-.004,.03,0))
def L_(k):return {(n+'L' if n in('h','el','th','sh','u','eb','tw') else n):v for n,v in k.items()}
def one(steps):return [(t,L_(k)) for t,k in steps]
ONE=dict(armL='ik',rig='grip',prop='kettlebell-rack',held='L',load=.15,root='bal',fast=True,camera=(-.75,.20,1))
KB1=dict(fw=.125,fo=16,kn=(.3,0,1),th=(-.8,0,.5),el=(.8,-.4,-.4),**REST);KB1={**{(k+'L' if k in('th','el') else k):v for k,v in KB1.items()}}
# one bell: between the legs, up along the body, in front of the shoulder
SWG=dict(drop=.055,lean=56,h=(-.155,-.50,-.28),nod=-14);FLR=dict(drop=.165,lean=52,h=(-.150,-.60,.03),nod=-12);HNG=dict(drop=.045,lean=40,h=(-.140,-.585,.06),nod=-8)
EXT=dict(drop=-.010,lean=-3,fp=14,h=(-.07,-.30,.24),el=(.8,-.3,-.6),sh=(0,.045,0));STD=dict(drop=.01,lean=8,h=(-.10,-.58,.18))
def R(d=.004,**m):return dict(drop=d,lean=0,**KR,**m)
def add(O):
    last,derive=tools(O)
    M='g h.8 tp.7 fd.6 q.6 bi.4 co.5'
    def kb(motion,name,like,m,st,sec,quick=(),two=False,base={},mist=None,**k):
        o={**ONE,**(dict(held='LR',camera=CAM) if two else {}),**k}
        if two:o.pop('armL');o['arm']='ik'
        seq(name,m,st if two else one(st),sec,{**(KS if two else KB1),**base},quick=quick,**o);return last(motion,name,like,mist)
    DB1='dumbbell-single-arm-clean-and-press';KP='kettlebell-push-press';KC='double-kettlebell-clean-and-press'
    # one-arm cleans: from the floor, and from the hang
    for n,mo,a in(('Kettlebell Single-Arm Clean','kettlebell-single-arm-clean-tl1',FLR),('Kettlebell Hang Clean','kettlebell-hang-clean-tl1',HNG)):
        kb(mo,n,'n_power',M,[(0,a),(.06,a),(.22,{**STD,'drop':.02}),(.32,EXT),(.44,R(.045)),(.56,R()),(.70,R()),(.84,{**STD,'h':(-.05,-.50,.24)})],3.2,quick=[(.22,.44)],mist=DB1)
    # both arms: two bells at once; one bell while the other hangs
    F2={**SWG,'h':(-.10,-.50,-.30)};S2=dict(drop=.01,lean=8,h=(-.04,-.58,.20));E2=dict(drop=.0,lean=-2,h=(.0,-.28,.28),el=(.7,-.6,-.5))
    Z2=dict(drop=.165,lean=50,h=(-.060,-.615,.05),nod=-12)
    kb('double-kettlebell-clean-tl1','Double Kettlebell Clean','n_power',M,[(0,Z2),(.07,Z2),(.24,S2),(.33,E2),(.45,dict(drop=.04,lean=1,**KR)),(.57,R()),(.70,R()),(.85,dict(drop=.03,lean=16,h=(-.03,-.54,.22)))],3.4,quick=[(.24,.45)],two=True,mist=KC)
    h2=(-.060,-.600,.06);L=lambda k:{(n+'L' if n in('h','el','th','sh') else n):v for n,v in k.items()};W=lambda k,**m:{**L(k),'hR':h2 if m.pop('low',0) else m.pop('hr'),**m}
    A=[(0,dict(drop=.055,lean=42,h=h2,nod=-9)),(.05,dict(drop=.055,lean=42,h=h2,nod=-9)),(.14,{**L({**S2,'h':(-.05,-.56,.17)}),'hR':(-.02,-.60,.12)}),(.19,{**L(E2),'hR':(.0,-.60,.09)}),(.26,{**L(R(.03)),'hR':(.0,-.60,.06)}),(.38,{**L(R()),'hR':(.0,-.60,.04)}),(.45,{**L({**S2,'h':(-.03,-.52,.22)}),'hR':(-.02,-.60,.12)})]
    kb('kettlebell-alternating-hang-clean-tl1','Kettlebell Alternating Hang Clean','n_power',M,A+[(t+.5,mirror(k)) for t,k in A],6.4,two=True,mist=KC)
    # presses and jerks
    PM='fd sd.7 tr.7 tp.4 co.5'
    a,b=KBO;ex('Kettlebell Alternating Press',PM,[a,{**a,**{k+'L':v for k,v in b.items()}},{**a,**{k+'R':v for k,v in b.items()}}],5.4,ALT,dict(fw=.085,fo=10,drop=.004,lean=0),prop='kettlebell-rack',held='LR',arm='ik',rig='overhead',load=.15);last('kettlebell-alternating-press-tl1','Kettlebell Alternating Press','h_press','two-arm-kettlebell-military-press')
    DIP=dict(drop=.055,lean=1,**KR);DRV=dict(drop=-.018,fp=20,lean=-2,h=(.04,.26,.20),el=(.9,-.8,.4),th=(-.8,.05,-.6));CT={**OHK,'drop':.065,'lean':4};UP_=dict(drop=.004,lean=0,**OHK)
    JK=[(0,R()),(.10,R()),(.21,DIP),(.30,DRV),(.39,CT),(.52,UP_),(.66,UP_),(.84,R(.02))]
    JM='fd sd.7 tr.7 q.7 g.6 co.5 ca.3'
    kb('double-kettlebell-jerk-tl1','Double Kettlebell Jerk','n_power',JM,JK,3.8,quick=[(.21,.39)],two=True,mist='push-jerk')
    kb('kettlebell-single-arm-jerk-tl1','Kettlebell Single-Arm Jerk','n_power',JM,JK,3.8,quick=[(.21,.39)],mist=DB1)
    kb('kettlebell-single-arm-push-press-tl1','Kettlebell Single-Arm Push Press','h_press',JM,[(0,R()),(.10,R()),(.22,{**DIP,'drop':.065}),(.32,DRV),(.46,UP_),(.64,UP_),(.86,R())],3.6,mist=KP)
    kb('kettlebell-single-arm-clean-and-jerk-tl1','Kettlebell Single-Arm Clean and Jerk','n_power',JM+' h.6',[(0,SWG),(.10,{**STD,'drop':.02}),(.17,EXT),(.24,R(.04)),(.33,R()),(.39,R()),(.45,DIP),(.50,DRV),(.55,CT),(.63,UP_),(.72,UP_),(.82,R()),(.91,{**STD,'h':(-.05,-.50,.24)})],5.6,quick=[(.10,.24),(.45,.55)],mist=DB1)
    # Arnold press with a kettlebell: the palm turns from facing in to facing forward
    ex('Kettlebell Arnold Press',PM,[L_(dict(h=(-.02,.03,.21),th=(.1,.1,-1),el=(.15,-1,.3))),L_(dict(h=(.05,.30,.16),th=(-.5,.05,-.85),el=(.7,-1,.4))),L_(OHK)],3.8,[(0,0),(.04,0),(.25,1),(.46,2),(.54,2),(.75,1),(.96,0),(1,0)],dict(fw=.085,fo=10,drop=.004,lean=0,**REST),**{**ONE,'root':'high','fast':False,'rig':'overhead'});last('kettlebell-arnold-press-tl1','Kettlebell Arnold Press','h_press','arnold-press')
    # snatches
    FLY=dict(drop=-.012,lean=-3,fp=16,h=(-.02,.0,.30),el=(.9,.0,-.5),th=(-.95,.1,-.1),sh=(0,.045,0));TRN=dict(drop=.02,lean=1,h=(.0,.42,.17),el=(1,-.1,.4),th=(-1,0,-.2))
    SNM='g h.8 sd.7 tp.7 fd.7 q.5 co.5'
    st=lambda s:[(0,s),(.14,STD if s is SWG else S2),(.235,{**FLY}),(.32,TRN),(.40,{**UP_,'drop':.03}),(.53,UP_),(.66,UP_),(.79,{**FLY,'drop':.0,'fp':0,'h':(-.02,.0,.38)}),(.90,{**STD,'h':(-.10,-.56,.26) if s is SWG else (-.04,-.56,.26)})]
    kb('kettlebell-single-arm-snatch-tl1','Kettlebell Single-Arm Snatch','n_power',SNM,st(SWG),3.6,quick=[(.14,.40)],mist='single-arm-dumbbell-snatch');kb('double-kettlebell-snatch-tl1','Double Kettlebell Snatch','n_power',SNM,st(F2),3.6,quick=[(.14,.40)],two=True,mist='single-arm-dumbbell-snatch')
    # one-arm swing
    OUT=dict(drop=.002,lean=-3,h=(-.155,-.06,.62));MID=dict(drop=.010,lean=10,h=(-.155,-.58,.22));BCK=dict(drop=.075,lean=64,h=(-.155,-.42,-.42),nod=-16)
    kb('kettlebell-single-arm-swing-tl1','Kettlebell Single-Arm Swing','d_hinge','g h.95 lb.6 co.6 fd.4 fa.5',[(0,{**BCK,'uR':(.5,-.9,-.35)}),(.24,MID),(.5,{**OUT,'uR':(.45,-1,.15)}),(.76,MID)],2.0,base=dict(thL=(-1,0,0),elL=(.8,-.6,-.2),fo=18,kn=(.4,0,1)),prop='kettlebell',load=.2,mist='kettlebell-swing')
    # overhead squat with one bell
    ex('Kettlebell Single-Arm Overhead Squat','q g.8 sd.6 fd.5 co.6 ad.4',[{**L_({**OHK}),'drop':.004,'lean':1},{**L_({**OHK,'h':(.03,.625,-.06)}),'drop':.225,'lean':24,'hip':(0,0,-.03),'uR':(.9,-.35,.4)}],4.0,LOWER,{**dict(fw=.125,fo=20,kn=(.45,0,1)),**REST},**{**ONE,'fast':False,'rig':'overhead'});last('kettlebell-single-arm-overhead-squat-tl1','Kettlebell Single-Arm Overhead Squat','a_squat','dumbbell-overhead-squat')
    # two bells in front of the shoulders: squat, and only hold them
    ex('Double Kettlebell Front Squat','q g.85 ad.5 co.5 ub.4',[dict(drop=.004,lean=0),dict(drop=.245,lean=20)],4.0,(.05,.44,.54,.93),{**KS,**KR,'fw':.115,'fo':20,'kn':(.45,0,1)},prop='kettlebell-rack',held='LR',arm='ik',rig='grip',root='bal',load=.3,camera=CAM);last('double-kettlebell-front-squat-tl1','Double Kettlebell Front Squat','a_squat','dumbbell-front-squat')
    ex('Kettlebell Rack Hold','co ub.6 fd.5 bi.4 g.3',[dict(drop=.004,lean=-1),dict(drop=.006,lean=0,sh=(0,.006,0))],4.0,HOLD,{**KS,**KR,'fw':.09},prop='kettlebell-rack',held='LR',arm='ik',rig='grip',root='bal',load=.2,camera=CAM);last('kettlebell-rack-hold-tl1','Kettlebell Rack Hold','i_raise','overhead-hold-with-load')
    # pistol squat with a bell held in front of the chest
    def pistol(s,e):
        for k in s['keys']:[k.pop(x,None) for x in('u','el','eb','tw')]
        s['base'].update(GOBLET);s['modes'].update(arm='ik',af='c');s['keys'][1].update(lean=38)
    derive('pistol-squat','kettlebell-pistol-squat-tl1','Kettlebell Pistol Squat',pistol,prop='goblet-kettlebell',rig='grip')
    # one-legged deadlift: the bell on the side of the standing leg (the right one)
    def leg1(s,e):
        for k in s['keys']:
            for n in('uL','elL','ebL','twL'):k.pop(n,None)
        s['base'].update(uL=(.45,-1,.10),elL=(.4,0,-1),ebL=12,twL=80)
    derive('single-leg-dumbbell-romanian-deadlift','kettlebell-single-leg-deadlift-tl1','Kettlebell Single-Leg Deadlift',leg1,prop='kettlebell',held='R')
    # sumo high pull: both hands on one bell, from the floor to the height of the chest
    SU=dict(fw=.16,fo=30,kn=(.6,0,1),th=(-1,0,0),el=(1,.2,-.3))
    seq('Kettlebell Sumo High Pull','g tp.9 sd.8 q.7 ad.6 h.5 ub.5',[(0,dict(drop=.19,lean=40,h=(-.135,-.63,.06),el=(.8,-.5,-.3),nod=-10)),(.07,dict(drop=.19,lean=40,h=(-.135,-.63,.06),el=(.8,-.5,-.3),nod=-10)),(.30,dict(drop=.01,lean=2,h=(-.135,-.50,.14),el=(1,-.1,-.3))),(.42,dict(drop=-.004,fp=8,lean=-2,h=(-.135,-.17,.23),el=(1,.30,-.25),sh=(0,.04,0))),(.52,dict(drop=.002,lean=-1,h=(-.135,-.16,.23),el=(1,.30,-.25),sh=(0,.035,0))),(.70,dict(drop=.01,lean=2,h=(-.135,-.56,.12),el=(.9,-.4,-.3)))],3.2,SU,prop='swing-bell-R',held='R',arm='ik',rig='grip',load=.25,root='bal');last('kettlebell-sumo-high-pull-tl1','Kettlebell Sumo High Pull','n_power','snatch-grip-high-pull')
    derive('dumbbell-tibialis-raise','kettlebell-tibialis-raise-tl1','Kettlebell Tibialis Raise',lambda s,e:e.update(gear=toebells))
    # standing triceps extension behind the head, the bell held by its handle with both hands
    ex('Kettlebell Overhead Triceps Extension','tr',[dict(h=(-.135,.22,-.25)),dict(h=(-.135,.46,-.25)),dict(h=(-.135,.62,.0)),dict(h=(-.135,.46,-.25))],3.2,[0,.24,.5,.76],dict(fw=.085,fo=10,drop=.012,lean=-2,th=(-1,0,0),el=(.45,.5,1)),flow=True,prop='goblet-kettlebell',arm='ik',rig='overhead',root='high',camera=(1,.24,.5));last('kettlebell-overhead-triceps-extension-tl1','Kettlebell Overhead Triceps Extension','j_arms','dumbbell-seated-overhead-tricep-extension')
    # floor press with one bell
    def fp1(s,e):
        for k in s['keys']:
            for n in('h','el','th','sh'):
                if n in k:k[n+'L']=k.pop(n)
        b=s['base']
        for n in('h','el','th','sh'):
            if n in b:b[n+'L']=b.pop(n)
        b.update(uR=(.75,-.66,.0),elR=(1,0,-.2),ebR=10,twR=170);s['modes'].pop('arm',None);s['modes'].update(armL='ik',armR='fk')
    derive('kettlebell-floor-press','kettlebell-single-arm-floor-press-tl1','Kettlebell Single-Arm Floor Press',fp1,held='L')
    # double windmill: one bell overhead, the other goes down along the front leg
    derive('kettlebell-windmill','double-kettlebell-windmill-tl1','Double Kettlebell Windmill',lambda s,e:None,held='LR')
    # dumbbell clean with both arms
    DZ=dict(drop=.155,lean=52,h=(.030,-.56,.06),nod=-12);DRK=dict(h=(.06,.07,.205),el=(.5,-1,.4),th=(-.6,0,-.8))
    seq('Dumbbell Clean','g h.8 q.7 tp.8 fd.5 bi.5 ca.4',[(0,DZ),(.07,DZ),(.25,dict(drop=.045,lean=14,h=(.03,-.56,.12))),(.33,dict(drop=-.020,lean=-4,fp=22,h=(.03,-.32,.20),el=(1,.6,-.1),sh=(0,.05,0))),(.43,dict(drop=.075,lean=6,**DRK)),(.56,dict(drop=.004,lean=0,**DRK)),(.70,dict(drop=.004,lean=0,**DRK)),(.85,dict(drop=.03,lean=14,h=(.03,-.54,.16)))],3.4,dict(fw=.100,fo=14,kn=(.3,0,1),th=(-1,0,.3),el=(.9,0,-.5)),arm='ik',rig='grip',prop='dumbbell',held='LR',load=.2,root='bal',fast=True,quick=[(.25,.43)]);last('dumbbell-clean-tl1','Dumbbell Clean','n_power','dumbbell-single-arm-clean-and-press')
    # Dumbbells by the side, sit back to a bench
    derive('dumbbell-squat','dumbbell-box-squat-tl1','Dumbbell Squat to a Bench',lambda s,e:(s['keys'][1].update(drop=.222,lean=40,hip=(0,0,-.03)),s.update(times=rep((.05,.46,.56,.93))),e.update(gear=touch_box,seconds=4.4)))
    # Vertical swing: one dumbbell held with both hands by one end, from between the legs to above the head, with a small jump
    seq('Dumbbell Vertical Swing','g h.8 q.7 fd.7 sd.5 ca.6 co.5',[(0,dict(drop=.10,lean=58,h=(-.135,-.50,-.28),nod=-14)),(.24,dict(drop=.02,lean=10,h=(-.135,-.58,.24))),(.40,dict(drop=-.024,fp=26,lean=-3,h=(-.135,.0,.60))),(.52,dict(drop=-.10/1.82-.05,fy=.10,fp=34,lean=-2,h=(-.135,.42,.44))),(.62,dict(drop=.03,lean=4,fp=6,h=(-.135,.30,.52))),(.78,dict(drop=.03,lean=14,h=(-.135,-.54,.30)))],2.6,dict(fw=.14,fo=18,kn=(.4,0,1),th=(-1,0,0),el=(.8,-.6,-.2)),arm='ik',rig='grip',prop='goblet-dumbbell',load=.2,root='bal',fast=True,camera=(1,.2,.6));last('dumbbell-vertical-swing-tl1','Dumbbell Vertical Swing','n_power','kettlebell-swing')
    # Overhead carry: walk with both dumbbells above the head
    carry('Dumbbell Overhead Carry','fd sd.8 tr.6 co.7 tp.7 ca.4',dict(u=(.10,1,.02),el=(1,0,-.4),eb=5,tw=175,sh=(0,.02,0)),prop='dumbbell',held='LR');last('dumbbell-overhead-carry-tl1','Dumbbell Overhead Carry','d_hinge')
    # Figure 8: round one leg, between the legs into the other hand, round the other leg
    P=lambda x,y,z:(x,y,z)
    N_=(.16,-.52,-.02)
    F=[(0,dict(hL=(-.15,-.60,.02),hR=(-.17,-.60,-.20),twist=-6)),(.10,dict(hR=(-.02,-.60,-.25),hL=(.06,-.55,.10),twist=-12)),(.22,dict(hR=(.17,-.57,-.02),hL=(.10,-.54,.10),twist=-10)),(.34,dict(hR=(.05,-.58,.22),hL=(.06,-.55,-.05),twist=-2)),(.44,dict(hR=(-.10,-.60,.12),hL=(-.12,-.60,-.18),twist=4))]
    seq('Kettlebell Figure 8','co ob.7 h.7 g.6 fa.5 ub.4',F+[(t+.5,mirror(k)) for t,k in F],3.2,dict(fw=.185,fo=18,kn=(.3,0,1),drop=.120,lean=62,nod=-14,th=(-.6,0,.8),el=(.7,-.5,-.4)),arm='ik',rig='grip',root='bal',fast=True,gear=passed,camera=(.6,.22,1));last('kettlebell-figure-8-tl1','Kettlebell Figure 8','d_hinge','kettlebell-sumo-deadlift')
    # Circus bell: a thick dumbbell, cleaned with both hands to one shoulder, then pressed with one
    B2=dict(hL=(-.14,-.60,.09),hR=(-.20,-.60,.13));CB0=dict(drop=.20,lean=52,nod=-12,**B2);RKC=dict(hL=(-.02,.06,.20),elL=(.4,-1,.4),thL=(-.7,0,-.7))
    FREE=dict(hR=(.10,-.40,.20),elR=(.6,-.3,-1),thR=(0,0,1))
    seq('Circus Bell Clean and Press','fd g.8 tr.8 sd.7 q.7 tp.6 co.6',[(0,CB0),(.06,CB0),(.19,dict(drop=.03,lean=12,hL=(-.14,-.54,.15),hR=(-.20,-.54,.19))),(.28,dict(drop=-.01,lean=-4,fp=12,hL=(-.10,-.22,.26),hR=(-.20,-.24,.30),elL=(1,.2,-.2),elR=(1,-.2,-.2))),(.36,dict(drop=.04,lean=-4,**RKC,hR=(-.20,-.02,.32),elR=(.8,-1,.2))),(.45,dict(drop=.004,lean=-3,**RKC,**FREE)),(.50,dict(drop=.045,lean=-1,**RKC,**FREE)),(.56,dict(drop=-.012,fp=14,lean=-2,hL=(.02,.28,.16),elL=(.9,-.7,.4),thL=(-.9,0,-.4),hR=(.26,-.30,.12),elR=(.6,-.3,-1),thR=(0,0,1))),(.64,dict(drop=.004,lean=0,hL=(.0,.62,.0),elL=(1,-.4,.3),thL=(-1,0,-.2),hR=(.30,-.34,.06),elR=(.6,-.3,-1),thR=(0,0,1))),(.72,dict(drop=.004,lean=0,hL=(.0,.62,.0),elL=(1,-.4,.3),thL=(-1,0,-.2),hR=(.30,-.34,.06),elR=(.6,-.3,-1),thR=(0,0,1))),(.82,dict(drop=.02,lean=-3,**RKC,hR=(-.20,-.02,.32),elR=(.8,-1,.2))),(.91,dict(drop=.06,lean=18,hL=(-.14,-.46,.20),hR=(-.20,-.46,.24)))],5.4,dict(fw=.13,fo=18,kn=(.4,0,1),th=(-1,0,0),el=(.8,-.5,-.3)),arm='ik',rig='grip',root='bal',fast=True,gear=circus,camera=(-.75,.2,1));last('circus-bell-clean-and-press-tl1','Circus Bell Clean and Press','n_power','dumbbell-single-arm-clean-and-press')
def bell(g,at,ax,down,r=.098):
    """A kettlebell hanging from at(i), its handle along ax(i), the ball in direction down(i)."""
    a=lambda i:unit(ax(i)-down(i)*(ax(i)@down(i)));q=lambda i,x,y:at(i)+a(i)*x+down(i)*y
    g.rod(lambda i:q(i,-.055,0),lambda i:q(i,.055,0),.015)
    for s in(-1,1):g.rod(lambda i,s=s:q(i,s*.055,0),lambda i,s=s:q(i,s*.062,.075),.014)
    g.move(2,2*r,2*r,0x23272E,lambda i:q(i,0,.155-r),lambda i:q(i,0,.155+r));g.move(0,.11,.11,0x23272E,lambda i:q(i,0,.155+r*.80),lambda i:q(i,0,.155+r*.96))
def toebells(g):
    """Two light bells whose handles sit on the tops of the feet."""
    c=g.pad(('pelvis','thigh'),UP_,(.36,.9,.08),centre=g.at('hips')*V(0,1,1)-V(0,0,.16));g.feet(c,c[2]-.3,c[2]+.28)
    for k in 'LR':
        j=g.J.index('foot'+k);F=lambda i,j=j:g.M[i][j][:,:3];T=g.lay(lambda i,k=k:g.at('ankle'+k,i)+F(i)@V(0,-.02,.115),lambda i:F(i)@Y,('foot'+k,),.05,.014,axis=X);bell(g,T,lambda i:X,lambda i:-Y,.075)
def passed(g):
    """One bell, in the right hand in the first half, in the left hand in the second; it changes hands between the legs."""
    n=g.n-1;w=.035
    def at(i):
        t=i/n;r,l=g.grip('R',i),g.grip('L',i);d=lambda a:min(abs(t-a),1-abs(t-a))
        for c,a,b in((0,l,r),(.5,r,l)):
            s=(t-c+.5)%1-.5
            if abs(s)<w:u=(s/w+1)/2;return a+(b-a)*u*u*(3-2*u)
        return r if t<.5 else l
    def ax(i):
        t=i/n;r,l=g.across('R',i),g.across('L',i);r=r*np.sign(r@Z or 1);l=l*np.sign(l@Z or 1);s=lambda c:(t-c+.5)%1-.5
        for c,a,b in((0,l,r),(.5,r,l)):
            if abs(s(c))<w:u=(s(c)/w+1)/2;return unit(a+(b-a)*u)
        return r if t<.5 else l
    bell(g,at,ax,lambda i:-Y)
def circus(g):
    """An oversized dumbbell in the left hand; the right hand helps on the handle."""
    a=lambda i:unit(g.across('L',i));h=lambda i:g.grip('L',i);g.rod(lambda i:h(i)-a(i)*.09,lambda i:h(i)+a(i)*.09,.026,STEEL)
    for s in(-1,1):g.move(2,.25,.25,0x2B3038,lambda i,s=s:h(i)+a(i)*s*.075,lambda i,s=s:h(i)+a(i)*s*.325)
