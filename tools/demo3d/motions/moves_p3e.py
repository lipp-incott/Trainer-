"""New movements for the owner's priority list, P3, fifth part (D-056): jumps, sprints, throws, sleds, hanging and bodyweight drills.
In the travelling jumps the figure stays in the picture and the obstacles come past while the feet are in the air."""
import copy
import numpy as np
import lib
from lib import *                                                # noqa: F401,F403
from gear import FRAME,STEEL,PAD,DARK,RUBBER,WOOD,BAND,STRAP,BLUE
from sets.a_squat import UP_,SIDES_
from sets.b_lunge import lunge,back,fwd,M as LM
from sets.n_power import seq,jump,fly,travel,box_,JM_,JB,LO_,MID_,LN,SD,SIMPLE,BH,BK,BU,STAND,AIR,PL,LAND,thrown,ONEB,OB
from sets.r_cardio import cycle,run,gait,both,foot,soft,mix,sled,GB,WB,WALK,RUNM,cos,sin,pi2
from sets.g_push import pushup,plank,PU
from sets.l_pulls import pullup,rack,H,OV,UN,LEGSP
from sets.k_rows import srow
from sets.i_raise import SW
from moves_p3a import tools
from moves_p3b import passed
from moves_p2 import rings
CONE=0xD9702B
def palms(keys,side=''):
    """Hands on both sides of a ball: the thumb stays at a right angle to the arm, whichever way the arm points."""
    for k in keys:
        d=k[1] if isinstance(k,tuple) else k;h=d.get('h'+side)
        if h:a=float(np.hypot(h[1],h[2]));d['th'+side]=(-.2,h[2]/a,-h[1]/a)
    return keys
def shaft(keys):
    """Both hands on one handle: the thumbs point from the right to the left hand."""
    for _,d in keys:
        l,q=d['hL'],d['hR'];v=(-(.11+l[0])-(.11+q[0]),l[1]-q[1],l[2]-q[2]);d['thL']=(-v[0],v[1],v[2]);d['thR']=v
    return keys
def shift(g,air,d):
    """How far the ground has gone past in frame i: only while the feet are in the air. air: [(from, to)] as shares of the loop."""
    n=g.n-1
    def f(i):
        t=i/n;return d*sum(soft(min(1,max(0,(t-a)/(b-a)))) for a,b in air)/len(air)
    return f
def things(draw,d,air,at=0.,axis=Z,k=(-1,0,1,2)):
    """The same obstacle every d metres; draw(g, place) with place(i) on the floor."""
    def g_(g):
        f=shift(g,air,d)
        for j in k:draw(g,lambda i,j=j:axis*(at+j*d-f(i)))
    return g_
def hurdle(h=.24,w=.34,ax=X,side=Z):
    def d_(g,p):
        g.rod(lambda i:p(i)+V(0,h,0)-ax*w,lambda i:p(i)+V(0,h,0)+ax*w,.014,CONE)
        for s in(-1,1):g.rod(lambda i,s=s:p(i)+ax*s*w,lambda i,s=s:p(i)+ax*s*w+V(0,h,0),.012,FRAME);g.rod(lambda i,s=s:p(i)+ax*s*w-side*.10+V(0,.012,0),lambda i,s=s:p(i)+ax*s*w+side*.10+V(0,.012,0),.012,FRAME)
    return d_
def cone(h=.20):
    def d_(g,p):
        g.move(1,.20,.20,CONE,lambda i:p(i)+V(0,.0,0),lambda i:p(i)+V(0,.012,0))
        for q in range(4):g.move(0,.13-.03*q,.13-.03*q,CONE,lambda i,q=q:p(i)+V(0,.012+h/4*q,0),lambda i,q=q:p(i)+V(0,.012+h/4*(q+1),0))
    return d_
