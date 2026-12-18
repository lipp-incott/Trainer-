"""Batch 9: remaining mapped priorities, genuine holds, and revised Olympic/complex demonstrations.
No workout data needed by the renderer.
"""
from render_batch8 import *
ASSETS9=[
 ('tl:shrug','shrugdual',1,4,'front oblique dual variant','Use either dumbbells at sides or barbell in front; lift shoulders with long arms, lower.'),
 ('fedb:barbell-shrug','barshrug',1,4,'front oblique','Hold bar in front with straight arms, elevate shoulders then lower.'),
 ('fedb:weighted-sissy-squat','sissy',1,4,'side oblique','Hold support with one hand and plate at chest; allow knees forward while torso and thighs stay aligned.'),
 ('fedb:standing-toe-touches','toetouch',1,6,'side','Stand, hinge forward with straight legs and relaxed arms; hold comfortably, then return.'),
 ('fedb:shoulder-stretch','shstretch',1,6,'front oblique','Reach a straight arm across the chest and support it with the opposite arm; hold, then release.'),
 ('tl:overhead-lunge','ohlunge',1,5,'side oblique','Hold a bar overhead with extended arms; step forward, descend and return.'),
 ('fedb:russian-twist','rustwist',1,5,'elevated oblique','Sit with bent, anchored legs; clasp hands and rotate torso from side to side.'),
 ('fedb:sled-push','sledpush',1,5,'side oblique','Lean into a loaded sled with straight arms and drive it forward with successive steps.'),
 ('fedb:overhead-squat','ohsquat',1,4,'three-quarter','Keep a wide-grip bar overhead, squat and stand.'),
 ('tl:copenhagen-plank','copenh',1,6,'side oblique','Top leg rests on bench, bottom forearm supports body; lift hips, hold, lower.'),
 ('tl:bosu-ball-push-up','bosupush',1,4,'side oblique','Hands on dome-up BOSU; lower chest toward it while maintaining straight body.'),
 ('fedb:external-rotation','dbexternal',1,4,'elevated oblique','Lie on side with upper arm against torso; rotate the dumbbell upward at elbow.'),
 ('fedb:dips-chest-version','chestdip',1,4,'three-quarter','Lean forward on parallel bars, lower with elbows slightly out, press up.'),
 ('fedb:low-cable-crossover','lowcross',1,4,'front oblique','Start with low handles at sides, sweep up toward chest midline; return.'),
 ('fedb:snatch-deadlift','snatchdl',1,4,'side oblique','Wide snatch grip; lift bar from floor, maintain back angle past knees, stand and lower.'),
 ('fedb:clean','cleanfull',1,5,'three-quarter','Pull from floor, extend, turn under bar into a deep front squat, stand.'),
 ('fedb:clean-and-press','cleanpress',1,6,'three-quarter','Clean from floor, receive on front shoulders, stand, press overhead without leg drive.'),
 ('fedb:power-clean','powerclean3',3,5,'three-quarter','Pull and extend from floor, turn elbows under bar into shallow catch, stand.'),
 ('fedb:power-snatch','powersnatch3',3,5,'three-quarter','Wide grip, extend from floor, receive overhead in shallow squat, stand.'),
 ('tl:negative-pull-up','negative2',2,6,'side oblique','Begin at the top on support, step off, slowly lower to a dead hang; stop.'),
 ('tl:toes-to-bar','toesbar2',2,4,'side oblique','Hang with straight arms, pike until toes contact the bar, lower under control.'),
 ('fedb:cross-body-crunch','crosscrunch2',2,5,'elevated oblique','Curl opposite elbow and shoulder toward raised knee, alternate sides.'),
 ('fedb:split-jump','splitjump',1,4,'side oblique','From split stance, jump, bring feet together in flight, return to split stance and land.'),
 ('tl:dumbbell-snatch','dbsnatch',1,5,'three-quarter','Drive one dumbbell from floor overhead in one movement, stand and lower.'),
 ('tl:wall-ball','wallball',1,5,'side oblique','Squat holding ball at chest, stand and throw against high wall target, catch.'),
 ('fedb:one-legged-cable-kickback','cablekick',1,4,'side oblique','Face and hold tower, ankle cuff attached to low cable; extend one hip back and return.'),
 ('fedb:close-grip-front-lat-pulldown','closepron',1,4,'front oblique','Seated close pronated grip on straight bar; pull down to upper chest.'),
 ('fedb:dumbbell-one-arm-triceps-extension','singletri',1,4,'side oblique','Upper arm overhead, bend and extend one elbow holding a dumbbell.'),
]
NONLOOP9={'toetouch','shstretch','copenh','sledpush','cleanfull','cleanpress','powerclean3','powersnatch3','negative2'}
def barshrug(t):
 p=pulse(t);a=FitRig(67,.93);a.shadow();h=(240,190,0);s=(240,108,0);a.body(h,s,standing(),None);arms=[]
 for sg in(-1,1):
  sh=(240,108-12*p,sg*24);e=plus(sh,(4,46,sg*3));w=plus(e,(2,43,sg*3));arms.append((sh,e,w))
 for i,ar in enumerate(arms):a.arm3(*ar,i==0)
 a.bar(246,197-12*p,156,20)
 return crop(a)
