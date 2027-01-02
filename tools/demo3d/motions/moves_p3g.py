"""New movements for the owner's priority list, P3, seventh part (D-056): stretches and mobility, standing, on a chair and sitting on the floor."""
import copy
import numpy as np
import lib
from lib import *                                                # noqa: F401,F403
from gear import FRAME,STEEL,PAD,DARK,RUBBER,WOOD,BAND,STRAP,BLUE
from sets.a_squat import UP_,SIDES_
from sets.e_glutes import STANDR,FK1
from sets.i_raise import SW,SEATB
from sets.m_core import matf
from sets.q_mobility import SLOW,BY,TH
from moves_p3a import tools
ROUND=lambda n:[q/n for q in range(n)]
def strap(g,foot='R',hands='LR',fwd=.07,w=.035):
    """A belt around the ball of one foot, both ends in the hands."""
    p=lambda i:g.sole(foot,i,.006,fwd);[g.move(1,w,.006,STRAP,lambda i,k=k:g.grip(k,i),lambda i,s=s:p(i)+g.M[i][g.J.index('foot'+foot)][:,:3]@X*s*.045) for s,k in SIDES_ if k in hands]
    g.move(1,.006,w,STRAP,lambda i:p(i)-g.M[i][g.J.index('foot'+foot)][:,:3]@X*.05,lambda i:p(i)+g.M[i][g.J.index('foot'+foot)][:,:3]@X*.05)
def chair(g,z=None,y=None):
    """A plain chair under the seated body."""
    h=g.at('hips');y=(h[1]-.098) if y is None else y;z=h[2]-.02 if z is None else z
    g.box([0,y-.018,z],[.44,.036,.44],WOOD,.012);[g.beam([s*.19,0,z+t],[s*.19,y-.03,z+t],.036,color=WOOD) for s in(-1,1) for t in(-.19,.19)];[g.beam([s*.19,y,z-.20],[s*.19,y+.46,z-.235],.032,color=WOOD) for s in(-1,1)];[g.beam([-.19,y+q,z-.21-.07*q],[.19,y+q,z-.21-.07*q],.05,.02,color=WOOD) for q in(.24,.42)]
