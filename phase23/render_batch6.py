"""Batch 6 — exact-definition demonstrations, custom overlay and common accessories.
Original procedural rig; no third-party artwork. All prior assets immutable.
"""
from render_batch5 import *
ASSETS6=[
 ('tl:heel-elevated-squat','wedgesquat',1,4,'side oblique','Set heels on wedge, descend with knees forward, stand without lifting heels.'),
 ('tl:single-leg-hip-thrust','slthrust',1,4,'side oblique','Upper back on bench, one foot planted; lift hips level and lower.'),
 ('tl:dumbbell-hip-thrust','dbthrust',1,4,'side oblique','Hold dumbbell across hips; lift through both planted feet.'),
 ('tl:neutral-grip-pull-up','neutralpull',1,4,'three-quarter','Hang from parallel handles with palms facing each other, pull up and lower.'),
 ('tl:negative-pull-up','negativepull',1,6,'side oblique','Step up on box, lower slowly to straight arms, step back up for reset.'),
 ('tl:single-arm-tricep-pushdown','sarope',1,4,'side oblique','Keep one elbow at your side; extend against a high cable and return.'),
 ('tl:ring-row','ringrow',1,4,'side oblique','Hold rings and keep body straight, pull chest toward rings and lower.'),
 ('tl:toes-to-bar','toesbar',1,4,'side oblique','Hang with straight arms, raise feet to bar and lower under control.'),
 ('tl:captains-chair-leg-raise','chairraise',1,4,'three-quarter','Support forearms on pads; raise knees toward chest, then lower without swinging.'),
 ('tl:single-leg-press','slpress',1,4,'side oblique','One foot centered on sled platform; bend and extend knee while pelvis stays seated.'),
 ('tl:barbell-split-squat','barsplit',1,4,'side oblique','Remain in split stance; lower rear knee and rise.'),
 ('tl:pendlay-row','pendlay',1,4,'three-quarter','Torso near parallel; pull from floor toward lower chest, reset bar on floor.'),
 ('tl:assisted-dip','assistdip',1,4,'three-quarter','Use moving assistance support under knees; bend elbows and press.'),
 ('tl:cable-lat-pullover','latpullover',1,4,'side oblique','Face high cable, hinge slightly, sweep attachment to thighs with nearly straight arms.'),
 ('fedb:dumbbell-alternate-bicep-curl','altcurl',1,5,'three-quarter','Curl one dumbbell, lower, then curl the other without swaying.'),
 ('fedb:incline-dumbbell-curl','inclinecurl',1,4,'side oblique','Lean against incline bench, keep upper arms still while curling both dumbbells.'),
 ('fedb:one-arm-dumbbell-preacher-curl','onepreacher',1,4,'three-quarter','One upper arm rests on preacher pad; curl dumbbell and lower.'),
 ('fedb:standing-biceps-cable-curl','cablecurl',1,4,'three-quarter','Face low pulley; curl straight attachment with elbows at sides.'),
 ('fedb:triceps-pushdown-v-bar-attachment','vpush',1,4,'three-quarter','Grip V attachment on high cable; straighten elbows and return.'),
 ('fedb:cable-rope-overhead-triceps-extension','ropeoh',1,4,'side oblique','Face away from low pulley; keep upper arms overhead and extend elbows.'),
 ('fedb:standing-calf-raises','machcalf',1,4,'side oblique','Shoulders under lever pads; balls of feet stay on platform as heels rise.'),
 ('fedb:butterfly','pecdeck',1,4,'front oblique','Sit against machine pad; bring the handles together and return.'),
 ('fedb:dumbbell-incline-row','inclinerow',1,4,'three-quarter','Chest supported on incline pad; row both dumbbells toward ribs.'),
 ('fedb:dumbbell-lunges','dblunge',1,5,'side oblique','Step forward, lower both knees, drive back to start.'),
]
def leg3set(h,feet,pole=(1,0,0)):
 out=[]
 for z,f in zip((-17,17),feet):
  hp=shoulder(h,z);out.append((hp,joint3(hp,f,77,74,pole),f))
 return out
