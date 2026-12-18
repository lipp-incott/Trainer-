"""Batch 7 — usage-prioritized originals, with exact definition IDs.
No workout records or client information are required by this renderer.
"""
from render_batch6 import *
ASSETS7=[
 ('fedb:leverage-iso-row','isorow',1,4,'side oblique','Sit into chest pad; pull both lever handles toward rib cage.'),
 ('fedb:standing-dumbbell-triceps-extension','dbohtri',1,4,'three-quarter','Hold one dumbbell with both hands overhead; bend and extend elbows.'),
 ('fedb:dumbbell-shoulder-press','dbshoulder',1,4,'front oblique','Sit against backrest and press two dumbbells up to meet overhead.'),
 ('fedb:flat-bench-lying-leg-raise','benchleg',1,4,'side','Lie on bench, raise straight legs to vertical and lower under control.'),
 ('fedb:plank','planksetup',1,6,'side','Set forearms beneath shoulders, lift knees to straight body line, hold for prescribed time; lower to finish.'),
 ('tl:ski-erg','skierg',1,4,'side oblique','Pull both overhead handles down as hips hinge slightly; return tall.'),
 ('fedb:sit-up','situp',1,4,'side','Feet anchored; curl torso up toward thighs, return under control.'),
 ('fedb:cable-chest-press','seatcablepress',1,4,'three-quarter','Sit with cables behind shoulders; press handles forward and together.'),
 ('fedb:front-barbell-squat','crossfront',1,4,'three-quarter','Cross arms over bar on front shoulders; descend with elbows raised.'),
 ('fedb:leverage-incline-chest-press','inclmachpress',1,4,'side oblique','Sit against incline back pad; press lever handles forward and upward.'),
 ('fedb:box-squat','boxsquat',1,4,'side oblique','Sit back to the box, touch down with control, drive up without rocking.'),
 ('fedb:standing-dumbbell-press','standdbpress',1,4,'front oblique','Strict standing press; keep knees still and ribs down.'),
 ('fedb:machine-shoulder-military-press','machshoulder',1,4,'front oblique','Sit with machine handles beside shoulders; press overhead and lower.'),
 ('fedb:cable-rear-delt-fly','rear cable fly',1,4,'front oblique','Opposite high cables cross at start; open straight arms back and outward.'),
 ('fedb:machine-bench-press','machbench',1,4,'side oblique','Sit in horizontal chest press; press the machine handles forward.'),
 ('fedb:knee-hip-raise-on-parallel-bars','kneehip',1,4,'three-quarter','Forearms supported on pads; lift legs and curl pelvis upward.'),
 ('fedb:reverse-hyperextension','revhyper',1,4,'side','Lie prone with hips at edge; lift loaded leg pendulum to body line, lower.'),
 ('fedb:arnold-dumbbell-press','arnold',1,4,'front oblique','Start palms inward in front of chest; rotate as you press overhead.'),
 ('fedb:sumo-deadlift','sumodead',1,4,'front oblique','Wide stance, hands inside knees; extend hips and knees, lower bar.'),
 ('fedb:alternating-renegade-row','renegade',1,5,'three-quarter','Wide-foot plank on kettlebells; row one then the other with torso steady.'),
 ('fedb:ab-roller','abroller',1,4,'side','Kneel and roll wheel forward while braced; pull back to start.'),
 ('fedb:pallof-press-with-rotation','pallofrot',1,4,'front oblique','Hold cable at chest, press and rotate away from anchor, return.'),
 ('fedb:cable-crunch','cablecrunch',1,4,'side oblique','Kneel with rope near head; curl rib cage toward thighs with hips steady.'),
 ('tl:bosu-ball-crunch','bosucrunch',1,4,'side','Lower back supported on dome; curl shoulders up, keep feet planted.'),
 ('fedb:plie-dumbbell-squat','pliesquat',1,4,'front oblique','Wide stance, hold dumbbell low with both hands; squat and rise.'),
 ('fedb:barbell-lunge','barlunge',1,5,'side oblique','Step forward with bar on back, lower rear knee and return to start.'),
 ('fedb:battling-ropes','battlerope',1,4,'three-quarter','Alternate arm waves with both rope ends anchored ahead.'),
 ('fedb:chin-up','chinup',1,4,'front oblique','Grip close with palms facing you; pull chin above bar, lower.'),
]
def dbrot(a,w,theta):
 c=a.p(w);u=(sin(theta),cos(theta));v=rot(u);a.line([add(c,mul(u,-13)),add(c,mul(u,13))],STEEL,5)
 for sg in(-1,1):
  center=add(c,mul(u,sg*12));a.poly([add(add(center,mul(u,m)),mul(v,n)) for m,n in [(-5,-9),(-5,9),(5,9),(5,-9)]],WEIGHT)
