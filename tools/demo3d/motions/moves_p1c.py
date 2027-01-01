"""New movements for the owner's priority list, third part (D-056): safety bar, ab wheel, landmine presses, cable rows, hops and steps."""
import copy
import numpy as np
import lib
from lib import *                                                # noqa: F401,F403
from gear import FRAME,STEEL,PAD,DARK,RUBBER,BLUE
from sets.a_squat import UP_,SIDES_,touch_box
from sets.b_lunge import HANG
from sets.i_raise import PRONEI,PIK,LMS
from sets.k_rows import KN,KNEEL,crow,srow,ptower,row_bench,vhandle,RM
from sets.n_power import seq,jump
def ssb(up=False):
    """Safety squat bar on the back: padded yoke, two handles towards the front, bent ends with plates. up: the handles are held higher, which turns the bar and brings the plates in front of the body."""
    def g_(g):
        C=lambda i,v:(g.at('shoulderL',i)+g.at('shoulderR',i))/2+g.M[i][1][:,:3]@(V(*v)*g.S);R=lambda a,b,r,c:g.rod(lambda i:C(i,a),lambda i:C(i,b),r,c)
        y,z=.052,-.100;dy,dz=(-.045,.05) if not up else (.030,.245)
        R((-.20,y,z),(.20,y,z),.017,STEEL);R((-.15,y,z),(.15,y,z),.036,PAD)
        for s in(-1,1):
            k=(s*.20,y,z);e=(s*.36,y+dy,z+dz);R(k,e,.017,STEEL);R(e,(s*.66,y+dy,z+dz),.017,STEEL);R((s*.66,y+dy,z+dz),(s*.95,y+dy,z+dz),.025,STEEL)
            for x in(.71,.755):g.move(0,.45,.45,RUBBER,lambda i,x=x:C(i,(s*x,y+dy,z+dz)),lambda i,x=x:C(i,(s*(x+.04),y+dy,z+dz)))
            K='L' if s<0 else 'R';h=lambda i,K=K:g.grip(K,i);a=lambda i,K=K:g.across(K,i);R((s*.135,y,z),(s*.135,y+.005,z+.10),.028,PAD)
            g.rod(lambda i,s=s:C(i,(s*.135,y+.005,z+.09)),lambda i,K=K:h(i)-a(i)*.07*np.sign(a(i)@(g.M[i][1][:,:3]@Z)),.014);g.rod(lambda i,K=K:h(i)-a(i)*.075,lambda i,K=K:h(i)+a(i)*.075,.0165,RUBBER)
    return g_
def landmine(z):
    """A bar in a floor pivot, held at its end. The pivot is far enough away that the hands stay at the end of the bar."""
    def g_(g):
        P=V(0,.06,z);d=lambda i:unit(g.mid(i)-P);E=lambda i:g.mid(i)+d(i)*.07
        g.rod(lambda i:P,lambda i:E(i)-d(i)*.42,.014);g.rod(lambda i:E(i)-d(i)*.42,E,.025);g.move(0,.36,.36,RUBBER,lambda i:E(i)-d(i)*.41,lambda i:E(i)-d(i)*.36);g.box([0,.015,z],[.5,.03,.5],DARK);g.tube([0,.02,z],[0,.09,z],.035,FRAME)
    return g_
