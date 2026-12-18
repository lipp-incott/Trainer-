"""Batch 2, original procedural illustrations. Prior render.py provides art primitives.
The oblique camera uses a fixed orthographic projection; no third-party visual assets.
Run from repo root: python phase23/render_batch2.py [scene ...].
"""
from render import *
import os
# id, scene, version, seconds, camera, cue
ASSETS2=[
('fedb:band-pull-apart','band2',2,4,'three-quarter','Reach forward with straight arms, open the band to the chest, and return.'),
('fedb:clean-shrug','shrug2',2,3,'three-quarter','Hold the bar at mid-thigh; lift shoulders toward ears with straight elbows.'),
('fedb:barbell-glute-bridge','bridge2',2,4,'three-quarter','Keep upper back on the floor; lift the hips through the padded bar.'),
('tl:bird-dog','bird2',2,4,'three-quarter','Reach opposite arm and leg, keeping pelvis and torso still.'),
('fedb:front-squat-clean-grip','front2',2,4,'three-quarter','Support the bar on the front shoulders; keep elbows high as you squat.'),
('tl:two-hand-kettlebell-swing','swing2',2,3,'side','Hike the bell, snap the hips tall, and let the arms guide it back into the hinge.'),
('fedb:pullups','pullup',1,4,'front','Raise your chest toward the bar; lower to extended arms without swinging.'),
('fedb:band-assisted-pull-up','bandpull',1,4,'front','Place one bent knee in the anchored band; pull up under control.'),
('fedb:barbell-hip-thrust','hipthrust',1,4,'three-quarter','Upper back against the bench, drive through feet to extend hips.'),
('fedb:split-squat-with-dumbbells','bulgarian',1,4,'side','Rear foot on bench; bend the front knee and hip, then stand.'),
('fedb:dumbbell-rear-lunge','rearlunge',1,4,'side','Step back, lower both knees, then drive through front foot to return.'),
('fedb:trap-bar-deadlift','trap',1,4,'three-quarter','Stand inside the hex bar; drive through the feet with arms long.'),
('fedb:bent-over-barbell-row','barrow',1,4,'three-quarter','Maintain hip hinge; pull bar to lower ribs and lower.'),
('fedb:one-arm-dumbbell-row','dbrow',1,4,'side','Support one hand and knee on bench; pull the dumbbell toward the hip.'),
('fedb:incline-dumbbell-press','incline',1,4,'side','Rest on inclined bench; lower dumbbells beside chest and press up.'),
('fedb:seated-dumbbell-press','seatpress',1,4,'front','Sit tall against back pad; press dumbbells overhead then return.'),
('fedb:hammer-curls','hammer',1,4,'three-quarter','Keep neutral grip and upper arms still; curl and lower.'),
('fedb:triceps-pushdown-rope-attachment','rope',1,4,'three-quarter','Upper arms still; extend elbows and separate rope ends at the bottom.'),
('fedb:face-pull','facepull',1,4,'three-quarter','Pull the two rope ends toward the face with elbows out.'),
('fedb:standing-cable-chest-press','cablepress',1,4,'three-quarter','With cables behind you, press both handles forward and return.'),
('fedb:leg-press','legpress',1,4,'side','Keep pelvis against seat and feet on platform; bend then extend the knees.'),
('fedb:lying-leg-curls','legcurl',1,4,'side','Lie prone; curl the roller toward the hips, keeping pelvis on the pad.'),
('fedb:seated-calf-raise','seatcalf',1,4,'side','Keep balls of feet on the step; raise heels against thigh pad.'),
('fedb:dead-bug','deadbug',1,4,'three-quarter','Keep ribs and pelvis still; reach opposite arm and leg, then return.'),
('fedb:external-rotation-with-band','erband',1,4,'front','Anchor band at elbow height; rotate forearm outward without moving upper arm.'),
('fedb:kettlebell-halo','halo',1,4,'three-quarter','Circle bell close to the head while keeping torso still.'),
('fedb:kettlebell-halo-with-overhead-extension','haloext',1,5,'three-quarter','Circle behind the head, extend elbows overhead, lower, and complete the circle.'),
('fedb:kettlebell-overhead-triceps-extension','kbext',1,4,'three-quarter','Keep upper arms alongside head, bend elbows behind head and extend.'),
('fedb:plyo-push-up','plyopush',1,3,'side','Lower, press explosively until hands leave floor, and absorb the landing.'),
('fedb:power-clean','powerclean',1,5,'three-quarter','Pull from floor, extend, receive in partial front squat, stand, then reset.'),
('fedb:power-snatch','powersnatch',1,5,'three-quarter','Wide grip, pull and extend, receive overhead in partial squat, stand and reset.'),
]
def xyz(x,y,z=0):return (x,y,z)
def m3(a,b,p):return tuple(x+(y-x)*p for x,y in zip(a,b))
def plus(a,b):return tuple(x+y for x,y in zip(a,b))
def proj(p,cam):
 x,y,z=p;theta=math.radians(cam);return(240+(x-240)*cos(theta)+z*sin(theta),y+z*cos(theta)*.23-(x-240)*sin(theta)*.12)