def hinged(s,h):return (s,h)
def draw7(scene,t):
 p=pulse(t);cam=25
 if scene in ('benchleg','planksetup','situp','revhyper','abroller','bosucrunch'):cam=0
 if scene in ('dbohtri','seatcablepress','crossfront','kneehip','renegade','battlerope'):cam=46
 if scene in ('dbshoulder','standdbpress','machshoulder','rear cable fly','arnold','sumodead','pallofrot','pliesquat','chinup'):cam=76
 a=FitRig(cam,.87 if scene in ('dbohtri','standdbpress','chinup','sumodead') else .98);a.shadow();h=(240,190,0);s=(240,108,0)
 if scene=='isorow':
  a.bench3(166,237,255,62);h=(204,240,0);s=(224,160,0)
  a.segment((245,211,0),(244,172,0),10,10,WEIGHT);support(a,245,220)
  for z in(-42,42):
   pivot=(310,126,z);a.line3([(310,126,z),(310,350,z)],STEEL,8)
   th=math.radians(-12-48*p);end=plus(pivot,(70*sin(th),70*cos(th),0))
   a.line3([pivot,end],STEEL,7);a.plate(a.p(plus(pivot,(0,25,0))),19)
  ws=[(310+70*sin(math.radians(-12-48*p)),126+70*cos(math.radians(-12-48*p)),z) for z in(-42,42)]
  arms=twoarms(s,ws,(-1,1,0));a.body(h,s,kink_legs(h,(254,276,0),(258,338,0)),arms)
  for ar in arms:a.disk3(ar[2],6,WEIGHT)
 elif scene=='dbohtri':
  arms=[];angle2=math.radians(180-118*p)
  # upper arms alongside head; wrists behind head when elbows flex.
  for z in(-15,15):
   sh=shoulder(s,z);e=plus(sh,(0,-46,0));w=plus(e,(-43*sin(angle2),43*cos(angle2),-z*.55));arms.append((sh,e,w))
  a.body(h,s,standing(),arms);w=(arms[0][2][0],arms[0][2][1],0)
  # Single dumbbell, on end, both hands support top plate.
  a.dumbbell(plus(w,(0,10,0)),True)
 elif scene in ('dbshoulder','standdbpress','machshoulder','arnold'):
  seated=scene!='standdbpress'
  if seated:
   a.bench3(207,276,258,65);a.segment((209,250,0),(213,153,0),11,11,WEIGHT);h=(240,241,0);s=(240,159,0);legs=[(shoulder(h,z),(280,276,z),(280,338,z)) for z in(-24,24)]
  else:legs=standing()
  arms=[]
  for sg in(-1,1):
   sh=shoulder(s,sg*23)
   if scene=='arnold':w=(s[0]+34*(1-p),s[1]+9-91*p,sg*(13+6*p));pole=m3((1,1,0),(0,0,sg),p)
   else:
    w=(s[0]+4,s[1]-82*p,sg*(57-31*p));pole=(0,1,sg)
   e=joint3(sh,w,46,43,pole);arms.append((sh,e,w))
   if scene=='machshoulder':
    pivot=(193,108,sg*73);a.line3([pivot,(193,350,sg*73)],STEEL,8);a.line3([pivot,plus(w,(-12,-16,0)),w],STEEL,8);a.plate(a.p(plus(pivot,(0,35,0))),18)
  a.body(h,s,legs,arms)
  for ar in arms:
   if scene=='machshoulder':a.disk3(ar[2],6,WEIGHT)
   else:dbrot(a,ar[2],(pi/2)*p if scene=='arnold' else pi/2)
 elif scene=='benchleg':
  a.bench(185,378,274);h=(196,255,0);s=(278,255,0);th=math.radians(-90-90*p);k=plus(h,(*angle(math.degrees(th),77),0));f=plus(k,(*angle(math.degrees(th),74),0))
  arms=[(shoulder(s,z),plus(s,(-37,8,z)),plus(h,(7,12,z))) for z in(-17,17)]
  a.body(h,s,kink_legs(h,k,f),arms,head=(310,252,0))
 elif scene=='planksetup':
  a.mat(63,412);# non-loop setup/hold/release; prescribed hold duration belongs to workout, not video.
  q,=phase(t,[(0,0),(.18,0),(.34,1),(.80,1),(.98,0),(1,0)])
  s=(305,285,0);f=(85,338,0);u=vu(vsub(s,f));h=plus(s,vmul(u,-82));k=plus(h,vmul(u,-77))
  k=m3((154,338,0),k,q);h=m3((221,296,0),h,q)
  arms=[(shoulder(s,z),(305,331,z),(348,331,z)) for z in(-15,15)]
  a.body(h,s,kink_legs(h,k,f),arms)
 elif scene=='skierg':
  # Two handles and overhead cord paths, a dedicated erg enclosure and flywheel.
  a.rect((357,55,378,350),STEEL,4);a.rect((339,56,383,93),'#80959b',4);a.disk((365,303),27,WEIGHT);a.disk((365,303),18,'#627680');a.rect((352,147,379,170),WEIGHT,3)
  h=(240-21*p,190+12*p,0);s=plus(h,(*angle(180-34*p,82),0));f=(238,338,0);k=joint3(h,f,77,74,(1,0,0));arms=[]
  for z in(-19,19):
   sh=shoulder(s,z);theta=math.radians(145-153*p);e=plus(sh,(46*sin(theta),46*cos(theta),0));w=plus(e,(43*sin(theta-.10),43*cos(theta-.10),0));arms.append((sh,e,w));a.line3([(366,62,z),w],STEEL,2)
  a.body(h,s,kink_legs(h,k,f),arms)
  for ar in arms:a.disk3(ar[2],5,WEIGHT)
 elif scene in ('situp','bosucrunch'):
  if scene=='situp':
   a.mat(80,399);h=(205,329,0);f=(115,338,0);k=joint3(h,f,77,74,(0,-1,0));a.rect((86,320,101,350),STEEL,3)
   th=math.radians(90+75*p);s=plus(h,(82*sin(th),82*cos(th),0))
  else:
   # Dome under lumbar spine, flat platform and planted feet.
   a.rect((197,339,281,350),WEIGHT,4);a.ellipse((199,290,279,348),'#6a9fa1');a.rect((199,337,279,348),'#6a9fa1')
   h=(213,307,0);f=(118,338,0);k=joint3(h,f,77,74,(0,-1,0));th=math.radians(76+42*p);s=plus(h,(82*sin(th),82*cos(th),0))
  arms=[(shoulder(s,z),plus(s,(16,-18,z)),plus(s,(28,-9,z))) for z in(-16,16)]
  a.body(h,s,kink_legs(h,k,f),arms,head=plus(s,(30*sin(th),30*cos(th),0)))
 elif scene in ('seatcablepress','inclmachpress','machbench'):
  incline=scene=='inclmachpress'
  a.bench3(158,229,258,61);a.segment((173,251,0),(145 if incline else 164,157,0),11,11,WEIGHT)
  h=(198,241,0);s=(174 if incline else 193,159,0);legs=kink_legs(h,(250,277,0),(253,338,0))
  arms=[]
  for sg in(-1,1):
   sh=shoulder(s,sg*23);w=(s[0]+33+48*p,s[1]+18-(39*p if incline else 10*p),sg*(35-19*p))
   e=joint3(sh,w,46,43,(-.2,1,sg));arms.append((sh,e,w))
   if scene=='seatcablepress':
    anchor=(116,122,sg*82);a.tower(a.p(anchor)[0],43,lift=20*p);a.line3([anchor,w],STEEL,2)
   else:
    pivot=(139,111,sg*43);a.line3([pivot,(139,350,sg*43)],STEEL,8);a.line3([pivot,plus(w,(-15,-17,0)),w],STEEL,8);a.plate(a.p(plus(pivot,(0,34,0))),19)
  a.body(h,s,legs,arms)
  for ar in arms:a.disk3(ar[2],6,WEIGHT)
 elif scene in ('crossfront','boxsquat'):
  f=(240,338,0);k=plus(f,(*angle(180-30*p,74),0));h=plus(k,(*angle(180+(86 if scene=='boxsquat' else 66)*p,77),0));s=plus(h,(*angle(180-(31 if scene=='boxsquat' else 16)*p,82),0))
  if scene=='boxsquat':
   # Box immediately behind hips at bottom, fixed height; no bouncing.
   xx,yy=a.p((126,278,0));xx2,yy2=a.p((219,350,0));a.rect((xx,yy,xx2,yy2),'#526872',4);a.rect((xx,yy,xx2,yy+5),'#82969b',2)
   arms=[(shoulder(s,z),plus(s,(20,20,z)),plus(s,(-6,-5,z))) for z in(-26,26)];bx=s[0]-6
  else:
   arms=[]
   for sg in(-1,1):
    sh=shoulder(s,sg*23);e=plus(s,(39,2,sg*24));w=plus(s,(8,-6,-sg*19));arms.append((sh,e,w))
   bx=s[0]+8
  a.body(h,s,kink_legs(h,k,f),arms);a.bar(bx,s[1]-5,157,22)
 elif scene=='rear cable fly':
  arms=[]
  for sg in(-1,1):
   anchor=(315,51,-sg*118);a.tower(a.p(anchor)[0],44,lift=17*p)
   sh=shoulder(s,sg*23);theta=math.radians(-22+111*p)
   e=plus(sh,(46*cos(theta),0,sg*46*sin(theta)));w=plus(e,(43*cos(theta),0,sg*43*sin(theta)));arms.append((sh,e,w));a.line3([anchor,w],STEEL,2)
  a.body(h,s,standing(),arms)
  for ar in arms:a.disk3(ar[2],5,WEIGHT)
 elif scene=='kneehip':
  h=(241,177,0);s=(232,95,0);a.segment((216,103,0),(216,206,0),12,12,WEIGHT)
  for z in(-43,43):
   a.line3([(218,123,z),(286,123,z)],WEIGHT,13);a.line3([(281,126,z),(281,350,z)],STEEL,7);a.line3([(286,123,z),(286,99,z)],STEEL,7)
  arms=[(shoulder(s,z*.5),(245,124,z),(285,118,z)) for z in(-43,43)]
  h=plus(h,(9*p,-14*p,0));legs=[]
  for z in(-17,17):
   hip=shoulder(h,z);k=plus(hip,(*angle(100*p,77),0));foot=plus(k,(*angle(83*p,74),0));legs.append((hip,k,foot))
  a.body(h,s,legs,arms)
 elif scene=='revhyper':
  a.bench(213,363,195);h=(213,179,0);s=(295,179,0);support(a,228,203)
  theta=math.radians(-18-72*p);k=plus(h,(77*sin(theta),77*cos(theta),0));f=plus(k,(74*sin(theta),74*cos(theta),0))
  a.line([h[:2],mix(k[:2],f[:2],.75)],STEEL,5);a.plate(mix(k[:2],f[:2],.4),19)
  arms=[(shoulder(s,z),(323,206,z),(350,206,z)) for z in(-17,17)];a.body(h,s,kink_legs(h,k,f),arms,head=(326,177,0))
  a.line3([plus(f,(0,-5,-22)),plus(f,(0,-5,22))],WEIGHT,11)
 elif scene=='sumodead':
  # Wide feet and hands inside knees, bar rises with shoulder/hip extension.
  h=(240-26*(1-p),205+73*(1-p),0);s=plus(h,(*angle(180-44*(1-p),82),0));feet=[(240,338,-72),(240,338,72)]
  legs=leg3set(h,feet,(1,0,0));bx=249;by=s[1]+sqrt(88**2-(bx-s[0])**2)
  arms=twoarms(s,[(bx,by,z) for z in(-22,22)],(0,1,0));a.body(h,s,None,arms)
  for j,(hip,k,f) in enumerate(legs):
   sg=(-1,1)[j];a.leg3(hip,k,f,j==0,toe=plus(f,(17,3,sg*12)))
  a.bar(bx,by,183,46)
 elif scene=='renegade':
  a.mat(57,418);f=(106,338,0);h=(238,267,0);s=(310,230,0);legs=[(shoulder(h,z),(171,302,z*1.7),(106,338,z*2.5)) for z in(-17,17)]
  arms=[];bell=[]
  for sg in(-1,1):
   z=sg*26;off=(t*2+(0 if sg>0 else 1))%2;q=pulse(off) if off<1 else 0;sh=shoulder(s,z);w=(311-35*q,313-65*q,z);e=joint3(sh,w,46,43,(-1,0,0));arms.append((sh,e,w));bell.append(w)
  a.body(h,s,legs,arms)
  for w in bell:a.kettle(w,(0,1))
 elif scene=='abroller':
  a.mat(78,411);k=(155,335,0);f=(82,338,0);h=plus(k,(*angle(180-64*p,77),0));s=plus(h,(*angle(100-12*p,82),0))
  w=(s[0]+sqrt(max(0,89**2-(329-s[1])**2)),329,0)
  arms=twoarms(s,[shoulder(w,z) for z in(-16,16)],(1,0,0));a.body(h,s,kink_legs(h,k,f),arms)
  a.disk3((w[0],336,0),14,WEIGHT);a.disk3((w[0],336,0),7,STEEL);a.line3([(w[0],329,-22),(w[0],329,22)],STEEL,5)
 elif scene=='pallofrot':
  anchor=(240,115,-148);a.tower(a.p(anchor)[0],51,lift=18*p);theta=math.radians(55*p);arms=[]
  for sg in(-1,1):
   sh=plus(s,(sg*23*sin(theta),0,sg*23*cos(theta)));w=plus(s,((25+43*p)*cos(theta),17,(25+43*p)*sin(theta)+sg*7));e=joint3(sh,w,46,43,(0,1,sg));arms.append((sh,e,w))
  a.line3([anchor,plus(s,((25+43*p)*cos(theta),17,(25+43*p)*sin(theta)))],STEEL,2);a.body(h,s,standing(),arms);a.disk3(plus(s,((25+43*p)*cos(theta),17,(25+43*p)*sin(theta))),6,WEIGHT)
 elif scene=='cablecrunch':
  anchor=(351,53,0);a.tower(a.p(anchor)[0],45,lift=18*p);k=(232,336,0);f=(158,337,0);h=(232,259,0);s=plus(h,(*angle(170-78*p,82),0));arms=[]
  for z in(-17,17):
   sh=shoulder(s,z);w=plus(s,(19,-9,z));e=plus(s,(39,25,z));arms.append((sh,e,w))
  w=arms[1][2];a.line3([anchor,(w[0]+3,w[1]-10,0)],STEEL,3);a.body(h,s,kink_legs(h,k,f),arms)
  for ar in arms:a.line3([(w[0]+3,w[1]-10,0),ar[2]],'#65594d',5);a.disk3(ar[2],5,WEIGHT)
 elif scene=='pliesquat':
  h=(240,204+52*p,0);s=plus(h,(0,-82,0));feet=[(240,338,-72),(240,338,72)];legs=leg3set(h,feet,(1,0,0))
  ws=[(255,h[1]+4,z) for z in(-7,7)];arms=twoarms(s,ws,(1,1,0))
  a.body(h,s,None,arms)
  for j,(hip,k,f) in enumerate(legs):a.leg3(hip,k,f,j==0,toe=plus(f,(15,3,(-1,1)[j]*16)))
  a.dumbbell((255,h[1]+14,0),True)
 elif scene=='barlunge':
  step,depth,footlift=phase(t,[(0,0,0,0),(.10,.45,0,20),(.22,1,0,0),(.45,1,1,0),(.55,1,1,0),(.76,1,0,0),(.87,.5,0,20),(.96,0,0,0),(1,0,0,0)])
  h=(205+50*step,190+14*step+54*depth,0);s=plus(h,(8*depth,-82,0));legs=leg3set(h,[(205,338-12*depth,-17),(205+112*step,338-footlift,17)])
  arms=[(shoulder(s,z),plus(s,(20,20,z)),plus(s,(-6,-5,z))) for z in(-26,26)]
  a.body(h,s,None,arms)
  for j,(hip,k,f) in enumerate(legs):a.leg3(hip,k,f,j==0,toe=(f[0]+22,341,f[2]) if j==0 else None)
  a.bar(s[0]-6,s[1]-5,155,23)
 elif scene=='battlerope':
  h=(208,211,0);s=plus(h,(19,-80,0));f=(242,338,0);k=joint3(h,f,77,74,(1,0,0));arms=[]
  clock=min(1,t/.94);anchor=(408,338,0);a.rect((a.p(anchor)[0]-8,331,a.p(anchor)[0]+8,350),WEIGHT,2)
  for sg in(-1,1):
   z=sg*24;sh=shoulder(s,z);wave=(1+sin(8*pi*clock+(0 if sg>0 else pi)))/2;th=math.radians(8+70*wave);e=plus(sh,(46*sin(th),46*cos(th),0));w=plus(e,(43*sin(th-.08),43*cos(th-.08),0));arms.append((sh,e,w))
   pts=[]
   for j in range(45):
    u=j/44;b=m3(w,anchor,u);amp=22*sin(pi*u);pts.append(plus(b,(0,amp*sin(8*pi*clock-4*pi*u+(0 if sg>0 else pi)),0)))
   a.line3(pts,'#5e534d',5)
  a.body(h,s,kink_legs(h,k,f),arms)
 elif scene=='chinup':
  ybar=53;a.line3([(240,ybar,-112),(240,ybar,112)],WEIGHT,7)
  for z in(-112,112):a.line3([(240,ybar,z),(240,350,z)],STEEL,8)
  s=(240,137-75*p,0);h=plus(s,(0,82,0));ws=[(240,ybar,z) for z in(-19,19)];arms=twoarms(s,ws,(1,1,0))
  legs=[(shoulder(h,z),plus(h,(25,67,z)),plus(h,(-15,108,z))) for z in(-17,17)]
  a.body(h,s,legs,arms)
  for w in ws:
   a.disk3(w,6,SKINL);a.line3([plus(w,(0,2,-3)),plus(w,(0,2,3))],SKIN,2)
 else:raise ValueError(scene)
 if scene in ('benchleg','planksetup','situp','revhyper','renegade','abroller','bosucrunch'):return crop(a,(25,48,455,395))
 return crop(a)
def render7(row):
 id,scene,ver,dur,cam,cue=row;stem=id.replace(':','--')+f'-v{ver}';path=ROOT/'media'/(stem+'.mp4');poster=ROOT/'media'/(stem+'.jpg');n=dur*24
 if path.exists() or poster.exists():raise RuntimeError('Version exists: '+stem)
 proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-an','-c:v','libx264','-threads','2','-preset','fast','-crf','23','-pix_fmt','yuv420p','-profile:v','baseline','-level','3.0','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
 for i in range(n):
  im=draw7(scene,i/n)
  if i==(n//2 if scene=='planksetup' else 0):im.save(poster,quality=84,optimize=True)
  proc.stdin.write(im.tobytes())
 proc.stdin.close()
 if proc.wait():raise RuntimeError(path)
 print(stem,path.stat().st_size,flush=True)
if __name__=='__main__':
 for row in ASSETS7:
  if not sys.argv[1:] or row[1] in sys.argv[1:]:render7(row)