def draw_oly9(scene,t):
 a=FitRig(46,.80);a.shadow();sn=scene=='powersnatch3';full=scene=='cleanfull';pr=scene=='cleanpress';spread=66 if sn else 32
 start=303 if not sn else 301
 # Monotonic pull / distinct pull-under / recovery; no reverse-motion reset.
 if scene=='snatchdl':
  p=pulse(t);hx,hy,tilt=205+35*p,269-79*p,53*(1-p);h,s,legs=olysquat(hx,hy,tilt,0);spread=66;bx=249;by=s[1]+sqrt(max(0,97**2-(spread-23)**2-(bx-s[0])**2));turn=0
 else:
  catch_y=234 if not full else 246
  # Front rack follows shoulder during descent/recovery; snatch bar follows locked arms vertically.
  vals=[(0,206,267 if sn else 258,54,0,249,start,0,19),(.08,206,267 if sn else 258,54,0,249,start,0,19),(.25,211,223,53,0,249,266,0,19),(.38,230,197,14,0,250,210,0,19),(.45,240,177,0,12,249,174,0,19),(.50,238,197,4,7,246,122 if sn else 131,.45,23),(.57,225,catch_y,12,0,242,64 if sn else 149,1,30)]
  if full:vals +=[(.68,207,284,13,0,239,199,1,30),(.87,240,190,0,0,250,104,1,30),(1,240,190,0,0,250,104,1,30)]
  elif pr:vals +=[(.68,240,190,0,0,250,104,1,25),(.78,240,190,0,0,245,20,2,25),(.87,240,190,0,0,245,20,2,25),(1,240,190,0,0,250,104,1,25)]
  else:vals +=[(.83,240,190,0,0,240,20 if sn else 104,1,30),(1,240,190,0,0,240,20 if sn else 104,1,30)]
  hx,hy,tilt,heel,bx,by,turn,stance=phase(t,vals);h,s,legs=olysquat(hx,hy,tilt,heel,stance)
  if turn>=.98 and sn:
   bx=s[0]+2;by=s[1]-sqrt(97**2-(spread-23)**2-4)
  elif turn>=.98 and not sn and turn<=1:bx=s[0]+8;by=s[1]-4
  bx,by=limit_bar(s,bx,by,spread)
 arms=[]
 for sg in(-1,1):
  sh=shoulder(s,sg*23);w=(bx,by,sg*spread)
  if scene=='snatchdl':pole=(0,1,sg)
  elif sn:pole=m3((0,1,sg),(0,-1,sg),min(1,turn))
  elif turn<=1:pole=m3((-1,1,sg*.5),(1,.05,sg*.12),turn)
  else:pole=m3((1,.05,sg*.12),(0,-1,sg),turn-1)
  arms.append((sh,joint3(sh,w,50,48,pole),w))
 a.body(h,s,None,arms)
 for i,(hip,k,f) in enumerate(legs):a.leg3(hip,k,f,i==0,toe=(f[0]+20,341 if scene=='snatchdl' else min(341,f[1]+3),f[2]))
 a.bar(bx,by,192 if sn or scene=='snatchdl' else 162,46 if not sn else 49)
 for ar in arms:a.disk3(ar[2],4,SKIN)
 im=crop(a)
 if scene in ('cleanfull','cleanpress','powerclean3'):
  side=FitRig(0,.83);side.shadow();side.body(h,s,legs,arms)
  # Omit large plates in this inset only to expose the elbow/wrist relationship.
  side.disk3((bx,by,0),5,WEIGHT);inset=crop(side,(140,35,340,390)).resize((102,174),Image.Resampling.LANCZOS)
  d=ImageDraw.Draw(im);d.rounded_rectangle((5,6,122,205),radius=6,fill='#dce5e6',outline='#98b0b3')
  d.text((11,12),'Side view',fill='#27343e');d.text((11,23),'Plates omitted',fill='#27343e');im.paste(inset.resize((102,165),Image.Resampling.LANCZOS),(12,37))
 return im