def twoarms(s,ws,pole=(1,1,0)):
 return [(shoulder(s,z),joint3(shoulder(s,z),w,46,43,pole),w) for z,w in zip((-21,21),ws)]
def rotating_db(a,w,q):
 c=a.p(w);u=(sin(q*pi/2),cos(q*pi/2));v=rot(u);a.line([add(c,mul(u,-13)),add(c,mul(u,13))],STEEL,5)
 for sg in(-1,1):
  center=add(c,mul(u,sg*12));a.poly([add(add(center,mul(u,m)),mul(v,n)) for m,n in [(-5,-9),(-5,9),(5,9),(5,-9)]],WEIGHT)
def draw6(scene,t):
 p=pulse(t);cam=25
 if scene in ('neutralpull','chairraise','pendlay','assistdip','altcurl','onepreacher','cablecurl','vpush','inclinerow'):cam=46
 if scene=='pecdeck':cam=76
 a=FitRig(cam,.88 if scene in ('toesbar','negativepull','neutralpull','chairraise') else .98);a.shadow();h=(240,190,0);s=(240,108,0)
 if scene=='wedgesquat':
  # Same fixed ankle position; heel wedge beneath shoe, not a flat floor squat.
  f=(240,327,0);k=plus(f,(*angle(180-38*p,74),0));h=plus(k,(*angle(180+72*p,77),0));s=plus(h,(*angle(180-18*p,82),0))
  for z in(-20,20):
   points=[a.p((229,348,z)),a.p((273,348,z)),a.p((229,335,z))]
   a.poly(points,'#c25d43')
  arms=[(shoulder(s,z),plus(s,(19,20,z)),plus(s,(-5,-4,z))) for z in(-26,26)]
  a.body(h,s,None,arms)
  for j,z in enumerate((-19,19)):a.leg3(shoulder(h,z),shoulder(k,z),shoulder(f,z),j==0,toe=(260,339,z))
  a.bar(s[0]-5,s[1]-5,156,23)
 elif scene in ('slthrust','dbthrust'):
  a.bench3(270,358,268,64);s=(288,254,0);ang=math.radians(43-41*p);h=(s[0]-81*cos(ang),s[1]+81*sin(ang),0)
  f=(151,338,20);k=joint3(shoulder(h,20),f,77,74,(0,-1,0))
  if scene=='slthrust':
   # non-working thigh lifted, foot clear of ground; hips remain level.
   fk=plus(h,(-34,-68,-20));ff=plus(fk,(-70,22,0));legs=[(shoulder(h,-20),fk,ff),(shoulder(h,20),k,f)]
   arms=[(shoulder(s,z),plus(s,(-22,20,z)),plus(s,(-8,-10,-z))) for z in(-17,17)]
  else:
   legs=leg3set(h,[(151,338,-17),(151,338,17)],(0,-1,0))
   arms=[(shoulder(s,z),plus(s,(-36,13,z)),plus(h,(0,-12,z))) for z in(-17,17)]
  a.body(h,s,legs,arms,head=(316,251,0))
  if scene=='dbthrust':
   # One transverse dumbbell held across padded hip crease.
   a.line3([plus(h,(0,-12,-29)),plus(h,(0,-12,29))],STEEL,7)
   for z in(-27,27):a.disk3(plus(h,(0,-12,z)),13,WEIGHT)
 elif scene in ('neutralpull','negativepull','toesbar'):
  ybar=13 if scene=='toesbar' else 55
  for z in(-112,112):a.line3([(240,ybar,z),(240,350,z)],STEEL,7)
  a.line3([(240,ybar,-112),(240,ybar,112)],WEIGHT,7)
  if scene=='neutralpull':
   for z in(-32,32):
    a.line3([(217,ybar,z),(268,ybar,z)],WEIGHT,7);a.line3([(217,ybar,z),(217,ybar-14,z)],STEEL,5)
   sy=137-76*p;s=(242,sy,0);h=plus(s,(0,82,0));ws=[(247,ybar,z) for z in(-32,32)]
   legs=[(shoulder(h,z),plus(h,(29,70,z)),plus(h,(-11,103,z))) for z in(-17,17)]
   a.body(h,s,legs,twoarms(s,ws,(0,1,0)))
  elif scene=='negativepull':
   # A box behind the bar; eccentric occupies 3+ seconds, step-assisted reset.
   xx,yy=a.p((131,260,0));xx2,yy2=a.p((213,350,0));a.rect((xx,yy,xx2,yy2),'#526872',4);a.rect((xx,yy,xx2,yy+5),'#82969b',2)
   sy,fx,fy,rx,ry=phase(t,[(0,65,180,248,180,248),(.10,65,180,248,180,248),(.18,78,229,238,229,238),(.68,137,240,338,240,338),(.73,137,240,245,240,338),(.79,137,186,248,240,338),(.87,91,186,248,231,245),(.96,65,180,248,180,248),(1,65,180,248,180,248)])
   s=(240,sy,0);h=plus(s,(0,82,0));ws=[(240,ybar,z) for z in(-37,37)]
   a.body(h,s,leg3set(h,[(rx,ry,-17),(fx,fy,17)]),twoarms(s,ws,(1,1,0)))
  else:
   # Strict pike: shoulder stays an arm-length below the fixed bar, torso tilts back.
   s=(240-37*p,99-8*p,0);h=plus(s,(*angle(-25*p,82),0))
   # At peak the pike brings toes to the bar; keep leg links fixed throughout.
   th=math.radians(0+155*p);k=plus(h,(77*sin(th),77*cos(th),0));f=plus(k,(74*sin(th),74*cos(th),0))
   arms=twoarms(s,[(240,ybar,z) for z in(-32,32)],(1,0,0));a.body(h,s,None,arms)
   for j,z in enumerate((-19,19)):
    vec=m3((1,0,0),vu(vsub((240,ybar,0),f)),p);toe=plus(shoulder(f,z),vmul(vu(vec),22));a.leg3(shoulder(h,z),shoulder(k,z),shoulder(f,z),j==0,toe=toe)
 elif scene=='sarope':
  anchor=(370,53,20);a.tower(a.p(anchor)[0],45,lift=18*p)
  sh=shoulder(s,21);e=plus(sh,(0,46,0));w=plus(e,(*angle(145*(1-p),43),0))
  a.line3([anchor,w],STEEL,2);a.body(h,s,standing(),[(shoulder(s,-21),plus(s,(0,46,-21)),plus(s,(0,89,-21))),(sh,e,w)]);a.disk3(w,6,WEIGHT)
 elif scene=='ringrow':
  foot=(117,338,0);th=math.radians(18+17*p);k=plus(foot,(74*cos(th),-74*sin(th),0));h=plus(k,(77*cos(th),-77*sin(th),0));s=plus(h,(82*cos(th),-82*sin(th),0))
  ws=[(300-8*p,188+4*p,z) for z in(-24,24)]
  a.line3([(292,43,-65),(292,43,65)],WEIGHT,7)
  for z,w in zip((-24,24),ws):
   a.line3([(292,43,z),plus(w,(0,-12,0))],STEEL,4)
   r=a.p(w);a.ellipse((r[0]-8,r[1]-10,r[0]+8,r[1]+10),'#5f727a');a.ellipse((r[0]-4,r[1]-6,r[0]+4,r[1]+6),BG)
  a.body(h,s,kink_legs(h,k,foot),twoarms(s,ws,(-1,1,0)))
 elif scene=='chairraise':
  # Supported forearms and back pad distinct from hanging leg raise.
  h=(241,179,0);s=(232,97,0)
  a.segment((216,105,0),(216,208,0),12,12,WEIGHT)
  for z in(-43,43):
   a.line3([(218,125,z),(286,125,z)],WEIGHT,13);a.line3([(281,128,z),(281,350,z)],STEEL,7);a.line3([(286,125,z),(286,101,z)],STEEL,7)
  arms=[(shoulder(s,z*.5),(245,126,z),(285,120,z)) for z in(-43,43)]
  h=plus(h,(4*p,-13*p,0));legs=[]
  for z in(-17,17):
   hip=shoulder(h,z);k=plus(hip,(*angle(110*p,77),0));f=plus(k,(*angle(-5+10*p,74),0));legs.append((hip,k,f))
  a.body(h,s,legs,arms)
 elif scene=='slpress':
  a.line([(179,331),(409,103)],STEEL,8);a.line([(199,342),(429,114)],STEEL,5)
  a.segment((126,297,0),(95,220,0),10,10,WEIGHT);a.bench3(123,191,306,58);h=(155,287,0);s=(123,211,0)
  foot=(223+44*p,241-44*p,0);hip=shoulder(h,17)
  k=joint3(hip,foot,77,74,(0,-1,0));other=(186,338,-26);rk=joint3(shoulder(h,-17),other,77,74,(1,0,0))
  a.line3([plus(foot,(-25,-25,-35)),plus(foot,(25,25,-35))],WEIGHT,13);a.line3([plus(foot,(-25,-25,35)),plus(foot,(25,25,35))],WEIGHT,13)
  a.line3([plus(foot,(-23,-23,-35)),plus(foot,(-23,-23,35)),plus(foot,(23,23,35)),plus(foot,(23,23,-35)),plus(foot,(-23,-23,-35))],STEEL,6)
  a.plate(a.p(plus(foot,(41,38,0))),23);a.body(h,s,[(shoulder(h,-17),rk,other),(hip,k,foot)],[(shoulder(s,z),(140,254,z),(163,288,z)) for z in(-17,17)])
 elif scene in ('barsplit','dblunge'):
  if scene=='barsplit':
   fx,rx=295,170;hx=236-4*p;hy=205+54*p
  else:
   step,depth,footlift=phase(t,[(0,0,0,0),(.10,.45,0,20),(.22,1,0,0),(.45,1,1,0),(.55,1,1,0),(.76,1,0,0),(.87,.5,0,20),(.96,0,0,0),(1,0,0,0)])
   fx=205+112*step;rx=205;hx=205+50*step;hy=190+14*step+54*depth
  h=(hx,hy,0);s=plus(h,(10*p,-82,0));feet=[(rx,338 if scene=='barsplit' else 338-12*depth,-17),(fx,338 if scene=='barsplit' else 338-footlift,17)]
  legs=leg3set(h,feet,(1,0,0))
  if scene=='barsplit':arms=[(shoulder(s,z),plus(s,(20,18,z)),plus(s,(-6,-5,z))) for z in(-26,26)]
  else:arms=[(shoulder(s,z),plus(s,(0,46,z)),plus(s,(0,89,z))) for z in(-21,21)]
  a.body(h,s,None,arms)
  for j,(hip,k,f) in enumerate(legs):a.leg3(hip,k,f,j==0,toe=(f[0]+22,341,f[2]) if j==0 else None)
  if scene=='barsplit':a.bar(s[0]-6,s[1]-5,153,23)
  else:
   for ar in arms:a.dumbbell(ar[2])
 elif scene=='pendlay':
  # Floor start and end; horizontal torso anchors. Bar diameter constant.
  h=(200,230,0);s=(281,219,0);f=(240,338,0);k=joint3(h,f,77,74,(1,0,0))
  y=308-78*p;x=281-12*p;ws=[(x,y,z) for z in(-29,29)];arms=twoarms(s,ws,(-1,-.2,0))
  a.body(h,s,kink_legs(h,k,f),arms);a.bar(x,y,168,42)
 elif scene=='assistdip':
  for z in(-42,42):
   a.line3([(180,166,z),(315,166,z)],WEIGHT,7);a.line3([(185,166,z),(185,350,z)],STEEL,8);a.line3([(310,166,z),(310,350,z)],STEEL,8)
  a.tower(130,64,lift=16*(1-p))
  s=(248+7*p,81+54*p,0);h=plus(s,(0,82,0));kn=(254,h[1]+65,0);ft=(214,h[1]+78,0)
  pad=(kn[0],kn[1]+11,0)
  a.line3([(180,pad[1],0),pad],STEEL,8);a.line3([plus(pad,(-17,0,-28)),plus(pad,(17,0,-28)),plus(pad,(17,0,28)),plus(pad,(-17,0,28)),plus(pad,(-17,0,-28))],WEIGHT,11)
  a.body(h,s,kink_legs(h,kn,ft),twoarms(s,[(249,166,z) for z in(-42,42)],(-1,0,0)))
 elif scene=='latpullover':
  anchor=(377,54,0);a.tower(a.p(anchor)[0],45,lift=24*p);h=(224,190,0);s=(244,111,0)
  ang=math.radians(148-139*p);arms=[]
  for z in(-22,22):
   sh=shoulder(s,z);e=plus(sh,(46*sin(ang),46*cos(ang),0));w=plus(e,(43*sin(ang-.06),43*cos(ang-.06),0));arms.append((sh,e,w))
  target=arms[1][2];a.line3([anchor,(target[0],target[1],0)],STEEL,2);a.body(h,s,standing(h,s),arms);a.bar(target[0],target[1],91,4)
 elif scene in ('altcurl','inclinecurl','onepreacher','cablecurl'):
  if scene=='inclinecurl':
   a.bench3(158,228,259,58);a.segment((207,258,0),(148,155,0),10,10,WEIGHT);support(a,182,216)
   h=(210,241,0);s=(169,170,0);legs=kink_legs(h,(264,277,0),(266,338,0))
  elif scene=='onepreacher':
   a.bench3(135,200,252,53);support(a,275,222);a.segment((228,174,0),(284,229,0),11,11,WEIGHT)
   h=(183,235,0);s=(208,157,0);legs=kink_legs(h,(223,276,0),(229,338,0))
  else:legs=standing()
  arms=[]
  for sg in(-1,1):
   z=sg*21;sh=shoulder(s,z)
   if scene=='altcurl':
    off=(t*2+(.0 if sg>0 else 1))%2;q=pulse(off) if off<1 else 0
   else:q=p
   e=plus(sh,(0,46,0))
   if scene=='inclinecurl':e=plus(sh,(4,46,0))
   if scene=='onepreacher' and sg>0:e=(247,194,z)
   if scene=='onepreacher' and sg<0:
    arms.append((sh,plus(sh,(8,46,0)),plus(sh,(35,76,0))));continue
   w=plus(e,(*angle((46 if scene=='onepreacher' else 4)+(115 if scene=='onepreacher' else 151)*q,43),0));arms.append((sh,e,w))
  if scene=='cablecurl':
   anchor=(368,305,0);a.tower(a.p(anchor)[0],55,lift=16*p);a.line3([anchor,(arms[1][2][0],arms[1][2][1],0)],STEEL,2)
  a.body(h,s,legs,arms)
  if scene=='cablecurl':a.bar(arms[1][2][0],arms[1][2][1],84,4)
  else:
   for i,ar in enumerate(arms):
    if scene=='altcurl':
     off=(t*2+(.0 if i==1 else 1))%2;rotating_db(a,ar[2],pulse(off) if off<1 else 0)
    elif scene!='onepreacher' or i==1:a.dumbbell(ar[2],True)
 elif scene in ('vpush','ropeoh'):
  anchor=(372,52,0) if scene=='vpush' else (116,304,0);a.tower(a.p(anchor)[0],46,lift=17*p);arms=[]
  for z in(-20,20):
   sh=shoulder(s,z)
   if scene=='vpush':e=plus(sh,(0,46,0));w=plus(e,(*angle(145*(1-p),43),-z*.35))
   else:e=plus(sh,(0,-46,0));w=plus(e,(*angle(-42-138*p,43),0))
   arms.append((sh,e,w))
  target=arms[1][2];center=(target[0],target[1]-12,0);a.line3([anchor,center],STEEL,2);a.body(h,s,standing(),arms)
  if scene=='vpush':a.line3([arms[0][2],center,arms[1][2]],WEIGHT,6)
  else:
   for ar in arms:a.line3([center,ar[2]],'#5f5148',5);a.disk3(ar[2],5,WEIGHT)
 elif scene=='machcalf':
  lift=17*p;f=(244,333-lift,0);k=plus(f,(0,-74,0));h=plus(k,(0,-77,0));s=plus(h,(0,-82,0))
  for z in(-36,36):
   a.line3([(219,51,z),(219,350,z)],STEEL,7);a.line3([(219,51,z),(285,51,z)],STEEL,7)
   a.line3([(219,s[1]-10,z),(258,s[1]-10,z)],WEIGHT,13);a.line3([(219,s[1]+15,z),(264,s[1]+25,z)],STEEL,6)
  a.plate(a.p((219,s[1]+8,0)),20);a.rect((a.p((264,339,0))[0],339,a.p((302,350,0))[0],350),WEIGHT,2)
  arms=[(shoulder(s,z),plus(s,(25,38,z)),plus(s,(23,25,z))) for z in(-18,18)]
  a.body(h,s,None,arms)
  for j,z in enumerate((-17,17)):a.leg3(shoulder(h,z),shoulder(k,z),shoulder(f,z),j==0,toe=(270,333,z))
 elif scene=='pecdeck':
  a.bench3(190,259,259,65);a.segment((190,251,0),(190,151,0),11,11,WEIGHT)
  h=(225,242,0);s=(225,160,0);legs=[(shoulder(h,z),(275,277,z),(275,338,z)) for z in(-23,23)]
  arms=[]
  for sg in(-1,1):
   sh=shoulder(s,sg*23);theta=math.radians(85-85*p);w=(225+82*cos(theta),160,sg*(7+97*sin(theta)));e=joint3(sh,w,46,43,(0,-.1,sg));arms.append((sh,e,w))
   pivot=(211,156,sg*52);a.line3([pivot,plus(w,(0,-23,0)),w],STEEL,8);a.line3([pivot,(211,350,sg*52)],STEEL,6)
  a.body(h,s,legs,arms)
  for ar in arms:a.disk3(ar[2],6,WEIGHT)
 elif scene=='inclinerow':
  a.bench3(143,212,269,56);a.segment((204,264,0),(282,179,0),11,11,WEIGHT);support(a,265,213);h=(209,248,0);s=(265,188,0);legs=kink_legs(h,(171,283,0),(169,338,0))
  arms=[]
  for z in(-21,21):
   sh=shoulder(s,z);e=m3(plus(sh,(0,46,0)),plus(sh,(-39,14,0)),p);w=plus(e,(*angle(12+18*p,43),0));arms.append((sh,e,w))
  a.body(h,s,legs,arms)
  for ar in arms:a.dumbbell(ar[2],True)
 else:raise ValueError(scene)
 if scene=='ringrow':return crop(a,(25,10,455,395))
 if scene in ('slthrust','dbthrust','slpress'):return crop(a,(25,59,455,395))
 return crop(a)
def render6(row):
 id,scene,ver,dur,cam,cue=row;stem=id.replace(':','--')+f'-v{ver}';path=ROOT/'media'/(stem+'.mp4');poster=ROOT/'media'/(stem+'.jpg');n=dur*24
 if path.exists() or poster.exists():raise RuntimeError('Version exists: '+stem)
 proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-an','-c:v','libx264','-threads','2','-preset','fast','-crf','23','-pix_fmt','yuv420p','-profile:v','baseline','-level','3.0','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
 for i in range(n):
  im=draw6(scene,i/n)
  if i==0:im.save(poster,quality=84,optimize=True)
  proc.stdin.write(im.tobytes())
 proc.stdin.close()
 if proc.wait():raise RuntimeError(path)
 print(stem,path.stat().st_size,flush=True)
if __name__=='__main__':
 for row in ASSETS6:
  if not sys.argv[1:] or row[1] in sys.argv[1:]:render6(row)
