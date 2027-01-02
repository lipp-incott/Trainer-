"""Movements for the exercise names the owner added to the library on 2027-01-01 (D-057). Most are a movement TalktoFit or Trainer Log
already has with one thing changed; the change is written beside it. None is shown before the owner approves it."""
import copy
import numpy as np
import lib
from lib import *                                                # noqa: F401,F403
from gear import RUBBER,STEEL,WOOD,BLUE
from sets.a_squat import UP_,SIDES_
from sets.b_lunge import HANG
from sets.h_press import NEU
from sets.k_rows import ptower,straight,SR,RM,row_bench,dtwo,OV
from sets.m_core import matf
from sets.n_power import seq,jump,fly,thrown,SD,LO_,MID_,LN,JM_,box_
from moves_p1b import dome
from moves_p3a import tools
from moves_p3e import palms
def add(O):
    last,derive=tools(O)
    # Alternating Cable Row: seated, a handle in each hand, one arm pulls while the other stays long
    F_=dict(h=(-.08,-.12,.60),th=(0,1,0),el=(.25,-.7,-1));B_=dict(h=(.0,-.29,.13))
    one=lambda s:dict(lean=2,twist=-7 if s=='L' else 7,**{'h'+s:B_['h'],'h'+('R' if s=='L' else 'L'):(-.07,-.12,.62)})
    ex('Alternating Cable Row',RM+' co.4',[dict(hL=F_['h'],hR=F_['h'],lean=4),one('L'),one('R')],5.0,ALT,{**SR,'th':F_['th'],'el':F_['el']},root='fix',arm='ik',rig='grip',gear=row_bench(at=dtwo),camera=(1,.22,.55));last('cable-alternating-row-tl1','Cable Alternating Row','k_rows','cable-seated-single-arm-row')
    # Single Leg Lying Curl: the other leg stays long
    def single(s,e):a,b=s['keys'];s['keys']=[{**a},{**a,'kbR':b['kb']}]
    derive('lying-leg-curl','machine-single-leg-lying-curl-tl1','Machine Single-Leg Lying Curl',single)
    # Bosu Ball Lunge: the front foot on the dome, the back leg steps down behind
    H=.222
    def bosu(s,e):
        b=s['base'];b.update(fyR=H,fw=.07);a,c=s['keys'];a.update(drop=.03-H*.5/1.82,lean=4);c.update(drop=.20-H*.5/1.82,lean=9);e['gear']=dome(.07,.30*1.0+.06)
        e['seconds']=3.8;s['times']=rep(LOWER)
    derive('split-squat-isometric-hold','bosu-ball-lunge-tl1','BOSU Ball Lunge',bosu,'q g.9 h.45 ad.4 ca.4 co.4')
    # Kettlebell Jump: a kettlebell in both hands between the legs, squat and jump straight up
    KH=lambda y,z:dict(h=(-.135,y,z))
    jump('Kettlebell Jump',[(0,dict(drop=.215,lean=36,**KH(-.60,.10))),(.26,dict(drop=-.016,lean=6,fp=28,**KH(-.62,.10))),(.42,dict(drop=-.19,fy=.24,fp=34,lean=0,**KH(-.61,.10))),(.58,dict(drop=.06,lean=14,fp=12,**KH(-.61,.10)))],2.0,JM_+' fa.3',base=dict(fw=.15,fo=22,kn=(.6,0,1),th=(-1,0,0),el=(.7,0,-1)),arm='ik',rig='grip',prop='goblet-kettlebell');last('kettlebell-jump-squat-tl1','Kettlebell Jump Squat','n_power','jump-squats')
    # Floor Seated Dumbbell Shoulder Press: on the floor, legs apart, a dumbbell in each hand
    def floorpress(s,e):
        b=s['base'];[b.pop(x,None) for x in('fw','fo','kn','drop','fz')];b.update(hip=(0,.105,0),lean=0,hf=90,kb=5,ha=26,ap=-8)
        for x in('sit','own','piece','load'):s['modes'].pop(x,None)
        s['modes'].update(root='fix',leg='fk',lf='w');e['gear']=lambda g:g.mat(-.4,1.1,1.1)
    derive('dumbbell-seated-overhead-press','dumbbell-floor-seated-press-tl1','Dumbbell Floor-Seated Press',floorpress,'fd sd.8 tr.7 co.5')
    # Seated Dumbbell Jump: dumbbells at the sides, up from a bench, straight up, and back to the seat
    DH=dict(h=(.05,-.58,.06),th=(0,0,1),el=(.5,0,-1))
    SIT=dict(drop=.243,hip=(0,0,-.20),lean=10,nod=-4,h=(.07,-.53,.08));FW=dict(drop=.235,hip=(0,0,-.12),lean=36,nod=-10,h=(.06,-.58,.10))
    def seat(g):
        h=g.skin(('pelvis','thighL','thighR'),1,1);z=g.at('hips')[2];m=h[h[:,2]<z+.08];y=m[:,1].min()-.002;g.box([0,y/2,z-.14],[.60,y,.38],WOOD,.015)
    jump('Seated Dumbbell Jump',[(0,SIT),(.10,SIT),(.20,FW),(.30,dict(drop=-.016,lean=6,fp=28,hip=(0,0,0))),(.41,dict(drop=-.19,fy=.24,fp=34,lean=0,hip=(0,0,.02))),(.53,dict(drop=.07,lean=16,fp=10,hip=(0,0,0))),(.62,dict(drop=.11,lean=22)),(.74,dict(drop=.02,lean=4)),(.92,FW)],3.8,JM_+' fa.4',base=dict(fw=.085,fo=9,**DH),arm='ik',root='high',rig='grip',prop='dumbbell',held='LR',gear=seat,camera=(1,.18,.55));last('dumbbell-seated-jump-tl1','Dumbbell Seated Jump','n_power','jump-squats')
    # Lateral Step Up: beside the box, one foot stays on it, the body rises over that leg, the free foot taps the floor
    def lateral(s,e):
        a,b=s['keys'];s['keys']=[{**b},{**a}];s['times']=rep(REP);e['seconds']=3.6
    derive('lateral-step-down-tl1','lateral-step-up-tl1','Lateral Step-Up',lateral,'q g.9 ab.5 h.3 ca.3')
    # Bent Over Cable Row: bent over in front of a low pulley, both hands on a bar
    ex('Bent Over Cable Row','ub la.9 rd.7 bi.6 lb.4',[dict(h=(-.02,-.43,.42),lean=50),dict(h=(.01,-.30,.17),lean=48)],3.2,REP,{'fw':.10,'fo':9,'drop':.075,'kn':(.15,0,1),'th':OV,'el':(.55,-.1,-1),'nod':-12},arm='ik',af='c',rig='grip',gear=ptower(.16,straight,z=1.25),camera=(1,.2,.55));last('cable-bent-over-row-tl1','Cable Bent-Over Row','k_rows','cable-standing-row-tl1')
    # Rear-Foot-Elevated Split Squat Jump: the back foot stays on the bench, the front foot leaves the floor
    def hop(s,e):
        b=s['base'];[b.pop(x,None) for x in('u','el','eb','tw')];b.update(el=(.35,0,-1),eb=60,tw=80)
        s['keys']=[dict(drop=.20,lean=16,u=(.22,-.70,.40)),dict(drop=.02,lean=7,fpR=26,u=(.20,-1,-.20)),dict(drop=-.075,fyR=.15,fpR=32,lean=4,u=(.24,-.9,.55)),dict(drop=.06,lean=9,fpR=8,u=(.22,-1,.10))]
        s['times']=[0,.26,.44,.60];s['flow']=True;s['modes']['fast']=True;e['seconds']=1.9
    derive('bulgarian-split-squat','rear-foot-elevated-split-squat-jump-tl1','Rear-Foot-Elevated Split Squat Jump',hop,'q g.95 ca.7 h.4 co.3',set='n_power',like='split-squat-hop-tl1')
    # Medicine Ball Toss-Up: from the chest out of a squat straight up over the head, and catch it
    CH=lambda y=-.06,z=.27:dict(h=(-.045,y,z));UPH=dict(h=(-.045,.56,.10))
    seq('Medicine Ball Toss-Up','q g.9 fd.8 tr.6 ca.5 co.5',palms([(0,dict(drop=.185,lean=26,**CH())),(.10,dict(drop=.185,lean=26,**CH())),(.27,dict(drop=.0,lean=2,fp=14,**CH(.10,.25))),(.36,dict(drop=-.016,lean=-3,fp=24,**UPH)),(.46,dict(drop=.004,lean=-3,**UPH)),(.68,dict(drop=.006,lean=-3,**UPH)),(.80,dict(drop=.05,lean=8,**CH(.06,.28))),(.93,dict(drop=.17,lean=24,**CH()))]),3.0,dict(fw=.12,fo=14,kn=(.35,0,1),th=(-.35,.1,1),el=(.8,-.9,.1)),arm='ik',root='bal',fast=True,gear=thrown((.36,.70),lambda g:V(0,2.9,.22),r=.16),camera=(1,.10,.7));last('medicine-ball-toss-up-tl1','Medicine Ball Toss-Up','n_power','medicine-ball-scoop-throw-tl1')
    # Kneeling Lunge Clean: one knee on the floor, dumbbells from beside the hips to the shoulders
    HT=dict(h=(.045,-.50,.06),th=(-.5,0,.85));HG=dict(lean=20,h=(.045,-.47,.10),nod=-6,th=(-.6,0,.8));UP1=dict(lean=-2,th=(-1,0,.3),h=(.01,-.28,.24),el=(1,.5,-.2),sh=(0,.04,0));RK=dict(h=(.06,.07,.205),el=(.5,-1,.4),th=(-.6,0,-.8))
    seq('Kneeling Lunge Clean','g tp.8 sd.6 fd.7 q.5 bi.5 co.5',[(0,HT),(.10,HT),(.26,HG),(.38,UP1),(.48,RK),(.66,RK),(.80,UP1),(.90,HT)],3.2,{'hip':(0,.515,-.02),'lean':2,'fzR':.40,'fzL':-.44,'fpL':74,'foL':0,'foR':3,'fwL':.062,'fwR':.085,'knL':(.05,-.6,1),'knR':(.16,.3,1),'th':(0,0,1),'el':(.9,0,-.5)},prop='dumbbell',held='LR',arm='ik',root='fix',rig='grip',gear=matf(-.75,.25),camera=(1,.2,.6));last('dumbbell-half-kneeling-clean-tl1','Dumbbell Half-Kneeling Clean','j_arms','dumbbell-kneeling-clean-tl1')
    # Split Squat Box Jump: from a split stance with both feet onto the box, step back down
    BX=.40;S_=dict(fzR=.16,fzL=-.34);T=lambda **m:{'fy':BX,'fz':.70,'hip':(0,0,.70),**m}
    jump('Split Squat Box Jump',[(0,dict(drop=.15,lean=12,fpL=44,u=(.22,-.70,.40),hip=(0,0,-.09),knL=(.05,-.3,1),**S_)),(.10,dict(drop=.19,lean=22,fpL=46,u=(.24,-.80,-.62),hip=(0,0,-.07),knL=(.05,-.3,1),**S_)),(.20,dict(drop=-.01,lean=14,fpL=52,fpR=30,u=(.22,-.2,.9),hip=(0,0,.05),**S_)),(.29,dict(drop=-.34/1.82,fy=.56,fz=.46,fp=18,lean=16,u=(.18,.1,1),eb=30,hip=(0,0,.44),kn=(.15,.4,1))),(.38,T(drop=.13-BX/1.82,lean=30,u=(.2,-.5,1),eb=30)),(.50,T(drop=.006-BX/1.82,u=(.2,-1,.05))),(.58,T(drop=.006-BX/1.82,u=(.2,-1,.05))),(.67,{'fzL':.28,'fyL':BX*.95,'fpL':10,'fzR':.70,'fyR':BX,'hip':(0,0,.52),'drop':.02-BX/1.82,'lean':6,'u':(.28,-1,.1)}),(.76,{'fzL':-.16,'fyL':0,'fpL':16,'fzR':.64,'fyR':BX,'fpR':22,'hip':(0,0,.0),'drop':.05,'lean':10,'u':(.28,-1,.1)}),(.84,{'fzL':-.34,'fpL':36,'fzR':.20,'fyR':.14,'fpR':14,'hip':(0,0,-.08),'drop':.05,'lean':6,'u':(.22,-1,.05)}),(.91,dict(drop=.07,lean=8,fpL=42,hip=(0,0,-.09),u=(.22,-.9,.2),**S_))],5.0,base=dict(eb=50),root='high',gear=box_(BX,.76),camera=(1,.16,.55));last('split-stance-box-jump-tl1','Split-Stance Box Jump','n_power','seated-box-jump-tl1')
    # Wagon Trap Bar: the trap bar stands on wagon wheels, so the handles start higher, just under the knee
    def wagon(s,e):
        s['keys'][0].update(drop=.145,lean=33);s['modes']['fit']={0:('hands',.53)}
        def g_(g):
            for s_ in(-1,1):
                c=lambda i:(g.grip('L',i)+g.grip('R',i))/2-V(0,.53-.33,0);g.move(0,.66,.66,RUBBER,lambda i,s_=s_:c(i)+X*s_*.70,lambda i,s_=s_:c(i)+X*s_*.76);g.move(0,.20,.20,STEEL,lambda i,s_=s_:c(i)+X*s_*.69,lambda i,s_=s_:c(i)+X*s_*.77)
        e['gear']=g_
    derive('trap-bar-deadlift','wagon-trap-bar-deadlift-tl1','Wagon Trap Bar Deadlift',wagon)
    # Bench Block: the block is clipped to the middle of the bar and travels with it; a little thicker than the board of the Board Press (owner, 2027-01-01)
    def block(s,e):
        y,z=s['keys'][1]['bar'];s['keys'][1]['bar']=(y,z+.0085)
        def g_(g):
            B=lambda i:g.bars[i]*V(0,1,1);g.move(1,.15,.10,BLUE,lambda i:B(i)-V(0,.016+.074,0),lambda i:B(i)+V(0,.030,0));g.bench(True)
        e['gear']=g_
    derive('barbell-board-press-tl1','bench-block-press-tl1','Barbell Bench Block Press',block)
    # Elevated Kettlebell Squat: each foot on a step, the kettlebell hangs between them and sinks below the feet
    E=.20
    def raised(s,e):
        b=s['base'];b.update(fy=E,fw=.17,fo=24,kn=(.75,0,1));a,c=s['keys'];a.update(drop=.235-E/1.82,lean=26,h=(-.135,-.62,.06));c.update(drop=.006-E/1.82);s['modes'].pop('fit',None);s.update(keys=[c,a],times=rep(LOWER));e['seconds']=3.8
        def g_(g):
            for s_,k in SIDES_:x=g.sole(k,0)[0];g.box([x+s_*.03,E*g.S/2,.03],[.24,E*g.S,.42],WOOD,.012)
        e['gear']=g_
    derive('kettlebell-sumo-deadlift','kettlebell-elevated-squat-tl1','Kettlebell Elevated Squat',raised,'q g.9 ad.7 h.3 fa.2',set='a_squat',like='kettlebell-goblet-squat')
    # Rotating Plank: from the high plank open to a side plank on one arm, back, and to the other side
    from sets.n_power import BU,PL
    SP_=dict(hip=(0,.53,-.23),lean=61,pturn=78,twist=10,hwL=(.0,0,.24),flL=1,flR=0,hR=(.0,.64,.0),thR=(0,0,1),elR=(1,0,-.2),fwL=-.03,fwR=.02,foL=70,foR=-70,fpL=20,fpR=20,fz=-1.06,fy=.055,look=0)
    ex('Rotating Plank','co ob sd.6 fd.5 tr.4',[PL,SP_,SP_,PL,mirror(SP_),mirror(SP_)],6.4,[0,.17,.33,.5,.67,.83],{**BU,'kn':(.05,-.3,1)},flow=True,root='fix',arm='mix',palm=True,rig='palm-flat',gear=matf(-1.5,.55),camera=(1,.22,.55));last('rotating-plank-tl1','Rotating Plank','m_core','elbow-side-plank')
    # Knee Pump (Stretch): half kneeling, the front knee travels over the toes and back, the heel stays down
    def pump(s,e):s['keys']=[dict(hip=(0,.515,.0)),dict(hip=(0,.465,.20),lean=6)];s['times']=[0,.5];s['flow']=True;e['seconds']=2.2;e['gear']=matf(-.75,.25)
    derive('knee-to-wall-ankle-dorsiflexion-test','half-kneeling-knee-pump-tl1','Half-Kneeling Knee Pump',pump)