def draw9(scene,t):
 if scene=='barshrug':return barshrug(t)
 if scene=='shrugdual':
  im=Image.new('RGB',(W,H),'#e6edef');d=ImageDraw.Draw(im)
  for i,src in enumerate((barshrug(t),draw8('dbshrug',t))):
   v=src.crop((120,20,360,380)).resize((240,360),Image.Resampling.LANCZOS);im.paste(v,(i*240,33))
  d.text((70,12),'Barbell',fill='#27343e');d.text((303,12),'Dumbbells',fill='#27343e');d.line((240,5,240,395),fill='#9eaeb3',width=2);return im
 if scene in ('cleanfull','cleanpress','powerclean3','powersnatch3','snatchdl'):return draw_oly9(scene,t)
 p=pulse(t);cam=35
 if scene in ('toetouch','bosupush','copenh','wallball'):cam=0
 if scene in ('shstretch','rustwist','lowcross','closepron'):cam=65
 if scene in ('crosscrunch2','dbexternal'):cam=43
 a=FitRig(cam,.78 if scene in ('sledpush','ohlunge','negative2','toesbar2','wallball','dbsnatch') else .92,.52 if scene in ('rustwist','crosscrunch2','dbexternal') else .23)
 if scene!='sledpush':a.shadow()
 h=(240,190,0);s=(240,108,0)
 if scene=='sissy':
  anchor=(309,143,0);a.line3([(309,60,0),(309,350,0)],STEEL,9);a.rect((a.p((309,350,0))[0]-20,344,a.p((309,350,0))[0]+20,350),WEIGHT,3)
  f=(240,338-15*p,0);k=plus(f,(*angle(180-55*p,74),0));h=plus(k,(*angle(180+22*p,77),0));s=plus(h,(*angle(180+22*p,82),0))
  arms=[(shoulder(s,-20),joint3(shoulder(s,-20),(309,143,-12),46,43,(0,1,-1)),(309,143,-12))]
  w=plus(s,(14,26,9));sh=shoulder(s,20);arms.append((sh,joint3(sh,w,46,43,(1,1,1)),w))
  for j,z in enumerate((-19,19)):a.leg3(shoulder(h,z),shoulder(k,z),shoulder(f,z),j==0,toe=plus(f,(21,3+15*p,z)))
  a.body(h,s,None,arms);a.plate(a.p(plus(s,(18,20,15))),20)
 elif scene=='toetouch':
  q,=phase(t,[(0,0),(.24,1),(.76,1),(1,0)])
  f=(240,338,0);k=(240,264,0);h=(232,190,0);m=plus(h,(*angle(180-99*q,41),0));s=plus(m,(*angle(180-133*q,41),0));hd=plus(s,(*angle(180-145*q,30),0));arms=[]
  for z in(-20,20):
   sh=shoulder(s,z);e=plus(sh,(0,46,z*.1));w=plus(e,(0,43,0));arms.append((sh,e,w))
  arcbody(a,h,m,s,kink_legs(h,k,f),arms,hd)
 elif scene=='shstretch':
  q,=phase(t,[(0,0),(.2,1),(.8,1),(1,0)])
  sh=shoulder(s,23);theta=math.radians(15+75*q);e=plus(sh,(46*sin(theta)*.65,46*cos(theta),-46*sin(theta)*.75));w=plus(e,(43*sin(theta)*.65,43*cos(theta),-43*sin(theta)*.75))
  sh2=shoulder(s,-23);w2=m3(plus(sh2,(0,89,0)),e,q);el2=joint3(sh2,w2,46,43,(0,1,-1));a.body(h,s,standing(),[(sh2,el2,w2),(sh,e,w)])
 elif scene in ('ohlunge','ohsquat'):
  if scene=='ohsquat':
   h,s,k,f=crouch(p,75);legs=kink_legs(h,k,f);spread=64
  else:
   step,depth,lift=phase(t,[(0,0,0,0),(.10,.45,0,20),(.22,1,0,0),(.45,1,1,0),(.55,1,1,0),(.76,1,0,0),(.87,.5,0,20),(.96,0,0,0),(1,0,0,0)])
   h=(205+50*step,190+14*step+54*depth,0);s=plus(h,(3*depth,-82,0));legs=leg3set(h,[(205,338-12*depth,-17),(205+112*step,338-lift,17)]);spread=37
  bx=s[0]-8;by=s[1]-sqrt(88**2-(spread-23)**2-64);arms=[]
  for sg in(-1,1):
   sh=shoulder(s,sg*23);w=(bx,by,sg*spread);arms.append((sh,joint3(sh,w,46,43,(0,0,sg)),w))
  a.body(h,s,legs,arms);a.bar(bx,by,165 if scene=='ohlunge' else 195,22)
 elif scene=='rustwist':
  a.mat(80,403);h=(223,327,0);s=(259,254,0);f=(122,338,0);k=joint3(h,f,77,74,(0,-1,0));a.line3([(113,332,-35),(113,332,35)],STEEL,9)
  th=math.radians(60*sin(2*pi*min(1,t/.94)));side=(-sin(th),0,cos(th));fwd=(cos(th),0,sin(th));arms=[]
  for sg in(-1,1):
   sh=plus(s,vmul(side,sg*23));w=plus(plus(s,vmul(fwd,72)),vmul(side,sg*5));arms.append((sh,joint3(sh,w,46,43,(0,1,sg)),w))
  a.leg3(*kink_legs(h,k,f)[0],True);a.arm3(*arms[0],True);a.poly([a.p(plus(h,(0,0,-14))),a.p(arms[0][0]),a.p(arms[1][0]),a.p(plus(h,(0,0,14)))],TOP);hd=plus(s,(10,-28,0));a.segment(s,m3(s,hd,.5),7,7,SKIN);a.disk3(hd,13,SKINL);c=a.p(hd);a.d.pieslice(a.xy((c[0]-13,c[1]-15,c[0]+13,c[1]+10)),180,350,fill='#35454b');a.leg3(*kink_legs(h,k,f)[1]);a.arm3(*arms[1])
 elif scene=='sledpush':
  x=68+186*t;h=(x,231,0);s=plus(h,(63,-52,0));a.shadow(a.p(h)[0],90);arms=[]
  for sg in(-1,1):
   sh=shoulder(s,sg*23);w=plus(sh,(82,22,0));arms.append((sh,joint3(sh,w,46,43,(0,1,0)),w))
  sled=x+154
  for sg in(-1,1):
   z=sg*32;a.line3([(sled-22,344,z),(sled+65,344,z)],WEIGHT,10);a.line3([(sled,344,z),(sled,arms[0][2][1],z)],STEEL,8);a.line3([(sled,arms[0][2][1],z),arms[0 if sg<0 else 1][2]],STEEL,5)
  a.line3([(sled,339,-32),(sled,339,32)],STEEL,7);a.line3([(sled+38,337,0),(sled+38,293,0)],STEEL,6)
  for j in range(3):a.bar(sled+38,330-j*9,45,11)
  feet=[]
  for sg in(-1,1):
   u=(t*2.5+(0 if sg<0 else .5))%1;dx=12-75*u if u<.62 else -34.5+46.5*(u-.62)/.38;feet.append((x-28+dx,338-(0 if u<.62 else 25*sin(pi*(u-.62)/.38)),sg*17))
  a.body(h,s,leg3set(h,feet,(1,0,0)),arms)
 elif scene=='copenh':
  q,=phase(t,[(0,0),(.23,1),(.8,1),(1,0)]);a.bench(69,170,254)
  top=(100,243,6);s=(328,279,0);h=m3((245,329,0),(249,265,0),q);k=m3((177,280,6),(172,251,6),q)
  # Top support stays at bench; bottom leg lifts toward it during hold.
  low=m3((107,338,-8),(103,273,-8),q);lk=joint3(plus(h,(0,5,-7)),low,77,74,(0,1,0));legs=[(plus(h,(0,5,-7)),lk,low),(plus(h,(0,-5,7)),k,top)]
  arms=[(plus(s,(0,8,-8)),(328,332,-8),(365,332,-8)),(plus(s,(0,-7,8)),plus(s,(-31,17,8)),plus(h,(-5,-12,8)))];a.body(h,s,legs,arms)
 elif scene=='bosupush':
  a.rect((308,339,390,350),WEIGHT,4);a.ellipse((308,292,390,348),'#6a9fa1');a.rect((308,338,390,348),'#6a9fa1')
  f=(94,338,0);s=(319-7*p,206+49*p,0);u=vu(vsub(s,f));h=plus(s,vmul(u,-82));k=plus(h,vmul(u,-77));arms=twoarms(s,[(345,286,z) for z in(-21,21)],(-1,1,0));a.body(h,s,kink_legs(h,k,f),arms)
 elif scene=='dbexternal':
  a.bench3(90,369,273,65);h=(200,252,0);s=(282,252,0);k=(127,252,0);f=(95,286,0)
  # Side-lying shoulder stacked vertically; upper arm stationary and forearm arcs from anterior to up.
  sh=(282,235,6);e=(236,235,6);th=math.radians(85*p);w=plus(e,(0,-43*sin(th),43*cos(th)));arms=[((282,260,-5),(315,264,-5),(319,248,-5)),(sh,e,w)]
  legs=[(plus(h,(0,7,-5)),plus(k,(0,7,-5)),plus(f,(0,7,-5))),(plus(h,(0,-7,5)),plus(k,(0,-7,5)),plus(f,(0,-7,5)))]
  a.body(h,s,legs,arms,head=(313,252,0));a.dumbbell(w,False)
 elif scene=='chestdip':
  for z in(-43,43):
   a.line3([(193,190,z),(294,190,z)],STEEL,7);a.line3([(193,190,z),(193,350,z)],STEEL,7);a.line3([(294,190,z),(294,350,z)],STEEL,7)
  s=(233+23*p,103+44*p,0);h=plus(s,(-41*p,sqrt(82**2-(41*p)**2),0));arms=[]
  for sg in(-1,1):
   sh=shoulder(s,sg*23);w=(241,190,sg*43);arms.append((sh,joint3(sh,w,46,43,(-1,0,sg)),w))
  legs=[(shoulder(h,z),plus(h,(-13,72,z)),plus(h,(-53,109,z))) for z in(-17,17)];a.body(h,s,legs,arms)
 elif scene=='lowcross':
  arms=[]
  for sg in(-1,1):
   anchor=(159,325,sg*115);a.tower(a.p(anchor)[0],52,lift=18*p);sh=shoulder(s,sg*23)
   w=plus(sh,(22+48*p,77-67*p,sg*(23-35*p)));e=joint3(sh,w,46,43,(0,1,sg));arms.append((sh,e,w));a.line3([anchor,w],STEEL,2)
  a.body(h,s,leg3set(h,[(206,338,-19),(275,338,19)]),arms)
  for ar in arms:a.disk3(ar[2],5,WEIGHT)
 elif scene=='negative2':
  ybar=24; a.line3([(240,ybar,-110),(240,ybar,110)],WEIGHT,7)
  for z in(-110,110):a.line3([(240,ybar,z),(240,350,z)],STEEL,7)
  a.bench3(116,205,270,65)
  sy,fx,fy=phase(t,[(0,39,184,258),(.12,39,184,258),(.22,47,232,255),(.88,108,240,325),(1,108,240,325)])
  s=(240,sy,0);h=plus(s,(0,82,0));arms=twoarms(s,[(240,ybar,z) for z in(-33,33)],(1,1,0));a.body(h,s,leg3set(h,[(fx,fy,-17),(fx,fy,17)],(1,0,0)),arms)
 elif scene=='toesbar2':
  ybar=14;a.line3([(240,ybar,-105),(240,ybar,105)],WEIGHT,7)
  for z in(-105,105):a.line3([(240,ybar,z),(240,350,z)],STEEL,7)
  s=(240-28*p,98-6*p,0);h=plus(s,(*angle(-27*p,82),0));target=(240,ybar,0);th=math.atan2(target[0]-h[0],target[1]-h[1])*p;k=plus(h,(77*sin(th),77*cos(th),0));f=plus(k,(74*sin(th),74*cos(th),0));arms=twoarms(s,[(240,ybar,z) for z in(-26,26)],(1,0,0));a.body(h,s,None,arms)
  for j,z in enumerate((-19,19)):
   vec=vu(m3((1,0,0),vu(vsub(target,f)),p));toe=plus(shoulder(f,z),vmul(vec,22));a.leg3(shoulder(h,z),shoulder(k,z),shoulder(f,z),j==0,toe=toe)
 elif scene=='crosscrunch2':
  a.mat(80,407);h=(216,327,0);u=(t*2)%1;q=pulse(u);sg=1 if t<.5 else -1;m=plus(h,(*angle(90+38*q,41),0));s=plus(m,(*angle(90+66*q,41),sg*13*q));hd=plus(s,(*angle(90+55*q,27),0));arms=[];legs=[]
  for sign in(-1,1):
   z=sign*19;hp=shoulder(h,z);f=(124+78*q*(sign==sg),338-61*q*(sign==sg),z);k=joint3(hp,f,77,74,(0,-1,0));legs.append((hp,k,f))
   sh=plus(s,(sg*sign*18*q,sg*sign*10*q,z*(1-.5*q)));w=plus(hd,(-7,0,sign*12));e=joint3(sh,w,46,43,(-1,-.2,sg if sign==-sg else sign));arms.append((sh,e,w))
  arcbody(a,h,m,s,legs,arms,hd)
 elif scene=='splitjump':
  # Stationary lunge stance; fly together then re-land in same split.
  dy,split,depth=phase(t,[(0,0,1,1),(.14,0,1,1),(.30,8,1,0),(.42,58,0,0),(.53,68,0,0),(.66,14,1,0),(.75,0,1,1),(1,0,1,1)])
  h=(240,202+55*depth-dy,0);s=plus(h,(0,-82,0));feet=[(240-59*split,338-dy-12*depth,-18),(240+59*split,338-dy,18)];arms=[]
  for sg in(-1,1):
   sh=shoulder(s,sg*23);ang=math.radians(15+105*(dy/68));e=plus(sh,(46*sin(ang),46*cos(ang),0));w=plus(e,(43*sin(ang),43*cos(ang),0));arms.append((sh,e,w))
  a.body(h,s,leg3set(h,feet,(1,0,0)),arms)
 elif scene=='dbsnatch':
  hx,hy,tilt,heel,bx,by,turn=phase(t,[(0,206,285,65,0,252,333,0),(.10,206,285,65,0,252,333,0),(.25,219,222,45,0,251,256,0),(.36,240,181,0,8,249,175,0),(.46,235,217,8,0,248,62,1),(.62,240,190,0,0,243,22,1),(.73,240,190,0,0,243,22,1),(.85,236,201,8,0,250,165,.1),(1,206,285,65,0,252,333,0)])
  h,s,legs=olysquat(hx,hy,tilt,heel);sh=shoulder(s,19);w=(bx,by,19);d=vn(vsub(w,sh))
  if d>88:w=plus(sh,vmul(vu(vsub(w,sh)),88))
  e=joint3(sh,w,46,43,(0,1 if turn<.5 else -1,1));sh2=shoulder(s,-23);e2=plus(sh2,(-22,40,-6));w2=plus(e2,(-20,37,0));a.body(h,s,legs,[(sh2,e2,w2),(sh,e,w)]);dbrot(a,w,pi/2*(1-turn))
 elif scene=='wallball':
  # Wall target, real release/flight and catch, no floating ball attached to hands during flight.
  q,reach=phase(t,[(0,1,0),(.07,1,0),(.27,0,1),(.41,0,1),(.62,0,1),(.74,0,0),(1,1,0)])
  wx,wy=a.p((407,22,0));a.rect((wx,wy,wx+13,350),STEEL,3);tx,ty=a.p((400,15,0));_,ty2=a.p((400,68,0));a.rect((tx,ty,wx,ty2),'#c25d43',2)
  f=(231,338,0);k=plus(f,(*angle(180-30*q,74),0));h=plus(k,(*angle(180+70*q,77),0));s=plus(h,(*angle(180-18*q,82),0));arms=[]
  for z in(-11,11):
   sh=shoulder(s,z);w=plus(s,(32+40*reach,12-57*reach,-z*.4));e=joint3(sh,w,46,43,(1,1,0));arms.append((sh,e,w))
  grip=m3(arms[0][2],arms[1][2],.5)
  if t<.27 or t>.69:ball=plus(grip,(8,-5,0))
  else:
   u=(t-.27)/.42;ball=(grip[0]+(386-grip[0])*sin(pi*u),grip[1]-44*sin(pi*u),0)
  a.body(h,s,kink_legs(h,k,f),arms);a.disk3(ball,15,'#a86a48')
 elif scene=='cablekick':
  a.tower(a.p((371,50,0))[0],47,lift=19*p);anchor=(371,326,0);h=(247,188,0);s=(268,109,0);arms=twoarms(s,[(339,146,z) for z in(-19,19)],(0,1,0));a.line3([(371,146,0),(339,146,0)],STEEL,6);a.line3([(339,146,-23),(339,146,23)],STEEL,6);legs=[]
  hp=shoulder(h,-17);f=(256,338,-17);legs.append((hp,joint3(hp,f,77,74,(1,0,0)),f));hp=shoulder(h,17);ang=math.radians(-8-47*p);k=plus(hp,(77*sin(ang),77*cos(ang),0));f=plus(k,(74*sin(ang+0.10),74*cos(ang+0.10),0));legs.append((hp,k,f));a.line3([anchor,f],STEEL,2);a.body(h,s,legs,arms);a.disk3(f,6,WEIGHT)
 elif scene=='closepron':
  a.bench3(209,264,260,59);h=(240,244,0);s=(224,163,0);xx=a.p((196,50,0))[0]-85;a.tower(xx,46,lift=20*p);a.line([(xx,53),a.p((240,53,0))],STEEL,7);a.segment((260,253,-34),(260,253,34),9,9,WEIGHT)
  by=81+86*p;arms=[]
  for sg in(-1,1):
   sh=shoulder(s,sg*23);w=(240,by,sg*15);arms.append((sh,joint3(sh,w,46,43,(0,1,sg)),w))
  a.line3([(240,53,0),(240,by,0)],STEEL,2);a.body(h,s,kink_legs(h,(280,277,0),(280,338,0)),arms);a.line3([(240,by,-64),(240,by,64)],STEEL,5)
 elif scene=='singletri':
  sh=shoulder(s,23);e=plus(sh,(0,-46,0));th=math.radians(180-120*p);w=plus(e,(-43*sin(th),43*cos(th),0));sh2=shoulder(s,-23);a.body(h,s,standing(),[(sh2,plus(sh2,(0,46,0)),plus(sh2,(5,89,0))),(sh,e,w)]);a.dumbbell(w,True)
 else:raise ValueError(scene)
 if scene in ('crosscrunch2','bosupush','copenh','dbexternal','rustwist'):return crop(a,(20,42,460,399))
 return crop(a)
def render9(row):
 id,scene,ver,dur,cam,cue=row;stem=id.replace(':','--')+f'-v{ver}';path=ROOT/'media'/(stem+'.mp4');poster=ROOT/'media'/(stem+'.jpg');n=dur*24
 if path.exists() or poster.exists():raise RuntimeError('Version exists: '+stem)
 proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-an','-c:v','libx264','-threads','2','-preset','fast','-crf','23','-pix_fmt','yuv420p','-profile:v','baseline','-level','3.0','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
 for i in range(n):
  im=draw9(scene,i/n)
  if i==(n//2 if scene in ('toetouch','shstretch','copenh') else 0):im.save(poster,quality=84,optimize=True)
  proc.stdin.write(im.tobytes())
 proc.stdin.close()
 if proc.wait():raise RuntimeError(path)
 print(stem,path.stat().st_size,flush=True)
if __name__=='__main__':
 for row in ASSETS9:
  if not sys.argv[1:] or row[1] in sys.argv[1:]:render9(row)
