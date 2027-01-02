"""New movements for the owner's priority list, P3, sixth part (D-056): core, bands, exercise ball, hips and knees."""
import copy
import numpy as np
import lib
from lib import *                                                # noqa: F401,F403
from gear import FRAME,STEEL,PAD,DARK,RUBBER,WOOD,BAND,STRAP,BLUE
from sets.a_squat import UP_,SIDES_
from sets.b_lunge import back,DEF,lunge,deficit,BB,M as LM
from sets.e_glutes import STANDR,FK1,SIDE,sidemat,SUP
from sets.g_push import pushup,plank,PU
from sets.i_raise import SW,SEATB,bench_seat
from sets.k_rows import KN,KNEEL
from sets.m_core import floor,FEET,LEGF,SIDEARM,CO,UPT,matf,eplank,ep,fore,hang
from sets.l_pulls import H,OV
from sets.c_legs import anchor,NOR
from sets.d_hinge import thrust,GM,ACROSS
from moves_p3a import tools
ALTN=[(0,0),(.06,0),(.44,1),(.56,1),(.94,0),(1,0)]
def add(O):
    last,derive=tools(O)
    C=lambda mo,n,lk:last(mo,n,'m_core',lk)
    R_=.30
    def ball(g,c,r=R_,col=BLUE):c=c if callable(c) else (lambda i,c=c:c);g.move(2,2*r,2*r,col,lambda i:c(i)*V(1,0,1),lambda i:c(i)*V(1,0,1)+V(0,2*r,0))
    def plate(g,at,n,r=.15):g.move(0,2*r,2*r,RUBBER,lambda i:at(i)-n(i)*.018,lambda i:at(i)+n(i)*.018)
    post=lambda g,x,z,h=1.5:(g.beam([x,0,z],[x,h,z],.07),g.box([x,.02,z],[.42,.04,.42]))
    # ------------------------------------------------ on the back
    floor('Alternate Heel Touchers','ob co.8',[dict(side=17),dict(side=-17)],2.4,ALTN,{**FEET,'fw':.115,'bend':26,'lean':-86,'nod':12,'u':(.20,-1,.40),'el':(1,0,-.2),'eb':4,'tw':88});C('heel-touch-crunch-tl1','Alternating Heel Touches','bicycle-crunches')
    SA=dict(SIDEARM);PL_=dict(pin=(0,.042,-.95));ROLLM=dict(root='pin',at='back',axes=(0,1,1),**LEGF)
    TU=dict(hf=204,kb=122);UPL=dict(hf=182,kb=5);RO=dict(hf=180,kb=5,lean=-128,bend=46,u=(.30,-1,.14))
    floor('Bottoms Up','co hf.6',[dict(hf=95,kb=4),TU,UPL,RO,RO,UPL,TU],4.6,[0,.20,.38,.52,.60,.72,.86],{'ha':2,'ap':16,**SA,**PL_},flow=True,**ROLLM);C('tuck-to-hip-raise-tl1','Tuck to Hip Raise','reverse-crunch')
    floor('Leg Pull-In','co hf.8',[dict(hf=97,kb=5),dict(hf=200,kb=128,lean=-96,bend=8)],3.0,REP,{'ha':2,'ap':14,**SA,**PL_},**ROLLM);C('lying-leg-pull-in-tl1','Lying Leg Pull-In','reverse-crunch')
    a,b=dict(hfL=103,hfR=146),dict(hfL=146,hfR=103);floor('Scissor Kick','co hf.8',[a,b],1.8,[(0,0),(.04,0),(.47,1),(.54,1),(.97,0),(1,0)],{'kb':7,'ha':3,'ap':22,'nod':6,**SA,'u':(.62,-1,-.08)},**LEGF);C('scissor-kick-tl1','Scissor Kick','lying-straight-leg-raise')
    floor('Tuck Crunch','co ob.3',[dict(bend=0,lean=-88),dict(bend=38,lean=-87,nod=14,u=(.20,-1,.62))],2.8,REP,{'hf':180,'kb':88,'ha':-.5,'ap':12,'u':(.20,-1,.06),'el':(1,0,-.2),'eb':4,'tw':176},**LEGF);C('tuck-crunch-tl1','Tuck Crunch','crunches')
    def held(r,col=0x3F5870):return lambda g:(g.mat(-1.5,.25),g.move(2,2*r,2*r,col,lambda i:g.mid(i)-V(0,r,0),lambda i:g.mid(i)+V(0,r,0)))
    floor('Weighted Crunches','co ob.3',[dict(bend=0,lean=-87),dict(bend=38,lean=-86,nod=12)],2.8,REP,{**FEET,'h':(-.055,-.10,.26),'th':(-.2,1,.1),'el':(1,-.7,-.1)},arm='ik',gear=held(.12));C('medicine-ball-crunch-tl1','Medicine Ball Crunch','crunches')
    def calfbench(g):g.mat(-1.5,.25);y=min(g.limb(k,.5,-.06,0)[1] for k in 'LR');z=g.limb('L',.55,0,0)[2];g.slab([0,y-.035,z+.02],UP_,(1.0,.32,.07));[g.beam([s*.38,0,z+.02],[s*.38,y-.07,z+.02],.05) for s in(-1,1)]
    HL={k+'L':v for k,v in HEAD.items()}
    floor('Oblique Crunches','ob co.8',[dict(bend=0,lean=-87),dict(bend=32,lean=-84,nod=10,twist=-24,uR=(.75,-1,.30))],2.8,REP,{'hf':178,'kb':88,'ha':4,'ap':6,**HL,'uR':(.62,-1,-.06),'elR':(1,0,-.2),'ebR':8,'twR':176},gear=calfbench,**LEGF);C('feet-elevated-oblique-crunch-tl1','Feet-Elevated Oblique Crunch','bicycle-crunches')
    def towel(g):g.mat(-1.2,.05);g.box([0,.004,.62],[.9,.008,1.10],0xB08A5C,.003);g.move(1,.18,.22,0xE6E2D6,lambda i:g.at('ankleR',i)*V(1,0,1)+V(0,.007,-.03),lambda i:g.at('ankleR',i)*V(1,0,1)+V(0,.018,-.03))
    derive('knee-flexion-extension-range-of-motion','hamstring-slide-tl1','Hamstring Slide',lambda s,e:(s['keys'][0].update(hfR=93,kbR=5,apR=-6),s['keys'][1].update(hfR=140,kbR=100,apR=-4)),'h ca.4 g.3',gear=towel)
    def hook(**k):return dict(bend=0,nod=4,**k)
    BN=dict(root='fix',af='c',leg='fk',lf='w',camera=(1,.22,.55),gear=lambda g:g.flat_bench(1.22,.16,('chest','pelvis'),.30))
    HO=dict(h=(.165,.43,-.52),th=(0,0,1),el=(1,.3,.2))
    lb=lying(0);[lb.pop(k,None) for k in('hf','kb')]
    ex('Bench Hollow Hold','co hf.7',[dict(bend=17,hf=103),dict(bend=19,hf=105)],4.0,HOLD,{**lb,'lean':-88,'kb':4,'ha':1,'ap':28,'nod':8,'u':(.10,1,.24),'el':(1,0,.2),'eb':8,'tw':90},rig='palm',**BN);C('bench-hollow-hold-tl1','Bench Hollow Hold','hollow-body-hold')
    HB_={**lb,'lean':-90,'kb':6,'ha':1,'ap':20,'h':(.165,.43,-.20),'th':(0,0,1),'el':(1,-.1,-.6)}
    ex('Flat Bench Leg Raise','co hf.9',[dict(hf=93),dict(hf=176)],3.2,REP,HB_,arm='ik',hand='w',rig='grip',**BN);C('bench-lying-leg-raise-tl1','Bench Lying Leg Raise','lying-straight-leg-raise')
    def incl(g):
        n=g.M[0][1][:,:3]@Z;c=g.pad(('chest','pelvis'),n,(.30,1.18,.07));t=g.M[0][1][:,:3]@Y
        for s in(-.42,.42):p=c+t*s-n*.05;[g.beam([x*.17,0,p[2]],[x*.17,p[1],p[2]],.05) for x in(-1,1)];g.beam([-.17,.03,p[2]],[.17,.03,p[2]],.05)
        g.beam([0,.03,(c+t*.42)[2]],[0,.03,(c-t*.42)[2]],.06)
    ex('Decline Reverse Crunch','co hf.6',[dict(hf=96,kb=14,lean=-72),dict(hf=198,kb=100,lean=-72),dict(hf=226,kb=108,lean=-110,bend=36)],3.4,UPT,{'ha':2,'ap':12,'pin':(0,.56,-.62),'u':(.16,1,.10),'el':(1,.2,.4),'eb':58,'tw':90,'nod':6},root='pin',at='back',axes=(0,1,1),leg='fk',lf='w',af='c',rig='grip',gear=incl,camera=(1,.22,.5));C('decline-reverse-crunch-tl1','Decline Reverse Crunch','reverse-crunch')
    ex('Seated Leg Tucks','co hf.8',[dict(hf=80,kb=10,lean=-44,bend=6),dict(hf=122,kb=112,lean=-20,bend=20,nod=6)],3.0,REP,{'hip':(0,.53,-.06),'ha':2,'ap':18,'h':(.20,.44,-.34),'th':(.2,0,1),'el':(.4,0,-1)},root='fix',leg='fk',lf='w',arm='ik',hand='w',rig='grip',gear=lambda g:g.flat_bench(1.10,-.10,('pelvis',),.34),camera=(1,.2,.45));C('bench-seated-knee-tuck-tl1','Seated Knee Tuck on Bench','v-up')
    # ------------------------------------------------ forearms and hands on the floor
    ex('Butt-Ups','co fd.5 hf.4',[dict(lean=88,**fore(0),hip=(0,.345,-.49),bend=0),dict(lean=117,**fore(-22),hip=(0,.53,-.555),fp=50,bend=4)],2.8,REP,{'tw':180,'nod':-8,'fz':-1.33,'fp':62,'fw':.045,'fo':3,'kn':(.05,-.3,1)},root='fix',gear=matf(-1.7,.45),camera=(1,.22,.4));C('forearm-plank-pike-tl1','Forearm Plank Pike','front-plank-on-elbows')
    def bosu(g):
        y=.20;z=g.mid(0)[2]-.0;n=6
        for q in range(n):h0,h1=y*.84*q/n,y*.84*(q+1)/n;r=.30*np.sqrt(max(.02,1-(1-(q+.6)/n)**2));g.fix(0,2*r,2*r,BLUE,[0,h0,z],[0,h1,z])
        g.fix(0,.64,.64,DARK,[0,y*.84,z],[0,y-.004,z])
    pushup('Bosu Push-Up','ch tr.8 fd.7 co.7',wide=.235,hy=.20/1.0,low=.19,gear=bosu);last('bosu-push-up-tl1','BOSU Ball Push-Up','g_push','push-up')
    from sets.n_power import BU,PL,LOWP
    SP_=dict(hip=(0,.53,-.23),lean=61,pturn=78,twist=10,hwL=(.0,0,.24),flL=1,flR=0,hR=(.0,.64,.0),thR=(0,0,1),elR=(1,0,-.2),fwL=-.03,fwR=.02,foL=70,foR=-70,fpL=20,fpR=20,fz=-1.06,fy=.055,look=0)
    ex('Push Up to Side Plank','ch ob.9 tr.7 fd.7 co.6',[PL,LOWP,PL,SP_,SP_,PL,LOWP,PL,mirror(SP_),mirror(SP_)],7.6,[0,.09,.18,.28,.40,.50,.59,.68,.78,.90],{**BU,'kn':(.05,-.3,1)},flow=True,root='fix',arm='mix',palm=True,rig='palm-flat',gear=matf(-1.5,.55),camera=(1,.22,.55));last('push-up-to-side-plank-tl1','Push-Up to Side Plank','g_push','push-up')
    ex('One Half Locust','lb g.6 q.4 fd.3',[dict(bend=-6,hfR=-4,kbR=104,hR=(.11,.50,-.16)),dict(bend=-20,hfR=-22,kbR=104,hR=(.11,.62,-.17),nod=-8)],6.0,[(0,0),(.08,0),(.36,1),(.66,1),(.92,0),(1,0)],{'lean':88,'hip':(0,.15,0),'ap':60,'ha':4,'kbL':3,'uL':(.02,-.12,-1),'elL':(1,0,-.1),'ebL':10,'twL':10,'thR':(0,.3,1),'elR':(1,.4,0)},root='fix',leg='fk',armR='ik',hand='w',soft=True,rig='palm',gear=matf(-1.1,.9),camera=(-1,.25,.4));last('half-locust-tl1','Half Locust','q_mobility','supermans')
    # ------------------------------------------------ exercise ball
    def under(g,down=-1):
        """A ball that the trunk rests on, in the middle of the trunk."""
        w=g.at('waist')+g.M[0][1][:,:3]@V(0,.06,0);ball(g,w)
    HB2=dict(hip=(0,.66,-.06),fz=.36,fw=.11,fo=12,kn=(.2,1,.4))
    ex('Exercise Ball Crunch','co ob.3',[dict(lean=-82,bend=-14,nod=-4),dict(lean=-76,bend=30,nod=12)],3.0,REP,{**HB2,**HEAD},root='fix',af='c',gear=under,camera=(1,.2,.45));C('stability-ball-crunch-tl1','Stability Ball Crunch','crunches')
    def sidetower(g):
        under(g);p=V(-1.25*g.S,.98*g.S,g.mid(0)[2]);g.cable(g.side_tower(-1.25,.98,p[2]),lambda i:g.mid(i))
        for k in 'LR':g.handle(k,.05)
    ex('Cable Russian Twist on a Ball','ob co.9 g.4',[dict(twist=40,look=-10),dict(twist=-40,look=10)],3.6,ALTN,{**HB2,'lean':-88,'bend':0,'h':(-.165,-.04,.56),'th':(0,1,0),'el':(1,-.3,0)},root='fix',af='c',arm='ik',rig='grip',gear=sidetower,camera=(.8,.3,1));C('cable-ball-russian-twist-tl1','Cable Russian Twist on Stability Ball','dumbbell-russian-twist')
    def legball(g):q=lambda i:(g.limb('L',.93,-.045,i)+g.limb('R',.93,-.045,i))/2;ball(g,q,min(q(i)[1] for i in range(g.n))/2)
    derive('suspension-knee-tuck','stability-ball-knee-tuck-tl1','Stability Ball Knee Tuck',lambda s,e:(s['keys'][0].update(lean=90.5,pin=(0,.505,0)),s['keys'][1].update(lean=113,hf=128,kb=128,ap=34,pin=(0,.505,.02))),gear=legball)
    thrust('Physioball Hip Bridge',GM,{**ACROSS},af='c');e=last('stability-ball-hip-bridge-tl1','Stability Ball Hip Bridge','d_hinge','barbell-hip-thrust');e.update(gear=lambda g:ball(g,g.at('waist')+g.M[0][1][:,:3]@V(0,.20,-.04)))
    PR=dict(hip=(0,.70,-.14),fz=-.80,fw=.12,fo=4,fp=52,kn=(.05,-.3,1))
    def platehead(g):under(g);plate(g,lambda i:g.at('neck',i)+g.M[i][1][:,:3]@V(0,.05,-.11),lambda i:g.M[i][1][:,:3]@Z)
    ex('Weighted Ball Hyperextension','lb g.8 h.6',[dict(lean=92,bend=34,nod=0),dict(lean=84,bend=-14,nod=-8)],3.4,(.05,.40,.54,.92),{**PR,**HEAD},root='fix',af='c',gear=platehead,camera=(1,.2,.45));last('weighted-stability-ball-back-extension-tl1','Weighted Stability Ball Back Extension','e_glutes','back-extension')
    ex('Downward Facing Balance','co g.6 lb.6 fd.4',[dict(hf=-3,lean=99),dict(hf=-6,lean=98)],4.0,HOLD,{'hip':(0,.70,-.14),'kb':4,'ha':4,'ap':58,'nod':-14,'h':(.19,0,.52),'el':(.6,.1,-.8)},root='fix',leg='fk',arm='flat',rig='palm-flat',gear=under,camera=(1,.2,.45));C('stability-ball-prone-balance-tl1','Prone Balance on Stability Ball','hand-plank')
    def sideball(g):
        M=g.M[0][0][:,:3];h=g.at('waist');n=max((M@X,-(M@X)),key=lambda v:-v[1]);ball(g,h+n*(.155+R_)*g.S)
        plate(g,lambda i:g.grip('R',i),lambda i:g.across('R',i),.11)
    derive('roman-chair-45-degree-side-bend','weighted-ball-side-bend-tl1','Weighted Side Bend on Stability Ball',lambda s,e:s['base'].update(hip=(0,.65,0),pside=62),gear=sideball)
    # ------------------------------------------------ hanging
    hang('Hanging Pike','co hf.9 la.5 fa.4',{});e=C('hanging-pike-tl1','Hanging Pike','toes-to-bar');s=e['spec'];lo=s['keys'][0];T=dict(hf=100,kb=96,bend=12,lean=-18,bar=(.71,.16));P_=dict(hf=158,kb=5,bend=26,lean=-52,bar=(.52,.42),nod=8);s.update(keys=[lo,T,P_,P_,T],times=[0,.24,.48,.58,.80],flow=True);e['seconds']=4.4
    # ------------------------------------------------ prone
    ex('Lower Back Curl','lb ub.5 g.3',[dict(bend=0,nod=-4,u=(1,.04,.13)),dict(bend=-22,nod=-8,u=(1,.04,.02))],3.4,(.05,.38,.54,.90),{**SUP,'tw':175},root='rest',on=('pelvis','chest','thigh'),leg='fk',af='c',camera=(1,.25,.4),gear=lambda g:g.mat(-1.0,1.15));last('prone-chest-lift-tl1','Prone Chest Lift','e_glutes','supermans')
    def pbench(g):c=g.flat_bench(.92,.30,('chest','pelvis'),.32) if 0 else g.pad(('pelvis','chest'),UP_,(.32,.86,.07),slide=.10);g.feet(c,c[2]-.30,c[2]+.30)
    a,b=dict(hfL=-2,hfR=-24),dict(hfL=-24,hfR=-2);ex('Flutter Kicks','g h.9 lb.6',[a,b],1.5,[(0,0),(.03,0),(.47,1),(.53,1),(.97,0),(1,0)],{'hip':(0,.56,-.10),'lean':90,'kb':5,'ha':3,'ap':58,'nod':-8,'h':(.155,.47,.72),'th':(-1,0,0),'el':(1,-.2,-.3)},root='fix',leg='fk',arm='ik',hand='w',rig='grip',gear=pbench,camera=(1,.22,.4));last('prone-bench-flutter-kick-tl1','Prone Bench Flutter Kick','e_glutes','reverse-hyperextension')
    # ------------------------------------------------ on the side
    def jk(s,e):
        s['keys']=[dict(haR=2,side=0),dict(haR=34,side=-20)]
        for q in('uR','elR','ebR','twR','sideR'):s['base'].pop(q,None)
        s['base'].update({k+'R':v for k,v in HEAD.items()});s['base'].update(hfL=8,kbL=12,hfR=2)
    derive('bodyweight-hip-abduction','side-jackknife-tl1','Side Jackknife',jk,'ob co.7 ab.6')
    # ------------------------------------------------ bands for the back and shoulders
    def across(g):g.stretch(lambda i:g.grip('L',i),lambda i:g.grip('R',i),.03);[g.handle(k,.03,BAND) for k in 'LR']
    PA=[dict(u=(.03,-.02,1),eb=6),dict(u=(1,-.03,.30),eb=5)]
    ex('Band Pull Apart','rd ub.9 tp.6 sd.3',PA,2.8,REP,{**SW,'el':(.3,-.2,-1),'tw':176},rig='grip',gear=across,camera=(.6,.3,1));last('band-pull-apart-tl1','Band Pull-Apart','i_raise','dumbbell-rear-delt-fly')
    def frontpost(g):z=1.25*g.S;y=g.at('shoulderL')[1];post(g,0,z,1.9);[(g.stretch(V(s*.03,y,z-.03),lambda i,k=k:g.grip(k,i),.022),g.handle(k,.045,BAND)) for s,k in SIDES_]
    ex('Back Flyes - With Bands','rd ub.9 tp.6 sd.3',PA,3.0,REP,{**SW,'el':(.3,-.2,-1),'tw':92},rig='grip',gear=frontpost,camera=(-.8,.3,1));last('band-standing-reverse-fly-tl1','Band Standing Reverse Fly','i_raise','dumbbell-rear-delt-fly')
    def foot(g):
        [g.stretch(lambda i,k=k:V(g.at('ankle'+k,i)[0],.012,.06),lambda i,k=k:g.grip(k,i),.024) for k in 'LR'];g.stretch(lambda i:V(g.at('ankleL',i)[0],.008,.06),lambda i:V(g.at('ankleR',i)[0],.008,.06),.04);[g.handle(k,.05,BAND) for k in 'LR']
    derive('dumbbell-upright-row','band-upright-row-tl1','Band Upright Row',prop=None,held=None,rig='grip',gear=foot)
    # ------------------------------------------------ one leg against a cable or a band
    def lowpost(x,z):
        def g_(g):post(g,x,z,1.15);d=unit(V(x,0,z));g.stretch(V(x,.12,z)-d*.04,lambda i:g.at('ankleL',i),.026);c=g.cuff('L')
        return g_
    AD=[dict(haL=30,side=-4,pside=-3),dict(haL=-15,side=1,pside=0)];ADB={**STANDR,**HIPS,'hfL':15,'apL':-6}
    def cadd(g):p=g.side_tower(-1.10,.16,.14);g.cable(p,g.cuff('L'))
    for n,mo,ge in(('Cable Hip Adduction','cable-hip-adduction-tl1',cadd),('Band Hip Adduction','band-hip-adduction-tl1',lowpost(-1.10,.14))):ex(n,'ad h.3',AD,3.0,REP,ADB,gear=ge,camera=(.45,.2,1),**FK1);last(mo,n,'e_glutes','cable-hip-abduction')
    def hold_on(g,z):y=g.mid(0)[1];post(g,0,z,1.5);g.tube([-.20,y,z],[.20,y,z],.016)
    def bext(g):z=g.mid(0)[2];hold_on(g,z);g.stretch(V(0,.12,z-.04),lambda i:g.at('ankleL',i),.026);g.cuff('L')
    ex('Hip Extension with Bands','g h.7',[dict(hfL=34,kbL=50,lean=3),dict(hfL=-24,kbL=34,lean=9,bend=-4)],3.0,REP,{**STANDR,'h':(.14,1.12,.52),'th':(-1,0,0),'el':(.7,-1,0),'apL':-4},arm='ik',hand='w',rig='grip',gear=bext,camera=(1,.2,.35),**FK1);last('band-hip-extension-tl1','Band Hip Extension','e_glutes','cable-kickback')
    ex('Hip Flexion with Band','hf q.4 co.3',[dict(hfL=6,kbL=36,apL=-10),dict(hfL=92,kbL=88,apL=4)],3.0,REP,{**STANDR,**HIPS},gear=lowpost(-.06,-1.05),camera=(1,.2,.45),**FK1);last('band-hip-flexion-tl1','Band Hip Flexion','m_core','high-knees-running')
    def chair(g):x,y,z=g.grip('R',0);g.tube([x,y,z-.24],[x,y,z+.24],.018,WOOD);[g.beam([x,0,z+t],[x,y,z+t],.035,color=WOOD) for t in(-.22,.22)];g.box([x+.22,.45,z],[.42,.035,.46],WOOD,.01);[g.beam([x+.41,0,z+t],[x+.41,.44,z+t],.035,color=WOOD) for t in(-.20,.20)]
    HC={**STANDR,'hR':(.40,1.0,.10),'thR':(0,0,1),'elR':(.6,0,-1),'uL':HIPS['u'],'elL':HIPS['el'],'ebL':121,'twL':40};ONEH=dict(armR='ik',hand='w',rig='grip',gear=chair,**FK1)
    ex('Side Leg Raises','ab ad.7 g.4',[dict(haL=-16,hfL=10),dict(haL=46,hfL=2,side=-5,pside=-5)],2.2,REP,{**HC,'kbL':4},camera=(.3,.18,1),**ONEH);last('standing-side-leg-swing-tl1','Standing Side Leg Swing','e_glutes','cable-hip-abduction')
    ex('Leg Lift','h g.7',[dict(hfL=14,kbL=32,apL=-12),dict(hfL=-4,kbL=100,apL=10)],3.0,REP,{**HC},camera=(-1,.18,.5),**ONEH);last('standing-leg-curl-tl1','Standing Bodyweight Leg Curl','c_legs','lying-leg-curl')
    ex('Standing Hip Circles','hf ab.8 g.6 ad.4',[dict(hfL=88,haL=-6),dict(hfL=94,haL=34),dict(hfL=60,haL=58),dict(hfL=14,haL=34),dict(hfL=6,haL=4),dict(hfL=48,haL=-4)],3.8,[0,.18,.36,.56,.72,.86],{**HC,'kbL':86,'apL':6},flow=True,camera=(.5,.2,1),**ONEH);last('standing-hip-circle-tl1','Standing Hip Circle','e_glutes','fire-hydrants')
    def kneeband(g):z=1.15*g.S;post(g,0,z,1.2);y=g.at('kneeL')[1];[g.stretch(V(s*.02,y,z-.04),lambda i,s=s:g.at('kneeL',i)+V(s*.062,0,-.02),.024) for s in(-1,1)];g.move(1,.13,.03,BAND,lambda i:g.at('kneeL',i)+V(0,-.02,-.068),lambda i:g.at('kneeL',i)+V(0,.02,-.068))
    ex('Banded Terminal Knee Extension','q',[dict(drop=.045,fpL=24,lean=5),dict(drop=.004,fpL=0,lean=2)],2.8,(.05,.38,.56,.92),{'fw':.055,'fo':4,'fzL':.10,'fzR':-.14,'fpR':6,'kn':(.05,0,1),**HIPS},root='high',gear=kneeband,camera=(-1,.18,.5));last('band-terminal-knee-extension-tl1','Banded Terminal Knee Extension','c_legs','bodyweight-squat')
    def sbc(g):bench_seat(g);z=1.45*g.S;post(g,0,z,.9);[g.stretch(V(s*.05,.40,z-.04),lambda i,k=k:g.at('ankle'+k,i)+V(0,.01,-.03),.024) for s,k in SIDES_];[g.cuff(k) for k in 'LR']
    ex('Seated Band Hamstring Curl','h ca.4',[dict(hf=86,kb=14),dict(hf=86,kb=98)],3.2,REP,{'hip':(0,.62,-.30),'lean':-10,'ha':4,'ap':4,'u':(.30,-1,-.26),'el':(.4,0,-1),'eb':20,'tw':88},root='fix',leg='fk',lf='w',rig='palm',gear=sbc,camera=(1,.2,.55));last('band-seated-leg-curl-tl1','Band Seated Leg Curl','c_legs','seated-leg-curl')
    # ------------------------------------------------ knees on the floor
    def dn(L):return dict(lean=L,kb=max(4,90-L))
    ex('Floor Glute-Ham Raise','h g.7 ca.4 lb.4',[{**dn(2),**CHEST},{**dn(66),'u':(.40,-.35,1),'el':(.9,-.3,0),'eb':88,'tw':170}],4.4,(.05,.50,.58,.92),NOR,root='pin',at='knees',leg='fk',af='c',gear=anchor,camera=(1,.2,.55));last('floor-glute-ham-raise-tl1','Floor Glute-Ham Raise','c_legs','nordic-hamstring-curl')
    ex('Reverse Nordic Curl','q hf.5 co.5',[dict(lean=0,kb=90),dict(lean=-46,kb=136)],4.2,LOWER,{**NOR,**CHEST,'hf':0,'ap':64},root='pin',at='knees',leg='fk',af='c',gear=lambda g:g.mat(-.85,.35),camera=(1,.2,.55));last('reverse-nordic-curl-tl1','Reverse Nordic Curl','c_legs','nordic-hamstring-curl')
    # ------------------------------------------------ bar on the floor
    def barw(g):m=lambda i:g.mid(i);g.rod(lambda i:m(i)-X*1.0,lambda i:m(i)+X*1.0,.014);[g.move(0,.225,.225,RUBBER,lambda i,s=s:m(i)+X*s*.68,lambda i,s=s:m(i)+X*s*.72) for s in(-1,1)];[g.rod(lambda i,s=s:m(i)+X*s*.66,lambda i,s=s:m(i)+X*s*1.0,.025) for s in(-1,1)]
    def onb(s,e):
        for k in s['keys']:h=k['h'];k['h']=(.20,.1125,h[2])
    derive('ab-wheel-rollout-tl1','barbell-kneeling-rollout-tl1','Barbell Kneeling Rollout',onb,gear=lambda g:(g.mat(-.75,.35),barw(g)))
    ex('Barbell Ab Rollout','co la.6 fd.5 hf.5 tr.3',[dict(lean=80,hip=(0,.44,-.28),h=(.21,.1125,.30),fp=60),dict(lean=134,hip=(0,.86,-.66),h=(.21,.1125,-.24),fp=22,nod=6)],3.8,REP,{'fz':-1.10,'fw':.06,'fo':4,'kn':(.05,-.1,1),'th':(-1,0,0),'el':(.6,.1,-.8),'nod':-6},root='fix',arm='ik',hand='w',rig='grip',gear=lambda g:(g.mat(-1.5,.45),barw(g)),camera=(1,.22,.45));C('barbell-pike-rollout-tl1','Barbell Pike Rollout','ab-wheel-rollout-tl1')
    # ------------------------------------------------ legs
    def sledl(g):
        n=g.M[0][1][:,:3]@Z;c=lambda i:g.at('waist',i)+g.M[i][1][:,:3]@V(0,.12,-.175);t=g.M[0][1][:,:3]@Y
        g.move(1,.34,.07,PAD,lambda i:c(i)-t*.42,lambda i:c(i)+t*.46);[g.move(1,.07,.14,PAD,lambda i,s=s:g.at('shoulder'+('L' if s<0 else 'R'),i)*V(0,1,1)+X*s*.15+t*.07,lambda i,s=s:g.at('shoulder'+('L' if s<0 else 'R'),i)*V(0,1,1)+X*s*.15+t*.14) for s in(-1,1)]
        y=c(0)[1]-.10;z0=min(c(0)[2],c(g.n//2)[2])-.75;z1=g.sole('L',0)[2];[g.tube([s*.20,y,z0],[s*.20,y,z1],.02) for s in(-1,1)];[g.beam([s*.20,0,z],[s*.20,y,z],.06) for s in(-1,1) for z in(z0+.05,z1-.05)];g.box([0,.60*g.S,z1+.03],[.62,.72,.05],FRAME,.01);g.beam([-.20,.03,z1-.05],[.20,.03,z1-.05],.06);[g.handle(k,.06) for k in 'LR'];g.tower(z0-.15,.5,height=1.5)
    ex('Lying Machine Squat','q g.8 ad.4 h.3',[dict(hip=(0,.56,-.52)),dict(hip=(0,.56,-.03))],3.8,(.05,.46,.54,.93),{'lean':-88,'fw':.10,'fo':10,'fz':.35,'fy':.60,'fp':-88,'kn':(.25,1,.1),'u':(.30,-1,-.02),'el':(.6,0,-1),'eb':20,'tw':88,'nod':8},root='fix',rig='grip',af='c',gear=sledl,camera=(1,.22,.6));last('lying-machine-squat-tl1','Lying Machine Squat','c_legs','machine-hack-squat')
    lunge('Elevated Back Lunge',LM,{'fy':DEF,'drop':.004-DEF/1.82},back(deep=.215-.5*DEF/1.82,fyR=DEF,fyL=0),back_bar(),**{**BB,'alternate':False,'gear':deficit});last('barbell-deficit-reverse-lunge-tl1','Barbell Deficit Reverse Lunge','b_lunge','barbell-reverse-lunge')
    def highbox(g):
        g.box([.06,.20*g.S,.02],[.46,.40*g.S,.46],WOOD,.015);top=V(.40,2.55,.34);g.beam([-.6,2.58,-.60],[.8,2.58,-.60],.07);[g.beam([x,0,-.60],[x,2.6,-.60],.07) for x in(-.6,.8)];g.beam([.40,2.58,.36],[.40,2.58,-.60],.05);g.stretch(top,lambda i:g.grip('R',i),.026);g.stretch(lambda i:g.grip('R',i),lambda i:g.grip('R',i)-V(0,.16,0),.026)
    HBX=.40
    ex('Single-Leg High Box Squat','q g.9 h.4 ad.4',[dict(drop=.006-HBX/1.82,lean=3,hfL=6,kbL=12,hR=(.34,1.62,.34)),dict(drop=.20-HBX/1.82,lean=30,hfL=30,kbL=20,haL=12,hR=(.34,1.46,.40))],4.0,LOWER,{'fyR':HBX,'fwR':.022,'foR':5,'knR':(.06,0,1),'apL':10,'thR':(0,1,0),'elR':(.6,-1,-.2),'uL':(.16,-1,.35),'elL':(.4,0,-1),'ebL':20,'twL':86},legL='fk',lf='w',root='balx',armR='ik',hand='w',rig='grip',gear=highbox,camera=(-.8,.16,1));last('single-leg-high-box-squat-tl1','Single-Leg High Box Squat','b_lunge','pistol-squat')
    def board(g):
        a=lambda i:unit(g.sole('R',i)-g.sole('L',i));m=lambda i:(g.sole('R',i)+g.sole('L',i))/2;g.move(0,.16,.16,0x9AA3AB,lambda i:V(0,.08,-.16),lambda i:V(0,.08,.22))
        g.move(1,.025,.30,WOOD,lambda i:m(i)-a(i)*.38,lambda i:m(i)+a(i)*.38)
    W_=lambda s:dict(pside=1.5*s,side=-4*s,hip=(.022*s,0,0),fyL=.185+.018*s,fyR=.185-.018*s,uL=(1,-.45+.22*s,.1),uR=(1,-.45-.22*s,.1))
    ex('Balance Board','ca g.6 co.7 ab.5 q.4',[W_(1),W_(-1)],3.2,[0,.5],{'fw':.145,'fo':6,'kn':(.1,0,1),'drop':.030-.185/1.82,'lean':6,'eb':16,'el':(.1,-.5,-1),'tw':150},flow=True,root='high',rig='palm',gear=board,camera=(.5,.16,1));last('balance-board-tl1','Balance Board','q_mobility','single-leg-balance')
    QC=lambda f,a,k=92:dict(hfR=f,haR=a,kbR=k)
    derive('fire-hydrants','quadruped-hip-circle-tl1','Quadruped Hip Circle',lambda s,e:(s.update(keys=[QC(114,10,122),QC(106,36,112),QC(78,54),QC(40,44),QC(16,14),QC(44,12),QC(80,32)],times=[0,.15,.31,.48,.64,.77,.89],flow=True),e.update(seconds=3.6)),'g ab.9 hf.6')
    # ------------------------------------------------ neck
    st={**SEATB,'lean':1}
    SIT_=dict(root='fix',rig='palm',gear=bench_seat,camera=(1,.14,.7))
    ex('Isometric Neck Front','ne',[dict(nod=-2),dict(nod=3)],4.0,HOLD,{**st,'hd':(.045,.205,.145),'el':(1,-.45,.5)},**SIT_);last('neck-isometric-front-tl1','Isometric Neck Hold, Front','q_mobility','neck-curl')
    ex('Isometric Neck Side','ne tp.4',[dict(tilt=1),dict(tilt=-3)],4.0,HOLD,{**st,**HL,'uR':(.16,-1,.30),'elR':(.5,-.1,-1),'ebR':48,'twR':170},**{**SIT_,'camera':(-.4,.12,1)});last('neck-isometric-side-tl1','Isometric Neck Hold, Side','q_mobility','neck-extension')
    def harness(g):
        bench_seat(g);H_=lambda i,v:g.at('neck',i)+g.M[i][g.J.index('head')][:,:3]@V(*v)
        for a_,b_ in(((-.085,.15,.10),(-.085,.16,-.07)),((.085,.15,.10),(.085,.16,-.07)),((-.085,.15,.105),(.085,.15,.105)),((-.085,.16,-.075),(.085,.16,-.075))):g.move(1,*((.012,.035) if a_[2]==b_[2] else (.035,.012)),STRAP,lambda i,a_=a_:H_(i,a_),lambda i,b_=b_:H_(i,b_))
        k=lambda i:(H_(i,(0,.13,.10)))*V(0,1,1)-V(0,.34,-.02)
        for s in(-1,1):g.rod(lambda i,s=s:H_(i,(s*.088,.13,.03)),k,.006)
        g.rod(k,lambda i:k(i)-V(0,.08,0),.006);g.move(0,.26,.26,RUBBER,lambda i:k(i)-V(.02,.19,0),lambda i:k(i)+V(.02,-.19,0))
    ex('Seated Head Harness','ne tp.5 ub.3',[dict(nod=26),dict(nod=-24)],3.2,(.05,.42,.54,.92),{**SEATB,'fw':.17,'fo':18,'lean':56,'h':(.17,.64,.16),'th':(-.6,.2,1),'el':(1,-.1,-.5)},root='fix',arm='ik',hand='w',soft=True,rig='palm',gear=harness,camera=(1,.16,.6));last('head-harness-neck-extension-tl1','Head Harness Neck Extension','q_mobility','neck-extension')
