"""New movements for the owner's priority list, P3, eighth part (D-056): stretches lying down and on all fours, and self massage on a foam roller."""
import numpy as np
import lib
from lib import *                                                # noqa: F401,F403
from gear import PAD,STRAP,BLUE
from sets.i_raise import SEATB,bench_seat
from sets.m_core import matf
from sets.q_mobility import SLOW,LYB,LYW,CROOK,QB,QW,table,BY
from moves_p3a import tools
from moves_p3g import strap
def add(O):
    last,derive=tools(O)
    Q=lambda mo,n,lk:last(mo,n,'q_mobility',lk)
    LY={**LYB,'hip':(0,0,0)};mat=matf(-1.0,1.15);HAM='knee-flexion-extension-range-of-motion'
    def sup(name,mo,nm,m,keys,base={},sec=6.0,times=SLOW,lk='lying-straight-leg-raise',**kw):ex(name,m,keys,sec,times,{**LY,**base},**{**LYW,**kw});return Q(mo,nm,lk)
    W=dict(arm='ik',hand='w',soft=True,rig='grip');belt=lambda foot='R',hands='LR':lambda g:(mat(g),strap(g,foot,hands))
    sup('90/90 Hamstring','supine-active-hamstring-stretch-tl1','90/90 Active Hamstring Stretch','h ca.3',[dict(hfR=180,kbR=90,apR=0),dict(hfR=178,kbR=8,apR=-6)],{'h':(.085,.42,-.08),'th':(0,1,-.2),'el':(1,-.2,0)},3.6,REP,**W)
    sup('Leg-Up Hamstring Stretch','supine-leg-up-hamstring-stretch-tl1','Supine Leg-Up Hamstring Stretch','h ca.3',[dict(hfR=172,kbR=46,apR=0),dict(hfR=186,kbR=5,apR=-8)],{'hfL':140,'kbL':100,'apL':-4,'haL':5})
    sup('Hamstring Stretch with Belt','supine-belt-hamstring-stretch-tl1','Supine Hamstring Stretch with Belt','h ca.6',[dict(hfR=166,kbR=6,apR=2,h=(.05,.50,-.14)),dict(hfR=188,kbR=4,apR=-18,h=(.05,.44,-.30))],{'th':(0,1,.2),'el':(1,-.3,0)},**{**W,'gear':belt()})
    sup('Intermediate Groin Stretch','supine-belt-groin-stretch-tl1','Supine Groin Stretch with Belt','ad h.7',[dict(haR=26,hfR=120,hR=(.24,.34,-.06)),dict(haR=62,hfR=124,apR=-14,hR=(.42,.28,-.16))],{'kbR':5,'thR':(0,1,0),'elR':(1,-.2,-.3),'uL':(1,-.5,-.02),'elL':(0,-1,0)},armR='ik',hand='w',soft=True,rig='grip',gear=belt('R','R'),camera=(.7,.45,.9),lk='frog-rock-backs')
    sup('IT Band and Glute Stretch','supine-belt-it-band-stretch-tl1','Supine IT Band Stretch with Belt','g ab.8 h.5',[dict(haR=0,hfR=170,hL=(.06,.46,-.20)),dict(haR=-38,hfR=160,pturn=14,twist=-12,apR=-16,hL=(.22,.40,-.22))],{'kbR':5,'thL':(0,1,0),'elL':(1,-.2,0),'uR':(1,-.3,-.02),'elR':(0,-1,0)},armL='ik',hand='w',soft=True,rig='grip',gear=belt('R','L'),camera=(.7,.4,1),lk='open-book-rotation')
    sup('Knee Across The Body','supine-knee-across-stretch-tl1','Supine Knee Across the Body Stretch','g lb.8 ob.6',[dict(hfL=170,kbL=92,hR=(.02,.40,.02)),dict(hfL=172,kbL=92,haL=-40,pturn=-52,twist=46,look=30,hR=(.22,.40,.02))],{'thR':(0,.6,-1),'elR':(1,.2,0),'uL':(1,-.1,.08),'elL':(0,-1,0)},armR='ik',hand='w',soft=True,rig='grip',camera=(-.5,.4,1),lk='open-book-rotation')
    wm=lambda s,t=1:{f'hf{s}':172,f'ha{s}':-52,f'kb{s}':8,'pturn':(34 if s=='R' else -34),'twist':(-30 if s=='R' else 30)}
    N=dict(pturn=0,twist=0);up=lambda s:{f'hf{s}':168,f'kb{s}':8,**N}
    sup('Windmills','supine-leg-crossover-tl1','Supine Leg Crossover','g lb.8 ob.8 h.5',[N,up('R'),wm('R'),up('R'),N,up('L'),wm('L'),up('L')],{'u':(1,-.02,-.02),'el':(0,-1,0)},5.6,[0,.12,.25,.38,.5,.62,.75,.88],flow=True,camera=(.6,.45,1),lk='open-book-rotation')
    HUG=dict(h=(.13,.34,-.22),th=(0,.3,-1),el=(1,-.1,0))
    sup('Hug Knees To Chest','knees-to-chest-stretch-tl1','Double Knee-to-Chest Stretch','lb g.9',[dict(hf=205,kb=118,h=(.13,.40,-.13)),dict(hf=232,kb=142,bend=8,h=(.13,.33,-.25))],{**HUG,'ap':10,'ha':6},**W)
    sup('One Knee To Chest','single-knee-to-chest-stretch-tl1','Single Knee-to-Chest Stretch','g lb.7 hf.4',[dict(hfR=205,kbR=116,hR=(.16,.40,-.13),hL=(-.02,.40,-.13)),dict(hfR=234,kbR=140,hR=(.16,.32,-.25),hL=(-.02,.32,-.25))],{**HUG,'apR':10},**W)
    sup('Ankle On The Knee','supine-figure-four-stretch-tl1','Supine Figure-Four Stretch','g ab.7',[dict(hfL=180,hR=(.00,.36,-.06),hL=(.16,.36,-.06),ftR=(-.10,.44,.06)),dict(hfL=208,hR=(.00,.33,-.18),hL=(.16,.33,-.18),ftR=(-.10,.42,-.14))],{**HUG,'kbL':98,'knR':(1,.25,-.15),'apR':0},legR='ik',camera=(.8,.28,.9),**W)
    # ------------------------------------------------ on the side: the left side is down, the head lies along +x
    SD=dict(pside=90,hf=0,kb=4,ap=20,ha=0,haR=2,hfL=70,kbL=86,uL=(0,.03,1),shL=(-.045,0,0),elL=(1,0,0),ebL=14,twL=90,uR=(.05,-1,.1),elR=(.5,0,-1),ebR=10,twR=90,tilt=8,floor=.018)
    SDW=dict(root='rest',on=('pelvis','upperL','chest'),leg='fk',rig='palm',gear=lambda g:g.slab([0,.004,.05],UP,(2.1,.8,.008),color=BLUE) ,camera=(.25,.35,1))
    SDW['gear']=lambda g:g.box([0,.004,.05],[2.1,.008,.85],0x6F93B8,.003)
    def side(name,mo,nm,m,keys,base={},lk='open-book-rotation',**kw):ex(name,m,keys,6.0,SLOW,{**SD,**base},**{**SDW,**kw});return Q(mo,nm,lk)
    side('On Your Side Quad Stretch','side-lying-quad-stretch-tl1','Side-Lying Quad Stretch','q hf.7',[dict(hfR=10,kbR=136,hR=(.0,.36,-.40)),dict(hfR=-12,kbR=140,hR=(.0,.36,-.46))],{'thR':(0,1,0),'elR':(0,.4,-1),'apR':40},armR='ik',hand='w',soft=True,rig='grip',camera=(-.5,.35,-1))
    side('Quad Stretch','side-lying-belt-quad-stretch-tl1','Side-Lying Quad Stretch with Belt','q hf.7',[dict(hfR=0,kbR=96,hR=(-.62,.44,-.10)),dict(hfR=-20,kbR=124,hR=(-.72,.44,-.06))],{'thR':(0,1,0),'elR':(-1,.6,.3),'apR':30,'hfL':30,'kbL':50},armR='ik',hand='w',soft=True,rig='grip',gear=lambda g:(SDW['gear'](g),strap(g,'R','R')),camera=(-.5,.4,-1))
    side('Side Lying Groin Stretch','side-lying-groin-stretch-tl1','Side-Lying Groin Stretch','ad h.7',[dict(hfR=60,haR=34,kbR=70,hR=(.18,.52,.20)),dict(hfR=92,haR=52,kbR=40,hR=(.04,.62,.24))],{'thR':(0,1,0),'elR':(0,1,.2)},armR='ik',hand='w',soft=True,rig='grip',lk='frog-rock-backs')
    side('Side-Lying Floor Stretch','side-lying-overhead-stretch-tl1','Side-Lying Overhead Stretch','la ob.9',[dict(side=0,hR=(-.86,.20,.12),hL=(.74,.07,.16)),dict(side=6,hR=(-1.02,.10,.12),hL=(.84,.06,.14))],{'hfR':-8,'haR':-2,'floor':-.03,'thR':(0,.2,1),'thL':(0,1,0),'elR':(-.2,1,.2),'elL':(0,-.2,1)},arm='ik',hand='w',soft=True)
    # ------------------------------------------------ prone, and on a bench
    ex('Intermediate Hip Flexor and Quad Stretch','hf q.9',[dict(hfR=0,kbR=84,h=(.10,.40,.40)),dict(hfR=-20,kbR=104,bend=-10,h=(.10,.46,.50))],6.0,SLOW,{'lean':90,'hip':(0,.16,0),'hf':0,'kb':3,'ap':60,'apR':30,'ha':3,'nod':-4,'th':(0,1,-.4),'el':(1,.5,1)},root='fix',leg='fk',arm='ik',hand='w',soft=True,rig='grip',gear=lambda g:(matf(-1.15,.75)(g),strap(g)),camera=(1,.28,.4));Q('prone-belt-quad-stretch-tl1','Prone Quad Stretch with Belt','half-kneeling-hip-flexor-rock')
    ex('On-Your-Back Quad Stretch','q hf.8',[dict(hfR=92,kbR=112,hR=(.26,.28,.06)),dict(hfR=76,kbR=132,hR=(.21,.23,-.03))],6.0,SLOW,{'hip':(.03,.715,0),'lean':-90,'nod':8,'hfL':150,'kbL':122,'haL':4,'apL':0,'haR':17,'apR':40,'uL':(.2,-.02,1),'elL':(1,.1,0),'ebL':20,'twL':170,'thR':(1,.2,.4),'elR':(1,.2,-.4)},root='fix',leg='fk',lf='w',armR='ik',hand='w',soft=True,rig='grip',gear=table(.595,-.90,.30,.40),camera=(1,.25,.5));Q('bench-lying-quad-stretch-tl1','Bench Lying Quad Stretch','half-kneeling-hip-flexor-rock')
    # ------------------------------------------------ on all fours
    AF=dict(QW)
    ex('Cat Stretch','lb ub.9 tp.4',[dict(lean=90,bend=0,nod=-10),dict(lean=72,bend=36,nod=26)],6.0,SLOW,QB,**AF);Q('cat-stretch-tl1','Cat Stretch','cat-camel')
    ex("Child's Pose",'lb la.7 g.5',[dict(hf=8,kb=98,lean=92,h=(.19,0,.56)),dict(hf=58,kb=148,lean=86,bend=12,nod=-6,h=(.19,0,.58)),dict(hf=60,kb=149,lean=87,bend=15,nod=-6,h=(.19,0,.58)),dict(hf=60,kb=149,lean=87,bend=15,nod=-6,h=(.19,0,.58))],7.0,[0,.34,.52,.72],{**QB,'nod':-10},**{**AF,'flow':True});Q('childs-pose-tl1',"Child's Pose",'cat-camel')
    ex('Kneeling Forearm Stretch','fa',[dict(hf=2,kb=92,lean=90),dict(hf=16,kb=106,lean=84)],6.0,SLOW,{**QB,'h':(.185,0,.37),'hy':180,'el':(.2,0,-1),'nod':-4},**AF);Q('kneeling-forearm-stretch-tl1','Kneeling Forearm Stretch','seated-wrist-flexor-stretch')
    def sideball(g):r=.25;g.mat(-.75,.85);e=g.grip('R',0);g.fix(2,2*r,2*r,BLUE,[.62,0,.50],[.62,2*r,.50])
    ex('Chest Stretch on Stability Ball','ch fd.7 bi.3',[dict(hf=4,kb=94,lean=90,hL=(.20,0,.50)),dict(hf=14,kb=104,lean=97,twist=-6,hL=(.24,0,.50))],6.0,SLOW,{**QB,'hR':(.56,.56,.70),'thR':(0,1,.0),'elR':(1,0,-1)},**{**AF,'arm':'flat','armR':'ik','hand':'w','soft':True,'rig':'palm','gear':sideball,'camera':(.5,.35,1)});Q('kneeling-ball-chest-stretch-tl1','Kneeling Chest Stretch on Stability Ball','seated-thoracic-extension-chest-opener')
    ex('All Fours Quad Stretch','q hf.9',[dict(hfR=16,kbR=150,lean=90,hR=(.12,.50,-.34)),dict(hfR=2,kbR=152,lean=88,bend=-6,hR=(.12,.58,-.40))],6.0,SLOW,{**QB,'nod':-10,'twist':-28,'shR':(0,0,-.04),'apR':34,'thR':(1,0,0),'elR':(1,.6,0),'hL':(.06,0,.40),'side':-24},**{**AF,'at':'kneeL','arm':'flat','armR':'ik','hand':'w','soft':True,'rig':'grip','camera':(1,.3,.6)});Q('quadruped-quad-stretch-tl1','Quadruped Quad Stretch','half-kneeling-hip-flexor-rock')
    # ------------------------------------------------ neck
    ex('Side Neck Stretch','ne tp.8',[dict(tilt=0),dict(tilt=30,side=2)],6.0,SLOW,{**SEATB,'lean':1,'hdL':(-.03,.285,.01),'elL':(1,.5,.1),'uR':(.16,-1,.10),'elR':(.5,0,-1),'ebR':30,'twR':170},root='fix',rig='palm',gear=bench_seat,camera=(.3,.12,1));Q('assisted-side-neck-stretch-tl1','Assisted Side Neck Stretch','seated-lateral-neck-flexion-hold')
    # ------------------------------------------------ foam roller: it turns on the spot, the body moves over it
    R=.075;COL=0x3F5870
    def roll(z,along='x',mats=(-1.15,1.15),w=.24):
        def f(g):
            if along=='x':g.mat(*mats);g.fix(0,2*R,2*R,COL,[-w,R+.008,z],[w,R+.008,z])
            else:SDW['gear'](g);g.fix(0,2*R,2*R,COL,[z,R+.008,-.22],[z,R+.008,.26])
        return f
    FR=dict(root='fix',leg='fk',lf='w',arm='flat',rig='palm-flat',camera=(1,.2,.55))
    def fr(name,mo,nm,m,a,b,base,gear,sec=3.6,**kw):ex(name,m,[a,b],sec,[0,.5],base,flow=True,gear=gear,**{**FR,**kw});return Q(mo,nm,'thoracic-extension-over-foam-roller')
    hz=lambda y,a,b:(dict(hip=(0,y,a)),dict(hip=(0,y,b)))
    BH={'h':(.25,0,-.46),'hy':-160,'el':(.5,0,-1),'lean':-40,'bend':8,'nod':14}
    fr('Hamstring-SMR','hamstring-foam-roll-tl1','Hamstring Foam Rolling','h',*hz(.245,-.10,.08),{**BH,'hf':91,'kb':5,'ap':8,'ha':2},roll(.20))
    fr('Calves-SMR','calf-foam-roll-tl1','Calf Foam Rolling','ca',*hz(.21,-.09,.09),{**BH,'hfR':94,'kbR':4,'apR':4,'haR':0,'fzL':.44,'foL':6,'knL':(.1,1,.3)},roll(.60),legL='plant')
    fr('Piriformis-SMR','glute-foam-roll-tl1','Glute Foam Rolling','g ab.6',*hz(.25,-.05,.05),{**BH,'hR':(.27,0,-.44),'hL':(.24,0,-.44),'ftR':(.02,.20,.30),'knR':(1,.2,.2),'apR':0,'fzL':.44,'foL':4,'knL':(.1,1,.3),'pside':-5},roll(.0),legR='ik',legL='plant')
    X=dict(h=(-.215,-.10,.175),th=(0,1,-.2),el=(.6,-1,.5))
    AC=dict(arm='ik',af='c',rig='palm',leg='plant')
    fr('Lower Back-SMR','lower-back-foam-roll-tl1','Lower Back Foam Rolling','lb',*hz(.215,.10,.22),{**X,'lean':-64,'bend':8,'nod':14,'fz':.62,'fw':.10,'kn':(.1,1,.3)},roll(.0),**AC)
    fr('Rhomboids-SMR','upper-back-foam-roll-tl1','Upper Back Foam Rolling','ub tp.6',*hz(.24,.33,.47),{**X,'lean':-84,'bend':6,'nod':12,'fz':.86,'fw':.10,'kn':(.1,1,.3)},roll(.0),**AC)
    fr('Quadriceps-SMR','quad-foam-roll-tl1','Quad Foam Rolling','q',*hz(.275,.10,.26),{'lean':82,'bend':-6,'nod':-10,'hf':-3,'kb':6,'ap':50,'ha':2,'h':(.22,0,.66),'el':(.6,.1,-.8)},roll(-.02),lf='p')
    sy=lambda y,a,b:(dict(hip=(a,y,0)),dict(hip=(b,y,0)))
    SR=dict(pside=72,hrL=-25,hfL=0,kbL=3,haL=-14,apL=20,fwR=.10,fzR=.34,foR=10,knR=(.2,1,.6),hL=(.62,0,.10),elL=(0,0,-1),hyL=0,uR=(.1,-1,.5),elR=(.6,0,-.6),ebR=60,twR=90,tilt=-10)
    SK=dict(legL='fk',lf='p',legR='plant',arm='fk',armL='flat',leg='plant',rig='palm-flat',camera=(.3,.25,1))
    fr('Iliotibial Tract-SMR','it-band-foam-roll-tl1','IT Band Foam Rolling','ab q.5',*sy(.28,.02,.18),{**SR,'haL':-20},roll(.32,'z'),**SK)
    fr('Peroneals-SMR','peroneal-foam-roll-tl1','Outer Calf Foam Rolling','ca',*sy(.29,.0,.14),{**SR,'haL':-14,'fwR':.16},roll(.60,'z'),**SK)
    fr('Latissimus Dorsi-SMR','lat-foam-roll-tl1','Lat Foam Rolling','la',*sy(.205,.34,.24),{**SR,'pside':75,'haL':-15,'uL':(1,.02,.12),'elL':(0,0,-1),'ebL':12,'twL':90,'fwR':.42,'tilt':6},roll(-.13,'z'),**{**SK,'armL':'fk','rig':'palm'})
    fr('Brachialis-SMR','upper-arm-foam-roll-tl1','Upper Arm Foam Rolling','bi tr.5 sd.4',*sy(.22,.42,.34),{**SR,'pside':80,'haL':-10,'uL':(-1,.03,.16),'elL':(0,0,-1),'ebL':30,'twL':90,'fwR':.52,'tilt':-6},roll(.0,'z'),**{**SK,'armL':'fk','rig':'palm'})
