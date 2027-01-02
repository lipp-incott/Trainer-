"""The movements of originals.py. Notation: motions/README.md and flow.py of TalktoFit (out, up, forward; lengths for a 1.82 m body)."""
import numpy as np
from flow import ease
from lib import *                                                # noqa: F401,F403
from sets.a_squat import UP_,SIDES_
from sets.h_press import *                                       # noqa: F401,F403
from sets.b_lunge import *                                       # noqa: F401,F403
from gear import FRAME,STEEL,PAD,DARK,RUBBER,WOOD,BAND,STRAP,BLUE
def add(O):
    fix,new=O.fix,O.new
    # ---- owner, 2026-12-31: "Make a universal change for dumbbell pressing. Slightly too low"
    @fix('dumbbell-bench-press','dumbbell-incline-bench-press','dumbbell-decline-bench-press','neutral-grip-dumbbell-bench-press','dumbbell-single-arm-chest-press')
    def press(e):
        for k in e['spec']['keys'][1:]:
            for n in('h','hL'):
                if n in k:x,y,z=k[n];k[n]=(x,y,.235 if x>.2 else .215)
    @fix('plate-front-raise') # "Elbow should be soft not locked but no moving when in motion": the hands go on an arc about the shoulders
    def plate(e):
        A=[-62,-56,-40,-17,-1,3,-1,-17,-40,-56];b=e['spec']['base'];b['el']=(1,-.55,-.3);r=.592
        e['spec'].update(flow=True,times=[0,.12,.21,.30,.39,.47,.56,.66,.77,.88],keys=[dict(h=(.025,r*np.sin(np.radians(a)),r*np.cos(np.radians(a))),th=(0,.85+.15*(a+62)/65,.6-.7*(a+62)/65)) for a in A])
    @fix('dumbbell-upright-row') # "Dumbbells should be by the chest more in front"
    def upright(e):
        s=e['spec'];s['base'].update(th=(-1,0,0));s['modes'].update(arm='ik');s['keys']=[dict(h=(-.09,-.56,.17),el=(1,.1,-.4)),dict(h=(-.050,-.205,.215),el=(1,.10,.0),sh=(.002,.012,0))]
    @fix('machine-dips') # "Make elbow tuck a bit more"
    def dips(e):
        for k,x in zip(e['spec']['keys'],((.075,-.28,.03),(.085,-.535,.10))):k['h']=x
        e['spec']['keys'][0]['el']=(0,-.6,-1);e['spec']['keys'][1]['el']=(.16,0,-1)
    # ---- "Elbows should be in a front rack position. More pointing forward"
    class Rack(O.B.Flow):
        """rack=True: while the bar lies on the shoulders the wrists are bent back, the fingers hold it from below and the elbows point forwards."""
        def pose(s,i,hips):
            o=super().pose(i,hips)
            if not s.g.get('rack'):return o
            for sd,k in SIDES_:
                at,q,el=o['hands'][k];C=o['chest'];w=hips+o['pelvis']@(s.b.p['waist']-s.b.p['hips']);sh=w+C@(s.b.p['shoulder'+k]-s.b.p['waist']+o['shoulders'][k]);v=C.T@(at-sh)/s.S
                m=(1-float(ease((np.linalg.norm(v)-.19)/.20))) if v[1]>-.04 else 1-float(ease((np.linalg.norm(v)-.17)/.10))
                if m<=0:continue
                f=unit(C@V(0,.80,.60));o['hands'][k]=(at,(lambda q,m,f:lambda a:q(unit(a*(1-m)+f*m)))(q,m,f),unit(el*(1-m)+C@V(sd*.05,-.35,1)*m))
            return o
    O.B.Flow=Rack
    @fix('barbell-clean-and-jerk','push-jerk')
    def rack(e):
        s=e['spec'];s['modes']['rack']=True;s['base']['gw']=.166
        for k in s['keys']:
            if k.get('el')==(.35,-1,.75):k.update(bar=(.050,.100))
    @fix('barbell-clean-and-jerk') # "Elbows are doing something strange"; reference of the owner: https://www.youtube.com/watch?v=9HyWjAk7fhY
    def cjerk(e):
        # clean: the elbows go up beside the bar, come round fast under it and point forwards in the rack (also in the dip); they stay there until the jerk.
        # way down: the elbows drop to the sides and the arms straighten; they no longer flare up in front of the shoulders
        rack(e);s=e['spec'];s['modes']['stiff']=True;K=s['keys'];F=(.20,-.55,1)
        for k in K:
            if k.get('bar')==(.050,.100):k['el']=F
        K[4].update(el=(1,.40,-.35),bar=(-.27,.17));K[5].update(el=(.60,-.55,-.8));K[10].update(el=(.6,-.7,.7))
        K[17].update(bar=(-.14,.215),el=(.40,-1,-.05));K[18].update(bar=(-.36,.22),el=(.45,-1,-.35));K[19]['el']=(.8,-.5,-.6)
    @fix('machine-tricep-extension') # "His body is going through the pad"
    def triceps(e):e['spec']['base'].update(lean=18,bend=16,sh=(0,0,.055))
    @fix('machine-plate-loaded-front-military-press') # "elbows should be more in front of the shoulders and not behind"
    def military(e):
        # 2027-01-01: "Wide grip, too much elbows moving forward": hands at the outer end of the handles, elbows out to the sides under the hands
        s=e['spec'];m=s['modes'];hold=m['hold']
        def wide(k,sw,p):at,*r=hold(k,sw,p);return (at+V(-.08 if k=='L' else .08,0,0),*r)
        m['hold']=wide
        for k,el in zip(s['keys'],((1,-1,.18),(1,-.6,.12))):k['el']=el
    @fix('hammer-strength-high-row') # "Should be underhand"
    def underhand(e):
        s=e['spec'];m=s['modes'];hold,gear=m['hold'],e['gear']
        def under(k,sw,p):at,_=hold(k,sw,p);sd=-1 if k=='L' else 1;return at-V(sd*.045,.05,0),V(sd,-.08,0)
        def g_(g):gear(g);[g.handle(k,.085) for k in 'LR']
        m['hold']=under;e['gear']=g_
        for k,el in zip(s['keys'],((.35,-1,.35),(.25,-1,-.55))):k['el']=el
    @fix('single-arm-dumbbell-overhead-press') # "The movement isn't wrong, but the anatomy looks wrong"
    def onearm_(e):
        a,b=e['spec']['keys'];a.update(hL=(.13,.09,.09),elL=(.55,-1,.45));b.update(hL=(.05,.585,.03),elL=(1,-.3,.45),shL=(.006,.035,.006),side=-3)
        e['spec']['base'].update(uR=(.20,-1,.05),ebR=14)
    @fix('mountain-climber') # "Looks too rigid, not life like"
    def climb(e):
        s=e['spec'];y=s['base']['pin'][1];q=dict(hf=13,kb=6,ap=-14);up=lambda k,o:{'hf'+k:128,'kb'+k:132,'ap'+k:24,'hf'+o:13,'kb'+o:6,'ap'+o:-14}
        def half(k,o,t):return [{**up(k,o),'bend':13,'lean':80,'pturn':5*t,'twist':-6*t,'pside':-3*t,'side':3*t,'nod':-16,'pin':(0,y+.004,.010)},
            {'hf'+k:96,'kb'+k:112,'ap'+k:22,'hf'+o:22,'kb'+o:18,'ap'+o:0,'bend':11,'lean':85,'pturn':2*t,'twist':-2*t,'nod':-18,'pin':(0,y+.006,0)},
            {'hf'+k:52,'kb'+k:78,'ap'+k:4,'hf'+o:66,'kb'+o:92,'ap'+o:20,'bend':9,'lean':87,'pturn':-1*t,'twist':1*t,'nod':-18,'pin':(0,y+.014,-.006)}]
        s.update(keys=half('L','R',1)+half('R','L',-1),times=[0,.17,.32,.5,.67,.82]);e['seconds']=1.7
    # ---- Curtsy Lunge, a dumbbell in each hand at the sides (owner, 2027-01-01)
    c=dict(drop=.205,lean=15,hip=(.02,0,-.19),fzL=-.44,fwL=-.150,fpL=52,foL=-4,knL=(.30,-.3,1),knR=(.05,0,1),bend=2)
    new('dumbbell-curtsy-lunge-tl1','Dumbbell Curtsy Lunge','b_lunge','g q.85 ab.7 ad.5 fa.3',[dict(drop=.006,lean=2,hip=(0,0,0)),c],3.8,(.05,.46,.54,.95),{**ON,**HANG},**{**STEP,**DB},camera=(.55,.22,1))
    # ---- Cable Step Down, reference of the owner: https://www.youtube.com/watch?v=xXq-B2esF9Y
    H=.18 # 2027-01-01: "Too much knee flexion": a lower box, the hips go back and the knee bends about half as far; the old depth is an incorrect form
    def low_cable(g):
        """Box, low cable in front, and the upright of the column to hold on to."""
        g.box([.075,H*g.S/2,.02],[.34,H*g.S,.42],WOODC,.015);p=g.tower(.465*g.S,.24,x=0,turn=180);g.cable(p,g.d_handle('L',p))
    CSD=dict(fwR=.030,foR=4,fyR=H,knR=(.08,0,1),fwL=.055,foL=2,knL=(.05,-.1,1),thL=(-1,.0,.25),elL=(.35,-.2,-1),hwR=(.02,1.32,.622),flR=1,thR=(0,1,0),elR=(.5,-1,-.2))
    new('cable-glute-step-down-tl1','Cable Glute Step-Down','b_lunge','g q.7 h.5 ad.3 ab.3',
        [dict(drop=.006-H/1.82,lean=14,hip=(.02,0,.01),fyL=H+.02,fzL=-.06,fpL=10,hL=(.10,-.52,.26)),dict(drop=.058-H/1.82,lean=40,hip=(.02,0,-.135),fyL=.008,fzL=-.46,fpL=34,hL=(.08,-.55,.26))],
        4.4,LOWER,CSD,root='high',box=False,armL='ik',armR='mix',rig='grip',gear=low_cable,camera=(-1,.22,.35))
