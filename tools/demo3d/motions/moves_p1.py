"""New movements for the owner's priority list, first part (D-056). The approved thumbnail of each exercise decides which form is meant.
Most are a movement of TalktoFit with one thing changed (legs, load, place of the bar); the change is written beside it."""
import copy
import numpy as np
import lib
from lib import *                                                # noqa: F401,F403
from sets.a_squat import UP_,SIDES_
from sets.b_lunge import HANG
from sets.h_press import NEU
from sets.e_glutes import QUAD,FOURS
from sets.g_push import gripped,low_bar,plank
from sets.k_rows import KN,KNEEL
from sets.m_core import floor,LEGF
from sets.n_power import RACK,DIPJ,DRIVE,OH
def add(O):
    def derive(src,motion,name,change,muscle=None,**k):
        """A copy of a TalktoFit movement under a name of its own, with one change."""
        e=copy.copy(O.find(src));e['spec']=copy.deepcopy(e['spec']);e.update(id=motion,name=name,**k)
        if muscle:e['muscles']=muscles(muscle)
        change(e['spec'],e);lib.ALL.append(e);O.NEW[motion]=e
    def last(motion,name,like):
        e=lib.ALL.pop();e.update(id=motion,name=name,set=like);lib.ALL.append(e);O.NEW[motion]=e
    # Captain's Chair Leg Raise: the legs stay straight
    def straight(s,e):s['keys']=[dict(hf=-1,kb=7),dict(hf=92,kb=7,bend=8,lean=-3)]
    derive('captains-chair-knee-raise','captains-chair-leg-raise-tl1',"Captain's Chair Leg Raise",straight,'co hf.9 q.3')
    # Dumbbell Romanian Deadlift: on the floor, soft knees, to the middle of the shin
    def rdl(s,e):s['keys'][1].update(drop=.050,lean=68,u=(.10,-1,-.27))
    derive('dumbbell-stiff-leg-deadlift','dumbbell-romanian-deadlift-tl1','Dumbbell Romanian Deadlift',rdl)
    # Squat, low-bar and high-bar: the place of the bar on the back and the lean that goes with it. Knees as the owner approved them (squats.py)
    def bar(y,z,gw,lean,drop):
        def f(s,e):
            b=s['base'];b.update(bar=(y,z),gw=gw,fo=25,kn=(.60,b['kn'][1],b['kn'][2]));s['keys']=[{**s['keys'][0]},{**s['keys'][1],'lean':lean,'drop':drop}]
        return f
    derive('barbell-squat','barbell-low-bar-squat-tl1','Barbell Low-Bar Squat',bar(-.050,-.020,.25,45,.225),'q.9 g h.5 ad.5 lb.5')
    derive('barbell-squat','barbell-high-bar-squat-tl1','Barbell High-Bar Squat',bar(.022,.012,.20,31,.250),'q g.8 ad.5 lb.35 h.3')
    # Push Press: dip, drive, and the arms finish the press. No second dip under the bar, that would be the jerk
    def ppress(s,e):
        F=(.050,.100);R={**RACK,'bar':F};s['modes']['rack']=True;s['base']['gw']=.166
        s.update(keys=[R,R,{**DIPJ,'bar':F},DRIVE,OH,OH,{**R,'drop':.012},R],times=[0,.14,.28,.38,.52,.66,.84,.92])
    derive('push-jerk','push-press-tl1','Push Press',ppress,'fd sd.7 tr.8 q.6 g.5 co.4',seconds=3.4,set='h_press')
    # Overhead Lunge: the bar stays over the head
    def over(s,e):
        for x in('th','el','bar','gw'):s['base'].pop(x,None)
        s['base'].update(bar=(.585,-.045),gw=.33,th=(-1,0,0),el=(1,-.3,.1),sh=(0,.03,0));s['modes'].update(arm='bar',barf='sh')
        for k in s['keys']:k['lean']=3
    derive('alternating-barbell-forward-lunges','barbell-overhead-lunge-tl1','Barbell Overhead Lunge',over,'q g.9 h.4 fd.5 sd.4 co.5',rig='overhead')
    # Front Loaded Lunge: a dumbbell in front of each shoulder
    def front(s,e):
        for x in('u','eb','tw'):s['base'].pop(x,None)
        s['base'].update(h=(.055,.065,.185),th=NEU,el=(.15,-1,.5));s['modes'].update(arm='ik')
    derive('dumbbell-alternating-forward-lunge','dumbbell-front-loaded-lunge-tl1','Dumbbell Front-Loaded Lunge',front,'q g.9 h.45 ad.4 ca.3 fd.3 co.3')
    # KB Reverse Lunge: the kettlebell in front of the chest
    derive('dumbbell-goblet-reverse-lunge','kettlebell-goblet-reverse-lunge-tl1','Kettlebell Goblet Reverse Lunge',lambda s,e:None,prop='goblet-kettlebell')
    # Kneeling Dumbbell Shoulder Press: on both knees, hips straight
    def kneel(s,e):
        for x in('fw','fo','kn','hip','drop'):s['base'].pop(x,None)
        s['base'].update(KN);s['modes'].pop('root',None);s['modes'].update(KNEEL);e['gear']=lambda g:g.mat(-.70,.30)
    derive('standing-dumbbell-overhead-press','dumbbell-kneeling-overhead-press-tl1','Kneeling Dumbbell Overhead Press',kneel)
    # Renegade Row: dumbbells, as in the approved picture
    D=.078;A,_,L=plank(D-.035,0,.612,share=0)
    def rene(s,e):
        s['base'].update(lean=90-A,ap=A-24,pin=(0,0,D-.160-L));s['modes']['own']=lambda S:dict(h=(.15,D/S,0))
        for k in s['keys'][1:]:
            for n in('hL','hR'):
                if n in k:k[n]=(.235,.56,-.17)
    derive('kettlebell-renegade-rows','dumbbell-renegade-row-tl1','Dumbbell Renegade Row',rene,prop='dumbbell')
    # Toe Touch: on the back, the legs stay up, the hands reach for the toes
    floor('Toe Touch','co hf.3',[dict(bend=0,lean=-88,u=(.03,.12,1)),dict(bend=40,lean=-84,nod=10,u=(.0,.10,1),sh=(0,0,.03))],2.8,REP,dict(hf=178,kb=6,ha=1,ap=6,el=(1,-.2,0),eb=6,tw=90),**LEGF);last('lying-toe-touch-tl1','Lying Toe Touch','m_core')
    # Bird Dog Hold: one arm and the other leg stay out
    def hold(s,e):
        p=dict(hL=(.16,.545,1.08),hfR=-2,kbR=5,apR=10);s.update(keys=[p,{**p,'hL':(.16,.552,1.08),'hfR':-3}],times=HOLD);e['seconds']=4.0
    derive('bird-dog','bird-dog-hold-tl1','Bird Dog Hold',hold)
    # Leg Extension, single-leg: the other leg stays down
    def single(s,e):
        a,b=s['keys'];s['keys']=[{**a},{**{k:v for k,v in a.items()},'kbR':b['kb'],'apR':b['ap']}]
    derive('machine-leg-extension','machine-single-leg-extension-tl1','Machine Single-Leg Extension',single)
    # Bar Push Up: hands on a bar at the height of the hips
    gripped('Bar Push Up','ch tr.8 fd.7 co.4',.25,.86,(-1,0,0),(.75,-.2,-.75),prop=None,held=None,gear=low_bar(.86));last('bar-push-up-tl1','Bar Push Up','g_push')
    # Bird Dog Row: one knee on the bench, the other hand holds its edge, the free leg straight behind, the free arm rows
    def bench(g):g.slab([0,.44*g.S,.14],UP_,(.30,1.25,.09));[(g.beam([0,0,z],[0,.44*g.S-.08,z],.06),g.box([0,.02,z],[.42,.04,.06])) for z in(-.32,.62)]
    ex('Bird Dog Row','ub la.9 co.7 g.5 bi.5 rd.5',[dict(hR=(.20,.33,.54)),dict(hR=(.21,.76,.22),twist=4)],3.0,REP,{**QUAD,'pin':(0,.496,0),'h':(.160,.475,.52),'hfL':-2,'kbL':5,'apL':10,'th':(0,0,1),'el':(.25,.5,-1)},arm='ik',hand='w',rig='grip',prop='dumbbell',held='R',gear=bench,camera=(1,.25,.45),**{k:v for k,v in FOURS.items() if k not in('arm','camera','rig')});last('dumbbell-bird-dog-row-tl1','Dumbbell Bird Dog Row','k_rows')
