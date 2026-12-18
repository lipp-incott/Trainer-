"""Batch 8: exact-ID usage backlog, articulated torso revisions.
Original mathematical motion, no workout export needed by generator.
"""
from render_batch7 import *
ASSETS8=[
 ('fedb:cable-crunch','cablecrunch2',2,4,'side','Kneel, keep hips steady; curl the upper trunk toward the abdomen with the rope beside the head.'),
 ('fedb:pallof-press-with-rotation','pallofrot2',2,4,'elevated oblique','Begin with hands at chest, press forward while rotating away from the anchor; return.'),
 ('fedb:bodyweight-walking-lunge','walklunge',1,6,'side oblique','Take successive forward steps, lower rear knee and drive through front foot.'),
 ('fedb:farmer-s-walk','farmer',1,5,'side oblique','Carry paired weights at sides, take controlled steps and maintain upright posture.'),
 ('fedb:seated-one-arm-cable-pulley-rows','sacablerow',1,4,'side oblique','Brace seated, draw one low cable handle toward ribs; return without turning.'),
 ('fedb:upright-barbell-row','uprightrow',1,4,'front oblique','Lead with elbows out, raise bar close to torso, lower under control.'),
 ('fedb:reverse-machine-flyes','reversepec',1,4,'front oblique','Face chest pad, open arms outward along machine arc, return.'),
 ('fedb:deficit-deadlift','deficit',1,4,'side oblique','Stand on a low platform; hinge and bend knees to start from floor, stand and lower.'),
 ('fedb:side-bridge','sidebridge',1,6,'front oblique','Set elbow beneath shoulder, stack feet, lift hips into a straight line; hold as prescribed.'),
 ('tl:plate-loaded-lateral-raise','platelateral',1,4,'front oblique','Sit at lever machine, lift padded arms outward, lower.'),
 ('fedb:incline-push-up','inclpush',1,4,'side','Hands on raised support, body straight; lower chest toward support and press up.'),
 ('fedb:t-bar-row-with-handle','tbar',1,4,'side oblique','Straddle anchored bar, hip hinge; draw close handle toward torso.'),
 ('fedb:ab-crunch-machine','abmachine',1,4,'side oblique','Sit with feet supported, curl upper torso against pads, return.'),
 ('tl:bosu-ball-squat','bosusquat',1,4,'side oblique','Stand on dome side of BOSU, descend and rise with control.'),
 ('fedb:dumbbell-shrug','dbshrug',1,3,'front oblique','Arms long with dumbbells at sides, elevate shoulders, lower.'),
 ('fedb:cable-hammer-curls-rope-attachment','ropehammer',1,4,'three-quarter','Face low cable, curl rope ends using neutral grip, return.'),
 ('fedb:mountain-climbers','climber',1,4,'side oblique','Support on hands and alternate knees toward chest, maintain trunk stable.'),
 ('fedb:floor-press','floorpress',1,4,'side oblique','Lie on floor, lower bar until upper arms contact floor, press.'),
 ('fedb:hanging-leg-raise','hangleg',1,4,'side oblique','Hang with straight arms and lift extended legs without swinging.'),
 ('fedb:underhand-cable-pulldowns','underlat',1,4,'front oblique','Use underhand grip on straight bar, draw down toward upper chest.'),
 ('fedb:bench-dips','benchdip',1,4,'side','Hands behind on bench, bend elbows with hips close to edge, press up.'),
 ('fedb:zercher-squats','zercher',1,4,'three-quarter','Cradle bar in elbows, maintain upright torso while squatting.'),
 ('fedb:butt-lift-bridge','glutebridge',1,4,'side oblique','Lie on floor, plant feet, lift hips and lower.'),
 ('fedb:cross-body-crunch','crosscrunch',1,5,'three-quarter','Plant both feet, curl opposite shoulder toward knee; alternate sides.'),
 ('fedb:overhead-slam','slam',1,4,'side oblique','Raise medicine ball overhead, drive down and release toward floor.'),
]
# Non-looping demonstrations: locomotion, timed hold and ballistic release.
NONLOOP={'walklunge','farmer','sidebridge','slam'}
def arcbody(a,h,m,s,legs,arms,head=None):
 if legs:a.leg3(*legs[0],True)
 if arms:a.arm3(*arms[0],True)
 a.segment(h,m,16,15,TOP);a.segment(m,s,15,17,TOP)
 a.segment(h,m3(h,m,.2),15,15,PANTS)
 hd=head or plus(s,vmul(vu(vsub(s,m)),30))
 a.segment(s,m3(s,hd,.52),7,7,SKIN);a.disk3(hd,13,SKINL);c=a.p(hd);a.d.pieslice(a.xy((c[0]-13,c[1]-15,c[0]+13,c[1]+10)),180,350,fill='#35454b');a.disk((c[0]+6,c[1]-2),1.4,'#5c463d')
 if legs:a.leg3(*legs[1])
 if arms:a.arm3(*arms[1])