def P(a,x,y,z=0):return a.p((x,y,z))
class Rig(Art):
 def __init__(self,cam=46):
    super().__init__();self.cam=cam
 def p(self,p):return proj(p,self.cam)
 def line3(self,pts,c,w):self.line([self.p(x) for x in pts],c,w)
 def disk3(self,p,r,c):self.disk(self.p(p),r,c)
 def segment(self,a,b,r1,r2,c):self.limb(self.p(a),self.p(b),r1,r2,c)
 def leg3(self,h,k,f,far=False,toe=None):
    self.leg(self.p(h),self.p(k),self.p(f),far,tip=self.p(toe) if toe else None)
 def arm3(self,s,e,w,far=False):self.arm(self.p(s),self.p(e),self.p(w),far)
 def body(self,h,s,legs,arms,head=None):
    # Far leg/arm first, then torso, then nearer joints. Explicit near/far depth.
    for j in [0]:
      if legs:self.leg3(*legs[j],True)
      if arms:self.arm3(*arms[j],True)
    hp,sp=self.p(h),self.p(s)
    if head is None:self.torso(hp,sp,front=self.cam>30)
    else:
      u=unit(sub(sp,hp));v=rot(u)
      self.poly([add(hp,mul(v,14)),add(sp,mul(v,16)),add(sp,mul(v,-16)),add(hp,mul(v,-14))],TOP)
      self.limb(hp,mix(hp,sp,.16),15,15,PANTS)
      hd=self.p(head);self.limb(sp,mix(sp,hd,.60),7,7,SKIN)
      self.ellipse((hd[0]-14,hd[1]-12,hd[0]+14,hd[1]+12),SKINL)
      self.d.pieslice(self.xy((hd[0]-14,hd[1]-12,hd[0]+14,hd[1]+12)),0,105,fill='#35454b')
      self.disk((hd[0]-4,hd[1]-7),1.4,'#5c463d')
    if legs:self.leg3(*legs[1],False)
    if arms:self.arm3(*arms[1],False)
 def bar(self,x,y,width=132,plate_r=23,z0=0,small=False,shaft=True):
    left=(x,y,z0-width/2);right=(x,y,z0+width/2)
    if shaft:self.line3([left,right],STEEL,5)
    for zz in (left[2],right[2]):
      q=self.p((x,y,zz))
      # Plate face is a projected ellipse in sagittal plane, not oversized circle.
      rx=max(5,plate_r*abs(cos(math.radians(self.cam))))
      self.ellipse((q[0]-rx,q[1]-plate_r,q[0]+rx,q[1]+plate_r),WEIGHT)
      self.ellipse((q[0]-rx*.70,q[1]-plate_r*.78,q[0]+rx*.70,q[1]+plate_r*.78),'#50616b')
      self.disk(q,3,'#b4c7cb')
 def dumbbell(self,w,neutral=False):self.db(self.p(w),vertical=neutral)
 def kettle(self,w,vec=(0,1),inverted=False):
    p=self.p(w);u=unit(vec);v=rot(u)
    if inverted:u=mul(u,-1);v=rot(u)
    j=add(p,mul(u,13));l=add(p,mul(v,10));r=add(p,mul(v,-10))
    self.line([add(l,mul(u,8)),l,r,add(r,mul(u,8))],STEEL,5)
    self.disk(add(j,mul(u,8)),15,WEIGHT);self.disk(add(add(j,mul(u,8)),mul(v,-4)),4,'#52646d')
 def bench3(self,x0,x1,y,width=55):
    a,b,c,d=[self.p((x,y,z)) for x,z in [(x0,-width/2),(x1,-width/2),(x1,width/2),(x0,width/2)]]
    for x in (x0+10,x1-10):
      for z in (-width/2+5,width/2-5):self.line3([(x,y,z),(x,F-5,z)],STEEL,7)
    self.poly([a,b,c,d],WEIGHT);self.poly([d,c,add(c,(0,8)),add(d,(0,8))],'#43535e')
 def mat(self,x0,x1,z=36):
    self.poly([self.p((x0,F-1,-z)),self.p((x1,F-1,-z)),self.p((x1,F-1,z)),self.p((x0,F-1,z))],'#afc4c7')
