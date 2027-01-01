"""New movements for the owner's priority list, P3, fourth part (D-056): Smith machine, racks, landmine, levers, calves and strongman."""
import copy
import numpy as np
import lib
from lib import *                                                # noqa: F401,F403
from gear import FRAME,STEEL,PAD,DARK,RUBBER,WOOD,BAND,STRAP,BLUE
from sets.a_squat import UP_,SIDES_,smith,touch_box
from sets.b_lunge import fwd,back,STEP
from sets.d_hinge import stride,SUMO,stand_on
from sets.e_glutes import calf,SIT,block,EDGE
from sets.f_bench import bar_press,smith_press,over as over_
from sets.i_raise import SW,SEATB,bench_seat,UA,UB,landmine
from sets.m_core import floor,LEGF
from sets.n_power import seq,OL,CB,CM
from sets.k_rows import OV
from moves_p3a import tools
def discs(g,at,out,w=.045,d=.45,color=RUBBER):
    """A weight plate beside the point at(i), on both sides."""
    for s in(-1,1):g.move(0,d,d,color,lambda i,s=s:at(i)+X*s*out,lambda i,s=s:at(i)+X*s*(out+w))
def turned(g):
    """The Smith machine used from its other side: on its slanted rails the bar moves away from the body on the way up."""
    from gym import Piece
    low,high=V(0,.294,.320),V(0,2.033,.106);P=Piece('smith-machine',turn=180);c=g.bars[0];at=lambda y:P.R@(low+(high-low)*(y-low[1])/(high[1]-low[1]));g.place(P.put((c-at(c[1]))*V(1,0,1)),height=lambda i:(g.bars[i][1]-low[1])/(high[1]-low[1]))
def rail_at(g,f,turn=0):
    """The Smith machine around a bar that the hands do not hold: f(i) is the middle of the bar."""
    from gym import Piece
    low,high=V(0,.294,.320),V(0,2.033,.106);P=Piece('smith-machine',turn=turn);c=f(0);at=lambda y:P.R@(low+(high-low)*(y-low[1])/(high[1]-low[1]));g.place(P.put((c-at(c[1]))*V(1,0,1)),height=lambda i:(f(i)[1]-low[1])/(high[1]-low[1]))
    b0=at(c[1]);F=lambda i:f(i)*V(0,1,0)+(c+(at(f(i)[1])-b0))*V(0,0,1);g.rod(lambda i:F(i)-X*1.0,lambda i:F(i)+X*1.0,.014);discs(g,F,.80)
