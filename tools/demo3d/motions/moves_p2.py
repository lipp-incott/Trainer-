"""New movements for the owner's priority list, P2 (D-056). The exercise's own instructions in the library decide which form is meant."""
import copy
import numpy as np
import lib
from lib import *                                                # noqa: F401,F403
from gear import FRAME,STEEL,PAD,DARK,RUBBER,BLUE,WOOD,BAND,STRAP
from sets.a_squat import UP_,SIDES_
from sets.b_lunge import stepup,BACK,BB
from sets.d_hinge import thrust,GM,LAPD,ID,flat_db
from sets.e_glutes import sidemat,loop,calf
from sets.f_bench import bar_press
from sets.g_push import pushup,DIP,bars
from sets.h_press import two,seat_back
from sets.i_raise import SW,shrug,FA,FB,LMS
from sets.j_arms import alternate,curl,c as C_
from sets.k_rows import SEAL,high_bench,stagrow,NT
from sets.n_power import seq,CB,OL,SN,ST_,SH_,SP,SE,SHI,TURN,soh,DOWNS,SM_
from sets.p_straps import frame,inverted,front as strapped
from sets.q_mobility import HK,HKM
from moves_p1c import landmine
def rings(A,R=.095):
    """Two gymnastics rings on straps, held in the hands. A: how high the straps hang, and how far forward (None: above the hands)."""
    def g_(g):
        z=g.grip('L',0)[2] if A[1] is None else A[1]*g.S;top=frame(g,z,A[0],1.0)
        for s,k in SIDES_:
            a=V(s*.24,top[1],z);h=lambda i,k=k:g.grip(k,i);u=lambda i,a=a,h=h:unit(a-h(i))
            def p(i,t,k=k,u=u,h=h):
                x=unit(g.across(k,i));n=u(i);n=unit(n-x*(n@x));return h(i)+n*R+(x*np.sin(t)-n*np.cos(t))*R
            T=np.linspace(0,2*np.pi,13);[g.rod(lambda i,t=t,p=p:p(i,t),lambda i,t=t,p=p:p(i,t+np.pi/6),.0145,WOOD) for t in T[:-1]]
            g.move(1,.03,.006,0xE0B23C,lambda i,a=a:a,lambda i,p=p:p(i,np.pi))
    return g_
def handles(g):
    """Farmer's walk handles: a frame with a grip on top and plates at both ends."""
    for s,k in SIDES_:
        g.handle(k,.075);q=lambda i,z,y=0.,k=k:g.grip(k,i)+V(0,y,z)
        for z in(-1,1):
            g.rod(lambda i,z=z,q=q:q(i,z*.09),lambda i,z=z,q=q:q(i,z*.16,-.13),.014,FRAME);g.rod(lambda i,z=z,q=q:q(i,z*.16,-.13),lambda i,z=z,q=q:q(i,z*.66,-.13),.022,FRAME)
            for w in(.44,.50):g.move(0,.34,.34,RUBBER,lambda i,z=z,w=w,q=q:q(i,z*w,-.13),lambda i,z=z,w=w,q=q:q(i,z*(w+.05),-.13))
        g.rod(lambda i,q=q:q(i,-.16,-.13),lambda i,q=q:q(i,.16,-.13),.014,FRAME)