def standing(h=(240,190,0),s=(240,108,0),footy=338):
 return [(plus(h,(0,0,z)),(240,264,z),(240,footy,z)) for z in (-20,20)]
def shoulder(s,z):return plus(s,(0,0,z))
def arm_ik2(s,w,L=46,M=43,side=1):
 # Sagittal IK; hand/shoulder depth may differ; approximate in projection.
 e=ik(s[:2],w[:2],L,M,side);return (*e,(s[2]+w[2])/2)
def kink_legs(h,k,f):return [(plus(h,(0,0,z)),plus(k,(0,0,z)),plus(f,(0,0,z))) for z in (-19,19)]
def crouch(p,depth=92):
 f=(240,338);k=add(f,angle(180-31*p,74));h=add(k,angle(180+depth*p,77));s=add(h,angle(180-25*p,82));return (*h,0),(*s,0),(*k,0),(*f,0)
def frontarm(s,z,w,e=None):
 sh=shoulder(s,z)
 if e is None:e=(sh[0],(sh[1]+w[1])/2, z+(-25 if z<0 else 25))
 return sh,e,w
def upright_frame(a,h,s,arms,legs=None):
 a.body(h,s,legs or standing(h,s),arms)
def crop(a,box=None):
 im=a.finish();return im.crop(box).resize((W,H),Image.Resampling.LANCZOS) if box else im
