"""New movements for the owner's priority list, P3, first part (D-056): Olympic lifts and their parts, barbell squats, jumps with a bar."""
import copy
import numpy as np
import lib
from lib import *                                                # noqa: F401,F403
from gear import FRAME,STEEL,PAD,DARK,RUBBER,WOOD
from sets.a_squat import touch_box
from sets.n_power import seq,jump,CB,OL,CM,JM,SM_,FLOOR_,KNEE,HANGK,POWER,TALL,EXT,HIGH,catch,RACK,LOWR,OH,DIPJ,DRIVE,SCATCH,SPLT,REC,RE,RACKB,SN,SF,SK,SH_,SP,ST_,SE,SHI,TURN,soh,DOWNS,MID_,LN
BK_=dict(bar=(-.012,-.075),el=(.35,-1,-.55))                      # the bar on the upper back, wide grip
def blocks(g):
    """Two wooden blocks that carry the plates in the lowest position."""
    b=g.bars[int(np.argmin(g.bars[:,1]))];h=b[1]-.226
    for s in(-1,1):g.box([s*.76,h/2,b[2]],[.34,h,.56],WOOD,.012)
def tools(O):
    def last(motion,name,like,mistakes=None):
        e=lib.ALL.pop();e.update(id=motion,name=name,set=like,**({'like':mistakes} if mistakes else {}));lib.ALL.append(e);O.NEW[motion]=e;return e
    def derive(src,motion,name,change=lambda s,e:None,muscle=None,**k):
        e=copy.copy(O.find(src));e['spec']=copy.deepcopy(e['spec']);e.update(id=motion,name=name,**k)
        if muscle:e['muscles']=muscles(muscle)
        change(e['spec'],e);lib.ALL.append(e);O.NEW[motion]=e;return e
    return last,derive
