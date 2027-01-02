"""New movements for the owner's priority list, fourth part (D-056): lever machines, glute ham raise, clean, pin squat, steps, jumps, band and stretch."""
import copy
import numpy as np
import lib
from lib import *                                                # noqa: F401,F403
from flow import skin_part
from gear import FRAME,STEEL,PAD,DARK,RUBBER,BLUE,WOOD,BAND,STRAP
from sets.a_squat import UP_,SIDES_
from sets.b_lunge import stepup
from sets.d_hinge import rdl
from sets.h_press import KBO
from sets.k_rows import KN,KNEEL,crow
from sets.m_core import floor,FEET,LEGF,matf
from sets.n_power import seq,jump,quicken,CB,OL,FLOOR_,KNEE,POWER,EXT,HIGH,catch,RACK,LOWR,TALL,CM,SD,LO_,MID_,box_,BX,top
from sets.g_push import plank
from moves_p1c import ssb
def add(O):
    def last(motion,name,like):
        e=lib.ALL.pop();e.update(id=motion,name=name,set=like);lib.ALL.append(e);O.NEW[motion]=e;return e
    def derive(src,motion,name,change,muscle=None,**k):
        e=copy.copy(O.find(src));e['spec']=copy.deepcopy(e['spec']);e.update(id=motion,name=name,**k)
        if muscle:e['muscles']=muscles(muscle)
        change(e['spec'],e);lib.ALL.append(e);O.NEW[motion]=e
    # SSB Front Squat: the bar rests on the back as in the SSB Squat; the handles are held higher, so the plates are in front of the body (owner, 2027-01-01)
    def front(s,e):
        b=s['base'];[b.pop(x,None) for x in('bar','gw')];b.update(h=(-.055,.050,.315),th=(0,.8,-.6),el=(.30,-1,.15),fo=26);s['modes'].pop('barf',None);s['modes'].update(arm='ik',af='c');e.update(prop=None,rig='grip',gear=ssb(True))
    derive('front-squat','safety-bar-front-squat-tl1','Safety Bar Front Squat',front)
    # Low Row Machine (owner's reference, 2027-01-01, "Machine Low Row for Lats"): on a seat with the feet in front on the floor, thigh pads over the legs;
    # the levers hang from a frame overhead, plates at the height of the head; the hands start low in front of the knees and are pulled back to the hips
    def lowrow(g):
        c=g.pad(('pelvis','thigh'),UP_,(.34,.36,.08),centre=g.at('hips')*V(0,1,1)+V(0,0,.03));za=max(g.sole(k,0)[2] for k in 'LR')+.34
        g.beam([0,.03,c[2]],[0,c[1]-.07,c[2]],.08);g.box([0,.03,c[2]-.08],[.55,.06,.10]);g.beam([0,.05,c[2]],[0,.05,za],.07);g.box([0,.03,za],[.90,.06,.10])
        H=[(g.grip('L',i)+g.grip('R',i))/2 for i in(0,g.n//2)];y=1.62;z=((H[0]@H[0]-H[1]@H[1])-2*y*(H[0][1]-H[1][1]))/(2*(H[0][2]-H[1][2]))
        K=(g.at('kneeL')+g.at('kneeR'))/2;t=K*.90+g.at('hips')*.10+V(0,.128,.0)
        g.beam([0,.05,t[2]+.16],[0,t[1],t[2]],.05);g.tube(t-X*.19,t+X*.19,.038,DARK)
        g.beam([0,.05,za],[0,y,za-.06],.09);g.beam([0,y,za-.06],[0,y,z],.08);g.tube([-.40,y,z],[.40,y,z],.03)
        for s,k in SIDES_:
            x=s*.345;A=V(x,y,z);h=lambda i,k=k:g.grip(k,i);n=lambda i,h=h,x=x:V(x,*h(i)[1:]);u=lambda i,A=A,n=n:unit(n(i)-A)
            g.move(1,.05,.05,FRAME,lambda i,A=A:A,n);g.rod(n,lambda i,h=h:h(i),.014);g.handle(k,.07);m=lambda i,A=A,u=u:A+u(i)*.34
            g.move(0,.38,.38,RUBBER,lambda i,m=m,s=s:m(i)+X*s*.10,lambda i,m=m,s=s:m(i)+X*s*.16);g.rod(lambda i,m=m:m(i),lambda i,m=m,s=s:m(i)+X*s*.22,.02)
    # 2027-01-01: "should be more leaned in at angled": the trunk stays leaned forward from the hips, also at the end of the pull
    LR=dict(hip=(0,.52,0),fw=.11,fo=8,fy=.0,fz=.57,fp=0,kn=(.15,1,.4))
    crow('Machine Low Row','ub la.9 rd.7 bi.6 lb.3',None,None,(-.2,.5,.85),(.20,-.35,-1),None,gear=lowrow,base=LR,keys=[dict(h=(.085,-.30,.49),lean=33,bend=3),dict(h=(.07,-.33,-.10),lean=28,bend=-5)]);last('machine-plate-loaded-low-row-tl1','Machine Plate-Loaded Low Row','k_rows')
    # Vertical Leg Press: flat on the back, the legs push the sled straight up
    def vertical(g):
        b=g.pad(('chest','pelvis'),UP_,(.40,1.02,.08));g.feet(b,b[2]-.36,b[2]+.34,.62)
        P=lambda i:(g.sole('L',i,.0,.02)+g.sole('R',i,.0,.02))/2*V(0,1,1);y=[g.skin(('footL','footR'),None,1)[:,1].max() for _ in(0,)];Q=[skin_part(g.b,('footL','footR'),1).pose(g.M[i])[:,1].max() for i in range(g.n)];z=P(0)[2]
        def c(i):
            q=skin_part(g.b,('footL','footR'),2).pose(g.M[i])[:,1];return V(0,np.sort(q)[-6:].mean()+.004,z)
        g.move(1,.62,.36,DARK,lambda i:c(i),lambda i:c(i)+V(0,.035,0))
        for s in(-1,1):
            g.beam([s*.42,.03,z],[s*.42,2.05,z],.06);g.move(1,.10,.10,FRAME,lambda i,s=s:c(i)+V(s*.42,-.03,0),lambda i,s=s:c(i)+V(s*.42,.13,0));g.move(0,.44,.44,RUBBER,lambda i,s=s:c(i)+V(s*.52,.05,0),lambda i,s=s:c(i)+V(s*.62,.05,0));g.box([s*.42,.03,z-.1],[.08,.06,.95])
        g.rod(lambda i:c(i)+V(-.70,.05,0),lambda i:c(i)+V(.70,.05,0),.02);g.beam([-.42,2.05,z],[.42,2.05,z],.06);g.handles()
    d=.118;ex('Machine Vertical Leg Press','q g.8 h.5 ad.3',[dict(ft=(d,.845,-.02)),dict(ft=(d,.475,-.02))],4.0,LOWER,{'hip':(0,.50,0),'lean':-90,'fp':-180,'fo':6,'kn':(.35,.2,-1),'u':(.28,-1,-.06),'el':(1,0,-.3),'eb':14,'tw':170,'nod':5},root='fix',leg='ik',af='c',rig='grip',gear=vertical,camera=(1,.24,.75));last('machine-vertical-leg-press-tl1','Machine Vertical Leg Press','c_legs')
    # Pit Shark: platform, belt and chain to a lever between the feet, plates at the far end, two upright handles
    def shark(posts=True):
        def g_(g):
            z0=(g.at('ankleL')+g.at('ankleR'))[2]/2+.06;g.box([0,.05,z0],[.95,.10*g.S,.80],0x3A4048);P=V(0,.34,z0+1.12);hip=lambda i:g.at('hips',i);e=lambda i:V(0,max(hip(i)[1]-.50,.19),z0+.16)
            m=lambda i:e(i)+(P-e(i))*.58;g.move(1,.055,.055,FRAME,e,lambda i:P);B=lambda i:hip(i)+V(0,-.07,.13);H=None if posts else g.mid
            if posts:g.cable(B,e,.008)
            else:g.cable(B,H,.008);g.cable(H,e,.008);g.bar(.03)
            for s in(-1,1):
                g.move(1,.045,.012,STRAP,lambda i,s=s:hip(i)+V(s*.13,.02,.09),B);g.move(0,.36,.36,RUBBER,lambda i,s=s:m(i)+V(s*.06,0,0),lambda i,s=s:m(i)+V(s*.15,0,0));g.beam([s*.10,.02,P[2]],[s*.10,P[1]+.03,P[2]],.05)
            g.rod(lambda i:m(i)-X*.20,lambda i:m(i)+X*.20,.02);g.box([0,.03,z0+.75],[.10,.06,.80]);g.box([0,.03,P[2]],[.7,.06,.10]);g.tube(P-X*.13,P+X*.13,.022)
            if posts:
                for s,k in SIDES_:x,y,z=g.grip(k,0);g.beam([x,.05,z],[x,y-.10,z],.05);g.tube([x,y-.10,z],[x,y+.12,z],.016,RUBBER)
        return g_
    def pit(s,e):s['base'].update(h=(.225,1.00,.40),th=(0,1,0),el=(.5,-1,-.3));e['gear']=shark()
    derive('belt-squat','pit-shark-belt-squat-tl1','Pit Shark Belt Squat',pit)
    # Romanian Deadlift Pitshark: the belt pulls down and forward, the hands slide down on the chain
    def chain(g):shark(False)(g)
    rdl('Pit Shark Romanian Deadlift','h g.95 lb.65 ad.4',58,.05-.10/1.82,base=dict(fy=.10,th=(-1,0,0),el=(.9,-.2,-.5)),top=dict(drop=.004-.10/1.82,lean=2,h=(-.075,-.47,.20)),low=dict(h=(-.075,-.50,.15)),prop=None,arm='ik',rig='grip',gear=chain);last('pit-shark-romanian-deadlift-tl1','Pit Shark Romanian Deadlift','d_hinge')
    # Ab Crunch Machine: sitting upright, pads on the shoulders, pull down with the stomach
    def crunch(g):
        c=g.pad(('pelvis','thigh'),UP_,(.38,.40,.08),centre=g.at('hips')*V(0,1,1)+V(0,0,.06));g.beam([0,.03,c[2]],[0,c[1]-.07,c[2]],.08);g.box([0,.03,c[2]-.18],[.5,.06,.62]);ax=g.at('waist')*V(0,1,1)+V(0,-.02,-.02);zt=ax[2]-.62
        T=lambda i,v:g.at('waist',i)+g.M[i][1][:,:3]@(V(*v)*g.S);g.move(1,.34,.07,PAD,lambda i:T(i,(0,.10,-.175)),lambda i:T(i,(0,.40,-.175)))
        for s,k in SIDES_:
            on=g.lay(lambda i,k=k,s=s:T(i,(s*.135,.50,.0)),lambda i:g.M[i][1][:,:3]@Y,('chest','upper'+k),.10,.045,axis=Z);g.move(0,.09,.09,PAD,lambda i,q=on:q(i)-g.M[i][1][:,:3]@Z*.12,lambda i,q=on:q(i)+g.M[i][1][:,:3]@Z*.12)
            g.handle(k);J=lambda i,s=s:T(i,(s*.30,.44,-.18));g.move(1,.045,.045,FRAME,lambda i,s=s:V(s*.30,*ax[1:]),J);g.rod(J,lambda i,k=k:g.grip(k,i),.014);g.rod(J,lambda i,q=on:q(i)-g.M[i][1][:,:3]@Z*.10,.016,FRAME);g.beam([s*.30,.03,ax[2]],[s*.30,ax[1]+.03,ax[2]],.05)
        g.rod(lambda i:T(i,(-.30,.44,-.18)),lambda i:T(i,(.30,.44,-.18)),.02,FRAME);g.beam([-.30,.05,ax[2]],[.30,.05,ax[2]],.05);g.cable(g.tower(zt,1.5,height=1.9),lambda i:T(i,(0,.44,-.20)))
    ex('Machine Ab Crunch','co ob.3',[dict(lean=-4,bend=0),dict(lean=4,bend=42,nod=10)],3.0,REP,{**SITTING,'h':(.01,.06,.14),'th':(0,1,.2),'el':(.45,-1,.35)},af='c',arm='ik',root='fix',rig='grip',gear=crunch,camera=(1,.2,.75));last('machine-seated-ab-crunch-tl1','Machine Seated Ab Crunch','m_core')
    # Ghd: glute ham raise, the knees on the pad, the body in one line from level to upright
    KH=.80;nordic=lambda L:dict(lean=L,kb=max(4,92-L))
    def ghd(g):
        k=(g.at('kneeL')+g.at('kneeR'))/2;m=k[1]-.072;g.tube([-.28,m-.125,k[2]-.01],[.28,m-.125,k[2]-.01],.125,PAD)
        r=g.roller(.86,-.085,'LR')(0);r2=g.roller(.74,.085,'LR')(0);f=(g.sole('L',0)+g.sole('R',0))/2;g.slab([0,f[1],f[2]-.060],V(0,0,1),(.50,.34,.03),FRAME,.008);zb=f[2]-.10
        g.beam([0,.05,zb],[0,r2[1],zb],.07);g.beam([0,.05,k[2]+.03],[0,m-.2,k[2]+.03],.08);g.beam([0,.06,zb-.1],[0,.06,k[2]+.55],.07);[g.box([0,.03,z],[.75,.06,.08]) for z in(zb,k[2]+.45)]
        for s in(-1,1):g.beam([s*.24,r[1],r[2]],[s*.24,r2[1],r2[2]],.03);g.beam([s*.24,(r[1]+r2[1])/2,r2[2]],[0,(r[1]+r2[1])/2,zb],.04)
    ex('Glute Ham Raise','h g.7 ca.4 lb.4',[{**nordic(10),**CHEST},{**nordic(84),**CHEST}],4.6,LOWER,dict(pin=(0,KH,0),hf=2,ha=4,ap=8),root='pin',at='knees',leg='fk',af='c',gear=ghd,camera=(1,.2,.55));last('glute-ham-raise-tl1','Glute Ham Raise','c_legs')
    # Sissy Squat: on the sissy bench, without a weight, the trunk leans back
    def sissy(s,e):
        [s['base'].pop(x,None) for x in('h','th')];s['base'].update(CHEST);s['modes'].pop('arm',None);e.update(prop=None,held=None,rig='palm');a,b=s['keys'];a.update(lean=-2);b.update(lean=-34,hip=(0,.63,-.36),nod=8)
    derive('machine-goblet-sissy-squat','machine-sissy-squat-tl1','Machine Sissy Squat',sissy,'q hf.5 co.4')
    # Cross Body Crunches: always the same elbow to the same knee, the other leg stays long
    floor('Cross-Body Crunch','ob co.95 hf.5',[dict(lean=-87,bend=6,twist=0,hfL=128,kbL=58),dict(lean=-84,bend=34,twist=24,hfL=172,kbL=112)],2.6,REP,{'hfR':106,'kbR':10,'ha':1,'ap':20,'nod':10,**HEAD},**LEGF);last('cross-body-crunch-tl1','Cross-Body Crunch','m_core')
    # Clean: from the floor, caught deep in the front squat
    seq('Barbell Clean',CM,[(0,FLOOR_),(.12,KNEE),(.20,POWER),(.25,EXT),(.30,HIGH),(.40,catch(.27,16)),(.46,catch(.28,16)),(.60,RACK),(.67,RACK),(.77,LOWR),(.84,TALL),(.92,KNEE)],6.0,CB,**OL,quick=[(.20,.40)]);last('barbell-clean-tl1','Barbell Clean','n_power')
    # Pin Squat: the bar comes to rest on the pins for a moment
    def pins(g):
        b=g.bars[int(np.argmin(g.bars[:,1]))]
        for s in(-1,1):
            x=s*.56
            for z in(b[2]-.50,b[2]+.50):g.beam([x,0,z],[x,2.1,z],.06)
            g.box([x,.03,b[2]],[.08,.06,1.2]);g.tube([x,b[1]-.034,b[2]-.56],[x,b[1]-.034,b[2]+.56],.018,STEEL);g.beam([x,2.07,b[2]-.5],[x,2.07,b[2]+.5],.05)
        g.beam([-.56,2.07,b[2]-.5],[.56,2.07,b[2]-.5],.05)
    def pin(s,e):s['times']=rep((.05,.42,.62,.93));e.update(seconds=5.2,gear=pins)
    derive('barbell-squat','barbell-pin-squat-tl1','Barbell Pin Squat',pin)
    # Seated Box Jump: up from a seat, no step before the jump
    SIT=dict(drop=.243,hip=(0,0,-.20),lean=12,u=(.16,-.62,.55),eb=40,nod=-4);FW=dict(drop=.235,hip=(0,0,-.12),lean=40,u=(.24,-.80,-.62),nod=-10)
    def seats(g):
        box_(BX,.74)(g);h=g.skin(('pelvis','thighL','thighR'),1,1);z=g.at('hips')[2];m=h[h[:,2]<z+.08];y=m[:,1].min()-.002;g.box([0,y/2,z-.14],[.50,y,.38],WOOD,.015)
    t8=lambda **m:{**top(**m),'fz':.68,**({} if 'hip' in m else {'hip':(0,0,.68)})}
    jump('Seated Box Jump',[(0,SIT),(.10,SIT),(.19,FW),(.255,{**MID_,'hip':(0,0,.06),'lean':12}),(.33,dict(drop=-.40/1.82,fy=.66,fz=.38,fp=18,lean=16,u=(.18,.1,1),eb=30,hip=(0,0,.38),kn=(.15,.4,1))),(.41,t8(drop=.13-BX/1.82,lean=30,u=(.2,-.5,1),eb=30)),(.53,t8(drop=.006-BX/1.82,u=(.2,-1,.05))),(.60,t8(drop=.006-BX/1.82,u=(.2,-1,.05))),(.68,{'fzL':.30,'fyL':BX*.95,'fpL':10,'fzR':.68,'fyR':BX,'hip':(0,0,.52),'drop':.02-BX/1.82,'lean':6,'u':(.28,-1,.1)}),(.75,{'fzL':.0,'fyL':0,'fpL':10,'fzR':.64,'fyR':BX,'fpR':22,'hip':(0,0,.08),'drop':.03,'lean':10,'u':(.28,-1,.1)}),(.82,{'fzR':.14,'fyR':.16,'fpR':24,'hip':(0,0,.01),'drop':.01,'u':(.22,-1,.05)}),(.87,dict(drop=.03,lean=10,u=(.2,-1,.1)))],5.4,root='high',gear=seats,camera=(1,.16,.55));last('seated-box-jump-tl1','Seated Box Jump','n_power')
    # Step Up Press: dumbbells at the shoulders on the way up, overhead on the box
    stepup('Dumbbell Step-Up to Press','q g.95 fd.8 tr.6 h.4 co.4',SHOULDERS,prop='dumbbell',held='LR',sec=6.2);e=last('dumbbell-step-up-press-tl1','Dumbbell Step-Up to Press','b_lunge');k=e['spec']['keys'];k.append({**k[4],**dict(u=(.16,1,.04),el=(1,-.3,.2),eb=12,tw=92)});e['spec']['times']=[(0,0),(.03,0),(.16,1),(.20,1),(.28,2),(.35,3),(.42,4),(.44,4),(.55,5),(.60,5),(.70,4),(.72,4),(.79,3),(.85,2),(.90,1),(.97,0),(1,0)]
    # Dumbbell Pass Through: high plank, drag the dumbbell under the body from one side to the other, one arm each way
    a,back,L=plank(0)
    def drag(g):
        n=g.n-1;t0,t1,t2,t3=[int(x*n) for x in(.14,.38,.62,.86)];A,B=V(-.40,.0,.0),V(.40,.0,.0)
        def at(i):
            p=g.grip('R',i) if i<n*.5 else g.grip('L',i)
            if i<=t0:q=g.grip('R',t0)
            elif i<t1:q=g.grip('R',i)
            elif i<=t2:q=g.grip('R',t1)
            elif i<t3:q=g.grip('L',i)
            else:q=g.grip('L',t3)
            return V(q[0],.075,q[2])
        D=Z*.05
        g.rod(lambda i:at(i)-Z*.07,lambda i:at(i)+Z*.07,.016)
        for s in(-1,1):g.move(0,.15,.15,RUBBER,lambda i,s=s:at(i)+Z*s*.065,lambda i,s=s:at(i)+Z*s*.145)
        g.mat(-1.7,.35)
    G=dict(y=.075)
    r=lambda x,y=.075,z=-.20:dict(hR=(x,y/1.82,z));l=lambda x,y=.075,z=-.20:dict(hL=(x,y/1.82,z))
    ex('Dumbbell Plank Pass-Through','co ob.9 fd.6 tr.4 g.3 la.4',[dict(),{**r(-.20),'twist':6},{**r(.20),'twist':-8},dict(),{**l(-.20),'twist':-6},{**l(.20),'twist':8}],5.6,[(0,0),(.14,1),(.38,2),(.50,3),(.62,4),(.86,5),(1,0)],{'lean':90-a,'ap':a-24,'pin':(0,0,-back-L),'th':(0,0,1),'el':(.6,.1,-.8),'kb':3,'ha':11,'nod':-10},own=lambda S:dict(h=(.17,.058/S,0)),root='pin',at='tips',leg='fk',arm='ik',hand='w',rig='grip',gear=drag,camera=(.9,.3,.7));last('dumbbell-plank-pass-through-tl1','Dumbbell Plank Pass-Through','m_core')
    # Shoulder Stretch: one arm straight across the chest, the other forearm draws it in
    ex('Cross-Body Shoulder Stretch','rd sd.5 ub.4',[dict(uR=(-.82,-.06,.56),uL=(.16,-.34,.94),ebL=104),dict(uR=(-.90,-.05,.40),uL=(.16,-.30,.90),ebL=112,twist=2)],5.0,HOLD,{**FEET0,'elR':(.3,-1,.3),'ebR':10,'twR':70,'elL':(.45,-1,.25),'twL':150},af='c',camera=(.45,.16,1));last('cross-body-shoulder-stretch-tl1','Cross-Body Shoulder Stretch','g_push')['like']='support-hold'
    # Banded Delt Fly: bent over, the band under both feet, arms out to the sides
    def band(g):
        for s,k in SIDES_:g.stretch(g.underfoot(k) ,lambda i,k=k:g.grip(k,i),.022);g.handle(k,.045,BAND)
    derive('dumbbell-rear-delt-fly','band-rear-delt-fly-tl1','Band Rear Delt Fly',lambda s,e:None,prop=None,held=None,rig='grip',gear=band)
    # Kneeling Clean and Kneeling Clean To Press: dumbbells, tall on both knees
    HT=dict(h=(.035,-.57,.10));HG=dict(lean=26,hf=26,h=(.035,-.55,.14),nod=-6);UPK=dict(lean=-3,hf=-3,h=(.0,-.30,.24),el=(1,.5,-.2),sh=(0,.04,0));RK=dict(h=(.06,.07,.205),el=(.5,-1,.4),th=(-.6,0,-.8));PR=dict(h=(.0,.63,-.01),el=(1,-.4,.3),th=(-1,0,-.2),sh=(0,.03,0))
    KB_={**KN,'th':(-1,0,.3),'el':(.9,0,-.5)}
    for name,motion,st,sec,m in(('Dumbbell Kneeling Clean','dumbbell-kneeling-clean-tl1',[(0,HT),(.10,HT),(.26,HG),(.38,UPK),(.48,RK),(.66,RK),(.80,UPK),(.90,HT)],3.2,'g tp.8 sd.6 fd.7 h.5 bi.5 co.4'),('Dumbbell Kneeling Clean to Press','dumbbell-kneeling-clean-to-press-tl1',[(0,HT),(.07,HT),(.18,HG),(.26,UPK),(.33,RK),(.40,RK),(.54,PR),(.62,PR),(.74,RK),(.79,RK),(.88,UPK),(.95,HT)],4.6,'fd g.8 tr.7 sd.7 tp.7 h.5 co.4')):
        seq(name,m,st,sec,KB_,prop='dumbbell',held='LR',arm='ik',**KNEEL,gear=lambda g:g.mat(-.70,.30),camera=(1,.2,.6));last(motion,name,'h_press' if 'press' in motion else 'j_arms')
    # Static Lunge and Stationary Lunge: the feet stay where they are, hands on the hips
    def static(s,e):s.update(keys=[dict(drop=.035,lean=3),dict(drop=.212,lean=5)],times=rep(LOWER) if len(LOWER)==4 else LOWER);e['seconds']=3.8
    derive('split-squat-isometric-hold','bodyweight-static-lunge-tl1','Bodyweight Static Lunge',static)
FEET0=dict(fw=.085,fo=8,drop=.004,lean=0)