def draw2(scene,t):
 p=pulse(t);cam=46 if scene in ('band2','shrug2','front2','bridge2','hipthrust','bird2','deadbug','trap','barrow','hammer','rope','facepull','cablepress','halo','haloext','kbext','powerclean','powersnatch') else 0
 if scene in ('pullup','bandpull','seatpress','erband'):cam=90
 a=Rig(cam);a.shadow();h=(240,190,0);s=(240,108,0)
 if scene=='band2':
    arms=[]
    # Both upper arm and forearm preserve reach length in the horizontal plane.
    theta=(12+75*p)*pi/180
    for sign in (-1,1):
      sh=(240,108,sign*23);u=(cos(theta),0,sign*sin(theta))
      arms.append((sh,plus(sh,tuple(46*v for v in u)),plus(sh,tuple(88*v for v in u))))
    a.body(h,s,standing(),arms);a.line3([arms[0][2],arms[1][2]],'#c25d43',6)
 elif scene=='shrug2':
    # Body anchors stay fixed. Only shoulder girdle, arms and bar rise.
    a.body(h,s,standing(),None)
    arms=[]
    for z in (-25,25):
      sh=(240,110-10*p,z);e=(241,155-10*p,z);w=(243,197-10*p,z);arms.append((sh,e,w))
    for i,x in enumerate(arms):a.arm3(*x,i==0)
    a.bar(243,197-10*p,145,21)
 elif scene in ('bridge2','hipthrust'):
    bench=scene=='hipthrust'; f=(145,338,0);sh=(287,258 if bench else 331,0)
    if bench:a.bench3(267,353,270,60)
    else:a.mat(99,347)
    # Fixed upper-back contact, hips move in arc with constant torso length.
    alpha=(50*(1-p)+2*p if bench else 2+30*p)*pi/180
    h=(sh[0]-81*cos(alpha),sh[1]+(81*sin(alpha) if bench else -81*sin(alpha)),0)
    kxy=ik(h[:2],f[:2],76,74,-1)
    if kxy[1]>min(h[1],f[1]):kxy=ik(h[:2],f[:2],76,74,1)
    legs=kink_legs(h,(*kxy,0),f);arms=[(plus(sh,(0,0,z)),plus(sh,(-36,9,z)),plus(h,(0,-12,z))) for z in (-18,18)]
    a.body(h,sh,legs,arms,head=(sh[0]+26,sh[1]-2,0));a.bar(h[0],h[1]-13,132,20)
    a.line3([(h[0],h[1]-13,-17),(h[0],h[1]-13,17)],'#a2b6b9',11)
 elif scene=='front2':
    h,s,k,f=crouch(p);legs=kink_legs(h,k,f)
    arms=[]
    for z in (-25,25):
      sh=shoulder(s,z);e=plus(sh,(42,5,0));w=plus(sh,(11,-5,0));arms.append((sh,e,w))
    a.body(h,s,legs,arms);a.bar(s[0]+10,s[1]-6,162,17)
 elif scene=='bird2':
    a.mat(65,400);h=(192,263,0);s=(273,263,0);legs=[((192,263,-19),m3((192,338,-19),(116,263,-19),p),m3((119,339,-19),(42,263,-19),p)),((192,263,19),(192,338,19),(119,339,19))]
    arms=[((273,263,-20),(273,303,-20),(273,343,-20)),((273,263,20),m3((273,303,20),(319,263,20),p),m3((273,343,20),(362,263,20),p))]
    a.body(h,s,legs,arms)
 elif scene=='swing2':
    # Faster hip extension, float at chest, controlled fall and backswing.
    q=1-p;f=(239,338,0);k2=add(f[:2],angle(180-7*q,74));h2=add(k2,angle(180+29*q,77));s2=add(h2,angle(180-72*q,82))
    h=(*h2,0);s=(*s2,0);legs=kink_legs(h,(*k2,0),f)
    theta=90-148*q;v=angle(theta,1);arms=[]
    for z in (-9,9):
      sh=shoulder(s,z);e=plus(sh,(46*v[0],46*v[1],0));w=plus(sh,(88*v[0],88*v[1],0));arms.append((sh,e,w))
    a.body(h,s,legs,arms);w=arms[1][2];a.kettle((w[0],w[1],0),v)
 elif scene in ('pullup','bandpull'):
    # Bar fixed; hand-to-shoulder distance never exceeds combined projected arm length.
    ybar=53
    a.line([(111,ybar),(369,ybar)],WEIGHT,6)
    for x in (111,369):a.rect((x-4,ybar,x+4,F),STEEL,2)
    sy=134-72*p;s=(240,sy,0);h=(240,sy+82,0);arms=[]
    for sign in (-1,1):
      sh=shoulder(s,sign*24);w=(240,ybar,sign*61);e2=ik(a.p(sh),a.p(w),46,43,sign)
      # Convert front-screen elbow back to world depth; exact bar contact.
      e=(240,e2[1],e2[0]-240)
      arms.append((sh,e,w))
    legs=[(shoulder(h,-18),(240,h[1]+65,-18),(240,h[1]+106,-18)),(shoulder(h,18),(240,h[1]+48,25),(225,h[1]+89,25))]
    if scene=='bandpull':
      knee=legs[1][1];a.line3([(240,ybar,0),(240,knee[1]+8,33),(240,knee[1]+8,10),(240,ybar,0)],'#bf6544',5)
    a.body(h,s,legs,arms)
 elif scene in ('bulgarian','rearlunge'):
    if scene=='bulgarian':
      ff=(282,338,0);rf=(151,267,0);a.bench3(110,170,279,55)
      h=(260-14*p,192+65*p,0);s=plus(h,(14*p,-80,0))
      fk=ik(h[:2],ff[:2],77,74,-1);rk=ik(h[:2],rf[:2],77,74,-1)
    else:
      ff=(260,338,0)
      # Step phase precedes descent; rear foot returns only after standing.
      if t<.18:step=ease(t/.18);q=0
      elif t<.40:step=1;q=ease((t-.18)/.22)
      elif t<.5:step=1;q=1
      elif t<.72:step=1;q=1-ease((t-.5)/.22)
      elif t<.92:step=1-ease((t-.72)/.20);q=0
      else:step=q=0
      rf=(252-120*step,338-7*sin(pi*step),0);h=(253-24*step,190+65*q,0);s=plus(h,(11*q,-82,0));fk=ik(h[:2],ff[:2],77,74,-1);rk=ik(h[:2],rf[:2],77,74,-1)
    legs=[(plus(h,(0,0,-10)),(*rk,-10),plus(rf,(0,0,-10))),(plus(h,(0,0,10)),(*fk,10),plus(ff,(0,0,10)))]
    arms=[(shoulder(s,z),plus(s,(0,46,z)),plus(s,(0,89,z))) for z in (-19,19)]
    a.body(h,s,legs,arms)
    for arm in arms:a.dumbbell(arm[2])
 elif scene=='trap':
    q=1-p;h,s,k,f=crouch(q*.79,85);s=plus(h,(43*q,-82+25*q,0))
    # Hex bar handles beside body: project hexagonal frame in horizontal plane.
    y=306-108*p;x=240
    shape=[(x-47,y,-45),(x+33,y,-45),(x+57,y,0),(x+33,y,45),(x-47,y,45),(x-66,y,0),(x-47,y,-45)]
    a.line3(shape,STEEL,6)
    arms=[(shoulder(s,z),(s[0]+(x-s[0])*.5,(s[1]+y)*.5,z),(x,y,z)) for z in (-45,45)]
    a.body(h,s,kink_legs(h,k,f),arms);a.bar(x,y,157,38,shaft=False)
 elif scene=='barrow':
    f=(239,338,0);k=(254,266,0);h=(202,217,0);s=(280,192,0)
    arms=[]
    for z in (-24,24):
      sh=shoulder(s,z);w=(280-37*p,279-63*p,z);e=arm_ik2(sh,w,46,43,1);arms.append((sh,e,w))
    a.body(h,s,kink_legs(h,k,f),arms);a.bar(arms[1][2][0],arms[1][2][1],140,23)
 elif scene=='dbrow':
    a.bench3(158,328,267,46);h=(192,205,0);s=(274,205,0)
    legs=[((192,205,-14),(192,258,-14),(133,258,-14)),((192,205,14),(158,270,14),(159,338,14))]
    arms=[((274,205,-14),(295,231,-14),(315,261,-14)),((274,205,14),(274-40*p,249-21*p,14),(274-18*p,294-58*p,14))]
    a.body(h,s,legs,arms);a.dumbbell(arms[1][2])
 elif scene=='incline':
    # Inclined back pad, seated pelvis, feet grounded.
    a.bench3(159,225,270,55);a.segment((220,270,0),(299,182,0),5,5,STEEL);a.segment((221,257,0),(297,173,0),10,10,WEIGHT);a.line3([(283,189,0),(283,F,0)],STEEL,6)
    h=(220,245,0);s=(274,184,0);legs=kink_legs(h,(177,283,0),(191,338,0))
    arms=[]
    for z in (-19,19):
      sh=shoulder(s,z);w=(269-4*p,158-62*p,z);e=(248+16*p,195-37*p,z);arms.append((sh,e,w))
    a.body(h,s,legs,arms)
    for ar in arms:a.dumbbell(ar[2])
 elif scene=='seatpress':
    a.rect((207,163,273,253),WEIGHT,4);a.bench(193,287,260);h=(240,244,0);s=(240,162,0)
    legs=[((240,244,z),(270,286,z*1.6),(270,338,z*1.6)) for z in (-19,19)]
    arms=[]
    for sign in (-1,1):
      sh=shoulder(s,sign*24);w=(240,151-78*p,sign*(61-18*p));e=(240,194-70*p,sign*(61-7*p));arms.append((sh,e,w))
    a.body(h,s,legs,arms)
    for ar in arms:a.dumbbell(ar[2])
 elif scene=='hammer':
    arms=[]
    for z in (-24,24):
      sh=shoulder(s,z);e=plus(sh,(0,46,0));v=angle(144*p,43);w=plus(e,(*v,0));arms.append((sh,e,w))
    a.body(h,s,standing(),arms)
    for ar in arms:a.dumbbell(ar[2],True)
 elif scene in ('rope','facepull','cablepress'):
    if scene=='rope':
      tower=(332,52,0);a.tower(a.p(tower)[0],52,lift=22*p)
      arms=[]
      for sign in (-1,1):
        sh=shoulder(s,sign*23);e=plus(sh,(11,45,0));v=angle(105*(1-p)+5,43);w=plus(e,(*v,sign*12*p));arms.append((sh,e,w))
      mid=((arms[0][2][0]+arms[1][2][0])/2+12,(arms[0][2][1]+arms[1][2][1])/2-12,0)
      a.line3([tower,mid],STEEL,2)
      for ar in arms:a.line3([mid,ar[2]],WEIGHT,5)
    elif scene=='facepull':
      tower=(367,91,0);a.tower(a.p(tower)[0],61,lift=24*p)
      arms=[]
      for sg in (-1,1):
        sh=shoulder(s,sg*22);e=(286-35*p,111,sg*(22+35*p));w=(327-72*p,108-15*p,sg*(8+23*p));arms.append((sh,e,w))
      mid=(332-55*p,98,0);a.line3([tower,mid],STEEL,2)
      for ar in arms:a.line3([mid,ar[2]],WEIGHT,5)
    else:
      arms=[]
      for sg in (-1,1):
        sh=shoulder(s,sg*23);e=(220+61*p,132,sg*(49-25*p));w=(259+67*p,117,sg*(52-40*p));arms.append((sh,e,w))
      for sg,ar in zip((-1,1),arms):
        tower=(136,111,sg*87);a.tower(a.p(tower)[0],64,lift=22*p);a.line3([tower,ar[2]],STEEL,2)
    a.body(h,s,standing(),arms)
    for ar in arms:a.disk3(ar[2],4,WEIGHT)
 elif scene=='legpress':
    # sled follows the rails; platform remains perpendicular to rail and follows fixed feet.
    a.line([(190,331),(403,107)],STEEL,8);a.line([(207,341),(420,117)],STEEL,5)
    a.segment((127,296,0),(91,219,0),10,10,WEIGHT);a.bench3(125,189,307,55)
    h=(155,287,0);s=(122,212,0);f=(252+72*p,200-65*p,0)
    k=ik(h[:2],f[:2],76,74,-1)
    a.line([(f[0]-20,f[1]-20),(f[0]+20,f[1]+20)],WEIGHT,12);a.line([(f[0],f[1]),(f[0]+36,f[1]+36)],STEEL,6);a.plate((f[0]+37,f[1]+36),23)
    arms=[(shoulder(s,z),(138,254,z),(160,289,z)) for z in (-17,17)]
    a.body(h,s,kink_legs(h,(*k,0),f),arms)
 elif scene=='legcurl':
    a.bench3(158,347,234,55);h=(228,217,0);s=(308,217,0);k=(153,217,0);f2=add(k[:2],angle(-90-106*p,74));f=(*f2,0)
    # Curl ankle toward glutes, pad on back of lower leg.
    arm=[(shoulder(s,z),(329,242,z),(350,242,z)) for z in (-17,17)]
    a.line([k[:2],f2],STEEL,5);a.body(h,s,kink_legs(h,k,f),arm);roller=mix(k[:2],f2,.82);a.disk(add(roller,(0,-8)),10,WEIGHT);a.line([(151,234),(151,299),(111,299)],STEEL,5)
 elif scene=='seatcalf':
    a.bench3(160,248,250,50);a.rect((235,333,270,350),STEEL,2)
    f=(227,338-16*p,0);k=(228,264-16*p,0);h=(155,236,0);s=(160,155,0)
    a.line([(228,264-16*p),(280,279-16*p),(280,338)],STEEL,7);a.rect((198,248-16*p,248,260-16*p),WEIGHT,4);a.plate((280,285-16*p),18)
    legs=kink_legs(h,k,f);arms=[(shoulder(s,z),(187,208,z),(225,251-16*p,z)) for z in (-16,16)]
    a.body(h,s,None,arms)
    for i,(lh,lk,lf) in enumerate(legs):a.leg3(lh,lk,lf,i==0,toe=(252,329,lf[2]))
 elif scene=='deadbug':
    a.mat(55,405);h=(192,331,0);s=(274,331,0)
    legs=[((192,331,-20),m3((192,256,-20),(116,312,-20),p),m3((119,256,-20),(43,320,-20),p)),((192,331,20),(192,256,20),(119,256,20))]
    arms=[((274,331,-20),(274,285,-20),(274,242,-20)),((274,331,20),m3((274,285,20),(320,331,20),p),m3((274,242,20),(363,323,20),p))]
    a.body(h,s,legs,arms,head=(305,329,0))
 elif scene=='erband':
    a.rect((105,80,116,F),STEEL,3)
    arms=[((240,108,-24),(240,154,-24),(240,195,-24)),((240,108,24),(240,154,24),(240,154,-9+69*p))]
    a.line([(116,154),a.p(arms[1][2])],'#bf6544',5);a.body(h,s,standing(),arms)
 elif scene in ('halo','haloext','kbext'):
    if scene=='kbext':
      # Both upper arms remain near vertical; flex at elbows behind head.
      w=(240-33*p,20+47*p,0);e=(240,62,0)
    else:
      if scene=='haloext':
        if t<.36:theta=pi*ease(t/.36);ext=0
        elif t<.50:theta=pi;ext=ease((t-.36)/.14)
        elif t<.64:theta=pi;ext=1-ease((t-.50)/.14)
        elif t<.94:theta=pi+pi*ease((t-.64)/.30);ext=0
        else:theta=2*pi;ext=0
      else:theta=2*pi*ease(min(1,t/.92));ext=0
      w=(240+32*cos(theta),128-62*(1-cos(theta))/2-44*ext,35*sin(theta));e=(240+9*cos(theta),121-55*(1-cos(theta))/2-22*ext,0)
    arms=[]
    for z in (-19,19):
      sh=shoulder(s,z);ew=(e[0],e[1],z);ww=plus(w,(0,0,z*.43));arms.append((sh,ew,ww))
    # When behind head, draw bell before torso so it is correctly occluded.
    if w[0]<232:a.kettle(w,(0,1),inverted=scene!='kbext')
    a.body(h,s,standing(),arms)
    if w[0]>=232:a.kettle(w,(0,1),inverted=scene!='kbext')
 elif scene=='plyopush':
    # Controlled descent, short ballistic rise, hands clear floor, absorb and settle.
    if t<.25:q=ease(t/.25);flight=0
    elif t<.38:q=1-ease((t-.25)/.13);flight=0
    elif t<.59:q=0;u=(t-.38)/.21;flight=28*4*u*(1-u)
    elif t<.73:q=.60*ease((t-.59)/.14);flight=0
    elif t<.93:q=.60*(1-ease((t-.73)/.2));flight=0
    else:q=flight=0
    f=(122,338,0);u=unit((198,-81+62*q-flight));h=(*add(f[:2],mul(u,138)),0);s=(*add(f[:2],mul(u,211)),0)
    legs=kink_legs(h,(*add(f[:2],mul(u,69)),0),f);arms=[]
    for z in (-10,10):
      sh=shoulder(s,z);w=(320,343-flight,z);e=arm_ik2(sh,w,46,43,1);arms.append((sh,e,w))
    a.body(h,s,legs,arms)
 elif scene in ('powerclean','powersnatch'):
    # Deliberately staged prototype: first pull -> extension -> catch -> stand -> controlled set-down.
    snatch=scene=='powersnatch'
    keys=[(0,1,306,0),(.08,1,306,0),(.29,.38,245,0),(.40,0,171,0),(.49,.46,70 if snatch else 119,1),(.67,0,21 if snatch else 102,1),(.75,0,21 if snatch else 102,1),(.90,.65,261,0),(1,1,306,0)]
    for j in range(len(keys)-1):
      ka,kb=keys[j:j+2]
      if ka[0]<=t<=kb[0]:
        r=ease((t-ka[0])/(kb[0]-ka[0]));q,y,catch=[ka[i]+(kb[i]-ka[i])*r for i in range(1,4)];break
    h,s,k,f=crouch(q*.85);x=245+5*(1-catch)
    if catch>.95:y=s[1]-83 if snatch else s[1]-5
    arms=[]
    for sg in (-1,1):
      z=sg*(55 if snatch else 25);sh=shoulder(s,sg*24);w=(x,y,z)
      e=arm_ik2(sh,w,46,43,1)
      if not snatch and catch>.7:e=(s[0]+42,s[1]+5,z)
      arms.append((sh,e,w))
    a.body(h,s,kink_legs(h,k,f),arms);a.bar(x,y,163,35 if y>180 else 22)
 else:raise ValueError(scene)
 if scene in ('dbrow','incline','legcurl','plyopush','legpress','seatcalf','hipthrust','bridge2','bird2','deadbug'):
    return crop(a,(27,58,453,395))
 return crop(a)
def render2(row):
 id,scene,ver,dur,cam,cue=row;stem=id.replace(':','--')+f'-v{ver}';path=ROOT/'media'/(stem+'.mp4');poster=ROOT/'media'/(stem+'.jpg');n=dur*24
 proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-an','-c:v','libx264','-threads','2','-preset','fast','-crf','23','-pix_fmt','yuv420p','-profile:v','baseline','-level','3.0','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
 for i in range(n):
    im=draw2(scene,i/n)
    if i==0:im.save(poster,quality=84,optimize=True)
    proc.stdin.write(im.tobytes())
 proc.stdin.close()
 if proc.wait():raise RuntimeError(path)
 print(stem,path.stat().st_size,flush=True)
if __name__=='__main__':
 for row in ASSETS2:
  if not sys.argv[1:] or row[1] in sys.argv[1:]:render2(row)