def add(O):
    def last(motion,name,like):
        e=lib.ALL.pop();e.update(id=motion,name=name,set=like);lib.ALL.append(e);O.NEW[motion]=e;return e
    def derive(src,motion,name,change,muscle=None,**k):
        e=copy.copy(O.find(src));e['spec']=copy.deepcopy(e['spec']);e.update(id=motion,name=name,**k)
        if muscle:e['muscles']=muscles(muscle)
        change(e['spec'],e);lib.ALL.append(e);O.NEW[motion]=e
    # SSB Squat: the safety bar on the back, hands on its handles, a little more upright than with the straight bar
    def safety(s,e):
        b=s['base'];[b.pop(x,None) for x in('bar','gw')];b.update(h=(-.060,-.055,.185),th=(0,.8,-.75),el=(.30,-1,.10),fo=25,kn=(.60,b['kn'][1],b['kn'][2]));s['modes'].pop('barf',None);s['modes'].update(arm='ik',af='c');s['keys']=[{**s['keys'][0]},{**s['keys'][1],'lean':33,'drop':.245}];e.update(prop=None,rig='grip',gear=ssb())
    derive('barbell-squat','safety-bar-squat-tl1','Safety Bar Squat',safety,'q g.85 ad.5 lb.45 h.3 ub.3')
    # Ab Wheel: from the knees, hips and back in one line on the way out
    def wheel(g):
        g.mat(-.55,.25);m=lambda i:g.mid(i);g.move(0,.18,.18,RUBBER,lambda i:m(i)-X*.022,lambda i:m(i)+X*.022);g.move(0,.10,.10,BLUE,lambda i:m(i)-X*.026,lambda i:m(i)+X*.026);g.rod(lambda i:g.grip('L',i)-X*.07,lambda i:g.grip('R',i)+X*.07,.014,RUBBER)
    ex('Ab Wheel Rollout','co la.6 hf.4 tr.3',[dict(lean=64,hf=62,kb=89,bend=14,h=(.095,.092,.50)),dict(lean=80,hf=18,kb=28,bend=3,h=(.095,.092,1.38),nod=-8)],3.8,LOWER,{**KN,'th':(-1,0,0),'el':(.5,.4,-1),'ap':72},arm='ik',hand='w',rig='grip',gear=wheel,camera=(1,.22,.5),**KNEEL);last('ab-wheel-rollout-tl1','Ab Wheel Rollout','m_core')
    # Landmine Rotational Press: from one hip, turn and press up to the other side
    W=lambda t,**k:dict(twist=t,pturn=t*.5,**k)
    ex('Landmine Rotational Press','ob fd.9 co.8 tr.6 g.4 sd.4',[W(26,drop=.07,lean=14,h=(-.14,-.24,.31),el=(1.3,-1,-.3)),W(-22,drop=.01,lean=4,h=(-.14,.34,.46),el=(.9,-.6,.1))],3.2,REP,{'fw':.16,'fo':12,'kn':(.3,0,1),'th':(.2,1,.3)},arm='ik',root='high',rig='grip',gear=landmine(1.95),camera=(.8,.2,1));last('landmine-rotational-press-tl1','Landmine Rotational Press','m_core')
    # Squat To Press Landmine
    L=dict(h=(-.14,-.12,.235),el=(.6,-1,-.2))
    seq('Landmine Squat to Press','q g.8 fd.9 tr.7 co.5 ch.4',[(0,dict(drop=.006,lean=6,**L)),(.27,dict(drop=.215,lean=24,hip=(0,0,-.05),**L)),(.33,dict(drop=.215,lean=24,hip=(0,0,-.05),**L)),(.52,dict(drop=.010,lean=8,**L)),(.66,dict(drop=.004,lean=13,h=(-.14,.27,.50),el=(.9,-.6,.1))),(.74,dict(drop=.004,lean=13,h=(-.14,.27,.50),el=(.9,-.6,.1))),(.93,dict(drop=.006,lean=6,**L))],4.2,dict(fw=.105,fo=18,kn=(.45,0,1),th=(.2,1,.3)),arm='ik',root='bal',rig='grip',gear=landmine(2.0),camera=(1,.2,.8));last('landmine-squat-to-press-tl1','Landmine Squat to Press','n_power')
    # Lunge, suitcase: one dumbbell at one side, the trunk stays level
    derive('dumbbell-alternating-forward-lunge','dumbbell-suitcase-lunge-tl1','Dumbbell Suitcase Lunge',lambda s,e:None,'q g.9 h.45 ob.5 co.4 fa.3',held='L')
    # Kettlebell Box Squat: goblet hold, sit back to the box for a moment
    def kbox(s,e):b=s['base'];b.update(fw=.115,fo=24,kn=(.60,b.get('kn',(0,0,1))[1],1));s['keys']=[s['keys'][0],dict(drop=.222,lean=32,hip=(0,0,-.03))];s['times']=rep((.05,.46,.58,.92));e.update(seconds=4.6,gear=touch_box)
    derive('kettlebell-goblet-squat','kettlebell-goblet-box-squat-tl1','Kettlebell Goblet Box Squat',kbox)
    # Chest Supported Lateral Raise: prone on the incline bench, arms out to the sides
    ex('Chest-Supported Lateral Raise','sd rd.7 tp.4 ub.4',[dict(u=(.10,-.75,.72),el=(.2,0,-1),eb=12,tw=88),dict(u=(1,-.10,.12),el=(0,-.2,-1),eb=13,tw=92)],3.2,REP,PRONEI,prop='dumbbell',held='LR',**PIK);last('chest-supported-lateral-raise-tl1','Chest-Supported Lateral Raise','i_raise')
    # Split Squat Hop: straight up out of the split squat, the feet stay split
    S_=dict(fzR=.27,fzL=-.31,knL=(.05,-.3,1));A_=dict(el=(.35,0,-1),eb=60)
    jump('Split Squat Hop',[(0,dict(drop=.165,lean=10,fpL=44,u=(.22,-.70,.40),**S_)),(.24,dict(drop=.03,lean=5,fpL=46,fpR=22,u=(.20,-1,-.20),**S_)),(.40,dict(drop=-.155,fy=.17,fpL=40,fpR=30,lean=2,u=(.24,-.9,.55),**S_)),(.55,dict(drop=.04,lean=6,fpL=42,fpR=8,u=(.22,-1,.10),**S_)),(.72,dict(drop=.165,lean=11,fpL=44,u=(.22,-.70,.40),**S_))],1.9,'q g.95 ca.7 h.4 co.3',base=dict(eb=60,fw=.075),root='high');last('split-squat-hop-tl1','Split Squat Hop','n_power')
    # Lateral Step Down: beside the box, the free foot goes straight down to the floor
    def lateral(s,e):
        a,b=s['keys'];H_=.20
        a.update(hf=5,kb=10,haL=6,ap=0);b.update(hf=15,kb=9,haL=10,ap=4,lean=20,drop=b['drop']+.026)
    derive('single-leg-step-down','lateral-step-down-tl1','Lateral Step Down',lateral)
    # Cable Row from a high pulley and standing with the V-handle, feet staggered
    crow('High Cable Row','ub rd.8 la.8 bi.6 tp.5',(-.12,.16,.58),(-.105,-.16,.20),(0,1,.1),(.55,-.55,-1),vhandle,y=1.55);last('cable-high-row-tl1','Cable High Row','k_rows')
    srow('Standing V-Handle Cable Row',RM,(-.12,-.14,.58),(-.105,-.30,.17),(0,1,0),(.30,-.6,-1),ptower(.95,vhandle),base=dict(fw=.07,fo=6,fzR=.22,fzL=-.24,fpL=24,lean=12,drop=.045),root='high');last('cable-standing-row-tl1','Standing Cable Row, V-Handle','k_rows')
    # Lat Pulldown Machine, underhand
    def under(s,e):
        m=s['modes'];hold,gear=m['hold'],e['gear']
        def h(k,sw,p):at,_=hold(k,sw,p);sd=-1 if k=='L' else 1;return at-V(sd*.05,.05,0),V(sd,-.05,0)
        def g_(g):gear(g);[g.handle(k,.085) for k in 'LR']
        m['hold']=h;e['gear']=g_
        for k,el in zip(s['keys'],((.3,-1,.5),(.25,-1,-.3))):k['el']=el
    derive('machine-pulldown','machine-underhand-pulldown-tl1','Machine Underhand Pulldown',under,'la bi.8 ub.7 fa.4 rd.3')