def add(O):
    last,derive=tools(O)
    Q=lambda mo,n,lk='seated-thoracic-extension-chest-opener':last(mo,n,'q_mobility',lk)
    HR={k+'R':v for k,v in HIPS.items()};HL={k+'L':v for k,v in HIPS.items()};ARMR={k+'R':v for k,v in BY.items()};ARML={k+'L':v for k,v in BY.items()};HEADR={k+'R':v for k,v in HEAD.items()};HEADL={k+'L':v for k,v in HEAD.items()}
    ST=dict(root='high',rig='palm',camera=(.8,.2,1))
    def stand(name,mo,nm,m,keys,base={},sec=6.0,times=SLOW,lk='seated-thoracic-extension-chest-opener',**kw):ex(name,m,keys,sec,times,{**SW,**base},**{**ST,**kw});return Q(mo,nm,lk)
    # ------------------------------------------------ swings and circles
    stand('Dynamic Back Stretch','arm-swing-overhead-tl1','Overhead Arm Swing','la ub.6 fd.5',[dict(u=(.10,-1,-.20)),dict(u=(.10,-.1,1)),dict(u=(.10,1,-.10)),dict(u=(.10,-.1,1))],{'el':(1,-.2,-.3),'eb':6,'tw':90},2.4,[0,.24,.48,.76],flow=True,camera=(1,.16,.5))
    stand('Dynamic Chest Stretch','arm-swing-chest-tl1','Chest Opener Arm Swing','ch fd.7 rd.4',[dict(u=(-.13,-.02,1)),dict(u=(1,.03,-.36))],{'el':(.4,-1,-.2),'eb':6,'tw':90},1.9,[(0,0),(.05,0),(.46,1),(.56,1),(.95,0),(1,0)],af='c',camera=(.5,.2,1))
    stand('Elbow Circles','elbow-circles-tl1','Elbow Circles','sd fd.7 tp.6 rd.6',[dict(u=(1,.05+.42*np.sin(a),.20+.42*np.cos(a))) for a in(-q/6*2*np.pi for q in range(6))],{'el':(.3,-.1,-.1),'eb':146,'tw':30},2.4,ROUND(6),flow=True,camera=(.5,.2,1))
    e=O.NEW['elbow-circles-tl1'];[k.update(el=tuple(np.array(k['u'])*(1,1,1)+np.array((0,-.9,-.2)))) for k in e['spec']['keys']]
    stand('Wrist Circles','wrist-circles-tl1','Wrist Circles','fa sd.4',[dict(wr=34*np.sin(a),tw=150+26*np.cos(a)) for a in(q/6*2*np.pi for q in range(6))],{'u':(1,-.02,.06),'el':(0,-.3,-1),'eb':5},1.8,ROUND(6),flow=True,camera=(.5,.2,1))
    stand('Knee Circles','knee-circles-tl1','Knee Circles','q g.5 ca.6 h.5',[dict(hip=(.055*np.sin(a),0,.05*np.cos(a)),drop=.055+.025*np.cos(a),lean=18+6*np.cos(a)) for a in(q/6*2*np.pi for q in range(6))],{'fw':.045,'fo':2,'kn':(.02,0,1),'u':(.05,-1,.42),'el':(.9,-.2,-.4),'eb':16,'tw':170},2.6,ROUND(6),flow=True,camera=(.6,.18,1),lk='bodyweight-squat')
    def support(g):x,y,z=g.grip('L',0);[g.beam([x,0,z+t],[x,2.0,z+t],.06) for t in(0,)];g.box([x,.02,z],[.40,.04,.40])
    stand('Ankle Circles','standing-ankle-circles-tl1','Standing Ankle Circles','ti ca.9',[dict(apR=-20),dict(arR=17),dict(apR=32),dict(arR=-17)],{'fwL':.022,'foL':5,'knL':(.05,0,1),'drop':.006,'hfR':33,'kbR':14,'haR':4,'hL':(.40,1.24,.16),'thL':(0,1,0),'elL':(.5,-1,-.3),**HR},2.4,ROUND(4),legR='fk',lf='w',root='balx',armL='ik',hand='w',flow=True,rig='grip',gear=support,camera=(.7,.1,1),lk='seated-ankle-circles')
    # ------------------------------------------------ standing stretches
    stand('Middle Back Stretch','standing-trunk-twist-tl1','Standing Trunk Twist Stretch','ob ub.5 lb.5',[dict(twist=0),dict(twist=44,pturn=10,look=16),dict(twist=-44,pturn=-10,look=-16)],{**HIPS,'fw':.10},8.0,ALT,camera=(.4,.2,1))
    stand('Overhead Stretch','interlaced-overhead-stretch-tl1','Interlaced Overhead Stretch','la ub.5 fa.4 co.3',[dict(h=(-.105,.30,.16),el=(1,-.3,.2)),dict(h=(-.11,.60,.02),el=(1,0,.3),sh=(0,.02,0),bend=-4)],{'th':(0,0,-1)},arm='ik',rig='palm',camera=(.6,.16,1))
    stand('Upward Stretch','upward-stretch-tl1','Palms-Together Upward Stretch','la fd.5 ub.5',[dict(h=(-.125,.02,.30),el=(1,-.8,.1)),dict(h=(-.125,.61,-.03),el=(1,0,.3),sh=(0,.02,0),bend=-6)],{'th':(0,0,-1)},arm='ik',rig='palm',camera=(.6,.16,1))
    stand('Upper Back Stretch','interlaced-forward-reach-tl1','Interlaced Forward Reach','ub rd.6 tp.5',[dict(h=(-.105,-.10,.34),el=(1,-.2,-.1)),dict(h=(-.11,-.05,.60),el=(1,.1,-.1),sh=(0,0,.045),bend=20,nod=22,lean=2)],{'th':(0,-1,0)},arm='ik',rig='palm',camera=(1,.2,.55))
    UPA=dict(uR=(.16,1,-.04),elR=(.3,0,1),twR=90)
    stand('Triceps Stretch','overhead-triceps-stretch-tl1','Overhead Triceps Stretch','tr la.4',[dict(ebR=120,side=0),dict(ebR=142,side=5,uR=(-.02,1,-.10))],{**UPA,'hL':(-.35,.30,-.05),'thL':(0,.2,-1),'elL':(1,.5,0)},armL='ik',camera=(.3,.16,1))
    stand('Tricep Side Stretch','cross-body-shoulder-stretch-tl1','Cross-Body Arm Stretch','rd tr.7 ub.5',[dict(uR=(-.45,-.10,1),hL=(-.24,-.10,.26)),dict(uR=(-.95,-.02,.62),hL=(-.14,-.06,.21))],{'elR':(.4,-1,.1),'ebR':20,'twR':120,'thL':(0,1,.1),'elL':(.7,-1,-.1)},armL='ik',camera=(.3,.2,1))
    stand('Side Wrist Pull','side-wrist-pull-tl1','Side Wrist Pull','sd rd.8 fa.4',[dict(hL=(-.24,-.46,.22),hR=(.02,-.47,.24)),dict(hL=(-.46,-.20,.34),hR=(.13,-.20,.36),twist=0)],{'thL':(0,.3,1),'thR':(-1,.1,.2),'elL':(.3,-1,-.2),'elR':(1,-.3,-.3)},arm='ik',camera=(.3,.2,1))
    stand('Standing Biceps Stretch','standing-biceps-stretch-tl1','Standing Biceps Stretch','bi fd.8 ch.6',[dict(h=(-.11,-.52,-.17)),dict(h=(-.11,-.36,-.40),lean=5,bend=-5)],{'th':(0,-.6,-1),'el':(1,0,-.2)},arm='ik',rig='palm',camera=(-1,.2,-.25))
    stand('Standing Lateral Stretch','standing-side-stretch-tl1','Standing Side Stretch','ob la.8 ub.3',[dict(side=0),dict(side=26,pside=-4)],{'fw':.115,'drop':.012,**HEADL,**HR},camera=(.25,.18,1),af='c')
    stand('Standing Pelvic Tilt','standing-pelvic-tilt-tl1','Standing Pelvic Tilt','lb co.8 g.5',[dict(lean=15,bend=-22,nod=2),dict(lean=-12,bend=18,nod=2)],{**HIPS,'fw':.085,'drop':.03},4.2,[0,.5],flow=True,camera=(1,.16,.4),lk='seated-pelvic-tilt-anterior-posterior')
    stand('Standing Toe Touches','standing-toe-touch-tl1','Standing Toe Touch Stretch','h lb.7 ca.4',[dict(lean=2,u=(.10,-1,.10)),dict(lean=88,bend=38,nod=24,hip=(0,0,-.08),u=(.05,-1,.06))],{'fw':.06,'kn':(.05,0,1),'drop':.006,'el':(.4,0,-1),'eb':8,'tw':88},6.5,camera=(1,.18,.3),lk='romanian-deadlift')
    SPLT=lambda f,b:dict(fzR=f,fzL=b)
    stand('Standing Soleus And Achilles Stretch','standing-soleus-stretch-tl1','Standing Soleus Stretch','ca',[dict(drop=.01,hip=(0,0,-.04)),dict(drop=.085,hip=(0,0,-.02),lean=8)],{'fw':.055,'fo':3,**SPLT(.16,-.18),**HIPS},camera=(1,.14,.35),lk='knee-to-wall-ankle-dorsiflexion-test')
    stand('Standing Hip Flexors','standing-hip-flexor-stretch-tl1','Standing Hip Flexor Stretch','hf q.6',[dict(drop=.03,fpL=34),dict(drop=.085,fpL=42,hip=(0,0,.05),lean=-7,bend=-3)],{'fw':.055,'fo':3,**SPLT(.20,-.30),**HIPS},camera=(1,.16,.35),lk='half-kneeling-hip-flexor-rock')
    def wallg(g):z=max(max(g.grip(k,i)[2] for k in 'LR') for i in range(0,g.n,4))+.095;g.box([0,1.05,z+.03],[1.3,2.1,.06],0xDDE2E6,.01)
    stand('Calf Stretch Hands Against Wall','wall-calf-stretch-tl1','Wall Calf Stretch','ca h.3',[dict(hip=(0,0,-.02),lean=16,drop=.05),dict(hip=(0,0,.07),lean=22,drop=.068)],{'fw':.055,'fo':2,**SPLT(.14,-.42),'h':(.20,1.36,.68),'th':(-.3,1,0),'el':(.6,-1,-.1)},arm='ik',hand='w',gear=wallg,camera=(1,.16,.35),lk='knee-to-wall-ankle-dorsiflexion-test')
    stand('Calf Stretch Elbows Against Wall','forearm-wall-calf-stretch-tl1','Forearm Wall Calf Stretch','ca h.3',[dict(hip=(0,0,.02),lean=17,drop=.014),dict(hip=(0,0,.10),lean=23,drop=.030)],{'fw':.06,'fo':2,'fz':-.34,'h':(.10,1.52,.50),'th':(-.3,.2,-1),'el':(.25,-1,.25)},arm='ik',hand='w',gear=wallg,camera=(1,.16,.35),lk='knee-to-wall-ankle-dorsiflexion-test')
    def step(h,z,w=.5,d=.32):return lambda g:g.box([0,h*g.S/2,z],[w,h*g.S,d],WOOD,.012)
    stand('Standing Gastrocnemius Calf Stretch','heel-step-calf-stretch-tl1','Heel on Step Calf Stretch','ca h.7',[dict(lean=20,drop=.05,hip=(0,0,-.10),hR=(.02,-.50,.28),fpR=-14),dict(lean=66,bend=20,drop=.085,hip=(0,0,-.13),hR=(.02,-.50,.42),fpR=-32)],{'fw':.065,'fo':2,'fzR':.36,'fyR':.16,'fzL':-.10,'kn':(.06,0,1),'thR':(-1,.2,0),'elR':(.5,0,-1),'uL':(.10,-1,.34),'elL':(.7,0,-1),'ebL':30,'twL':160},6.5,armR='ik',gear=step(.15,.42),camera=(1,.18,.35),lk='romanian-deadlift')
    stand('Standing Hamstring and Calf Stretch','standing-belt-hamstring-stretch-tl1','Standing Hamstring and Calf Stretch with Belt','h ca.8',[dict(lean=24,drop=.05,hip=(0,0,-.10),fpR=-8,h=(-.10,-.44,.26)),dict(lean=46,bend=6,drop=.085,hip=(0,0,-.14),fpR=-30,h=(-.10,-.40,.22))],{'fw':.065,'fo':2,'fzR':.34,'fzL':-.10,'kn':(.06,0,1),'th':(0,.4,1),'el':(.5,0,-1)},6.5,arm='ik',rig='grip',gear=lambda g:strap(g,'R'),camera=(1,.18,.35),lk='romanian-deadlift')
    stand('Standing Elevated Quad Stretch','bench-quad-stretch-tl1','Rear-Foot Elevated Quad Stretch','q hf.9',[dict(drop=.01,hip=(0,0,.02)),dict(drop=.075,hip=(0,0,.0),lean=-5)],{'fw':.065,'fo':3,'fzR':.06,'fzL':-.46,'fyL':.50,'fpL':116,'knL':(.02,-1,.2),**HIPS},gear=lambda g:(lambda q:(g.slab([0,q[1]-.075,q[2]-.03],UP_,(.9,.30,.07)),[g.beam([s*.34,0,q[2]-.03],[s*.34,q[1]-.11,q[2]-.03],.05) for s in(-1,1)]))(g.at('ankleL')),camera=(1,.16,.4),lk='half-kneeling-hip-flexor-rock')
    RS=dict(hip=(0,.42,-.08),lean=68,fzR=.34,fwR=.07,fzL=-.78,fpL=56,knL=(.05,-.4,1),fl=1,hw=(.20,0,.36),h=(.2,-.5,.1))
    ex("Runner's Stretch",'hf h.8 g.5',[RS,{**RS,'hip':(0,.60,-.17),'lean':88,'bend':10,'fpL':50}],6.5,SLOW,dict(fw=.07,fo=3,kn=(.12,.3,1),th=(0,.2,1),el=(.5,0,-1),nod=-6),root='fix',arm='mix',palm=True,rig='palm-flat',gear=matf(-.95,.6),camera=(1,.2,.4));Q('runners-stretch-tl1',"Runner's Stretch",'spiderman-stretch')
    def hugb(g):r=.26;z=g.mid(0)[2]-.20;g.move(2,2*r,2*r,BLUE,lambda i:V(0,0,z),lambda i:V(0,2*r,z))
    stand('Hug A Ball','hug-a-ball-squat-stretch-tl1','Hug-a-Ball Squat Stretch','ad g.8 lb.7',[dict(drop=.215,lean=30),dict(drop=.245,lean=38,bend=10)],{'fw':.20,'fo':28,'kn':(.9,0,1),'h':(-.10,-.30,.46),'th':(-.5,.8,.2),'el':(1,-.3,.1)},arm='ik',root='bal',gear=hugb,camera=(.8,.2,1),lk='goblet-squat')
    # ------------------------------------------------ on a chair
    CH=dict(hip=(0,.55,-.26),fw=.10,fo=8,kn=(.2,0,1),lean=0);CB=dict(root='fix',rig='palm',gear=chair,camera=(1,.16,.7))
    def sit(name,mo,nm,m,keys,base={},sec=6.0,times=SLOW,lk='seated-thoracic-extension-chest-opener',**kw):ex(name,m,keys,sec,times,{**CH,**base},**{**CB,**kw});return Q(mo,nm,lk)
    SEATH=dict(h=(.215,.52,-.24),th=(0,0,1),el=(.5,0,-1))
    sit('Chair Leg Extended Stretch','chair-leg-abduction-stretch-tl1','Chair Extended Leg Swing','ad hf.8 q.6',[dict(hfR=86,kbR=88,haR=4,apR=0),dict(hfR=84,kbR=5,haR=2,apR=-14),dict(hfR=84,kbR=5,haR=38,apR=-14),dict(hfR=84,kbR=5,haR=2,apR=-14)],{**SEATH,'lean':-4},5.6,[0,.24,.52,.78],flow=True,legR='fk',lf='w',arm='ik',hand='w',rig='grip',lk='seated-hip-rotation-range-test')
    sit('Chair Lower Back Stretch','chair-side-bend-stretch-tl1','Chair Side Bend Stretch','ob la.8 lb.5',[dict(side=0,uR=(.35,1,.05)),dict(side=27,uR=(-.10,1,.05))],{'elR':(1,0,.2),'ebR':26,'twR':90,'hL':(.225,.52,-.22),'thL':(0,0,1),'elL':(.6,0,-1)},armL='ik',hand='w',af='c',camera=(.35,.16,1))
    sit('Chair Upper Body Stretch','chair-chest-stretch-tl1','Chair Chest Stretch','ch fd.9 bi.5',[dict(lean=2,hip=(0,.55,-.10)),dict(lean=24,bend=-10,hip=(0,.55,-.07))],{'h':(.20,.90,-.52),'th':(-.3,1,0),'el':(.5,.1,-1)},arm='ik',hand='w',soft=True,rig='grip',gear=lambda g:chair(g,-.27),camera=(-1,.18,.6))
    sit('Spinal Stretch','chair-twist-side-stretch-tl1','Seated Spinal Twist Stretch','ob lb.8 ub.6',[dict(twist=0),dict(twist=40,look=10),dict(twist=48,lean=44,bend=26,nod=10),dict(twist=40,look=10)],{**HEAD,'nod':10,'fw':.17,'fo':16},7.0,[0,.24,.54,.80],flow=True,af='c',camera=(.7,.2,1))
    # ------------------------------------------------ sitting on the floor: hips .11 m high, legs in the axes of the room
    FLR=dict(root='fix',leg='fk',lf='w',rig='palm',gear=matf(-.55,1.15),camera=(1,.22,.6));F0=dict(hip=(0,.108,0),hf=92,kb=4,ap=-4,ha=4,lean=-2)
    BF=dict(ft=(.045,-.030,.36),kn=(1,.10,.25),ap=10);BUT=dict(leg='ik')
    def fl(name,mo,nm,m,keys,base={},sec=6.5,times=SLOW,lk='romanian-deadlift',**kw):ex(name,m,keys,sec,times,{**F0,**base},**{**FLR,**kw});return Q(mo,nm,lk)
    fl('Seated Floor Hamstring Stretch','seated-single-leg-hamstring-stretch-tl1','Seated Single-Leg Hamstring Stretch','h lb.6 ca.4',[dict(lean=4,h=(.05,.30,.45)),dict(lean=46,bend=30,nod=10,h=(.05,.20,.84))],{'ftL':(-.0,-.030,.40),'knL':(1,.08,.25),'apL':20,'hR':(.14,.3,.5),'th':(-.3,1,0),'el':(.6,-.4,-.6)},legL='ik',arm='ik',hand='w',soft=True)
    [k.update(hL=(-.02,*k['h'][1:]),hR=(.17,*k.pop('h')[1:])) for k in O.NEW['seated-single-leg-hamstring-stretch-tl1']['spec']['keys']]
    PULL=[dict(lean=-4,apR=10,h=(.02,.38,.34)),dict(lean=14,bend=8,apR=-26,h=(.03,.36,.28))];PB={'th':(0,.6,.8),'el':(.7,-.5,-.8)};BK=dict(arm='ik',hand='w',rig='grip',gear=lambda g:(matf(-.55,1.15)(g),strap(g,'R')))
    fl('Seated Hamstring and Calf Stretch','seated-belt-hamstring-stretch-tl1','Seated Hamstring and Calf Stretch with Belt','ca h.9',PULL,PB,**BK)
    fl('Seated Calf Stretch','seated-calf-stretch-tl1','Seated Calf Stretch','ca h.5',[{**k,'lean':k['lean']*.5,'bend':0} for k in PULL],{**PB,'hfL':142,'kbL':102,'apL':-2,'haL':6},**BK)
    fl('Peroneals Stretch','seated-belt-foot-inversion-stretch-tl1','Seated Foot Inversion Stretch with Belt','ca ti.5',[dict(apR=4,arR=0),dict(apR=6,arR=-26)],{**PB,'lean':-2,'h':(.03,.37,.30),'hfR':98},lk='seated-ankle-circles',**BK)
    fl('Posterior Tibialis Stretch','seated-belt-foot-eversion-stretch-tl1','Seated Foot Eversion Stretch with Belt','ca ti.5',[dict(apR=4,arR=0),dict(apR=-4,arR=24)],{**PB,'lean':-2,'h':(.03,.37,.30),'hfR':98},lk='seated-ankle-circles',**BK)
    fl('The Straddle','seated-straddle-stretch-tl1','Seated Straddle Stretch','ad h.9 lb.5',[dict(lean=2,h=(.14,0,.30)),dict(lean=46,bend=24,nod=-4,h=(.16,0,.58))],{'ha':38,'ap':-2,'el':(.6,.1,-.8)},arm='flat',rig='palm-flat',camera=(.8,.28,1))
    fl('Groin and Back Stretch','butterfly-fold-stretch-tl1','Butterfly Fold Stretch','ad lb.9 ub.5',[dict(lean=0,bend=0),dict(lean=34,bend=46,nod=16)],{**BF,**HEAD},af='c',camera=(.8,.22,1),**BUT)
    fl('Seated Overhead Stretch','seated-side-bend-stretch-tl1','Seated Side Bend Stretch','ob la.8',[dict(side=0,hL=(.30,0,.02)),dict(side=27,hL=(.46,0,.06))],{**BF,**HEADR,'elL':(.4,.1,-1),'hyL':-60},armL='flat',af='c',camera=(.35,.22,1),**BUT)
    fl("Dancer's Stretch",'seated-crossed-leg-twist-stretch-tl1','Seated Crossed-Leg Twist','g ob.9 lb.6',[dict(twist=0,hR=(.26,0,-.12)),dict(twist=-46,pturn=-6,look=-16,hR=(.24,0,-.20))],{'ftR':(-.15,-.028,.40),'knR':(.10,1,.35),'apR':-14,'uL':(-.15,-.55,1),'elL':(1,-.4,0),'ebL':40,'twL':100,'hyR':-130,'elR':(.4,0,-1),'lean':-4},legR='ik',armR='flat',camera=(-.9,.24,1))
    fl('Chin To Chest Stretch','seated-chin-to-chest-stretch-tl1','Seated Chin-to-Chest Stretch','ne tp.6 ub.5',[dict(nod=0),dict(nod=40,bend=12)],{**BF,'hd':(.07,.10,-.10),'el':(1,-.2,.9)},af='c',lk='neck-extension',camera=(1,.18,.6),**BUT)
    def stick(g,mat=True):mat and matf(-.55,1.0)(g);d=lambda i:unit(g.grip('R',i)-g.grip('L',i));g.rod(lambda i:g.grip('L',i)-d(i)*.08,lambda i:g.grip('R',i)+d(i)*.08,.013,DARK);g.rod(lambda i:g.mid(i)-d(i)*.13,lambda i:g.mid(i)+d(i)*.13,.022,0x3F5870)
    KU=dict(hf=142,kb=100,ap=-4,ha=6)
    sh=lambda t:dict(h=(.155,.52-.28*t,.40+.26*t),lean=10+12*t)
    fl('Anterior Tibialis-SMR','shin-roller-massage-tl1','Shin Massage with Roller Stick','ti ca.4',[sh(0),sh(.9)],{**KU,'th':(-1,0,0),'el':(1,-.1,-.4),'bend':12,'nod':10},3.0,REP,arm='ik',hand='w',rig='grip',gear=stick,lk='seated-ankle-circles')
    # ------------------------------------------------ self massage on a chair
    def pipe(g):chair(g);z=(g.sole('R',0,0,.0)[2]+g.sole('R',g.n//2,0,.0)[2])/2+.02;g.move(0,.07,.07,0x3F5870,lambda i:V(.02,.035,z+(g.sole('R',i)[2]-z)*.5),lambda i:V(.26,.035,z+(g.sole('R',i)[2]-z)*.5))
    sit('Foot-SMR','foot-roller-massage-tl1','Foot Massage with Roller','ca ti.4',[dict(fzR=.06),dict(fzR=.20)],{'fyR':.068,'fzL':.10,**TH},2.8,REP,gear=pipe,lk='seated-ankle-circles')
    sit('Neck-SMR','neck-roller-massage-tl1','Neck Massage with Roller Stick','ne tp.9',[dict(h=(.06,.02,-.13)),dict(h=(.06,.11,-.13))],{'th':(-1,0,0),'el':(1,.2,.5),'nod':10},3.0,REP,arm='ik',rig='grip',gear=lambda g:(chair(g),stick(g,False)),camera=(-.8,.2,-1),lk='neck-extension')