def add(O):
    last,derive=tools(O)
    def lift(motion,name,like,m,st,sec,base=CB,quick=(),**k):
        seq(name,m,st,sec,base,**{**OL,**k},quick=quick);return last(motion,name,'n_power',like)
    BEL=dict(drop=.095,lean=53,bar=(-.66,.0),nod=-9);SBEL=dict(drop=.115,lean=58,bar=(-.60,.0),nod=-11)
    # from the floor, slowly: clean grip, hips and shoulders rise together
    lift('barbell-clean-deadlift-tl1','Barbell Clean Deadlift','snatch-grip-deadlift','g h.8 q.8 lb.7 ub.5 fa.4',[(0,FLOOR_),(.06,FLOOR_),(.28,KNEE),(.42,{**POWER,'drop':.02,'lean':12,'bar':(-.655,.085)}),(.50,TALL),(.58,TALL),(.74,KNEE)],4.4,fast=False)
    lift('barbell-clean-pull-tl1','Barbell Clean Pull','snatch-pull','g h.8 q.8 tp.9 lb.7 ub.5 ca.4',[(0,FLOOR_),(.20,KNEE),(.34,POWER),(.42,EXT),(.50,{**EXT,'bar':(-.56,.12)}),(.62,TALL),(.80,KNEE)],3.8,quick=[(.34,.5)])
    # shrugs: knees slightly bent, trunk slightly forward, straight arms
    for n,mo,b,gb,z in(('Barbell Clean Shrug','barbell-clean-shrug-tl1',CB,(-.645,.085),.085),('Barbell Snatch Shrug','barbell-snatch-shrug-tl1',SN,(-.585,.09),.09)):
        lo=dict(drop=.018,lean=13,bar=gb,sh=(0,-.006,0));hi=dict(drop=.010,lean=11,bar=(gb[0]+.002,z),sh=(0,.062,0));ex(n,'tp ub.6 fa.4 g.3',[lo,hi],2.6,REP,b,**{**OL,'fast':False},camera=(1,.2,.62));last(mo,n,'i_raise','barbell-shrug')
    # hang, from below the knees
    lift('barbell-hang-clean-below-knees-tl1','Barbell Hang Clean Below the Knees','hang-clean',CM,[(0,BEL),(.05,BEL),(.19,POWER),(.25,EXT),(.305,HIGH),(.42,catch(.27,16)),(.48,catch(.28,16)),(.64,RACK),(.72,RACK),(.82,LOWR),(.89,TALL)],4.8,quick=[(.19,.42)])
    lift('barbell-hang-snatch-below-knees-tl1','Barbell Hang Snatch Below the Knees','hang-snatch',SM_,[(0,SBEL),(.05,SBEL),(.19,SP),(.245,SE),(.295,SHI),(.35,{**TURN,'drop':.14,'lean':10}),(.42,soh(.26,19,-.12)),(.48,soh(.265,19,-.12)),(.63,soh()),(.72,soh()),(.83,DOWNS),(.90,ST_)],5.2,SN,quick=[(.19,.42)])
    # from blocks: the bar starts just above the knees
    CBL=dict(drop=.075,lean=46,bar=(-.655,.015),nod=-9);SBL=dict(drop=.085,lean=50,bar=(-.595,.02),nod=-10)
    for n,mo,c,lk in(('Barbell Clean from Blocks','barbell-clean-from-blocks-tl1',.27,'hang-clean'),('Barbell Power Clean from Blocks','barbell-power-clean-from-blocks-tl1',.075,'hang-power-clean')):
        L=16 if c>.1 else 6;lift(mo,n,lk,CM,[(0,CBL),(.07,CBL),(.20,POWER),(.26,EXT),(.315,HIGH),(.42,catch(c,L)),(.48,catch(c+(.01 if c>.1 else 0),L)),(.63,RACK),(.72,RACK),(.83,LOWR),(.90,TALL)],4.8,quick=[(.20,.42)],gear=blocks)
    for n,mo,a,b,lk in(('Barbell Snatch from Blocks','barbell-snatch-from-blocks-tl1',soh(.26,19,-.12),soh(.265,19,-.12),'hang-snatch'),('Barbell Power Snatch from Blocks','barbell-power-snatch-from-blocks-tl1',soh(.075,7,-.06),soh(.075,7,-.06),'barbell-power-snatch')):
        lift(mo,n,lk,SM_,[(0,SBL),(.05,SBL),(.19,SP),(.245,SE),(.295,SHI),(.35,{**TURN,**({'drop':.14,'lean':10} if 'Power' not in n else {})}),(.42,a),(.48,b),(.63,soh()),(.72,soh()),(.83,DOWNS),(.90,ST_)],5.2,SN,quick=[(.19,.42)],gear=blocks)
    # split receiving position, then the front foot and the back foot come together
    spc=lambda k,**m:{**k,**SPLT,**m};rec=lambda k:{**k,'fzR':.12,'fzL':-.10,'drop':.012,'fpL':8}
    lift('barbell-split-clean-tl1','Barbell Split Clean','hang-clean',CM,[(0,FLOOR_),(.12,KNEE),(.20,POWER),(.25,EXT),(.30,HIGH),(.39,spc(catch(.19,4),drop=.19)),(.46,spc(catch(.195,4),drop=.195)),(.57,rec(RACK)),(.64,RACK),(.70,RACK),(.79,LOWR),(.86,TALL),(.93,KNEE)],6.0,quick=[(.20,.39)])
    lift('barbell-split-snatch-tl1','Barbell Split Snatch','barbell-snatch',SM_,[(0,SF),(.12,SK),(.20,SP),(.25,SE),(.295,SHI),(.345,{**TURN,'fzR':.16,'fzL':-.18,'fpL':24,'drop':.08}),(.41,{**soh(),**SPLT,'drop':.18}),(.47,{**soh(),**SPLT,'drop':.185}),(.59,rec(soh())),(.66,soh()),(.72,soh()),(.81,DOWNS),(.88,ST_),(.94,SK)],6.0,SN,quick=[(.20,.41)])
    # jerk family
    NS={'shy':False}
    lift('barbell-squat-jerk-tl1','Barbell Squat Jerk','push-jerk',JM,[(0,RACK),(.10,RACK),(.20,DIPJ),(.28,DRIVE),(.36,{**OH,'drop':.25,'lean':15,'bar':(.60,-.09)}),(.45,{**OH,'drop':.26,'lean':15,'bar':(.60,-.09)}),(.62,OH),(.74,OH),(.88,{**RACK,'drop':.02})],4.8,quick=[(.20,.36)],**NS)
    SPS=dict(fzR=.13,fzL=-.20,fpL=20,foR=2,foL=-2,knL=(.05,-.1,1));J=lambda k,**m:{**k,**SPS,**m}
    lift('barbell-jerk-balance-tl1','Barbell Jerk Balance','split-jerk',JM,[(0,J(RACK,drop=.03)),(.10,J(RACK,drop=.03)),(.22,J(DIPJ,drop=.085)),(.31,J(DRIVE,drop=.008,fpR=0,fp=0)),(.40,{**SCATCH}),(.55,SCATCH),(.70,J(OH,drop=.03)),(.76,J(OH,drop=.03)),(.90,J(RACK,drop=.04))],4.4,quick=[(.22,.40)],**NS)
    ex('Barbell Jerk Dip Squat','q g.7 ca.4 co.4',[RACK,dict(drop=.078,lean=1,bar=RACKB,el=RE)],2.6,REP,CB,**{**OL,**NS,'fast':False},camera=(1,.2,.62));last('barbell-jerk-dip-squat-tl1','Barbell Jerk Dip Squat','a_squat','front-squat')
    # under the bar: from the back of the shoulders straight into the overhead squat
    B0=dict(drop=.004,lean=3,**BK_);BD=dict(drop=.055,lean=4,**BK_);BU=dict(drop=-.004,fp=10,lean=0,bar=(.16,-.05),el=(1,-.55,.0),sh=(0,.03,0))
    for n,mo,w in(('Barbell Snatch Balance','barbell-snatch-balance-tl1',.065),('Barbell Heaving Snatch Balance','barbell-heaving-snatch-balance-tl1',None)):
        f={} if w is None else dict(fw=w);U={} if w is None else dict(fy=.025,fw=.085)
        lift(mo,n,'barbell-snatch','q g.8 fd.7 sd.6 tr.6 co.6 ub.5',[(0,{**B0,**f}),(.10,{**B0,**f}),(.20,{**BD,**f}),(.28,{**BU,**U}),(.37,soh(.26,19,-.12)),(.46,soh(.27,20,-.12)),(.63,soh()),(.72,soh()),(.80,{**BU,'fp':0,'drop':.01}),(.90,{**B0,'drop':.02})],4.8,{**SN,'fw':.105,'fo':18,'kn':(.4,0,1)},quick=[(.20,.37)],**NS)
    ex('Barbell Overhead Squat','q g.8 ad.4 co.6 fd.5 ub.5',[soh(),soh(.265,20,-.12)],3.8,LOWER,{**SN,'fw':.105,'fo':20,'kn':(.45,0,1)},**{**OL,**NS,'fast':False},camera=(1,.2,.62));last('barbell-overhead-squat-tl1','Barbell Overhead Squat','a_squat','dumbbell-overhead-squat')
    # Front squat to a bench; box squat at speed; speed squats
    derive('front-squat','barbell-front-box-squat-tl1','Barbell Front Squat to a Bench',lambda s,e:(s['keys'][1].update(drop=.222,hip=(0,0,-.04)),s.update(times=rep((.05,.46,.56,.93))),e.update(gear=touch_box,seconds=4.4)))
    derive('barbell-box-squats','barbell-speed-box-squat-tl1','Barbell Speed Box Squat',lambda s,e:(s.update(times=rep((.06,.52,.64,.84))),e.update(seconds=2.8)))
    derive('barbell-squat','barbell-speed-squat-tl1','Barbell Speed Squat',lambda s,e:(s.update(times=rep((.06,.56,.60,.84))),e.update(seconds=2.3)))
    # Frankenstein squat: the bar lies on the front of the shoulders, the arms straight ahead and free
    def frank(s,e):
        b=s['base'];[b.pop(x,None) for x in('gw','th','el')];b.update(u=(.06,.02,1),el=(.8,-.6,0),eb=4,tw=4);s['modes'].update(arm='fk')
        e.update(prop=None,rig='palm',gear=lambda g:bar_at(g,lambda i:(g.at('shoulderL',i)+g.at('shoulderR',i))/2+g.M[i][1][:,:3]@(V(0,.074,.082)*g.S)))
    derive('front-squat','barbell-frankenstein-squat-tl1','Barbell Frankenstein Squat',frank)
    # Jefferson squat: the bar between the legs, one hand in front, one behind
    def jeff(s,e):
        s.update(keys=[dict(drop=.006,lean=4,hL=(-.165,-.592,.14),hR=(-.165,-.590,-.15)),dict(drop=.215,lean=27,hL=(-.165,-.58,.12),hR=(-.165,-.575,-.15),nod=-10)],times=rep(LOWER),base=dict(fw=.185,fo=32,kn=(.6,0,1),thL=(0,0,1),thR=(0,0,-1),el=(.6,-.1,-.3)));s['modes'].clear();s['modes'].update(arm='ik',root='bal')
        e.update(prop=None,held=None,rig='grip',gear=lambda g:fore_bar(g))
    derive('barbell-deadlift','barbell-jefferson-squat-tl1','Barbell Jefferson Squat',jeff,'q g.9 ad.6 h.5 lb.4 fa.3',camera=(.75,.2,1),like='sumo-deadlift')
    # jump squat with the bar on the back
    JW=dict(fp=34,lean=3)
    def jsq(s,e):
        d=s['keys'];s.update(keys=[dict(drop=.006,lean=4),dict(drop=.155,lean=27),dict(drop=-.016,lean=6,fp=28),dict(drop=-.16/1.82-.045,fy=.16,**JW),dict(drop=.03,lean=9,fp=10),dict(drop=.10,lean=20)],times=[0,.30,.43,.57,.70,.80],flow=True);s['modes'].update(root='bal',fast=True);e['seconds']=2.3
    derive('barbell-squat','barbell-jump-squat-tl1','Barbell Jump Squat',jsq,'q g.9 ca.8 h.4 lb.3',set='n_power',like='jump-squats')
def plates(g,C,D,half=.96,r=.225):
    """A loaded bar through C(i) along D(i)."""
    g.rod(lambda i:C(i)-D(i)*half,lambda i:C(i)+D(i)*half,.014)
    for s in(-1,1):
        g.rod(lambda i,s=s:C(i)+D(i)*s*.66,lambda i,s=s:C(i)+D(i)*s*half,.025)
        for x in(.70,.745):g.move(0,2*r,2*r,RUBBER,lambda i,s=s,x=x:C(i)+D(i)*s*x,lambda i,s=s,x=x:C(i)+D(i)*s*(x+.04))
def bar_at(g,C):plates(g,C,lambda i:X)
def fore_bar(g):
    a=lambda i:g.grip('L',i);b=lambda i:g.grip('R',i);plates(g,lambda i:(a(i)+b(i))/2,lambda i:unit(a(i)-b(i)));[g.handle(k,.05) for k in 'LR']