def add(O):
    last,derive=tools(O)
    # ------------------------------------------------ Smith machine
    SMB=dict(prop='bar-heavy',gear=smith);SMT=dict(prop='bar-heavy',gear=turned)
    ex('Smith Machine Upright Row','sd tp.9 fd.5 bi.3',[dict(bar=(-.645,.150),el=(1,.35,-.2)),dict(bar=(-.05,.223),el=(1,.75,-.15))],3.2,REP,{**SW,'gw':.155,'th':OV,'pin':(0,0,0)},arm='bar',barf='sh',root='high',camera=(.5,.22,1),**SMT);last('smith-machine-upright-row-tl1','Smith Machine Upright Row','i_raise','barbell-upright-row')
    ex('Smith Machine Single-Arm Upright Row','sd tp.9 fd.5 bi.3',[dict(hL=(.02,-.640,.150),elL=(1,.35,-.2)),dict(hL=(.02,-.05,.223),elL=(1,.75,-.15))],3.2,REP,{**SW,'th':(-1,0,0),'uR':(.22,-1,.02),'elR':(.3,0,-1),'ebR':14,'twR':80},armL='ik',root='high',rig='grip',gear=lambda g:rail_at(g,lambda i:g.grip('L',i)*V(0,1,1),180),camera=(-.45,.22,1));last('smith-machine-single-arm-upright-row-tl1','Smith Machine Single-Arm Upright Row','i_raise','barbell-upright-row')
    derive('barbell-stiff-leg-deadlifts','smith-machine-stiff-leg-deadlift-tl1','Smith Machine Stiff-Leg Deadlift',lambda s,e:(s['keys'][1].update(lean=76,drop=.018),s['keys'][1].pop('bz',None)),gear=smith)
    ex('Smith Machine Pistol Squat','q g.9 ad.4 hf.4 co.4',[dict(drop=.006,lean=2,hf=24,kb=10),dict(drop=.250,lean=22,hf=80,kb=4,ap=-8)],4.4,LOWER,{'fwR':.02,'foR':4,'knR':(.05,0,1),'fzR':.13,**back_bar(),'pin':(0,0,-.02)},legL='fk',lf='w',root='balx',arm='bar',barf='back',zpin='hands',camera=(1,.22,.7),**SMB);last('smith-machine-pistol-squat-tl1','Smith Machine Pistol Squat','b_lunge','pistol-squat')
    def heels(g):z=g.at('ankleL')[2];h=.10*g.S;g.box([0,h/2,z-.085],[.46,h,.17],DARK,.01);smith(g)
    ex('Smith Machine Reverse Calf Raise','ti',[dict(fp=14),dict(fp=-24)],2.8,(.05,.40,.52,.93),{**EDGE,**back_bar(),'fy':.10,'drop':-.1/1.82+.006},root='high',arm='bar',barf='back',camera=(1,.2,.55),prop='bar-heavy',gear=heels);last('smith-machine-reverse-calf-raise-tl1','Smith Machine Reverse Calf Raise','e_glutes','tibialis-raise')
    # on the back, the soles under the bar
    SO=lambda g:lambda i:(g.sole('L',i,.016,.02)+g.sole('R',i,.016,.02))/2*V(0,1,1)
    floor('Smith Machine Leg Press','q g.85 ad.4 h.35',[dict(hf=238,kb=120,ap=-20),dict(hf=186,kb=12,ap=2)],3.8,(.05,.44,.52,.93),{'ha':5,'u':(.34,-1,-.12),'el':(1,0,0),'eb':8,'tw':172,'nod':4},gear=lambda g:(g.mat(-1.05,.55),rail_at(g,SO(g))),rig='palm-flat',**LEGF);last('smith-machine-leg-press-tl1','Smith Machine Leg Press','c_legs','machine-leg-press')
    def hipb(g):
        g.flat_bench(1.22,.16,('chest',),.30);rail_at(g,SO(g))
    ex('Smith Machine Hip Raise','co hf.5',[dict(hf=180,kb=5,lean=-90,bend=0),dict(hf=180,kb=5,lean=-140,bend=58,pin=(0,.555,-.98))],3.0,REP,{'ha':4,'ap':2,'pin':(0,.50,-.95),'h':(.165,.44,-1.35),'th':(0,0,1),'el':(1,.4,.2)},root='pin',at='back',axes=(0,1,1),arm='ik',hand='w',leg='fk',lf='w',rig='grip',gear=hipb,camera=(1,.22,.5));last('smith-machine-hip-raise-tl1','Smith Machine Hip Raise','m_core','reverse-crunch')
    smith_press('Smith Machine Incline Shoulder Raise','fd ch.4 tp.4',50,y=.02,gw=.18);e=last('smith-machine-incline-shoulder-raise-tl1','Smith Machine Incline Shoulder Raise','i_raise','dumbbell-shrug');k=e['spec']['keys'];a,b=copy.deepcopy(k[0]),copy.deepcopy(k[0]);y,l=a['bar'][:2];a.update(bar=(y,l-.012),sh=(0,-.004,-.014));b.update(bar=(y,l+.042),sh=(0,.012,.050));e['spec'].update(keys=[a,b],times=rep(REP));e['seconds']=2.8
    # ------------------------------------------------ rack and bench
    def board(g):
        j=int(np.argmin(g.bars[:,1]));b=g.bars[j];g.fix(1,.14,.24,WOOD,b*V(0,1,1)-V(0,.016+.058,0),b*V(0,1,1)-V(0,.016,0));g.bench(True)
    bar_press('Barbell Board Press','tr ch.8 fd.6',gw=.175,keys=[dict(bar=over_(0,.03,.62),el=(1,-.6,-.2)),dict(bar=(-.155,-.064),el=(.6,-.8,-.45))],gear=board,sec=3.8);e=last('barbell-board-press-tl1','Barbell Board Press','f_bench','barbell-close-grip-bench-press');e['spec']['times']=rep((.05,.44,.56,.93))
    def pins(w=.50,half=.34,post=.36):
        def g_(g):
            j=int(np.argmin(g.bars[:,1]));y,z=g.bars[j][1]-.034,g.bars[j][2]
            for s in(-1,1):
                g.tube([s*w,y,z-half],[s*w,y,z+half],.018)
                for t in(-1,1):g.beam([s*w,0,z+t*half],[s*w,2.15,z+t*half],.06)
                g.beam([s*w,.03,z-half],[s*w,.03,z+half],.06)
            for t in(-1,1):g.beam([-w,2.12,z+t*half],[w,2.12,z+t*half],.06)
        return g_
    bar_press('Barbell Pin Press','ch tr.9 fd.6',keys=[dict(bar=(-.13,.10),el=(.85,-.6,-.45)),dict(bar=over_(0,.03,.62),el=(1,-.6,-.2))],gear=lambda g:(g.bench(False),pins(.62,.50)(g)),sec=3.8);e=last('barbell-pin-press-tl1','Barbell Pin Press','f_bench','barbell-bench-press');e['spec']['times']=[(0,0),(.16,0),(.46,1),(.54,1),(.92,0),(1,0)]
    def rb(s,e):
        old=e['gear']
        def g_(g):
            old(g);z=g.bars[0][2]
            for s_ in(-1,1):g.box([s_*.34,.02,z],[.10,.04,.16],DARK);[g.stretch(V(s_*.34,.04,z+t*.05),lambda i,s_=s_:g.bars[i]*V(0,1,1)+V(s_*.34,0,0),.022) for t in(-1,1)]
        e['gear']=g_
    derive('barbell-rack-pull','barbell-banded-rack-pull-tl1','Barbell Banded Rack Pull',rb)
    derive('good-mornings','barbell-stiff-leg-good-morning-tl1','Barbell Stiff-Leg Good Morning',lambda s,e:s['keys'][1].update(drop=.014,lean=64),'h g.7 lb.9 ub.3')
    def offp(s,e):
        a,b=s['keys'];s.update(keys=[{**b,'lean':72,'drop':.05},a],times=[(0,0),(.14,0),(.46,1),(.54,1),(.92,0),(1,0)])
    derive('good-mornings','barbell-pin-good-morning-tl1','Barbell Good Morning off Pins',offp,gear=pins(.50,.40))
    def boxseat(g):c=g.pad(('pelvis','thigh'),UP_,(.50,.38,.06),centre=g.at('hips')*V(0,1,1)+V(0,0,.02));g.box([0,(c[1]-.06)/2,c[2]],[.46,c[1]-.06,.34],0xC9A67B,.015)
    ex('Barbell Seated Good Morning','lb g.7 h.6 ub.4',[dict(lean=2),dict(lean=52,nod=-8)],4.0,LOWER,{**SEATB,**back_bar(),'hip':(0,.53,-.30),'fw':.17,'fo':22,'kn':(.55,.5,1)},prop='bar',arm='bar',barf='back',root='fix',gear=boxseat,camera=(1,.22,.7));last('barbell-seated-good-morning-tl1','Barbell Seated Good Morning','d_hinge','good-mornings')
    ex('Barbell Seated Twist','ob co.8 lb.3',[dict(twist=36,look=-8),dict(twist=-36,look=8)],3.8,[(0,0),(.06,0),(.46,1),(.56,1),(.96,0),(1,0)],{**SEATB,**back_bar(),'hip':(0,.53,-.30),'fw':.16,'fo':16,'lean':2},prop='bar-light',arm='bar',barf='back',root='fix',gear=boxseat,camera=(.7,.3,1));last('barbell-seated-twist-tl1','Barbell Seated Twist','m_core','dumbbell-russian-twist')
    # both dumbbells from one hip to the other, the trunk turns, the arms stay straight
    hi=dict(h=(-.085,-.40,.46),twist=0,drop=.03);A=dict(hL=(.03,-.55,.30),hR=(-.20,-.50,.36),twist=46,pturn=16,drop=.02);B=dict(hL=(-.20,-.50,.36),hR=(.03,-.55,.30),twist=-46,pturn=-16,drop=.02);HI={'hL':(-.085,-.36,.50),'hR':(-.085,-.36,.50),'twist':0,'pturn':0,'drop':.03}
    ex('Dumbbell Spell Caster','ob sd.6 fd.5 co.8',[A,HI,B,HI],3.6,[0,.25,.5,.75],{'fw':.20,'fo':22,'kn':(.45,0,1),'lean':6,'th':(-1,0,0),'el':(.7,-.3,-1)},flow=True,af='c',arm='ik',rig='grip',prop='dumbbell',held='LR',root='high',camera=(.3,.22,1));last('dumbbell-spell-caster-tl1','Dumbbell Spell Caster','m_core','cable-wood-chopper')
    def plate_mid(g):g.move(0,.34,.34,RUBBER,lambda i:g.mid(i)-V(0,.02,0),lambda i:g.mid(i)+V(0,.02,0))
    def pt(s,e):
        old=e['gear'];s['base'].update(hf=124,kb=40,h=(-.045,-.16,.37));e.update(prop=None,rig='grip',gear=lambda g:(old(g),plate_mid(g)))
        for k in s['keys']:k.pop('h',None)
    derive('bodyweight-russian-twist','plate-russian-twist-tl1','Plate Russian Twist',pt)
    # ------------------------------------------------ landmine: both hands on the end of the bar, from hip to hip
    hw=lambda x,y,z:dict(hL=(.035-x,y,z),hR=(x+.035,y,z))
    S_=dict(twist=-42,pturn=-38,drop=.035);M_=dict(twist=0,pturn=0,drop=.012)
    ex("Landmine Rotation",'ob co.9 fd.6 sd.5 g.4',[{**hw(.37,.97,.22),**S_,'fpL':20},{**hw(.24,1.27,.42),'twist':-15,'pturn':-10,'drop':.015},{**hw(0,1.41,.57),**M_},{**hw(-.24,1.27,.42),'twist':15,'pturn':10,'drop':.015},{**hw(-.37,.97,.22),'twist':42,'pturn':38,'drop':.035,'fpR':20},{**hw(-.24,1.27,.42),'twist':15,'pturn':10,'drop':.015},{**hw(0,1.41,.57),**M_},{**hw(.24,1.27,.42),'twist':-15,'pturn':-10,'drop':.015}],4.6,[0,.15,.25,.35,.5,.65,.75,.85],{'fw':.17,'fo':14,'kn':(.35,0,1),'th':(0,.84,-.55),'el':(.6,-1,-.1)},flow=True,arm='ik',hand='w',rig='grip',root='high',gear=landmine(z=1.50),camera=(.55,.24,1));last('landmine-rotation-tl1','Landmine Rotation','m_core','cable-wood-chopper')
    def jam(g):
        P=V(0,.06,1.95);e=lambda i,d:g.mid(i)+unit(g.mid(i)-P)*d
        g.rod(lambda i:P,lambda i:e(i,-.36),.014);g.rod(lambda i:e(i,-.36),lambda i:e(i,.05),.025);g.move(0,.34,.34,RUBBER,lambda i:e(i,-.34),lambda i:e(i,-.29));g.box([0,.03,1.97],[.34,.06,.30],DARK);g.rod(lambda i:g.mid(i)-X*.20,lambda i:g.mid(i)+X*.20,.015)
    seq('Landmine Linear Jammer','fd q.8 g.8 tr.8 ch.5 co.5',[(0,dict(drop=.17,lean=26,h=(.0,-.05,.20))),(.10,dict(drop=.17,lean=26,h=(.0,-.05,.20))),(.30,dict(drop=.0,lean=16,fp=16,h=(.0,.03,.30))),(.40,dict(drop=-.01,lean=18,fp=22,h=(-.03,.20,.57))),(.52,dict(drop=.002,lean=17,fp=8,h=(-.03,.19,.57))),(.78,dict(drop=.03,lean=17,h=(.0,-.02,.20)))],3.4,dict(fw=.10,fo=12,kn=(.3,0,1),th=(-1,.05,0),el=(.45,-1,-.1)),arm='ik',root='high',rig='grip',gear=jam,camera=(1,.22,.7),fast=True,quick=[(.10,.40)]);last('landmine-linear-jammer-tl1','Landmine Linear Jammer','n_power','landmine-press')
    # ------------------------------------------------ pulldown machine, the other grips
    def other(dx):
        def c_(s,e):
            m=s['modes'];hold,gear=m['hold'],e['gear']
            def h(k,sw,p):at,_=hold(k,sw,p);sd=-1 if k=='L' else 1;return at-V(sd*dx,.05,0),V(0,0,-1)
            def g_(g):gear(g);[g.handle(k,.07) for k in 'LR']
            m['hold']=h;e['gear']=g_
            for k,el in zip(s['keys'],((.5,-1,.3),(.35,-1,-.2))):k['el']=el
        return c_
    derive('machine-pulldown','machine-neutral-pulldown-tl1','Machine Neutral-Grip Pulldown',other(.04),'la ub.8 bi.7 rd.4 fa.4')
    derive('machine-pulldown','machine-close-pulldown-tl1','Machine Close-Grip Pulldown',other(.13),'la ub.8 bi.7 rd.4 fa.4')
    # ------------------------------------------------ plate-loaded levers: the handles of a frame that turns behind the lifter
    def levers(pz=-1.15,py=.34):
        def g_(g):
            h=lambda k:(lambda i:g.grip(k,i))
            for s,k in SIDES_:
                x=g.grip(k,0)[0];P=V(x,py,pz);H=h(k);E=lambda i,H=H,P=P:H(i)+unit((H(i)-P)*V(0,1,1))*.34+V(0,-.0,0)
                g.move(1,.05,.05,FRAME,lambda i,P=P:P,lambda i,H=H,s=s:H(i)+V(s*.07,0,-.16));g.move(1,.05,.05,FRAME,lambda i,H=H,s=s:H(i)+V(s*.07,0,-.16),lambda i,H=H,s=s:H(i)+V(s*.07,0,.42));g.rod(lambda i,H=H:H(i)-Z*.09,lambda i,H=H:H(i)+Z*.09,.015)
                [g.rod(lambda i,H=H,s=s,t=t:H(i)+V(s*.07,0,t),lambda i,H=H,t=t:H(i)+V(0,0,t),.012,FRAME) for t in(-.09,.09)];g.move(0,.44,.44,RUBBER,lambda i,H=H,s=s:H(i)+V(s*.13,0,.34),lambda i,H=H,s=s:H(i)+V(s*.19,0,.34));g.rod(lambda i,H=H,s=s:H(i)+V(s*.06,0,.34),lambda i,H=H,s=s:H(i)+V(s*.30,0,.34),.022)
                g.beam([x,0,pz],[x,py+.05,pz],.07)
            g.beam([-.45,.03,pz],[.45,.03,pz],.07);[g.box([s*.42,.025,pz+.3],[.07,.05,.9]) for s in(-1,1)]
        return g_
    derive('trap-bar-deadlift','machine-lever-deadlift-tl1','Machine Lever Deadlift',lambda s,e:None,prop=None,rig='grip',gear=levers())
    derive('trap-bar-shrug','machine-lever-shrug-tl1','Machine Lever Shrug',lambda s,e:None,prop=None,rig='grip',gear=levers(py=.9))
    # a frame around the lifter, the weight behind, the front end on the floor
    def rickshaw(drag=0):
        def g_(g):
            for s,k in SIDES_:
                H=lambda i,k=k:g.grip(k,i);O_=lambda i,H=H,s=s:H(i)+V(s*.08,0,0)
                lo=lambda i,O_=O_:V(O_(i)[0],.05,1.10);g.move(1,.05,.05,FRAME,lo,lambda i,O_=O_:O_(i)+V(0,0,.16));g.move(1,.05,.05,FRAME,lambda i,O_=O_:O_(i)+V(0,0,.16),lambda i,O_=O_:O_(i)+(O_(i)+V(0,0,.16)-V(O_(i)[0],.05,1.10))*V(0,.38,.0)+V(0,0,-.62));g.rod(lambda i,H=H:H(i)-Z*.09,lambda i,H=H:H(i)+Z*.09,.016)
                [g.rod(lambda i,H=H,s=s,t=t:H(i)+V(s*.08,0,t),lambda i,H=H,t=t:H(i)+V(0,0,t),.012,FRAME) for t in(-.09,.09)]
            B=lambda i:g.mid(i)*V(0,1,1)+(g.mid(i)*V(0,1,0)-V(0,.05,0))*.38+V(0,0,-.62);g.move(1,.05,.05,FRAME,lambda i:B(i)-X*.60,lambda i:B(i)+X*.60);discs(g,B,.52);discs(g,B,.57)
            g.move(1,.05,.05,FRAME,lambda i:V(-.5,.05,1.10),lambda i:V(.5,.05,1.10))
        return g_
    derive('trap-bar-deadlift','rickshaw-deadlift-tl1','Rickshaw Deadlift',lambda s,e:None,prop=None,rig='grip',gear=rickshaw())
    def rc(s,e):
        for k in s['keys']:k.update({a:v*.72 for a,v in k.items() if a in('fzR','fzL')})
        e['seconds']=e['seconds']*.85
    derive('trap-bar-carry','rickshaw-carry-tl1','Rickshaw Carry',rc,prop=None,rig='grip',gear=rickshaw())
    # ------------------------------------------------ calves
    calf('Barbell Calf Raise',base=back_bar(),prop='bar-heavy',arm='bar',barf='back',root='high');last('barbell-standing-calf-raise-tl1','Barbell Standing Calf Raise','e_glutes','smith-machine-calf-raise')
    calf('Dumbbell Calf Raise',base=HANG,prop='dumbbell',held='LR');last('dumbbell-standing-calf-raise-tl1','Dumbbell Standing Calf Raise','e_glutes','kettlebell-calf-raise')
    def under(g):
        g.box([0,.02,0],[.001,.001,.001])
        for s,k in SIDES_:
            b=lambda i,k=k:V(g.at('ankle'+k,i)[0],.008,g.b.ball[2]);g.stretch(b,lambda i,k=k:g.grip(k,i),.026)
        g.stretch(lambda i:V(g.at('ankleL',i)[0],.008,g.b.ball[2]),lambda i:V(g.at('ankleR',i)[0],.008,g.b.ball[2]),.05)
    calf('Band Calf Raise',base=dict(u=(.10,-1,.10),el=(.3,0,-1),eb=96,tw=90),h=.0,keys=[dict(fp=0,drop=-1.),dict(fp=34)],rig='grip',gear=None);e=last('band-calf-raise-tl1','Band Calf Raise','e_glutes','kettlebell-calf-raise');e['gear']=under
    bar_on=lambda g:(lambda i:g.limb('R',.78,.085,i,'thigh')*V(0,1,1))
    def seated_bar(g):
        g.pad(('pelvis','thigh'),UP_,(.34,1.0,.08),centre=g.at('hips')*V(0,1,1)-V(0,0,.3));h=g.at('hips');g.feet(V(0,h[1]-.13,h[2]),h[2]-.65,h[2]+.02);g.box([0,.06*g.S/2,g.b.ball[2]+.10],[.5,.06*g.S,.34],DARK);f=lambda i:g.mid(i)*V(0,1,1);g.rod(lambda i:f(i)-X*1.05,lambda i:f(i)+X*1.05,.014);g.rod(lambda i:f(i)-X*.14,lambda i:f(i)+X*.14,.035,PAD);discs(g,f,.72)
    ex('Barbell Seated Calf Raise','ca',[dict(fp=-16,h=(.20,.115,.33)),dict(fp=32,h=(.20,.222,.33))],2.8,(.05,.40,.52,.93),{**SIT,'th':(-1,0,0),'el':(.9,-.3,-.5),'lean':8},root='fix',ball=True,arm='ik',hand='hip',rig='grip',gear=seated_bar,camera=(1,.22,.6));last('barbell-seated-calf-raise-tl1','Barbell Seated Calf Raise','e_glutes','seated-calf-raise')
    def one(s,e):
        b=s['base'];b.update(fwR=.10,fzR=-.02,fpR=0,uR=(.30,-1,.10),elR=(.4,0,-1),ebR=20,twR=80);[b.pop(k,None) for k in('fp',)]
        for k in s['keys']:k['fpL']=k.pop('fp');k['hL']=k.pop('h')
        old=e['gear'];e['gear']=lambda g:(old(g),g.box([0,.06*g.S/2,g.b.ball[2]+.02],[.5,.06*g.S,.18],DARK));s['modes'].pop('arm',None);s['modes'].update(armL='ik')
    derive('seated-calf-raise','dumbbell-seated-single-leg-calf-raise-tl1','Dumbbell Seated Single-Leg Calf Raise',one,held='L',camera=(-1,.22,.6))
    # ------------------------------------------------ strongman
    FL=dict(drop=.235,lean=52,nod=-8);AX=dict(drop=.11,lean=40);TP=dict(drop=.004,lean=-2)
    def axle(s,e):
        s['base'].update(thL=(1,0,0),thR=(-1,0,0),twL=4);old=e.get('gear');e['gear']=lambda g:((old(g) if old else None),g.rod(lambda i:g.bars[i]*V(0,1,1)-X*.62,lambda i:g.bars[i]*V(0,1,1)+X*.62,.025))
    derive('barbell-clean-deadlift-tl1','axle-deadlift-tl1','Axle Deadlift',axle,like='barbell-deadlift')
    YB=back_bar()
    def yoke(g):
        b=lambda i:g.bars[i]*V(0,1,1)
        g.rod(lambda i:b(i)-X*.66,lambda i:b(i)+X*.66,.030,FRAME)
        for s in(-1,1):
            g.move(1,.06,.06,FRAME,lambda i,s=s:b(i)+V(s*.66,.32,0),lambda i,s=s:b(i)+V(s*.66,-b(0)[1]+.10,0));g.move(1,.06,.06,FRAME,lambda i,s=s:b(i)+V(s*.66,-b(0)[1]+.10,-.50),lambda i,s=s:b(i)+V(s*.66,-b(0)[1]+.10,.50))
            for t in(-.30,.30):g.move(0,.44,.44,RUBBER,lambda i,s=s,t=t:b(i)+V(s*.70,-b(0)[1]+.34,t),lambda i,s=s,t=t:b(i)+V(s*.80,-b(0)[1]+.34,t));g.rod(lambda i,s=s,t=t:b(i)+V(s*.66,-b(0)[1]+.10,t),lambda i,s=s,t=t:b(i)+V(s*.66,-b(0)[1]+.34,t),.02,FRAME)
        g.move(1,.06,.06,FRAME,lambda i:b(i)+V(-.66,.32,0),lambda i:b(i)+V(.66,.32,0))
    def small(K,q):
        for k in K:k.update({a:v*q for a,v in k.items() if a in('fzR','fzL')});
        return K
    ex('Yoke Walk','q g.8 co.9 ub.5 tp.5 ca.4',small(stride({}),.62),2.0,[0,.25,.5,.75],{'fw':.06,'fo':6,'kn':(.1,0,1),'lean':6,**YB},flow=True,root='high',lift=0,arm='bar',barf='back',rig='grip',gear=yoke,camera=(.7,.2,1));last('yoke-walk-tl1','Yoke Walk','d_hinge','trap-bar-carry')
    ZA=dict(u=(-.02,-1,.50),el=(.2,-1,.2),eb=118,tw=40)
    def wheel(g):
        c=lambda i:(g.at('elbowL',i)+g.at('elbowR',i))/2+V(0,.085,.045)
        g.rod(lambda i:c(i)+X*.34,lambda i:V(-.75,c(i)[1],c(i)[2]+.0),.028,FRAME);g.move(1,.07,.07,FRAME,lambda i:V(-.75,c(i)[1],c(i)[2]),lambda i:V(-2.3,.60,c(0)[2]));g.beam([-2.3,0,c(0)[2]],[-2.3,.72,c(0)[2]],.12);g.box([-2.3,.02,c(0)[2]],[.7,.04,.7],DARK)
        for t in(0,.06,.12):g.move(0,.44,.44,RUBBER,lambda i,t=t:V(-1.05-t,c(i)[1]*.90+.05,c(i)[2]),lambda i,t=t:V(-1.10-t,c(i)[1]*.90+.05,c(i)[2]))
    ex("Conan's Wheel",'co q.9 g.8 ub.7 bi.6 lb.6',small(stride(ZA),.62),2.0,[0,.25,.5,.75],{'fw':.06,'fo':6,'kn':(.1,0,1),'lean':-4},flow=True,root='high',lift=0,af='c',rig='grip',gear=wheel,camera=(.5,.24,1));last('conans-wheel-tl1',"Conan's Wheel",'d_hinge','trap-bar-carry')
    # a log with handles inside: two-part clean, then a press
    def log(g):
        m=lambda i:g.mid(i)
        for s,k in SIDES_:g.rod(lambda i,s=s:m(i)+X*s*.245,lambda i,s=s:m(i)+X*s*.70,.135,0x8A6B45);g.rod(lambda i,s=s:m(i)+X*s*.70,lambda i,s=s:m(i)+X*s*.98,.025);g.move(0,.40,.40,RUBBER,lambda i,s=s:m(i)+X*s*.74,lambda i,s=s:m(i)+X*s*.80)
        g.rod(lambda i:m(i)-X*.125,lambda i:m(i)+X*.125,.120,0x8A6B45);[g.move(1,.49,.012,0x8A6B45,lambda i,t=t:m(i)+V(0,t*.122-.006,0),lambda i,t=t:m(i)+V(0,t*.122+.006,0)) for t in(-1,1)]
    LG=dict(fw=.11,fo=14,kn=(.35,0,1),el=(.6,-.4,-1))
    F0=dict(th=(0,.1,1),drop=.235,lean=62,h=(-.0,-.60,.06),nod=-8);F1=dict(th=(0,.1,1),drop=.155,lean=50,h=(-.0,-.60,.05),nod=-6);LAP=dict(th=(0,.75,.65),drop=.19,lean=30,h=(-.0,-.38,.28));PULL=dict(th=(0,1,.0),drop=.03,lean=4,fp=10,h=(.0,-.25,.25),el=(1,.0,-.6));RK=dict(th=(0,.1,-1),drop=.006,lean=-8,h=(-.005,-.02,.235),el=(.35,-1,.25));DP=dict(th=(0,.1,-1),drop=.06,lean=-7,h=(-.005,-.02,.235),el=(.35,-1,.25));UPH=dict(th=(0,0,-1),drop=.0,lean=0,h=(-.005,.60,.03),el=(1,-.4,.2));MID=dict(th=(0,.1,-1),drop=-.005,lean=-6,fp=10,h=(-.005,.20,.21),el=(.7,-1,.2))
    seq('Log Clean and Press','fd q.9 g.9 tr.8 ub.7 lb.6 h.6 co.6',[(0,F0),(.05,F0),(.15,F1),(.22,LAP),(.28,LAP),(.36,PULL),(.43,{**RK,'drop':.03}),(.50,RK),(.56,DP),(.62,MID),(.70,UPH),(.77,UPH),(.84,RK),(.91,{**LAP,'drop':.10,'lean':20})],6.4,LG,arm='ik',root='bal',rig='grip',far=.95,gear=log,camera=(1,.2,.62),fast=True,quick=[(.56,.70)]);last('log-clean-and-press-tl1','Log Clean and Press','n_power','dumbbell-clean-and-press')
    # a stone: hugged from the floor to the lap, then to a platform at chest height
    R=.215
    def stone(g):
        c=lambda i:g.mid(i)+V(0,.06,0);g.move(2,2*R,2*R,0x8C8F92,lambda i:c(i)-V(0,R,0),lambda i:c(i)+V(0,R,0));g.box([0,.41,.84],[.60,.82,.44],0x5B4A36,.02)
    ST=dict(fw=.15,fo=16,kn=(.45,0,1),th=(-.15,-.2,1),el=(1,-.1,-.5))
    S0=dict(drop=.245,lean=72,h=(.02,-.47,.16),nod=-4);S1=dict(drop=.14,lean=62,h=(.02,-.45,.18));S2=dict(drop=.235,lean=34,bend=18,h=(.02,-.33,.28));S3=dict(drop=.05,lean=8,fp=6,h=(.02,-.16,.27));S4=dict(drop=.0,lean=6,fp=8,h=(.02,-.05,.33))
    ex('Atlas Stone Lift','g lb.9 h.8 q.8 ub.7 bi.5 fa.6 co.6',[S0,S1,S2,S2,S3,S4,S3,S2],6.6,[0,.14,.27,.36,.50,.60,.74,.88],ST,flow=True,arm='ik',root='bal',rig='palm',far=.95,gear=stone,camera=(1,.2,.62));last('atlas-stone-lift-tl1','Atlas Stone Lift','n_power','barbell-deadlift')