def add(O):
    def last(motion,name,like,mistakes=None):
        e=lib.ALL.pop();e.update(id=motion,name=name,set=like,**({'like':mistakes} if mistakes else {}));lib.ALL.append(e);O.NEW[motion]=e;return e
    def derive(src,motion,name,change,muscle=None,**k):
        e=copy.copy(O.find(src));e['spec']=copy.deepcopy(e['spec']);e.update(id=motion,name=name,**k)
        if muscle:e['muscles']=muscles(muscle)
        change(e['spec'],e);lib.ALL.append(e);O.NEW[motion]=e;return e
    # Bench Press with bands: from the floor beside the bench to both ends of the bar
    def bands(s,e):
        old=e['gear']
        def g_(g):
            old(g)
            for s in(-1,1):z=g.bars[0][2];g.box([s*.80,.03,z],[.14,.06,.34],0x1F2328);[g.stretch(V(s*.80,.06,z+d),lambda i,s=s:g.bars[i]+V(s*.80,0,0),.024) for d in(-.11,.11)]
        e['gear']=g_
    derive('barbell-bench-press','barbell-banded-bench-press-tl1','Barbell Banded Bench Press',bands)
    # Monster Walk: one band at the ankles and one at the knees, forward
    derive('banded-monster-walk','double-band-monster-walk-tl1','Double-Band Monster Walk',lambda s,e:e.update(gear=lambda g:(loop(g,'shin',.88,.065,.035),loop(g,'thigh',.84,.085,.04))))
    derive('kettlebell-farmers-carry','farmers-walk-handles-tl1',"Farmer's Walk with Handles",lambda s,e:None,prop=None,held=None,gear=handles,rig='grip',like='kettlebell-farmers-carry')
    # Half kneeling: the back knee on a mat, the trunk upright
    def half(s,e):
        b=s['base'];[b.pop(x,None) for x in('fw','fo','kn','hip','drop','fz','fzL','fzR','fp','fpL','fpR','fy')];b.update({**HK,'lean':2});[k.pop('drop',None) for k in s['keys']];[k.pop('lean',None) for k in s['keys']];s['modes'].update(root='fix');old=e['gear'];e['gear']=lambda g:(HKM(g),old(g))
    def lm(s,e):e['gear']=landmine(2.05);half(s,e);s['base'].update(lean=8)
    derive('landmine-press','landmine-half-kneeling-press-tl1','Half-Kneeling Landmine Press',lm)
    from sets.m_core import side_cable
    def pal(s,e):e['gear']=side_cable(.93);half(s,e)
    derive('cable-pallof-press','cable-half-kneeling-pallof-press-tl1','Half-Kneeling Cable Pallof Press',pal)
    # Lateral raise machine with plates on its own arms
    def lateral(g):
        a,_=seat_back(g)
        for s,k in SIDES_:
            ax=g.at('shoulder'+k)+V(0,.02,-.24);d=lambda i,k=k:g.at('elbow'+k,i)-g.at('shoulder'+k,i);e=lambda i,k=k,s=s,d=d:g.at('elbow'+k,i)+d(i)*.02+unit(np.cross(d(i),Z))*-s*.062;q=lambda i,e=e,z=ax[2]:V(*e(i)[:2],z)
            g.move(1,.09,.06,PAD,lambda i,e=e:e(i)-Z*.09,lambda i,e=e:e(i)+Z*.12);g.move(1,.05,.05,FRAME,lambda i,ax=ax:ax,q);g.move(1,.04,.04,FRAME,q,lambda i,e=e:e(i)-Z*.08)
            n=lambda i,q=q,ax=ax:ax+unit(q(i)-ax)*.20;g.rod(lambda i,n=n:n(i),lambda i,n=n:n(i)-Z*.20,.02);g.move(0,.34,.34,RUBBER,lambda i,n=n:n(i)-Z*.07,lambda i,n=n:n(i)-Z*.13);g.beam([0,ax[1],ax[2]],ax,.06);g.handle(k)
        z=ax[2];g.beam([0,0,z-.05],[0,ax[1]+.05,z-.05],.08);g.box([0,.03,z-.05],[.9,.06,.10]);g.box([0,.03,z+.35],[.08,.06,.8])
    derive('machine-lateral-raise','machine-plate-loaded-lateral-raise-tl1','Machine Plate-Loaded Lateral Raise',lambda s,e:e.update(gear=lateral))
    # Weighted Sissy Squat: one hand on the rack, the other holds a plate on the chest
    def sissy(s,e):
        c={k:s['base'].pop(k) for k in('u','el','eb','tw')};s['base'].update({k+'L':v for k,v in c.items()});s['base'].update(ebL=c['eb']-20,hR=(.36,.96,.17),thR=(0,1,0),elR=(.5,-1,-.3));s['modes'].update(armL='fk',armR='ik',hand='w')
        def g_(g):
            T=lambda i,v:g.at('waist',i)+g.M[i][1][:,:3]@(V(*v)*g.S);q=g.lay(lambda i:T(i,(0,.27,.14)),lambda i:g.M[i][1][:,:3]@Z,('chest',),.16,.022,axis=Y);n=lambda i:g.M[i][1][:,:3]@Z;g.move(0,.36,.36,RUBBER,lambda i:q(i)-n(i)*.020,lambda i:q(i)+n(i)*.020);g.move(0,.05,.05,STEEL,lambda i:q(i)-n(i)*.022,lambda i:q(i)+n(i)*.022)
            P=g.grip('R',0);g.beam([P[0]+.05,0,P[2]],[P[0]+.05,2.1,P[2]],.06);g.beam([P[0]+.05,.035,P[2]-.5],[P[0]+.05,.035,P[2]+.5],.07)
        e.update(gear=g_,rig='grip')
    derive('sissy-squat','plate-sissy-squat-tl1','Plate Sissy Squat',sissy,'q hf.4 co.35',camera=(-.9,.2,.8))
    # Heel-Elevated Squat with the barbell
    def heel(s,e):
        b=s['base'];b.update(fw=.085,fo=12,kn=(.35,b['kn'][1],b['kn'][2]),fp=12,fy=.010);s['keys'][1].update(lean=27,drop=.262)
        def wedge(g):
            for k in 'LR':a=g.at('ankle'+k,0);g.box([a[0]*1.06,.022,a[2]-.02],[.16,.044,.12],0x1F2328,.006)
        e['gear']=wedge
    derive('barbell-squat','heel-elevated-barbell-squat-tl1','Heel-Elevated Barbell Squat',heel,'q g.65 ad.4 lb.35')
    thrust('Dumbbell Hip Thrust',GM,LAPD,gear=flat_db,**ID);last('dumbbell-hip-thrust-tl1','Dumbbell Hip Thrust','d_hinge')
    derive('banded-clamshell','bodyweight-clamshell-tl1','Clamshell',lambda s,e:e.update(gear=sidemat))
    # Ring Row, ring muscle up
    inverted('Ring Row','ub la.8 rd.7 bi.6 co.5',(.06,-.18,.16),(0,1,0),(.4,-.6,-1));last('ring-row-tl1','Ring Row','p_straps','suspension-inverted-row').update(gear=rings((2.55,.06)))
    K=dict(kb=72,ap=30)
    ex('Ring Muscle Up','la tr.8 ch.7 ub.7 bi.5 co.4',[dict(h=(.02,.74,.0),lean=2,hf=-6,el=(1,-.6,.2)),dict(h=(.0,.66,.20),lean=-16,hf=16),dict(h=(-.02,.06,.24),lean=-20,hf=26,el=(.5,-1,-.1)),dict(h=(.02,-.17,.14),lean=26,hf=30,el=(.3,.2,-1)),dict(h=(.06,-.60,.06),lean=5,hf=4,el=(.3,.2,-1)),dict(h=(.02,-.20,.14),lean=24,hf=22,el=(.3,.2,-1)),dict(h=(-.02,.06,.24),lean=-18,hf=14,el=(.5,-1,-.1))],5.0,[0,.12,.30,.43,.57,.74,.86],{'pin':(0,1.98,0),'th':(0,0,-1),'ha':2,'nod':-6,**K},arm='ik',root='pin',at='hands',leg='fk',rig='grip',flow=True,gear=rings((3.05,None)),camera=(1,.08,.6));last('ring-muscle-up-tl1','Ring Muscle Up','l_pulls','muscle-up')
    # Assisted Dip: the knees on a pad that pushes up
    def dips(g):
        bars(g);k=lambda i:(g.at('kneeL',i)+g.at('kneeR',i))/2+V(0,-.075,-.10);z=k(0)[2]-.62;g.move(1,.40,.30,PAD,lambda i:k(i)+V(0,-.07,0),k);g.move(1,.06,.06,FRAME,lambda i:k(i)+V(0,-.10,0),lambda i:V(0,k(i)[1]-.10,z));g.beam([0,0,z-.02],[0,2.05,z-.02],.08);g.tower(z-.10,.5,height=2.0)
    def adip(s,e):s['base'].update(hf=2,kb=90,ap=50);[k.update(lean=l) for k,l in zip(s['keys'],(3,16))];s['keys'][1].update(hip=(0,1.03,-.10),hf=4);e['gear']=dips
    derive('parallel-bar-dips','machine-assisted-dip-tl1','Machine Assisted Dip',adip,'tr ch.9 fd.6')
    # Cuban Press with two dumbbells
    derive('cuban-press','dumbbell-cuban-press-tl1','Dumbbell Cuban Press',lambda s,e:None,prop='dumbbell',held='LR')
    # Muscle Snatch from the middle of the thigh
    seq('Hang Muscle Snatch',SM_,[(0,ST_),(.13,SH_),(.24,SP),(.31,SE),(.38,SHI),(.46,{**TURN,'drop':.004}),(.56,soh()),(.72,soh()),(.86,DOWNS)],4.6,SN,**OL,quick=[(0.24,0.56)]);last('barbell-hang-muscle-snatch-tl1','Barbell Hang Muscle Snatch','n_power','barbell-muscle-snatch')
    # Single-Arm Cable Crossover: high pulleys, one arm stays in front, the other opens and comes back
    def cross(s,e):
        f=dict(uL=(.03,-.30,1),elL=(1,-.3,-.3),ebL=16,twL=20);s.update(keys=[{**f,**{k[:-1]+'R':v for k,v in f.items()}},{**f,'uR':(1,-.02,.06),'elR':(0,-.8,-.9),'ebR':24,'twR':20}],times=rep(REP));e.update(gear=two(2.0))
    derive('cable-high-to-low-fly','cable-single-arm-crossover-tl1','Single-Arm Cable Crossover',cross,'ch fd.4 co.3')
    # Front raises, one arm after the other, and with one arm on a low pulley behind
    derive('dumbbell-front-raise','dumbbell-alternating-front-raise-tl1','Dumbbell Alternating Front Raise',lambda s,e:(s.update(keys=alternate(FA,FB),times=ALT),e.update(seconds=5.2)))
    def one(s,e):
        a={'u':(.06,-1,.10),**{k:v for k,v in FA.items() if k!='u'}};s['keys']=[{k+'L':v for k,v in a.items()},{k+'L':v for k,v in FB.items()}];s['base'].update({k+'R':v for k,v in HIPS.items()});e['gear']=lambda g:(lambda p:g.cable(p,g.d_handle('L',p)))(g.tower(-.62,.16,x=-.30))
    derive('cable-front-raise','cable-single-arm-front-raise-tl1','Cable Single-Arm Front Raise',one)
    a,b=C_(tw=(88,4));curl('Alternating Dumbbell Curl',keys=alternate(a,b),sec=5.2,times=ALT,prop='dumbbell',held='LR');last('dumbbell-alternating-curl-tl1','Dumbbell Alternating Curl','j_arms','alternating-hammer-curl')
    # Kettlebell press, sitting on the floor with the legs apart, one arm
    from sets.h_press import KBO,REST
    def floorpress(s,e):
        s.update(keys=[{k+'L':v for k,v in x.items()} for x in KBO]);b=s['base'];[b.pop(x,None) for x in('fw','fo','kn','drop','th','el')];b.update(hip=(0,.105,0),lean=0,hf=90,kb=5,ha=26,ap=-8,uR=(.62,-1,-.10),elR=(.4,0,-1),ebR=14,twR=80);s['modes'].update(root='fix',leg='fk',lf='w',arm='fk',armL='ik');e['gear']=lambda g:g.mat(-.4,1.1,1.1)
    derive('two-arm-kettlebell-military-press','kettlebell-floor-seated-press-tl1','Kettlebell Floor-Seated Press',floorpress,'fd sd.7 tr.7 co.6 ob.3',held='L')
    # Flat on the chest on a high bench: rear raises with both arms, and with one arm while the other holds the bench
    PR={**SEAL};RA=dict(u=(.10,-.06,1),el=(1,0,.1),eb=12,tw=10);RB=dict(u=(1,-.04,.06),el=(0,-.2,-1),eb=14,tw=10)
    from sets.i_raise import REAR,RM
    PK=dict(af='c',root='fix',leg='fk',rig='grip',gear=high_bench,prop='dumbbell',camera=(1,.22,.5))
    ex('Prone Rear Delt Raise',RM,REAR,3.2,REP,PR,held='LR',**PK);last('dumbbell-prone-rear-delt-raise-tl1','Dumbbell Prone Rear Delt Raise','i_raise')
    def R1(k):return {n+'L':v for n,v in k.items()}
    ex('Prone Single-Arm Lateral Raise',RM,[R1(k) for k in REAR],3.2,REP,{**PR,'hR':(-.045,.27,.155),'thR':(0,0,-1),'elR':(1,0,.35)},held='L',arm='fk',armR='ik',**{**PK,'camera':(-1,.24,.5)});last('dumbbell-prone-single-arm-lateral-raise-tl1','Dumbbell Prone Single-Arm Lateral Raise','i_raise')
    # Close push-up: hands closer than the shoulders, elbows along the trunk
    pushup('Close-Grip Push-Up','tr ch.8 fd.6 co.4',wide=.150,el=(.35,.1,-1),low=.21);last('close-grip-push-up-tl1','Close-Grip Push-Up','g_push')
    # Donkey calf raise in the machine: a lever pad on the lower back
    def donkey(g):
        ax=V(0,1.02*g.S,.95);p=g.lay(lambda i:g.at('hips',i)+V(0,.14,-.02),UP_,('pelvis','thighL','thighR','chest'),.20,.055,press=.006);g.rod(lambda i:p(i)-X*.20,lambda i:p(i)+X*.20,.055,PAD)
        for s,k in SIDES_:
            J=lambda i,s=s:p(i)+V(s*.30,.02,0);g.move(1,.05,.05,FRAME,lambda i,s=s:V(s*.30,*ax[1:]),lambda i,J=J,s=s:J(i)+unit(J(i)-V(s*.30,*ax[1:]))*.34);g.beam([s*.30,0,ax[2]],[s*.30,ax[1]+.03,ax[2]],.06);m=lambda i,J=J,s=s:J(i)+unit(J(i)-V(s*.30,*ax[1:]))*.24;g.move(0,.36,.36,RUBBER,lambda i,m=m,s=s:m(i)+X*s*.03,lambda i,m=m,s=s:m(i)+X*s*.09);g.tube(g.grip(k,0)-Z*.07,g.grip(k,0)+Z*.07,.016,RUBBER);g.beam([s*.30,g.grip(k,0)[1],ax[2]],[g.grip(k,0)[0],g.grip(k,0)[1],g.grip(k,0)[2]+.06],.035)
        g.rod(lambda i:p(i)-X*.30,lambda i:p(i)+X*.30,.02);e=(g.at('elbowL')+g.at('elbowR'))/2;g.box([0,.03,.45],[.10,.06,1.2]);g.beam([-.30,.05,ax[2]],[.30,.05,ax[2]],.06)
    calf('Machine Donkey Calf Raise',base=dict(lean=82,h=(.24,.66,.66),th=(0,0,1),el=(.8,-.1,-.5),hip=(0,0,-.02),nod=-12),arm='ik',hand='w',rig='grip',gear=donkey,root='high');last('machine-donkey-calf-raise-tl1','Machine Donkey Calf Raise','e_glutes','bodyweight-donkey-calf-raise')
    # Treadmill walk on the level
    from sets.r_cardio import cycle,gait,WALK,WALKM,WB
    from gym import Piece
    P=Piece('treadmill',at=(0,0,.30));cycle('Treadmill Walk',WALKM,gait(slope=0,**WALK),1.10,base=WB,rig='palm',gear=lambda g:g.place(P,skip=(2,)),raised=lambda S:.203);last('treadmill-walk-tl1','Treadmill Walk','r_cardio','incline-treadmill-walk')
    # Calf Press in a machine of its own: sitting, legs almost straight, the plate moves straight ahead
    from sets.c_legs import legpress
    w=V(0,np.sin(np.radians(6)),np.cos(np.radians(6)));legpress('Seated Calf Press','ca',a=6,recline=-28,lie_=62,hip=(0,.52,-.45),lo=.46,plates=False,keys=[dict(ft=(.08,*(w*.80)[1:]),fp=-111),dict(ft=(.08,*(w*.845)[1:]),fp=-62)],sec=3.0);last('machine-seated-calf-press-tl1','Machine Seated Calf Press','c_legs','calf-press')
    # One-arm kettlebell row, standing with the feet side by side, no bench
    def stand(s,e):
        b=s['base'];[b.pop(x,None) for x in('fzR','fzL','fpL')];b.update(fw=.115,fo=12,kn=(.25,0,1),drop=.10,lean=62,hip=(0,0,-.03),hR=(-.02,-.555,-.07))
    derive('kettlebell-row-single','kettlebell-standing-single-arm-row-tl1','Kettlebell Standing Single-Arm Row',stand)
    stepup('Barbell Step-Up','q g.95 h.5 ad.3 co.3',BACK,h=.36,**BB);last('barbell-step-up-tl1','Barbell Step-Up','b_lunge')
    # Dumbbell pullover across the bench: only the shoulders on it, hips lower, the arms stay long
    def over(s,e):
        s['keys']=[dict(h=(-.118,.10,.60)),dict(h=(-.118,.62,-.02))];b=s['base'];[b.pop(x,None) for x in('hf','kb','ap')];b.update(hip=(0,.345,.0),lean=-79,fw=.10,fo=10,fz=.46,kn=(.2,1,.2),nod=10);s['modes'].update(root='fix',af='c')
        def g_(g):c=g.pad(('chest',),UP_,(1.20,.30,.08),centre=(g.at('shoulderL')+g.at('shoulderR'))/2*V(0,1,1)+V(0,0,.10));[(g.beam([s*.42,.03,c[2]],[s*.42,c[1]-.07,c[2]],.05),g.box([s*.42,.025,c[2]],[.05,.05,.44])) for s in(-1,1)];g.beam([-.42,.10,c[2]],[.42,.10,c[2]],.045)
        e['gear']=g_
    derive('dumbbell-pullover','dumbbell-cross-bench-pullover-tl1','Dumbbell Cross-Bench Pullover',over,'ch la.8 tr.4')
    # Front squat in the clean grip: elbows high and in front
    derive('front-squat','front-squat-clean-grip-tl1','Front Squat, Clean Grip',lambda s,e:s['base'].update(el=(.20,-.55,1),gw=.150,bar=(.022,-.012)))
    # Cable shrug with a bar on one low pulley
    shrug('Cable Bar Shrug',dict(u=(.03,-1,.16),el=(0,0,-1),eb=5,tw=92,lean=1),'tp ub.5 fa.4',gear=lambda g:(lambda p:(g.bar(),g.cable(p,lambda i:g.mid(i))))(g.tower(.72,.16,back=1)),rig='grip');last('cable-bar-shrug-tl1','Cable Bar Shrug','i_raise')
    # Suspension push-up near the floor and the fallout from standing
    strapped('Suspended Push-Up','ch tr.8 fd.7 co.7',(.14,-.08,.12),((-1,0,0),)*2,((.9,-.4,-.4),)*2,A=(2.5,1.30),L=2.17,at='tips',base=dict(pin=(0,0,.16)));e=last('suspension-push-up-tl1','Suspension Push-Up','p_straps','suspension-chest-press');[k.update(ap=66-k['lean']) for k in e['spec']['keys']]
    strapped('Suspended Fallout','co la.6 tr.4 fd.5',(-.02,.58,.14),((-1,0,0),)*2,((1,-.4,0),)*2,h0=(-.02,-.10,.60),A=(2.5,1.15),L=1.72,sec=3.8,at='tips',base=dict(pin=(0,0,.16)));last('suspension-standing-fallout-tl1','Suspension Standing Fallout','p_straps','suspension-kneeling-rollout');[k.update(ap=a) for k,a in zip(lib.ALL[-1]['spec']['keys'],(-18,-14))]