def draw8(scene,t):
 p=pulse(t);cam=25
 if scene in ('cablecrunch2','inclpush','benchdip','climber','floorpress'):cam=0
 if scene=='sidebridge':cam=24
 if scene in ('uprightrow','platelateral','dbshrug','underlat','pallofrot2'):cam=69
 if scene=='reversepec':cam=49
 if scene=='crosscrunch':cam=43
 if scene in ('sacablerow','tbar','zercher','ropehammer','glutebridge','walklunge','farmer'):cam=33
 a=FitRig(cam,.78 if scene in ('hangleg','walklunge','farmer','slam') else .92)
 if scene not in ('walklunge','farmer'):a.shadow()
 h=(240,190,0);s=(240,108,0)
 if scene=='cablecrunch2':
  anchor=(365,55,0);a.tower(a.p(anchor)[0],49,lift=18*p);k=(235,336,0);f=(162,338,0);h=(235,259,0)
  m=plus(h,(*angle(172-31*p,41),0));s=plus(m,(*angle(165-88*p,41),0));hd=plus(s,(*angle(164-98*p,30),0))
  arms=[]
  for z in(-17,17):
   sh=shoulder(s,z);w=plus(hd,(5,0,z));e=joint3(sh,w,46,43,(1,1,0));arms.append((sh,e,w))
  rope=plus(hd,(8,-9,0));a.line3([anchor,rope],STEEL,2);arcbody(a,h,m,s,kink_legs(h,k,f),arms,hd)
  for ar in arms:a.line3([rope,ar[2]],'#65594d',5)
 elif scene=='pallofrot2':
  a=FitRig(48,.96,.65);a.shadow();anchor=(240,115,-155);a.tower(a.p(anchor)[0],53,lift=19*p)
  theta=math.radians(67*p);fwd=(cos(theta),0,sin(theta));side=(-sin(theta),0,cos(theta));m=plus(h,(0,-42,0));s=plus(m,(0,-40,0));arms=[]
  # Ribcage visibly turns: two shoulder landmarks and a chest seam in rotated plane.
  for sg in(-1,1):
   sh=plus(s,vmul(side,sg*23));w=plus(plus(s,vmul(fwd,24+54*p)),plus((0,18,0),vmul(side,sg*5)))
   e=joint3(sh,w,46,43,(0,1,sg));arms.append((sh,e,w))
  center=m3(arms[0][2],arms[1][2],.5);a.line3([anchor,center],STEEL,2)
  a.leg3(*standing()[0],True);a.arm3(*arms[0],True)
  a.poly([a.p(plus(h,(0,0,-15))),a.p(arms[0][0]),a.p(arms[1][0]),a.p(plus(h,(0,0,15)))],TOP)
  a.line3([plus(m,vmul(fwd,8)),plus(s,vmul(fwd,12))],TOPD,3)
  a.segment(h,m3(h,m,.2),15,15,PANTS);hd=plus(s,(0,-30,0));a.segment(s,plus(s,(0,-13,0)),7,8,SKIN);a.disk3(hd,13,SKINL);c=a.p(hd);a.d.pieslice(a.xy((c[0]-13,c[1]-16,c[0]+13,c[1]+9)),180,355,fill='#35454b');a.disk3(plus(hd,vmul(fwd,11)),2,SKIN)
  a.leg3(*standing()[1]);a.arm3(*arms[1]);a.disk3(center,6,WEIGHT)
 elif scene in ('walklunge','farmer'):
  # Translation across a stationary floor. Two successive steps; no sliding reset.
  if scene=='walklunge':
   x0=112;stride=90;stage=min(1.999999,t*2);i=int(stage);u=stage-i
   step,depth,lift=phase(u,[(0,0,0,0),(.24,1,0,0),(.5,1,1,0),(.66,1,1,0),(.83,1,0,0),(1,1,0,0)])
   x=x0+i*stride;h=(x+stride*.52*step+stride*.48*ease(max(0,(u-.83)/.17)),190+16*step*(1-ease(max(0,(u-.83)/.17)))+51*depth,0);s=plus(h,(5*depth,-82,0))
   # back foot settles beside lead in final phase; next leg steps.
   rearx=x+stride*ease(max(0,(u-.83)/.17));rear=(rearx,338-14*depth-22*sin(pi*max(0,(u-.83)/.17)),-17 if i==0 else 17);lead=(x+stride*step,338-22*sin(pi*min(1,u/.24)),17 if i==0 else -17);feet=[rear,lead] if i==0 else [lead,rear]
  else:
   x=110+240*t;h=(x,192+4*sin(4*pi*t)**2,0);s=plus(h,(0,-82,0));feet=[]
   for sg in(-1,1):
    u=(t*2+(0 if sg<0 else .5))%1
    # Stance foot remains approximately fixed relative to world while the body advances.
    dx=34-113.333333*u if u<.6 else -34+68*(u-.6)/.4
    feet.append((x+dx,338-(0 if u<.6 else 18*sin(pi*(u-.6)/.4)),sg*18))
  a.shadow(a.p(h)[0],100);legs=leg3set(h,feet);arms=[]
  for sg in(-1,1):
   sh=shoulder(s,sg*24)
   if scene=='farmer':e=plus(sh,(0,46,sg*6));w=plus(e,(0,43,0))
   else:e=plus(sh,(14*sg,43,0));w=plus(e,(12*sg,35,0))
   arms.append((sh,e,w))
  a.body(h,s,legs,arms)
  if scene=='farmer':
   for ar in arms:
    w=ar[2];a.line3([plus(w,(-21,25,0)),plus(w,(-10,0,0)),plus(w,(10,0,0)),plus(w,(21,25,0))],STEEL,5);a.line3([plus(w,(-32,25,0)),plus(w,(32,25,0))],STEEL,7)
    for dx in(-27,27):a.plate(a.p(plus(w,(dx,25,0))),12)
 elif scene=='sacablerow':
  anchor=(365,274,0);a.tower(a.p(anchor)[0],61,lift=18*p);a.bench3(150,221,265,53);h=(192,249,0);s=(198,167,0);feet=[(306,314,z) for z in(-19,19)]
  for z in(-32,32):a.segment((315,329,z),(306,297,z),7,7,WEIGHT)
  arms=[]
  for sg in(-1,1):
   sh=shoulder(s,sg*22);w=(281-68*p,191+7*p,sg*18) if sg>0 else (237,238,-22)
   arms.append((sh,joint3(sh,w,46,43,(-1,1,0)),w))
  a.line3([anchor,arms[1][2]],STEEL,2);a.body(h,s,leg3set(h,feet,(0,-1,0)),arms);a.disk3(arms[1][2],6,WEIGHT)
 elif scene=='uprightrow':
  by=195-73*p;arms=[]
  for sg in(-1,1):
   sh=shoulder(s,sg*22);w=(255,by,sg*19);e=joint3(sh,w,46,43,(0,-.2,sg));arms.append((sh,e,w))
  a.body(h,s,standing(),arms);a.bar(255,by,139,18)
 elif scene=='reversepec':
  h=(238,241,0);s=(247,159,0);a.bench3(209,265,258,60);a.segment((269,215,0),(269,167,0),9,9,WEIGHT);support(a,272,221);a.tower(a.p((173,160,0))[0]-20,63,lift=16*p)
  arms=[]
  for sg in(-1,1):
   sh=shoulder(s,sg*23);th=math.radians(12+76*p);e=plus(sh,(46*cos(th),0,sg*46*sin(th)));w=plus(e,(43*cos(th),0,sg*43*sin(th)));arms.append((sh,e,w))
   pivot=(247,140,sg*23);mount=(205,140,sg*23);a.line3([mount,(205,350,sg*23)],STEEL,7);a.line3([mount,pivot,plus(w,(0,-19,0)),w],STEEL,6);a.disk3(pivot,7,WEIGHT)
  a.body(h,s,kink_legs(h,(281,277,0),(281,338,0)),arms)
  for ar in arms:a.disk3(ar[2],6,WEIGHT)
 elif scene in ('deficit','dbrdl'):
  deficit=scene=='deficit';fy=320 if deficit else 338;f=(240,fy,0)
  if deficit:a.rect((200,333,284,350),WEIGHT,3)
  h=(205+35*p,251-82*p,0);s=plus(h,(*angle(110+70*p,82),0));k=joint3(h,f,77,74,(1,0,0))
  arms=[]
  for sg in(-1,1):
   sh=shoulder(s,sg*24);w=(249,s[1]+sqrt(max(0,88**2-(249-s[0])**2)),sg*24);e=joint3(sh,w,46,43,(0,1,0));arms.append((sh,e,w))
  a.body(h,s,kink_legs(h,k,f),arms)
  if deficit:a.bar(arms[0][2][0],arms[0][2][1],167,45)
  else:
   for ar in arms:a.dumbbell(ar[2],True)
 elif scene=='sidebridge':
  a.mat(65,415);q,=phase(t,[(0,0),(.22,1),(.8,1),(1,0)])
  s=(313,278,0);f=(84,337,0);u=vu(vsub(s,f));h=plus(s,vmul(u,-82));k=plus(h,vmul(u,-77));h=m3((236,329,0),h,q);k=m3((157,335,0),k,q)
  arms=[(plus(s,(0,9,-7)),(313,331,-7),(340,331,-36)),(plus(s,(0,-9,7)),plus(s,(-30,18,7)),plus(h,(-6,-12,7)))]
  legs=[(plus(h,(0,5,-5)),plus(k,(0,5,-5)),plus(f,(0,0,-5))),(plus(h,(0,-5,5)),plus(k,(0,-5,5)),plus(f,(0,-12,5)))]
  a.body(h,s,legs,arms)
 elif scene=='platelateral':
  a.bench3(210,268,258,60);a.segment((210,248,0),(210,153,0),9,9,WEIGHT);h=(240,241,0);s=(240,159,0);arms=[]
  for sg in(-1,1):
   sh=shoulder(s,sg*23);th=math.radians(12+75*p);e=plus(sh,(0,46*cos(th),sg*46*sin(th)));w=plus(e,(28,-21,sg*14));arms.append((sh,e,w))
   pivot=(235,159,sg*25);a.line3([pivot,(190,258,sg*62),(190,350,sg*62)],STEEL,6)
   a.line3([pivot,e],STEEL,6);a.segment(plus(e,(0,4,-7)),plus(e,(0,4,7)),10,10,WEIGHT);a.plate(a.p(plus(pivot,(0,12,sg*15))),18)
  a.body(h,s,kink_legs(h,(280,277,0),(280,338,0)),arms)
 elif scene=='inclpush':
  a.bench(330,414,248);f=(90,338,0);w=(350,242,0);s=(320-9*p,161+52*p,0);u=vu(vsub(s,f));h=plus(s,vmul(u,-82));k=plus(h,vmul(u,-77));arms=twoarms(s,[shoulder(w,z) for z in(-21,21)],(-1,1,0));a.body(h,s,kink_legs(h,k,f),arms)
 elif scene=='tbar':
  h=(211,218,0);s=plus(h,(*angle(118,82),0));f=(242,338,0);k=joint3(h,f,77,74,(1,0,0));anchor=(65,345,0);theta=math.radians(20+15*p);w=plus(anchor,(240*cos(theta),-240*sin(theta),0));arms=twoarms(s,[shoulder(w,z) for z in(-12,12)],(-1,1,0))
  ap=a.p(anchor);a.rect((ap[0]-15,ap[1]-6,ap[0]+15,ap[1]+5),WEIGHT,2);a.line3([anchor,w],STEEL,6);plate=m3(anchor,w,.84);a.bar(plate[0],plate[1],62,25);a.body(h,s,kink_legs(h,k,f),arms);a.line3([arms[0][2],arms[1][2]],STEEL,5)
 elif scene=='abmachine':
  a.bench3(192,251,258,60);a.segment((192,250,0),(193,154,0),10,10,WEIGHT);h=(228,241,0);m=plus(h,(*angle(174-23*p,41),0));s=plus(m,(*angle(174-65*p,41),0));hd=plus(s,(*angle(175-70*p,30),0));arms=[]
  for sg in(-1,1):
   sh=shoulder(s,sg*20);w=plus(s,(25,-9,sg*22));e=joint3(sh,w,46,43,(1,1,0));arms.append((sh,e,w))
   a.line3([(193,152,sg*45),(193,350,sg*45)],STEEL,7);a.line3([(193,152,sg*45),w],STEEL,6);a.plate(a.p((193,163,sg*45)),17)
  a.segment(plus(s,(16,9,-28)),plus(s,(16,9,28)),10,10,WEIGHT);arcbody(a,h,m,s,kink_legs(h,(274,277,0),(274,338,0)),arms,hd)
 elif scene=='bosusquat':
  a.rect((199,339,281,350),WEIGHT,4);a.ellipse((199,300,281,348),'#6a9fa1');a.rect((199,337,281,348),'#6a9fa1')
  f=(240,294,0);k=plus(f,(*angle(180-29*p,74),0));h=plus(k,(*angle(180+65*p,77),0));s=plus(h,(*angle(180-21*p,82),0));arms=twoarms(s,[(s[0]+76,s[1]+19,z) for z in(-17,17)],(0,1,0));a.body(h,s,kink_legs(h,k,f),arms)
 elif scene=='dbshrug':
  a.body(h,s,standing(),None);arms=[]
  for sg in(-1,1):
   sh=(240,109-12*p,sg*25);e=plus(sh,(0,46,sg*5));w=plus(e,(0,43,0));arms.append((sh,e,w))
  for i,ar in enumerate(arms):a.arm3(*ar,i==0);a.dumbbell(ar[2],True)
 elif scene=='ropehammer':
  anchor=(372,326,0);a.tower(a.p(anchor)[0],53,lift=18*p);arms=[]
  for sg in(-1,1):
   sh=shoulder(s,sg*21);e=plus(sh,(0,46,0));th=math.radians(12+128*p);w=plus(e,(43*sin(th),43*cos(th),0));arms.append((sh,e,w))
  center=plus(m3(arms[0][2],arms[1][2],.5),(14,8,0));a.line3([anchor,center],STEEL,2);a.body(h,s,standing(),arms)
  for ar in arms:a.line3([center,ar[2]],'#65594d',5);a.disk3(ar[2],5,WEIGHT)
 elif scene=='climber':
  a.mat(62,418);s=(316,251,0);h=(234,278,0);arms=twoarms(s,[(316,337,z) for z in(-20,20)],(-1,1,0));legs=[]
  for sg in(-1,1):
   u=(t*4+(0 if sg<0 else .5))%1;q=pulse(u);hip=shoulder(h,sg*18);f=(100+137*q,338-34*q,sg*18);k=joint3(hip,f,77,74,(1,1,0));legs.append((hip,k,f))
  a.body(h,s,legs,arms)
 elif scene=='floorpress':
  a.mat(83,407);h=(193,328,0);s=(275,328,0);f=(114,338,0);k=joint3(h,f,77,74,(0,-1,0));arms=[];by=287-43*p
  for sg in(-1,1):
   sh=shoulder(s,sg*22);w=(275,by,sg*48);e=joint3(sh,w,46,43,(0,1,sg));arms.append((sh,e,w))
  a.body(h,s,kink_legs(h,k,f),arms,head=(305,327,0));a.bar(275,by,164,22)
 elif scene=='hangleg':
  ybar=7;a.line3([(240,ybar,-118),(240,ybar,118)],STEEL,7)
  for z in(-118,118):a.line3([(240,ybar,z),(240,350,z)],STEEL,8)
  s=(240,91,0);h=plus(s,(0,82,0));arms=twoarms(s,[(240,ybar,z) for z in(-25,25)],(1,0,0));th=math.radians(90*p);k=plus(h,(77*sin(th),77*cos(th),0));f=plus(k,(74*sin(th),74*cos(th),0));a.body(h,s,kink_legs(h,k,f),arms)
  for ar in arms:a.disk3(ar[2],5,SKIN)
 elif scene=='underlat':
  a.bench3(209,264,260,59);h=(240,244,0);s=(240,162,0);a.tower(a.p((196,50,0))[0]-85,46,lift=20*p);a.line([(a.p((196,50,0))[0]-85,55),a.p((240,50,0))],STEEL,7);a.segment((239,53,0),(240,53,0),6,6,WEIGHT)
  a.segment((260,253,-34),(260,253,34),9,9,WEIGHT)
  by=80+88*p;arms=[(shoulder(s,sg*23),joint3(shoulder(s,sg*23),(247,by,sg*34),46,43,(0,1,sg)),(247,by,sg*34)) for sg in(-1,1)];a.line3([(240,50,0),(247,by,0)],STEEL,2);a.body(h,s,kink_legs(h,(280,277,0),(280,338,0)),arms);a.line3([(247,by,-55),(247,by,55)],STEEL,5)
 elif scene=='benchdip':
  a.bench(103,203,259);h=(222,252+35*p,0);s=plus(h,(0,-82,0));f=(327,338,0);k=joint3(h,f,77,74,(1,-1,0));arms=twoarms(s,[(197,253,z) for z in(-22,22)],(-1,0,0));a.body(h,s,kink_legs(h,k,f),arms)
 elif scene=='zercher':
  h,s,k,f=crouch(p,76);arms=[]
  for sg in(-1,1):
   sh=shoulder(s,sg*22);e=plus(sh,(21,41,sg*6));w=plus(e,(-8,-42,-sg*6));arms.append((sh,e,w))
  a.body(h,s,kink_legs(h,k,f),arms);e=arms[0][1];a.bar(e[0],e[1]-7,152,23)
 elif scene=='glutebridge':
  a.mat(95,380);s=(287,329,0);theta=math.radians(1+31*p);h=plus(s,(-82*cos(theta),-82*sin(theta),0));f=(145,338,0);k=joint3(h,f,77,74,(0,-1,0));arms=[(shoulder(s,z),plus(s,(-40,8,z)),plus(s,(-81,8,z))) for z in(-20,20)];a.body(h,s,kink_legs(h,k,f),arms,head=(316,329,0))
 elif scene=='crosscrunch':
  a.mat(75,401);h=(216,327,0);u=(t*2)%1;q=pulse(u);sg=1 if t<.5 else -1
  th=math.radians(48*q);s=plus(h,(82*cos(th),-82*sin(th),sg*13*q));hd=plus(s,(28*cos(th),-28*sin(th),0));arms=[];legs=[]
  for sign in(-1,1):
   z=sign*19;hp=shoulder(h,z);f=(123,338,z);k=joint3(hp,f,77,74,(0,-1,0));legs.append((hp,k,f))
   # The opposite shoulder advances toward the knee and the other stays back.
   sh=plus(s,(sg*sign*16*q,sg*sign*9*q,z*(1-.43*q)));w=plus(hd,(-5,0,sign*12));e=joint3(sh,w,46,43,(-1,-.3,sg if sign==-sg else sign));arms.append((sh,e,w))
  a.body(h,s,legs,arms,head=hd)
 elif scene=='slam':
  # One release; no artificial reverse flight. Ball stays on floor through end.
  bend,armang=phase(t,[(0,0,180),(.18,0,180),(.43,1,25),(.82,1,20),(1,1,20)])
  f=(240,338,0);k=plus(f,(*angle(180-20*bend,74),0));h=plus(k,(*angle(180+35*bend,77),0));s=plus(h,(*angle(180-53*bend,82),0));arms=[]
  for z in(-12,12):
   sh=shoulder(s,z);e=plus(sh,(*angle(armang,46),0));w=plus(e,(*angle(armang-9,43),-z*.6));arms.append((sh,e,w))
  grip=m3(arms[0][2],arms[1][2],.5)
  if t<.36:ball=plus(grip,(0,-7,0))
  else:
   # Ballistic downward segment starts at the hand position at release.
   b0,a0=phase(.36,[(0,0,180),(.18,0,180),(.43,1,25),(.82,1,20),(1,1,20)])
   kk=plus(f,(*angle(180-20*b0,74),0));hh=plus(kk,(*angle(180+35*b0,77),0));ss=plus(hh,(*angle(180-53*b0,82),0));ww=plus(plus(ss,(*angle(a0,46),0)),(*angle(a0-9,43),0))
   v=min(1,(t-.36)/.17);ball=(ww[0]+13*v, min(334,ww[1]-7+115*v+75*v*v),0)
  a.body(h,s,kink_legs(h,k,f),arms);a.disk3(ball,15,'#a86a48');a.disk3(plus(ball,(0,-4,0)),5,'#ce966d')
 else:raise ValueError(scene)
 if scene in ('sidebridge','inclpush','climber','floorpress','benchdip','glutebridge','crosscrunch'):return crop(a,(20,48,460,398))
 return crop(a)
def render8(row):
 id,scene,ver,dur,cam,cue=row;stem=id.replace(':','--')+f'-v{ver}';path=ROOT/'media'/(stem+'.mp4');poster=ROOT/'media'/(stem+'.jpg');n=dur*24
 if path.exists() or poster.exists():raise RuntimeError('Version exists: '+stem)
 proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-an','-c:v','libx264','-threads','2','-preset','fast','-crf','23','-pix_fmt','yuv420p','-profile:v','baseline','-level','3.0','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
 for i in range(n):
  im=draw8(scene,i/n)
  if i==(n//2 if scene=='sidebridge' else 0):im.save(poster,quality=84,optimize=True)
  proc.stdin.write(im.tobytes())
 proc.stdin.close()
 if proc.wait():raise RuntimeError(path)
 print(stem,path.stat().st_size,flush=True)
if __name__=='__main__':
 for row in ASSETS8:
  if not sys.argv[1:] or row[1] in sys.argv[1:]:render8(row)