def crate(h,w=.62,dd=.5):return lambda g,p:g.move(1,w,dd,WOOD,lambda i:p(i)+V(0,.0,0),lambda i:p(i)+V(0,h*g.S,0))
def line(g,p):g.move(1,.9,.04,0xD9A441,p,lambda i:p(i)+V(0,.006,0))
def add(O):
    last,derive=tools(O)
    J=lambda mo,n,lk='box-jump':last(mo,n,'n_power',lk)
    STAY=dict(root='bal')
    # ------------------------------------------------ jumps on the spot
    jump('Star Jump',[(0,SD),(.08,SD),(.30,{**LO_,'drop':.19}),(.42,MID_),(.56,{**fly(.34),'fw':.25,'u':(1,.62,.05),'eb':6,'fp':30}),(.68,{**LN,'drop':.04,'lean':10,'fp':12,'fw':.10}),(.77,LN),(.93,SD)],2.9,JM_+' ab.5 sd.5');J('star-jump-tl1','Star Jump','jump-squats')
    def sci(p):
        s=p*2%1;k=1 if p<.5 else -1;e=soft(min(1,max(0,(s-.40)/.36)));u=np.sin(np.pi*min(1,max(0,(s-.34)/.48)));A,B_=('R','L') if k==1 else ('L','R');d=.155+(.03 if s<.2 or s>.9 else 0)
        return {f'fz{A}':mix(.34,-.42,e),f'fz{B_}':mix(-.42,.34,e),f'fp{A}':mix(0,46,e),f'fp{B_}':mix(46,0,e),'fyL':.34*u,'fyR':.34*u,'drop':.165-.34*u,'lean':9-7*u,'u':(.22,-.9+.1*u,-.5+1.3*u),'eb':60}
    cycle('Scissors Jump','q g.9 ca.7 h.6 hf.4',sci,2.4,N=24,base={**GB,'fw':.05,'kn':(.08,-.05,1)},rig='palm');J('scissors-jump-tl1','Scissors Jump','lunge-sprint')
    # ------------------------------------------------ travelling
    HJ=[(0,{**LN,'drop':.11,'lean':24,'u':(.24,-.85,-.35)}),(.16,MID_),(.38,dict(drop=-.34/1.82,fy=.50,fz=.06,fp=16,kn=(.15,.4,1),lean=12,u=(.20,-.1,1),eb=40)),(.60,{**LN,'drop':.03,'lean':10,'fp':10}),(.76,LN)]
    jump('Hurdle Hops',HJ,1.35,base={},gear=things(hurdle(.30),1.15,[(.16,.62)],at=.575),**STAY);J('hurdle-hop-tl1','Hurdle Hop')
    def two(box=.34,B=1.0):
        h=box;T=lambda **m:{'fy':h,**m};D=h/1.82
        return [(0,T(drop=.006-D,u=(.2,-1,.05))),(.07,T(drop=.03-D,lean=14,u=(.24,-.9,-.4))),(.17,dict(fyL=.30,fyR=.34,fzL=.14,fzR=.02,drop=-.24/1.82,fp=18,lean=8,u=(.24,-.6,.7))),(.27,{**LN,'drop':.06,'lean':16,'fp':8}),(.34,{**LN,'drop':.125,'lean':32,'u':(.24,-.8,-.55)}),(.43,MID_),(.56,dict(drop=-.50/1.82,fy=.66,fz=.05,fp=12,kn=(.15,.4,1),lean=14,u=(.18,.1,1),eb=30)),(.69,T(drop=.10-D,lean=26,u=(.2,-.5,1))),(.80,T(drop=.006-D,u=(.2,-1,.05)))]
    jump('Linear Depth Jump',two(),3.0,gear=things(crate(.34,.70,.50),1.25,[(.08,.27),(.43,.66)]),**STAY);J('depth-jump-to-box-tl1','Depth Jump to Box')
    jump('Quick Leap',[(0,LN),(.10,{**LO_,'drop':.13}),(.18,MID_),(.28,dict(drop=-.38/1.82,fy=.54,fz=.06,fp=12,kn=(.15,.4,1),lean=14,u=(.18,.0,1),eb=30)),(.37,dict(fy=.34,drop=.10-.34/1.82,lean=26,u=(.24,-.8,-.3))),(.45,dict(fy=.34,drop=.11-.34/1.82,lean=28,u=(.24,-.8,-.5))),(.53,dict(fy=.34,drop=-.016-.34/1.82,lean=6,fp=26,u=(.2,-.2,1))),(.68,{**fly(.62),'u':(.2,1,.5)}),(.84,{**LN,'drop':.03,'lean':10,'fp':12}),(.91,LN)],3.4,gear=things(crate(.34,.70,.50),1.5,[(.19,.36),(.54,.84)],at=.75),**STAY);J('quick-leap-tl1','Quick Leap')
    # one foot drives off the box while the other knee comes up
    def skip():
        h=.24;G0=dict(fzR=-.18,fyR=0,fpR=34,fzL=.14,fyL=.34,fpL=-4,knL=(.05,.6,1),drop=-.02,lean=6,uL=(.2,-1,-.7),uR=(.2,-.5,.9));A0=dict(fzR=-.24,fyR=.34,fpR=46,fzL=.20,fyL=.50,fpL=6,knL=(.05,.6,1),drop=-.34/1.82,lean=6,uL=(.2,-1,-.5),uR=(.2,-.4,.9));B0=dict(fzL=.04,fyL=h,fpL=0,fzR=-.20,fyR=h+.18,fpR=42,drop=.04-h/1.82,lean=12,uL=(.2,-1,.2),uR=(.2,-1,-.1));B1=dict(fzL=-.14,fyL=h,fpL=32,fzR=.16,fyR=h+.36,fpR=-4,knR=(.05,.6,1),drop=-.02-h/1.82,lean=6,uR=(.2,-1,-.7),uL=(.2,-.5,.9));A1=dict(fzL=-.24,fyL=.50,fpL=46,fzR=.18,fyR=.56,fpR=4,knR=(.05,.6,1),drop=-.46/1.82,lean=6,uR=(.2,-1,-.5),uL=(.2,-.4,.9));L1=dict(fzR=.06,fyR=0,fpR=2,fzL=-.22,fyL=.20,fpL=44,drop=.055,lean=14,uR=(.2,-1,.2),uL=(.2,-1,-.1))
        return [(0,G0),(.14,A0),(.30,B0),(.44,B1),(.62,A1),(.82,L1)]
    jump('Box Skip',skip(),2.1,base=dict(eb=80,fw=.045,kn=(.08,0,1)),gear=things(crate(.24,.62,.48),2.1,[(.02,.30),(.45,.80)],at=1.05),root='high');J('box-skip-tl1','Box Skip','bounds')
    # sideways: the left side leads
    ly=dict(u=(.5,-.5,.6),eb=40)
    jump('Lateral Cone Hops',[(0,{**LN,'drop':.10}),(.16,{**MID_,'fp':28}),(.40,dict(drop=-.30/1.82,fy=.44,fp=18,kn=(.2,.4,1),lean=10,**ly)),(.64,{**LN,'drop':.03,'lean':10,'fp':10}),(.80,{**LN,'drop':.115})],1.15,'q g.9 ca.9 ab.6 h.4',gear=things(cone(.24),.80,[(.16,.66)],at=.40,axis=-X),camera=(.35,.18,1),**STAY);J('lateral-cone-hop-tl1','Lateral Cone Hop','timed-side-hop-test')
    jump('Side Standing Long Jump',[(0,SD),(.08,SD),(.26,{**LO_,'fw':.11,'side':-4}),(.35,{**MID_,'fw':.12,'pside':-8}),(.50,dict(drop=-.26/1.82,fy=.34,fp=22,fw=.14,lean=10,pside=-5,u=(.6,-.1,.5),eb=30)),(.64,{**LN,'drop':.05,'lean':14,'fp':8,'fw':.12}),(.74,{**LN,'drop':.15,'fw':.12}),(.92,SD)],2.9,'q g.9 ab.8 ca.8 h.4',gear=things(lambda g,p:g.move(1,.04,.9,0xD9A441,p,lambda i:p(i)+V(0,.006,0)),1.5,[(.35,.66)],at=.75,axis=-X),camera=(.35,.18,1),**STAY);J('lateral-long-jump-tl1','Lateral Long Jump','broad-jump')
    def latbox():
        h=.34;X0=.16;D=h/1.82;g0=lambda **m:dict(hip=(X0,0,0),fwR=X0+.07,fwL=-X0+.07,**m);b0=lambda **m:dict(hip=(-X0-.02,0,0),fwR=-X0+.05,fwL=X0+.09,fy=h,**m)
        return [(0,g0(**SD)),(.06,g0(**SD)),(.18,g0(**LO_)),(.25,g0(**MID_)),(.345,dict(hip=(0,0,0),fwR=.07,fwL=.07,drop=-.38/1.82,fy=.54,fp=16,kn=(.2,.4,1),lean=12,**ly)),(.44,b0(drop=.10-D,lean=26,u=(.2,-.5,1))),(.55,b0(drop=.006-D,u=(.2,-1,.05))),(.62,b0(drop=.006-D,u=(.2,-1,.05))),(.72,dict(hip=(-.05,0,0),fwR=.14,fyR=.24,fpR=10,fwL=X0+.09,fyL=h,drop=.03-D*.9,lean=6,u=(.34,-1,.1))),(.81,dict(hip=(.06,0,0),fwR=X0+.07,fyR=0,fwL=X0+.09,fyL=h,fpL=8,drop=.035,lean=8,u=(.34,-1,.1))),(.90,dict(hip=(.12,0,0),fwR=X0+.07,fyR=0,fwL=.06,fyL=h*.8,drop=.02,lean=5,u=(.3,-1,.1)))]
    jump('Lateral Box Jump',latbox(),4.0,'q g.9 ca.8 ab.6 h.4',root='high',gear=lambda g:g.box([-.36,.17*g.S,.02],[.50,.34*g.S,.60],WOOD,.015),camera=(.35,.18,1));J('lateral-box-jump-tl1','Lateral Box Jump')
    # one foot on the box
    a=dict(hip=(.155,0,0),fwR=.17,fyR=0,fwL=-.0,fyL=.22,drop=.075,lean=20,uL=(.3,-.9,.5),uR=(.3,-.9,-.5));b=dict(hip=(.0,0,0),fwR=.06,fyR=.46,fwL=.06,fyL=.48,fp=20,drop=-.30/1.82,lean=6,u=(.55,-.3,.5))
    jump('Side to Side Box Shuffle',[(0,a),(.14,{**a,'drop':.03,'lean':8,'fpR':24}),(.27,b),(.40,mirror({**a,'drop':.04,'lean':12})),(.5,mirror(a)),(.64,mirror({**a,'drop':.03,'lean':8,'fpR':24})),(.77,b),(.90,{**a,'drop':.04,'lean':12})],2.1,'q g.9 ca.8 ab.6',base=dict(eb=50),root='high',gear=lambda g:g.box([0,.11*g.S,.03],[.34,.22*g.S,.50],WOOD,.015),camera=(.4,.2,1));J('side-to-side-box-shuffle-tl1','Side-to-Side Box Shuffle','timed-side-hop-test')
    bL=dict(fzL=.20,fyL=.34,fwL=.06)
    jump('Single Leg Push-off',[(0,dict(**bL,fzR=-.12,drop=.045,lean=20,u=(.24,-.9,-.5))),(.14,dict(**bL,fzR=-.12,drop=.06,lean=24,u=(.24,-.9,-.6))),(.32,dict(fzL=.20,fyL=.34,fpL=30,fzR=.02,fyR=.36,fpR=30,drop=-.33/1.82,lean=8,hip=(0,0,.10),u=(.2,.2,1))),(.48,dict(fzL=.20,fyL=.62,fpL=28,fzR=.04,fyR=.60,fpR=30,drop=-.60/1.82,lean=3,hip=(0,0,.11),u=(.2,.9,.6))),(.64,dict(fzL=.20,fyL=.34,fpL=6,fzR=-.02,fyR=.30,fpR=24,drop=-.27/1.82,lean=12,hip=(0,0,.08),u=(.24,-.4,.9))),(.80,dict(**bL,fzR=-.12,fpR=10,drop=.02,lean=18,u=(.24,-.9,.1)))],2.5,'q g.9 ca.7 h.5',base=dict(fw=.06),root='high',gear=lambda g:g.box([0,.17*g.S,.20*g.S+.06],[.60,.34*g.S,.44],WOOD,.015));J('single-leg-box-push-off-tl1','Single-Leg Box Push-Off')
    derive('single-leg-hop','single-leg-cone-hop-tl1','Single-Leg Cone Hop',lambda s,e:(s['keys'][1].update(fyR=.30,drop=-.28/1.82,kbL=92),e.update(gear=things(cone(.18),.95,[(.14,.86)],at=.475),seconds=1.1)))
    def sl(s,e):
        for k in s['keys']:
            x=k['hip'][0];k.update(hip=(x*1.35,0,0),fwR=k['fwR']*1.5)
            if 'fyR' in k:k.update(fyR=.30,drop=-.28/1.82)
        e.update(gear=lambda g:cone(.18)(g,lambda i:V(0,0,.02)),seconds=1.5)
    derive('timed-side-hop-test','single-leg-lateral-hop-tl1','Single-Leg Lateral Hop',sl)
    h_=lambda x:dict(hip=(x,0,0),fwR=x/1.82+.055,fwL=-x/1.82+.055)
    jump('Side Hop',[(0,{**LN,**h_(-.24),'drop':.10}),(.12,{**MID_,**h_(-.24)}),(.25,{**h_(0),'drop':-.32/1.82,'fy':.46,'fp':18,'kn':(.2,.4,1),'lean':10,**ly}),(.38,{**LN,**h_(.24),'drop':.04,'fp':10}),(.5,{**LN,**h_(.24),'drop':.10}),(.62,{**MID_,**h_(.24)}),(.75,{**h_(0),'drop':-.32/1.82,'fy':.46,'fp':18,'kn':(.2,.4,1),'lean':10,**ly}),(.88,{**LN,**h_(-.24),'drop':.04,'fp':10})],1.9,'q g.9 ca.9 ab.7 h.4',root='high',gear=lambda g:hurdle(.26,.34,Z,X)(g,lambda i:V(0,0,.02)),camera=(.35,.18,1));J('side-hop-tl1','Side Hop','timed-side-hop-test')
    def ddrop():
        h=.38;D=h/1.82;T=dict(fy=h,fz=-.26,hip=(0,0,-.26))
        return [(0,{**T,'drop':.006-D,'u':(.2,-1,.05)}),(.10,{**T,'hip':(0,0,-.22),'fzL':.02,'fyL':h+.02,'drop':.012-D,'lean':3,'u':(.24,-1,.1)}),(.20,dict(fyL=.26,fyR=.34,fzL=.14,fzR=.02,hip=(0,0,.06),drop=-.26/1.82,fp=18,lean=5,u=(.26,-.6,.6))),(.29,{**LN,'fz':.16,'hip':(0,0,.14),'drop':.05,'lean':14,'fp':10}),(.36,{**LN,'fz':.16,'hip':(0,0,.14),'drop':.15,'lean':36,'u':(.24,-.9,-.3)}),(.54,{**LN,'fz':.16,'hip':(0,0,.14),'drop':.15,'lean':36,'u':(.24,-.9,-.3)}),(.66,dict(fz=.16,hip=(0,0,.15),drop=.006,lean=1,u=(.2,-1,.05))),(.77,dict(fzL=.16,fzR=-.24,fyR=h+.05,fpR=10,hip=(0,0,.06),drop=.02,lean=14,u=(.3,-1,.1))),(.86,dict(fzL=.10,fyL=.03,fpL=30,fzR=-.26,fyR=h,hip=(0,0,-.12),drop=-.03,lean=20,u=(.3,-1,.2))),(.94,dict(fzL=-.10,fyL=h+.05,fpL=16,fzR=-.26,fyR=h,hip=(0,0,-.24),drop=.03-D,lean=8,u=(.24,-1,.1)))]
    jump('Depth Drop',ddrop(),4.4,root='high',gear=box_(.38,-.50,.46));J('depth-drop-tl1','Depth Drop','2-to-1-landing')
    # ------------------------------------------------ running drills
    def diag(s,e):
        N=len(s['keys'])
        for j,k in enumerate(s['keys']):
            c=np.cos(pi2*(j/N-.13));k.update(hip=(-.13*c,0,k['hip'][2]),pside=k.get('pside',0)+4*c);
            for f,sd in(('L',-1),('R',1)):k['fw'+f]=.045+max(0.,c*(-sd))*.09
        e['seconds']=1.3
    derive('bounds','diagonal-bound-tl1','Alternate-Leg Diagonal Bound',diag,'g q.9 ca.9 ab.7 h.7')
    run('Fast Skipping',.80,'hf q.8 ca.9 g.5 co.4',L=.10,B=.12,duty=.46,lift=.34,kick=-.26,heel=34,toe=10,lean=4,arms=38,bounce=.022,low=.010);J('fast-skip-tl1','Fast Skip','bounds')
    def chop(g):cone(.22)(g,lambda i:V(-.48,0,.05))
    run('Single-Cone Sprint Drill',.54,'hf q.9 ca.9 g.5 co.5',L=.08,B=.08,duty=.42,lift=.26,kick=-.14,heel=30,toe=16,lean=10,arms=42,bounce=.010,low=.030,gear=chop,base=dict(fw=.055));J('cone-fast-feet-tl1','Cone Fast Feet','high-knees-running')
    aR=dict(uR=(.3,-.6,.9),uL=(.3,-.9,-.6));aL=dict(uL=(.3,-.6,.9),uR=(.3,-.9,-.6));OPN=dict(fwL=.135,fwR=.135,drop=.045,lean=8,u=(.7,-.5,.3))
    jump('Carioca Quick Step',[(0,OPN),(.13,dict(fwL=.09,fwR=-.02,fzR=-.10,fyR=.16,fpR=26,drop=.02,lean=6,pturn=22,twist=-24,**aR)),(.25,dict(fwL=.07,fwR=-.15,fzR=-.15,fpR=14,drop=.05,lean=10,pturn=26,twist=-28,**aR)),(.38,dict(fwL=.16,fyL=.10,fpL=16,fwR=.0,fzR=-.06,drop=.02,lean=6,pturn=8,twist=-8,u=(.6,-.6,.2))),(.5,OPN),(.63,dict(fwL=.09,fwR=-.02,fzR=.16,fyR=.40,fpR=6,knR=(-.3,.5,1),drop=.01,lean=4,pturn=-22,twist=26,**aL)),(.75,dict(fwL=.07,fwR=-.15,fzR=.15,fpR=0,drop=.05,lean=10,pturn=-26,twist=28,**aL)),(.88,dict(fwL=.16,fyL=.10,fpL=16,fwR=.0,fzR=.06,drop=.02,lean=6,pturn=-8,twist=8,u=(.6,-.6,.2)))],1.5,'ab ad.8 ca.8 g.6 hf.6 ob.6',base=dict(eb=60),root='high',camera=(.3,.18,1));J('carioca-tl1','Carioca','skater-bound')
    # leaning on a wall, knees driven one after the other
    def wallg(g):z=max(max(g.grip(k,i)[2] for k in 'LR') for i in range(0,g.n,2))+.115;g.box([0,1.0,z+.03],[1.5,2.0,.06],0xDDE3E6,.01)
    w0=dict(fzL=-.58,fpL=26,fzR=-.24,fyR=.44,fpR=-2,knR=(.05,.5,1));w1=dict(fzL=-.58,fpL=26,fzR=-.58,fpR=26)
    ex('Linear Acceleration Wall Drill','hf q.8 g.8 ca.8 co.6',[w1,w0,w0,w1,mirror(w0),mirror(w0)],2.4,[0,.10,.32,.5,.60,.82],{'fw':.045,'fo':3,'kn':(.06,0,1),'drop':.045,'lean':34,'hip':(0,0,-.24),'h':(.20,1.28,.52),'el':(.6,-1,-.1),'hy':0},arm='ik',hand='w',flow=True,root='high',rig='palm',gear=wallg,camera=(1,.18,.45));J('acceleration-wall-drill-tl1','Acceleration Wall Drill','high-knees-running')
    # three-point start: one hand on the line, then the first steps
    sp=dict(root='fix',arm='mix',palm=True,rig='palm',fast=True,camera=(1,.18,.5));S3=dict(hip=(0,.71,-.06),lean=95,fzL=-.16,fzR=-.44,fpR=46,fpL=8,hwR=(.10,0,.43),flR=1,hL=(.10,-.42,-.34),elL=(.3,.5,-1),nod=-16)
    seq('3-Part Start',RUNM,[(0,{**S3,'hip':(0,.58,-.13),'lean':90}),(.20,{**S3,'hip':(0,.58,-.13),'lean':90}),(.36,S3),(.54,S3),(.64,dict(hip=(0,.80,.10),lean=50,fzL=-.20,fpL=40,fzR=-.06,fyR=.20,fpR=20,hR=(.10,-.40,-.36),elR=(.3,.5,-1),hL=(.04,-.22,.40),elL=(.5,-1,-.3),nod=-10)),(.74,dict(hip=(0,.88,.34),lean=38,fzL=-.18,fpL=58,fzR=.34,fyR=.26,fpR=4,knR=(.05,.5,1),hR=(.10,-.34,-.40),elR=(.3,.5,-1),hL=(.02,-.10,.42),elL=(.5,-1,-.3))),(.84,dict(hip=(0,.90,.30),lean=14,fzL=.02,fyL=.10,fpL=34,fzR=.34,fpR=0,hR=(.12,-.48,.04),elR=(.4,0,-1),hL=(.12,-.48,.10),elL=(.4,0,-1))),(.93,dict(hip=(0,.74,-.02),lean=48,fzL=-.16,fzR=-.20,fyR=.05,fpR=36,hR=(.10,-.52,.16),elR=(.4,0,-1),hL=(.10,-.50,.02),elL=(.4,0,-1)))],4.6,dict(fw=.05,fo=4,kn=(.08,0,1),th=(0,.2,1)),gear=lambda g:g.box([0,.004,.44*g.S/1.0],[1.1,.008,.05],0xD9A441,.003),**sp);J('three-point-start-tl1','Three-Point Start','sled-push-pull')
    # ------------------------------------------------ throws: the ball leaves the hands
    BL=.16
    OVH=[(0,dict(h=(-.055,.10,.36),drop=.02,lean=0)),(.14,dict(h=(-.055,.50,.13),el=(.8,-.2,.8),drop=.04,lean=-6)),(.26,dict(h=(-.060,.30,-.12),el=(.7,.5,1),drop=.055,lean=-12,bend=-6)),(.35,dict(h=(-.060,.46,.22),drop=.02,lean=4)),(.42,dict(h=(-.05,.22,.54),drop=.03,lean=22,bend=6)),(.52,dict(h=(-.02,.05,.52),drop=.03,lean=18)),(.70,dict(h=(-.02,.12,.50),drop=.02,lean=4)),(.84,dict(h=(-.055,.10,.40),drop=.025,lean=2))]
    for n,mo,b in(('Standing Two-Arm Overhead Throw','medicine-ball-overhead-throw-tl1',dict(fw=.09,fo=8)),):
        seq(n,'la tr.8 co.8 fd.6 ch.4',palms(OVH),2.8,{'kn':(.12,0,1),'th':(-.35,1,0),'el':(.7,-1,.1),**b},arm='ik',root='high',fast=True,gear=thrown((.385,.74),lambda g:V(0,1.45,2.3),wall=2.4,r=BL),camera=(1,.18,.5));J(mo,'Medicine Ball Overhead Throw','medicine-ball-slam-tl1')
    def up_throw(T,lo,hi):
        return lambda m:palms([(0,{**m,**lo}),(.12,{**m,**lo}),(.24,dict(drop=.06,lean=18,h=(-.05,-.34,.44))),(.34,dict(drop=-.02,lean=-4,fp=24,**hi)),(.42,{**fly(.14),'lean':-8,**hi}),(.54,dict(drop=.06,lean=8,fp=4,h=(-.01,.30,.34),eb=0)),(.72,dict(drop=.01,lean=0,h=(-.03,.30,.30))),(.86,dict(drop=.09,lean=26,h=(-.05,-.30,.40)))])
    LOWB=dict(drop=.19,lean=56,h=(-.050,-.50,.14),nod=-12)
    BT=dict(fw=.13,fo=14,kn=(.35,0,1),th=(-.35,.1,1),el=(.8,-.5,-.6))
    seq('Medicine Ball Scoop Throw','g q.9 h.8 fd.7 lb.6 co.6 ca.5',up_throw(0,{**LOWB},dict(h=(-.045,.50,.26)))({}),3.0,BT,arm='ik',root='bal',fast=True,gear=thrown((.385,.74),lambda g:V(0,3.1,.55),r=BL),camera=(1,.10,.7));J('medicine-ball-scoop-throw-tl1','Medicine Ball Scoop Throw','kettlebell-swing')
    seq('Backward Medicine Ball Throw','g h.9 lb.8 q.7 fd.7 co.6 tp.5',up_throw(0,{**LOWB,'h':(-.055,-.46,-.10),'lean':60},dict(h=(-.045,.58,.02)))({}),3.0,BT,arm='ik',root='bal',fast=True,gear=thrown((.385,.76),lambda g:V(0,2.9,-1.9),r=BL),camera=(1,.10,.55));J('medicine-ball-backward-throw-tl1','Medicine Ball Backward Throw','kettlebell-swing')
    # one-arm slam
    def slam1(a,b):
        def g_(g):
            n=g.n-1;h=lambda i:g.grip('L',i)+V(0,-.0,0)+unit(V(0,0,1))*0;A=g.grip('L',int(a*n));F=V(A[0]*.6,BL,A[2]+.06)
            def at(i):
                t=i/n
                if not a<t<b:p=h(i)+V(0,0,0);return V(p[0],max(p[1],BL),p[2])
                u=min((t-a)/.06,1);q=A+(F-A)*u
                return q if u<1 else F+(h(int(b*n))-F)*soft(min(1,max(0,(t-a-.10)/(b-a-.10))))
            g.move(2,2*BL,2*BL,0x3F5870,lambda i:at(i)-V(0,BL,0),lambda i:at(i)+V(0,BL,0))
        return g_
    Q=dict(fzR=.15,fzL=-.19,fpL=24,fw=.08,kn=(.2,0,1),thL=(-.2,.3,1),elL=(1,-.2,-.5),uR=(.35,-1,.15),elR=(.4,0,-1),ebR=30,twR=90);OL=dict(drop=.17,lean=52,hL=(.04,-.46,.22),nod=-10)
    seq('One-Arm Medicine Ball Slam','co la.8 fd.6 ob.6 tr.5 g.5 q.5',palms([(0,OL),(.14,dict(drop=.05,lean=14,hL=(.10,-.30,.34))),(.28,dict(drop=.01,lean=0,hL=(.20,.22,.24),twist=10)),(.40,dict(drop=-.01,lean=-5,fpR=8,fpL=40,hL=(.08,.54,.02),elL=(1,-.2,.5),twist=14)),(.47,dict(drop=-.01,lean=-4,fpR=8,fpL=40,hL=(.08,.54,.04),elL=(1,-.2,.5),twist=14)),(.56,dict(drop=.06,lean=28,hL=(.02,.06,.54),twist=-8)),(.645,dict(drop=.12,lean=48,hL=(.03,-.38,.40),twist=-12)),(.76,dict(drop=.14,lean=50,hL=(.05,-.46,.26))),(.90,OL)],'L'),3.2,Q,armL='ik',root='bal',fast=True,gear=slam1(.60,.90),camera=(-1,.16,.75));J('medicine-ball-single-arm-slam-tl1','Medicine Ball Single-Arm Slam','medicine-ball-slam-tl1')
    W_=lambda t,**k:dict(twist=t*.58,pturn=t*.42,**k);B_=dict(h=(-.055,-.24,.40))
    def heldball(r,col=0x3F5870,dy=0.):return lambda g:g.move(2,2*r,2*r,col,lambda i:g.mid(i)+V(0,dy-r,0),lambda i:g.mid(i)+V(0,dy+r,0))
    ex('Medicine Ball Full Twist','ob co.8 g.5 fd.4',[W_(88,fpR=30,**B_),W_(0,**B_),W_(-88,fpL=30,**B_),W_(0,**B_)],3.0,[0,.25,.5,.75],{'fw':.13,'fo':14,'kn':(.3,0,1),'drop':.03,**BH},arm='ik',af='c',flow=True,root='high',fast=True,gear=heldball(BL),camera=(.4,.2,1));J('medicine-ball-full-twist-tl1','Medicine Ball Full Twist','cable-wood-chopper')
    SWB=.275;WT=lambda t:dict(twist=t*.7,pturn=t*.3)
    ex('Stability Ball Torso Rotation','ob co.8 fd.6',[WT(62),WT(-62)],3.8,[(0,0),(.05,0),(.46,1),(.55,1),(.96,0),(1,0)],{**SW,'fw':.12,'drop':.02,'h':(.035,-.06,.50),'th':(0,1,.0),'el':(.8,-1,-.1)},arm='ik',af='c',root='high',rig='palm',gear=heldball(SWB,BLUE),camera=(.5,.2,1));last('stability-ball-torso-rotation-tl1','Stability Ball Torso Rotation','m_core','cable-wood-chopper')
    # ------------------------------------------------ sleds and a hammer
    def spr(s,e):
        e['seconds']=.80
        for k in s['keys']:k.update(lean=50)
    derive('sled-push-pull','sled-sprint-tl1','Sled Sprint',spr,'q g ca.9 h.7 hf.5 co.5')
    def behind(g):
        z0=-2.15
        for s in(-1,1):g.box([s*.27,.04,z0],[.06,.06,1.0],FRAME,.02);g.move(1,.03,.006,STRAP,lambda i,s=s:g.at('waist',i)+V(s*.12,-.02,-.10),lambda i,s=s:V(s*.20,.12,z0+.44))
        g.box([0,.08,z0],[.56,.03,.60],FRAME);g.tube([0,.09,z0],[0,.50,z0],.024,STEEL);[g.fix(0,.45,.45,c,[0,.10+.06*j,z0],[0,.15+.06*j,z0]) for j,c in enumerate((RUBBER,0x35414D,RUBBER))];g.lay and g.move(0,.345,.27,STRAP,lambda i:g.at('hips',i)+V(0,.09,.0),lambda i:g.at('hips',i)+V(0,.135,.005))
    cycle('Sled Drag Harness','q g.9 ca.9 h.7 co.4',gait(L=.10,B=.44,duty=.60,lift=.12,kick=.02,heel=46,toe=2,lean=26,bounce=.006,low=.060,arms=30,eb=70,twist=5,amid=10),1.25,base=GB,rig='palm',gear=behind,camera=(1,.18,.5));last('sled-harness-drag-tl1','Sled Harness Drag','r_cardio','sled-push-pull')
    def towed(g):
        d=lambda i:g.mid(i)*V(0,0,1)+V(0,0,1.15)
        for s in(-1,1):g.move(1,.06,1.0,FRAME,lambda i,s=s:d(i)+V(s*.27,.01,.40),lambda i,s=s:d(i)+V(s*.27,.07,.40))
        g.move(1,.56,.60,FRAME,lambda i:d(i)+V(0,.07,.45),lambda i:d(i)+V(0,.10,.45));[g.move(0,.45,.45,c,lambda i,j=j:d(i)+V(0,.10+.06*j,.45),lambda i,j=j:d(i)+V(0,.15+.06*j,.45)) for j,c in enumerate((RUBBER,0x35414D,RUBBER))]
        for s,k in SIDES_:g.handle(k);g.move(1,.03,.006,STRAP,lambda i,k=k:g.grip(k,i),lambda i,s=s:d(i)+V(s*.12,.10,-.02))
    ex('Sled Row','ub la.9 rd.7 bi.6 lb.4 q.3',[dict(h=(.0,-.20,.56),lean=26,el=(.6,-1,-.2),sh=(.006,0,.02)),dict(h=(.06,-.27,.10),lean=18,el=(.35,-.3,-1),sh=(-.014,0,-.03))],2.6,REP,{**SW,'fw':.11,'drop':.07,'kn':(.25,0,1),'hip':(0,0,-.05),'th':(0,1,.1)},arm='ik',root='high',rig='grip',gear=towed,camera=(1,.2,.55));last('sled-row-tl1','Sled Row','k_rows','cable-standing-row-tl1')
    def hammer(g):
        u=lambda i:unit(g.grip('L',i)-g.grip('R',i));e=lambda i:g.grip('R',i)+u(i)*.78;g.rod(lambda i:g.grip('R',i)-u(i)*.07,e,.017,WOOD)
        a=lambda i:unit(np.cross(u(i),X)+1e-6);g.move(1,.075,.075,DARK,lambda i:e(i)-a(i)*.10,lambda i:e(i)+a(i)*.10)
        z=.92;top=min(e(i)[1]-abs(a(i)[1])*.10-.037*abs(u(i)[1]) for i in range(g.n));m=top*.5;g.fix(0,1.05,1.05,RUBBER,[0,0,z],[0,m,z]);g.fix(0,1.00,1.00,0x2A2E33,[0,m,z],[0,top-.004,z]);g.fix(0,.50,.50,0x0E1013,[0,top-.004,z],[0,top,z])
    HM=dict(fw=.11,fo=14,kn=(.3,0,1),fzR=-.06,fzL=.06,th=(0,0,1))
    seq('Sledgehammer Swings','co ob.8 la.8 fd.6 fa.6 g.5 tr.4',shaft([(0,dict(drop=.12,lean=50,hR=(-.10,-.43,.22),hL=(-.13,-.475,.31),nod=-10)),(.10,dict(drop=.12,lean=50,hR=(-.10,-.43,.22),hL=(-.13,-.475,.31),nod=-10)),(.28,dict(drop=.03,lean=14,hR=(-.14,-.38,.24),hL=(.12,-.18,.36),twist=12,thL=(-.3,.9,.2))),(.42,dict(drop=.01,lean=-2,hR=(-.02,.10,.34),hL=(.14,.34,.20),twist=14,thL=(-.1,1,-.2),thR=(0,1,-.2))),(.53,dict(drop=.0,lean=-6,hR=(-.08,.42,.20),hL=(-.10,.50,.04),el=(1,-.2,.3),thL=(0,.7,-1),thR=(0,.7,-1))),(.62,dict(drop=.03,lean=12,hR=(-.10,.20,.50),hL=(-.12,.34,.50),thL=(0,1,.1),thR=(0,1,.1))),(.70,dict(drop=.085,lean=36,hR=(-.10,-.30,.42),hL=(-.13,-.24,.54),thL=(0,.2,1),thR=(0,.2,1))),(.75,dict(drop=.12,lean=50,hR=(-.10,-.43,.22),hL=(-.13,-.475,.31),nod=-10))]),3.2,HM,arm='ik',root='bal',fast=True,rig='grip',gear=hammer,camera=(1,.18,.7));last('sledgehammer-swing-tl1','Sledgehammer Swing','n_power','medicine-ball-slam-tl1')
    # ------------------------------------------------ hanging
    def wind(s,e):
        a,b=s['keys'];u={k:b[k] for k in('bar','lean')};K=lambda k:{**u,'bend':6,'lean':-4,'hf'+k:104,'kb'+k:108};s.update(keys=[a,K('L'),a,K('R')],times=[0,.25,.5,.75]);s['flow']=True;e['seconds']=1.9
    derive('hanging-knee-raises','hanging-alternating-knee-drive-tl1','Hanging Alternating Knee Drive',wind)
    def vbar(g):
        y=g.grip('L',0)[1];z=g.grip('L',0)[2];top=y+.14;g.tube([-.78,top,z],[.78,top,z],.0165)
        for s in(-1,1):g.beam([s*.78,0,z],[s*.78,top+.06,z],.07);g.box([s*.78,.025,z],[.08,.05,1.0])
        for s,k in SIDES_:x=g.grip(k,0)[0];g.tube([x,y,z-.10],[x,y,z+.10],.0165);[g.tube([x,y,z+t*.10],[0,top+.02,z+t*.02],.011,STEEL) for t in(-1,1)]
    pullup('V-Bar Pull-Up','la bi.8 ub.8 fa.6 rd.3',gw=.062,th=(0,0,-1),el=(.25,-1,.30),gear=vbar);last('v-bar-pull-up-tl1','V-Bar Pull-Up','l_pulls','neutral-grip-pull-up')
    e=derive('pull-ups','negative-pull-up-tl1','Negative Pull-Up');e['spec']['times']=[(0,1),(.05,1),(.74,0),(.80,0),(.96,1),(1,1)];e['seconds']=6.0
    def towel(g):
        y,z=g.grip('L',0)[1:];g.tube([-.78,y,z],[.78,y,z],.0155)
        for s in(-1,1):g.beam([s*.78,0,z],[s*.78,y+.06,z],.07);g.box([s*.78,.025,z],[.08,.05,1.0])
        x=g.grip('R',0)[0];[g.beam([x,y,z+t*.018],[x,y-.40,z+t*.012],.055,.012,color=0xE6E2D6) for t in(-1,1)]
    def onearm(s,e):
        b=s['base'];gw=b.pop('gw',.105);K=s['keys'];lo,hi=K
        for k in K:y,z=k.pop('bar')[:2];z+=.05*(k is hi);k.update(hL=(-.05,y,z),hR=(-.02,y-.24,z+.01))
        b.update(thL=UN,thR=(0,.45,-.9),elL=(.12,-1,.7),elR=(.6,-1,.2));[b.pop(q,None) for q in('th','el')];m=s['modes'];m.pop('barf',None);m.update(arm='ik',at=m['at'])
    derive('chin-ups','towel-assisted-single-arm-chin-up-tl1','Towel-Assisted Single-Arm Chin-Up',onearm,'la bi ub.7 fa.8 co.5',gear=towel)
    def low1(g):y,z=g.grip('L',0)[1:];g.tube([-.78,y,z],[.78,y,z],.0155);[(g.beam([s*.78,0,z],[s*.78,y+.06,z],.07),g.box([s*.78,.025,z],[.08,.05,1.0])) for s in(-1,1)]
    ex('One Handed Hang','fa la.7 ub.5 fd.3',[dict(drop=.055,lean=0),dict(drop=.060,lean=-1)],4.0,HOLD,{'fw':.09,'fo':10,'kn':(.25,0,1),'hL':(.05,1.99,.02),'thL':(-1,0,0),'elL':(1,-.2,.2),'uR':(.22,-1,.05),'elR':(.3,0,-1),'ebR':14,'twR':80,'side':-5,'sh':(0,.0,0)},armL='ik',hand='w',root='high',rig='grip',gear=low1,camera=(.6,.14,1));last('single-arm-assisted-hang-tl1','Single-Arm Assisted Hang','l_pulls','dead-hang')
    def rd(s,e):
        e.update(gear=rings((2.75,None)))
    derive('parallel-bar-dips','ring-dip-tl1','Ring Dip',rd,'tr ch.9 fd.7 co.5')
    def kip(s,e):
        K=s['keys'];K[0].update(hf=-22,bend=-8,lean=8);K[1].update(hf=52,lean=-30,bend=6);K[2].update(hf=44,lean=-26);K[3].update(hf=34);e['seconds']=4.0;s.update(times=[0,.16,.28,.40,.57,.74,.86])
    derive('ring-muscle-up-tl1','kipping-ring-muscle-up-tl1','Kipping Ring Muscle-Up',kip)
    def rope(g):z=(g.grip('L',0)[2]+g.grip('R',0)[2])/2;g.tube([0,.02,z],[0,3.3,z],.019,0xC9B48A);g.beam([-.6,3.3,z],[.6,3.3,z],.08)
    RC=dict(hip=(0,1.28,-.14),el=(.7,-1,-.1),fw=.03,kn=(.25,.5,1));c=dict(hL=(-.11,.50,.20),hR=(-.11,.02,.22),thL=(0,.6,-.8),thR=(0,.9,-.4),fyL=.62,fyR=.60,fz=.02,fp=18,lean=-4);d_=dict(hL=(-.11,.24,.22),hR=(-.11,.22,.22),th=(0,.75,-.65),fyL=.36,fyR=.34,fz=.0,fp=24,lean=-10)
    ex('Rope Climb','la bi.9 fa.9 ub.8 co.6 hf.4',[c,d_,{**mirror(c),'fyL':.62,'fyR':.60},d_],3.2,[0,.25,.5,.75],RC,flow=True,arm='ik',root='fix',rig='grip',gear=rope,camera=(.9,.10,.8));last('rope-climb-tl1','Rope Climb','l_pulls','towel-hang')
    # ------------------------------------------------ on the hands
    def sap(k,l):
        q={'uR':(.40,-.5,-.85),'elR':(.8,0,.6),'ebR':88,'twR':90};return [{**k,**q,'pside':0},{**l,**q,'twist':-5}]
    pushup('Single-Arm Push-Up','ch tr.9 fd.8 co.9 ob.6',wide=.07,low=.24,el=(.55,.1,-.9),base=dict(ha=13),keys=None,sec=3.4);e=last('single-arm-push-up-tl1','Single-Arm Push-Up','g_push','push-up');s=e['spec'];s['keys']=sap(*s['keys']);b=s['base'];b['hL']=b.pop('h');b['elL']=b.pop('el');s['modes'].pop('arm');s['modes'].update(armL='flat')
    def wallb(g):z=max(max(g.sole(k,i,.0,-.13)[2] for k in 'LR') for i in range(g.n))+.03;g.box([0,1.25,z+.03],[1.3,2.5,.06],0xDDE3E6,.01)
    ex('Handstand Push-Ups','fd sd.8 tr.9 tp.6 co.5',[dict(lean=182,hip=(0,1.14,-.02)),dict(lean=184,hip=(0,.90,-.02),nod=-30)],3.4,(.05,.46,.52,.93),{'h':(.22,0,.06),'el':(.8,.3,-.7),'hf':0,'kb':2,'ha':2,'ap':30,'nod':-20},root='fix',arm='flat',leg='fk',gear=wallb,camera=(1,.2,-.7));last('wall-handstand-push-up-tl1','Wall Handstand Push-Up','g_push','pike-push-up')
    G=dict(hip=(0,.40,-.22),lean=72,fp=10,fz=.04,fl=1,fw=.165,fo=18,kn=(.7,.3,1),nod=-16);B3=dict(root='fix',arm='mix',palm=True,rig='palm-flat',fast=True,camera=(1,.22,.6))
    seq('Groiners','hf ad.9 co.8 fd.6 q.6 g.5',[(0,PL),(.14,{**AIR,'fw':.11,'fz':-.62}),(.28,{**AIR,'fw':.16,'fz':-.18,'hip':(0,.47,-.22)}),(.38,G),(.54,G),(.68,{**AIR,'fw':.13,'fz':-.45}),(.82,PL)],2.0,BU,**B3);J('groiner-tl1','Groiner','burpee')
    # walking the hands out to a plank and the feet back to the hands; the hands stay in the middle of the picture
    F_=lambda x,z:dict(hwL=(x,0,z),hwR=(x,0,z));I0=dict(hip=(0,.90,-.62),lean=134,fz=-.56,fp=2,nod=10)
    seq('Inchworm','co h.8 fd.7 ca.5 ch.4',[(0,{**I0,**F_(.13,-.20)}),(.10,dict(hip=(0,.89,-.60),lean=128,fz=-.56,fp=8,hwL=(.13,0,-.06),hwR=(.13,.03,-.18))),(.20,dict(hip=(0,.83,-.50),lean=120,fz=-.56,fp=22,hwL=(.14,.0,-.04),hwR=(.14,0,.16))),(.30,dict(hip=(0,.72,-.36),lean=108,fz=-.56,fp=40,hwL=(.15,0,.36),hwR=(.15,.03,.20))),(.40,dict(hip=(0,.56,-.06),lean=90,fz=-.56,fp=56,hwL=(.17,0,.40),hwR=(.17,0,.56))),(.48,dict(hip=(0,.43,.30),lean=78,fz=-.56,fp=62,**F_(.18,.50))),(.56,dict(hip=(0,.47,.27),lean=82,fzL=-.38,fyL=.05,fpL=52,fzR=-.56,fpR=58,**F_(.18,.50))),(.66,dict(hip=(0,.66,.10),lean=102,fzL=-.30,fpL=40,fzR=-.14,fyR=.05,fpR=36,**F_(.17,.50))),(.76,dict(hip=(0,.80,.06),lean=118,fzL=-.02,fyL=.05,fpL=26,fzR=-.06,fpR=18,**F_(.15,.50))),(.86,dict(hip=(0,.88,.14),lean=130,fzL=.06,fpL=8,fzR=.16,fyR=.04,fpR=8,**F_(.14,.54))),(1-.06,dict(hip=(0,.90,.18),lean=134,fz=.24,fp=2,nod=10,**F_(.13,.58)))],7.0,dict(fw=.05,fo=4,kn=(.06,0,1),th=(0,.2,1),el=(.6,0,-.9),nod=-6,fl=1),root='fix',arm='mix',palm=True,rig='palm-flat',camera=(1,.2,.35));last('inchworm-tl1','Inchworm','m_core','bear-crawl')
    sp_=dict(hip=(.02,.235,-.155),lean=91,hL=(.24,0,.30),hR=(.24,0,.14),fzR=-1.02,fpR=60,fzL=-.42,fyL=.10,fwL=.20,fpL=40,foL=70,knL=(1,.25,.4),pside=0,twist=4,nod=-16);mid_=dict(hip=(0,.245,-.15),lean=91,hL=(.24,0,.22),hR=(.24,0,.22),fz=-.90,fp=60,fyL=.05,nod=-16)
    ex('Spider Crawl','co ch.7 tr.6 fd.6 ob.7 hf.6',[sp_,mid_,mirror(sp_),mirror(mid_)],3.0,[0,.25,.5,.75],{'fw':.06,'fo':4,'kn':(.1,-.3,1),'el':(.75,.1,-.75)},flow=True,root='fix',arm='flat',lift=0,rig='palm-flat',camera=(1,.35,.55));last('spider-crawl-tl1','Spider Crawl','m_core','bear-crawl')
    # ------------------------------------------------ lunges, squats
    lunge('Crossover Reverse Lunge',LM+' ob.5',{},back(k='L',lean=8,twist=26),{'h':(-.13,-.16,.22),'th':(-.3,1,0),'el':(.7,-1,-.1)},arm='ik',af='c');last('reverse-lunge-twist-tl1','Reverse Lunge with Twist','b_lunge','walking-lunge-with-twist')
    derive('bodyweight-squat','half-squat-pulse-tl1','Sit Squat',lambda s,e:(s['keys'][1].update(drop=.15,lean=30),e.update(seconds=2.0)))
    def lp():
        D=dict(hL=(-.02,-.58,.20),hR=(-.02,-.58,.02));a=fwd('L',far=.60,deep=.215,lean=18);return a
    def bellpass(g):
        """The kettlebell goes from hand to hand below the front thigh."""
        n=g.n-1
        def at(i):
            t=(i/n)%1;r,l=g.grip('R',i),g.grip('L',i);w=.045
            for c,a,b in((.25,r,l),(.75,l,r)):
                if abs(t-c)<w:u=((t-c)/w+1)/2;return a+(b-a)*soft(u)
            return l if .25<t<.75 else r
        def ax(i):return Z*1.
        from moves_p3b import bell;bell(g,at,ax,lambda i:-Y,.085)
    KO=dict(u=(.20,-1,.05),el=(.3,0,-1),eb=10,tw=90);st=dict(drop=.004,lean=2,hip=(0,0,0),hL=(.06,-.60,.06),hR=(.06,-.60,.06));dn=lambda k:{**fwd(k,far=.60,deep=.215,lean=24),('hL' if k=='L' else 'hR'):(.10,-.50,.34),('hR' if k=='L' else 'hL'):(-.12,-.55,.26)}
    ex('Kettlebell Lunge Pass-Through',LM+' co.5 fa.5',[st,dn('L'),st,dn('R')],5.6,[(0,0),(.04,0),(.20,1),(.30,1),(.46,2),(.54,2),(.70,3),(.80,3),(.96,0),(1,0)],{'fw':.065,'fo':4,'kn':(.1,0,1),'th':(0,0,1),'el':(.6,-.1,-1)},arm='ik',root='high',stepping=True,rig='grip',gear=bellpass,camera=(1,.2,.6));last('kettlebell-lunge-pass-through-tl1','Kettlebell Lunge Pass-Through','b_lunge','dumbbell-walking-lunges')
    # from kneeling, sitting on the heels, straight into the squat
    KB_=back_bar();k0=dict(hip=(0,.36,-.20),lean=20,fz=-.41,fp=150,fw=.085);k1=dict(hip=(0,.50,-.01),lean=6,fz=-.41,fp=140,fw=.085)
    seq('Kneeling Jump Squat','g q h.6 ca.6 co.6',[(0,k0),(.10,k0),(.22,k1),(.29,dict(hip=(0,.74,-.06),lean=10,fz=-.24,fy=.16,fp=80)),(.37,dict(hip=(0,.58,-.20),lean=34,fz=.02,fp=6)),(.45,dict(hip=(0,.52,-.24),lean=38,fz=.02)),(.60,dict(hip=(0,.945,-.02),lean=3,fz=.02)),(.68,dict(hip=(0,.945,-.02),lean=3,fz=.02)),(.79,dict(hip=(0,.60,-.12),lean=12,fzL=.10,fzR=-.42,fpR=70)),(.89,dict(hip=(0,.515,-.04),lean=8,fzL=-.14,fyL=.07,fpL=70,fzR=-.41,fpR=130))],5.0,{**KB_,'fw':.085,'fo':12,'kn':(.25,0,1)},root='fix',arm='bar',barf='back',prop='bar-light',fast=True,gear=lambda g:g.mat(-.95,.5),camera=(1,.2,.6));J('barbell-kneeling-jump-squat-tl1','Barbell Kneeling Jump Squat','jump-squats')
    # ------------------------------------------------ recumbent bike and skates
    RB=V(0,.46,.60);CR=.15
    def rb(p):
        ft=lambda q:dict(fz=float(RB[2]-.02+CR*sin(q)),fy=float(RB[1]-.05+CR*cos(q)),fp=-52+10*sin(q));return {**both(ft(p),ft(p+.5)),'hip':(0,.52,-.26),'lean':-22}
    def rbg(g):
        b=g.M[0][g.J.index('chest')][:,:3];c=g.pad(('pelvis','chest'),b@Z,(.38,.60,.07));s=g.pad(('pelvis','thigh'),UP_,(.40,.34,.08),centre=g.at('hips')*V(0,1,1)+V(0,0,.03));g.beam([0,.10,-.62],[0,.10,.95],.10);[g.box([0,.03,z],[.60,.06,.08],DARK) for z in(-.60,.92)];g.beam([0,.10,s[2]],[0,s[1]-.07,s[2]],.09);g.beam([0,s[1]-.06,s[2]-.10],c-unit(g.M[0][1][:,:3]@V(0,0,-1))*-.06,.06);B=RB*g.S;g.box([0,.34,B[2]+.12],[.15,.50,.48],DARK,.05);g.beam([0,.5,B[2]+.22],[0,1.12,B[2]+.14],.06);g.box([0,1.18,B[2]+.10],[.34,.22,.05],DARK,.02)
        for s_,k in SIDES_:
            f=lambda i,k=k:g.sole(k,i,.014,.06);g.rod(lambda i,s_=s_:B+X*s_*.05,lambda i,s_=s_:B+X*s_*.10,.02,STEEL);g.move(1,.03,.016,STEEL,lambda i,s_=s_:B+X*s_*.10,lambda i,s_=s_,f=f:f(i)*V(0,1,1)+X*s_*.10);g.move(1,.10,.02,DARK,lambda i,f=f:f(i)-X*.05,lambda i,f=f:f(i)+X*.05);x=g.grip(k,0);g.tube(x-Z*.07,x+Z*.07,.015,RUBBER);g.beam(x-Z*.05,[s_*.20,s[1]-.06,s[2]],.03)
    cycle('Recumbent Bike','q g.8 h.7 ca.6 hf.4',rb,1.0,base=dict(fw=.060,fo=2,kn=(.06,1,.3),u=(.36,-1,-.10),el=(.3,0,-1),eb=14,tw=90,nod=8),root='fix',rig='grip',gear=rbg,camera=(1,.22,.5));last('recumbent-bike-tl1','Recumbent Bike','r_cardio','upright-stationary-bike')
    def wheels(g):
        for s,k in SIDES_:
            Fk=lambda i,k=k:g.M[i][g.J.index('foot'+k)][:,:3]
            g.move(1,.05,.02,DARK,lambda i,k=k:g.sole(k,i,.014,-.13),lambda i,k=k:g.sole(k,i,.014,.13))
            for q in(-.10,-.035,.035,.10):g.move(0,.062,.062,0xE8E2D2,lambda i,k=k,q=q,Fk=Fk:g.sole(k,i,.05,q)-Fk(i)@X*.012,lambda i,k=k,q=q,Fk=Fk:g.sole(k,i,.05,q)+Fk(i)@X*.012)
    y_=.085
    def sk():
        a=dict(hip=(.06,0,0),fwR=.045,fyR=y_,fwL=.25,fyL=y_,foL=30,fzL=-.18,fpL=4,drop=.10-y_/1.82,lean=34,uL=(.15,-.6,.8),uR=(.3,-.7,-.7));b=dict(hip=(.07,0,0),fwR=.045,fyR=y_,fwL=.12,fyL=y_+.12,fzL=-.30,fpL=36,drop=.075-y_/1.82,lean=32,uL=(.3,-.9,.2),uR=(.3,-.9,-.1));return [a,b,mirror(a),mirror(b)]
    ex('Inline Skating','g q.9 ab.8 ad.6 ca.5 lb.4',sk(),2.4,[0,.25,.5,.75],dict(fw=.05,fo=6,kn=(.12,0,1),eb=50,el=(.35,0,-1),tw=86),flow=True,root='high',lift=0,rig='palm',gear=wheels,camera=(.5,.2,1));last('inline-skating-tl1','Inline Skating','r_cardio','skater-bound')
    # ------------------------------------------------ tyre and sandbag
    def tyre(g):
        R,w=.62,.34;n=g.n-1;E=V(0,.0,.42*g.S+2*R)           # the far edge of the tyre stays on the floor
        def ang(i):
            h=g.mid(i);d=h-E;return float(np.clip(np.arctan2(d[1]-.02,-d[2]),.02,np.pi/2))
        def q(i,s):
            a=ang(i);r=V(0,np.sin(a),-np.cos(a));nrm=V(0,np.cos(a),np.sin(a));return E+r*R+nrm*(w*s)
        g.move(0,2*R,2*R,RUBBER,lambda i:q(i,0.),lambda i:q(i,1.));g.move(0,1.1*R,1.1*R,0x0E1013,lambda i:q(i,-.006),lambda i:q(i,1.006))
    TF=dict(fw=.13,fo=16,kn=(.4,0,1),th=(.9,.1,.3),el=(.6,-1,-.1))
    ex('Tire Flip','g q.9 h.8 lb.8 ub.7 bi.5 ch.5 tr.4 ca.5',[dict(drop=.245,lean=60,h=(.03,-.46,.25),nod=-10),dict(drop=.17,lean=44,h=(.03,-.36,.36)),dict(drop=.05,lean=20,h=(.03,-.16,.42),hip=(0,0,.10)),dict(drop=.03,lean=14,h=(.03,.06,.44),hip=(0,0,.24),fzR=.26,fzL=-.06,fpL=26,th=(-.9,.3,0),el=(.6,-1,.0))],5.0,[(0,0),(.10,0),(.28,1),(.44,2),(.56,3),(.64,3),(.76,2),(.86,1),(.96,0),(1,0)],TF,arm='ik',root='high',rig='palm',gear=tyre,camera=(1,.2,.55));last('tire-flip-tl1','Tire Flip','n_power','barbell-deadlift')
    def bag(g):
        c=lambda i:g.mid(i)*V(0,1,1)+V(0,.10,0);col=0x6B5B45;g.move(0,.27,.27,col,lambda i:c(i)-X*.27,lambda i:c(i)+X*.27);[g.move(2,.27,.27,col,lambda i,s=s:c(i)+V(s*.27,-.135,0),lambda i,s=s:c(i)+V(s*.27,.135,0)) for s in(-1,1)]
    from sets.d_hinge import stride
    HUG=dict(h=(-.055,-.20,.25),th=(-.9,.2,.2),el=(1,-.5,-.1))
    ex('Sandbag Carry','co q.8 g.8 ub.8 bi.7 fa.6 lb.6',stride(HUG),2.6,[0,.25,.5,.75],{'fw':.05,'fo':6,'kn':(.1,0,1),'lean':-3},flow=True,root='high',lift=0,arm='ik',rig='palm',gear=bag,camera=(.7,.2,1));last('sandbag-carry-tl1','Sandbag Carry','d_hinge','trap-bar-carry')
    def bagl(g):bag(g);g.box([0,.45,.86],[.80,.90,.46],0x5B4A36,.02)
    SG=dict(fw=.13,fo=15,kn=(.4,0,1),th=(-.9,.1,.3),el=(1,-.3,-.2))
    ex('Sandbag Load','g q.9 lb.8 h.8 ub.8 bi.6 fa.6 co.6',[dict(drop=.235,lean=68,h=(-.05,-.50,.20),nod=-6),dict(drop=.15,lean=54,h=(-.05,-.46,.20)),dict(drop=.21,lean=30,bend=10,h=(-.05,-.34,.30)),dict(drop=.03,lean=2,h=(-.05,-.17,.28)),dict(drop=.0,lean=10,fp=6,h=(-.05,-.14,.40))],6.0,[(0,0),(.05,0),(.16,1),(.26,2),(.33,2),(.44,3),(.54,4),(.60,4),(.70,3),(.80,2),(.90,1),(.98,0),(1,0)],SG,arm='ik',root='bal',rig='palm',far=.95,gear=bagl,camera=(1,.2,.62));last('sandbag-load-tl1','Sandbag Load','n_power','barbell-deadlift')
