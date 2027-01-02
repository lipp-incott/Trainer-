"""New movements for the owner's priority list, second part (D-056): medicine ball, BOSU ball, level cable rotations, band, landmine."""
import copy
import numpy as np
import lib
from lib import *                                                # noqa: F401,F403
from shapes import lathe
from gear import BLUE,RUBBER
from sets.d_hinge import rdl
from sets.e_glutes import loop
from sets.i_raise import landmine
from sets.m_core import chop,side_cable
from sets.n_power import seq,BH
BALL=.15
def dome(x=0,z=0,r=.315,h=.235):
    """A BOSU ball, flat side down."""
    def g_(g):
        a=np.linspace(0,np.pi/2,14);lathe(g.mesh,V(x,0,z),Y,[(0,.02),(0,r+.015),(.035,r+.015),(.045,r-.005)],RUBBER);lathe(g.mesh,V(x,0,z),Y,[(.045+(h-.045)*np.sin(t),(r-.005)*max(np.cos(t),1e-3)**.8) for t in a],BLUE)
    return g_
def add(O):
    def last(motion,name,like):
        e=lib.ALL.pop();e.update(id=motion,name=name,set=like);lib.ALL.append(e);O.NEW[motion]=e;return e
    def derive(src,motion,name,change,muscle=None,**k):
        e=copy.copy(O.find(src));e['spec']=copy.deepcopy(e['spec']);e.update(id=motion,name=name,**k)
        if muscle:e['muscles']=muscles(muscle)
        change(e['spec'],e);lib.ALL.append(e);O.NEW[motion]=e
    # Ball Slams: overhead, throw it down in front of the feet, squat down for it
    def slam(a,b):
        def g_(g):
            n=g.n-1;A,B=g.mid(int(a*n)),g.mid(int(b*n));F=V(B[0],BALL,B[2])
            def at(i):
                t=i/n
                if not a<t<b:p=g.mid(i);return V(p[0],max(p[1],BALL),p[2])
                u=min((t-a)/.055,1);return A+(F-A)*u
            g.move(2,2*BALL,2*BALL,0x3F5870,lambda i:at(i)-V(0,BALL,0),lambda i:at(i)+V(0,BALL,0))
        return g_
    LOW=dict(drop=.235,lean=62,h=(-.050,-.52,.20),nod=-14)
    seq('Ball Slams','co la.8 fd.6 q.6 g.6 tr.4 ca.3',[(0,LOW),(.16,dict(drop=.05,lean=16,h=(-.050,-.26,.34))),(.30,dict(drop=.004,lean=2,h=(-.055,.20,.38))),(.42,dict(drop=-.014,lean=-6,fp=16,h=(-.055,.53,.14),el=(1,-.3,.4))),(.49,dict(drop=-.014,lean=-6,fp=16,h=(-.055,.53,.12),el=(1,-.3,.4))),(.57,dict(drop=.045,lean=26,h=(-.045,.10,.56))),(.645,dict(drop=.11,lean=50,h=(-.03,-.36,.40))),(.72,dict(drop=.13,lean=52,h=(.02,-.50,.20))),(.88,LOW)],3.4,dict(fw=.125,fo=16,kn=(.4,0,1),**BH),arm='ik',root='bal',fast=True,gear=slam(.60,.88),camera=(1,.16,.75));last('medicine-ball-slam-tl1','Medicine Ball Slam','n_power')
    # BOSU Ball Squat: both feet on the dome
    H=.222
    def bosu(s,e):
        a,b=s['keys'];a['drop']=.004-H/1.82;b.update(drop=.205-H/1.82,lean=36);s['base'].update(fy=H,fw=.085,fo=10);e['gear']=dome(0,.045)
    derive('bodyweight-squat','bosu-ball-squat-tl1','BOSU Ball Squat',bosu,'q g.85 ad.5 h.35 ca.4 co.4')
    # BOSU Ball Crunch: the lower back on the dome
    def crunch(s,e):
        h=HEAD;s.update(keys=[dict(lean=-91,bend=-5,nod=0),dict(lean=-82,bend=32,nod=12)],base={**h,'hip':(0,.350,-.02),'fw':.10,'fo':8,'fz':.50,'kn':(.12,1,.2)});s['modes'].clear();s['modes'].update(root='fix',af='c');e['gear']=dome(0,-.17)
    derive('crunches','bosu-ball-crunch-tl1','BOSU Ball Crunch',crunch)
    # Cable Rotations and Pallof Rotation: the hands stay at the height of the chest, the arms straight
    chop('Cable Rotations',(.60,1.26,.42),(-.60,1.26,.42),side_cable(1.26));e=last('standing-cable-rotation-tl1','Standing Cable Rotation','m_core');[k.update(drop=.02,lean=0) for k in e['spec']['keys']]
    chop('Pallof Rotation',(.04,1.26,.70),(-.60,1.26,.40),side_cable(1.26));e=last('cable-pallof-rotation-tl1','Cable Pallof Rotation','m_core');[k.update(drop=.02,lean=0) for k in e['spec']['keys']];e['spec']['keys'][0].update(twist=2,look=0)
    # Dumbbell Clean and Press: a dumbbell in each hand
    def floor_(s,e):
        k=s['keys'];k[0]=dict(drop=.150,lean=50,h=(.035,-.555,.06),nod=-14);k[-1]=dict(drop=.06,lean=32,h=(.035,-.555,.08))
    derive('double-kettlebell-clean-and-press','dumbbell-clean-and-press-tl1','Dumbbell Clean and Press',floor_,prop='dumbbell')
    # Tricep Dip: the trunk stays upright, the elbows point back
    def dip(s,e):s['keys']=[dict(hip=(0,1.295,-.005),lean=2),dict(hip=(0,1.045,-.075),lean=9,hf=2,nod=-3)];s['base'].update(el=(.15,.1,-1),h=(.255,1.20,0))
    derive('parallel-bar-dips','parallel-bar-triceps-dip-tl1','Parallel Bar Triceps Dip',dip,'tr ch.5 fd.5')
    # Lateral Walks (band above the knees) and Crab Walks (band at the ankles): two steps to one side and back
    def side(name,motion,bone,at):
        p=lambda l,r,x,**k:dict(fwL=l,fwR=r,hip=(-x,0,-.05),**k);A=p(.10,.10,0);L=.20
        ex(name,'ab g.9 q.5',[A,p(.10+L*.6,.10,L*.28,fyL=.045),p(.10+L,.10,L*.5),p(.10+L,.10-L*.4,L*.72,fyR=.045),p(.10+L,.10-L,L),p(.10+L,.10-L*.4,L*.72,fyR=.045),p(.10+L,.10,L*.5),p(.10+L*.6,.10,L*.28,fyL=.045)],3.6,[0,.12,.24,.37,.5,.62,.74,.87],{**CHEST,'fo':4,'kn':(.22,0,1),'lean':30,'drop':.12},flow=True,root='high',lift=0,gear=lambda g:loop(g,bone,*at),camera=(.35,.2,1));last(motion,name,'e_glutes')
    side('Banded Lateral Walk','banded-lateral-walk-tl1','thigh',(.80,.085,.045));side('Ankle Band Crab Walk','ankle-band-crab-walk-tl1','shin',(.86,.065,.035))
    # Landmine Romanian Deadlift: both hands hold the end of the bar
    rdl('Landmine Romanian Deadlift','h g.9 lb.65 ad.4 fa.35 ub.3',62,.055,base=dict(th=(.0,.3,1),el=(.8,-.6,-.4)),top=dict(drop=.004,lean=2,h=(-.15,-.55,.14)),low=dict(h=(-.15,-.52,.20)),prop=None,arm='ik',rig='grip',gear=landmine(z=1.75));last('landmine-romanian-deadlift-tl1','Landmine Romanian Deadlift','d_hinge')
    # Rotational Medicine Ball Throw: from the hip, turn through, against a wall at the side
    def wall(a,b,x):
        def g_(g):
            n=g.n-1;A,B=g.mid(int(a*n)),g.mid(int(b*n));T=V(x,1.05,A[2]+.05)
            def at(i):
                t=i/n
                if not a<t<b:return g.mid(i)
                u=(t-a)/(b-a);p,q,w=(A,T,u/.42) if u<.42 else (T,B,(u-.42)/.58);return p+(q-p)*w+V(0,.5*w*(1-w)*(.12 if u<.42 else .5),0)
            g.move(2,2*BALL,2*BALL,0x3F5870,lambda i:at(i)-V(0,BALL,0),lambda i:at(i)+V(0,BALL,0));s=np.sign(x);g.box([x+s*(BALL+.05),.95,.35],[.05,1.9,1.5],0xDDE2E6)
        return g_
    B_=dict(h=(-.055,-.34,.34));W=lambda t,**k:dict(twist=t,pturn=t*.45,**k)
    seq('Rotational Medicine Ball Throw','ob co.9 g.5 fd.5 ch.4',[(0,W(34,drop=.05,lean=10,**B_)),(.22,W(42,drop=.06,lean=12,h=(-.055,-.38,.28))),(.36,W(-4,drop=.045,lean=6,h=(-.055,-.26,.44))),(.46,W(-40,drop=.03,lean=2,h=(-.055,-.16,.56))),(.56,W(-44,drop=.03,lean=2,h=(-.045,-.16,.52))),(.74,W(-36,drop=.03,lean=2,h=(-.055,-.16,.52))),(.86,W(0,drop=.045,lean=6,h=(-.055,-.28,.40)))],3.0,dict(fw=.17,fo=14,kn=(.3,0,1),**BH),arm='ik',root='bal',fast=True,gear=wall(.46,.74,-2.1),camera=(.35,.18,1));last('rotational-medicine-ball-throw-tl1','Rotational Medicine Ball Throw','n_power')
