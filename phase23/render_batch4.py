"""Fourth production batch, original motion curves and exercise-specific equipment.
Preserve all previous versioned media. Python/Pillow/ffmpeg, no external art.
"""
from render_batch3 import *
ASSETS4=[
 ('fedb:preacher-curl','preacher2',2,4,'three-quarter','Brace upper arms on preacher pad; curl the EZ bar and lower slowly.'),
 ('fedb:seated-leg-curl','seatedcurl2',2,4,'side','Fix thighs under lap restraint; curl the lower-leg roller down and back.'),
 ('fedb:hack-squat','hack2',2,4,'side','Keep back and shoulders against the moving sled; feet stay on the platform.'),
 ('fedb:dumbbell-step-ups','stepup2',2,6,'side','Place leading foot fully on the box; step up, step down with the trailing leg first.'),
 ('fedb:front-box-jump','boxjump2',2,6,'side','Jump onto the box, absorb with bent knees, stand, then step down one foot at a time.'),
 ('fedb:single-leg-glute-bridge','slbridge2',2,4,'side oblique','Bring one knee toward chest; lift hips through the planted heel.'),
 ('tl:clamshells','clam2',2,4,'three-quarter','Keep hips stacked and feet touching, open the top knee without rolling back.'),
 ('tl:cossack-squat','cossack2',2,5,'front oblique','Shift into one leg, keep the other leg extended and return through center.'),
 ('fedb:barbell-curl','barcurl',1,4,'three-quarter','Keep upper arms still and curl the bar upward, then lower.'),
 ('fedb:barbell-shoulder-press','seatbarpress',1,4,'three-quarter','Sit against a backrest; press the bar above shoulders and lower to the front.'),
 ('fedb:bent-over-two-dumbbell-row','twodbrow',1,4,'three-quarter','Hold the hip hinge; draw both dumbbells toward your ribs.'),
 ('fedb:tricep-dumbbell-kickback','kickback',1,4,'three-quarter','Keep upper arms aligned with the torso; straighten elbows behind you.'),
 ('fedb:seated-side-lateral-raise','seatlateral',1,4,'front','Sit tall; raise both dumbbells laterally to shoulder height.'),
 ('fedb:lateral-raise-with-bands','bandlateral',1,4,'front','Stand on band, raise handles outward and return under tension.'),
 ('fedb:single-leg-leg-extension','sllegext',1,4,'side oblique','With knee aligned to pivot, extend one leg against the shin roller.'),
 ('fedb:thigh-abductor','abductor',1,4,'front oblique','Press outer thighs outward against machine pads; return under control.'),
 ('fedb:thigh-adductor','adductor',1,4,'front oblique','Press inner thighs together against machine pads; return under control.'),
 ('fedb:inverted-row','invrow',1,4,'side oblique','Hang under fixed bar with heels grounded; pull chest toward bar.'),
 ('fedb:glute-kickback','glutekick',1,4,'side','From hands and knees lift one bent leg until thigh aligns with torso.'),
 ('fedb:90-90-hamstring','ham90',1,4,'side','Lie on back, hold raised thigh still and straighten knee toward ceiling.'),
 ('fedb:jerk-dip-squat','jerkdip',1,3,'three-quarter','Bar stays on front shoulders; dip vertically through knees and drive tall.'),
 ('tl:reverse-nordic-curl','revnordic',1,4,'side','Kneel tall and lean back as a straight line from knees to shoulders; return.'),
 ('tl:banded-terminal-knee-extension','tke',1,4,'side','Band pulls behind knee toward anchor; straighten knee without shifting foot.'),
 ('tl:standing-cable-row','standrow',1,4,'three-quarter','Face low-mid pulley, hold torso steady and pull handles toward ribs.'),
]
def constarm(s,w,z,side=1):return (shoulder(s,z),arm_ik2(shoulder(s,z),w,46,43,side),w)
def sidefeet(a,h,s,k,f,arms):a.body(h,s,kink_legs(h,k,f),arms)
def support(a,x,y):a.rect((x-5,y,x+5,350),STEEL,2);a.rect((x-20,344,x+20,350),STEEL,2)
def step_pose(t,boxjump=False):
 # x/y ankle waypoints clear the leading edge before crossing it. Distinct trailing foot path.
 if not boxjump:
  keys=[(0,205,338,177,338,195,190),(.12,210,265,177,338,195,190),(.23,294,278,177,338,211,189),(.36,294,278,201,265,267,146),(.46,294,278,326,278,309,130),(.55,294,278,326,278,309,130),(.66,294,278,232,245,275,157),(.77,294,278,185,338,211,190),(.87,223,251,185,338,198,191),(.96,205,338,177,338,195,190),(1,205,338,177,338,195,190)]
 else:
  keys=[(0,205,338,187,338,196,190),(.14,205,338,187,338,174,235),(.20,205,332,187,332,196,181),(.28,257,225,239,225,248,112),(.36,312,278,290,278,280,157),(.45,312,278,290,278,301,130),(.55,312,278,290,278,301,130),(.65,312,278,232,235,279,157),(.78,312,278,185,338,223,190),(.88,226,246,185,338,210,191),(.97,205,338,187,338,196,190),(1,205,338,187,338,196,190)]
 return phase(t,keys)
def draw4(scene,t):
 p=pulse(t);cam=46 if scene in ('preacher2','barcurl','seatbarpress','twodbrow','kickback','jerkdip','standrow') else 0
 if scene in ('slbridge2','sllegext','invrow'):cam=25
 if scene=='clam2':cam=52
 if scene in ('abductor','adductor','cossack2'):cam=78
 if scene in ('seatlateral','bandlateral'):cam=90
 a=Rig(cam);a.shadow();h=(240,190,0);s=(240,108,0)
 if scene=='preacher2':
  # FEDB original instruction explicitly calls for EZ bar; catalog equipment is broad 'barbell'.
  a.bench3(135,200,252,53);support(a,275,222);a.segment((228,174,0),(284,229,0),11,11,WEIGHT)
  h=(183,235,0);s=(208,157,0);legs=kink_legs(h,(223,276,0),(229,338,0));arms=[]
  for z in(-19,19):
   sh=shoulder(s,z);e=(247,194,z);v=angle(46+115*p,43);w=plus(e,(*v,0));arms.append((sh,e,w))
  a.body(h,s,legs,arms);ezbar(a,arms[1][2][0],arms[1][2][1],112)
 elif scene in ('seatedcurl2','sllegext'):
  a.rect((125,144,144,246),WEIGHT,4);a.bench3(139,242,247,65);support(a,235,254)
  h=(166,232,0);s=(148,152,0);k=(240,238,0)
  arms=[(shoulder(s,z),(183,192,z),(211,235,z)) for z in(-17,17)]
  a.line3([(158,238,-34),(213,238,-34)],STEEL,6);a.line3([(158,238,34),(213,238,34)],STEEL,6)
  if scene=='seatedcurl2':
   a.line([(217,254),(217,216),(246,216)],STEEL,7);a.rect((204,213,245,226),WEIGHT,5)
   f2=add(k[:2],angle(90-157*p,74));f=(*f2,0);a.line([k[:2],f2],STEEL,7);a.disk(k[:2],8,'#a0b5bb')
   a.body(h,s,kink_legs(h,k,f),arms);u=unit(sub(f2,k[:2]));v=rot(u);roll=add(mix(k[:2],f2,.86),mul(v,11));a.disk(roll,11,WEIGHT);a.disk(roll,5,STEEL)
  else:
   f2=add(k[:2],angle(0+88*p,74));f=(*f2,19)
   far=(shoulder(h,-19),shoulder(k,-19),(240,312,-19))
   a.line3([shoulder(k,19),f],STEEL,6);a.body(h,s,[far,(shoulder(h,19),shoulder(k,19),f)],arms)
   u=unit(sub(f2,k[:2]));v=rot(u);roll=add(mix(k[:2],f2,.84),mul(v,-10));a.disk(a.p((*roll,19)),11,WEIGHT);a.disk3((*roll,19),4,STEEL)
 elif scene=='hack2':
  # Rails, back pad and shoulder block travel along a single axis. Feet supported on fixed ramp.
  a.line([(114,334),(290,70)],STEEL,9);a.line([(137,340),(313,76)],STEEL,5)
  f=(293,322,0);h=(244-48*p,185+72*p,0);s=plus(h,(-43,-70,0));k=ik(h[:2],f[:2],77,74,-1)
  a.poly([(264,344),(318,300),(329,309),(275,353)],WEIGHT)
  a.segment(plus(h,(-15,8,0)),plus(s,(-15,-5,0)),13,13,WEIGHT)
  a.line3([plus(s,(-14,-15,-32)),plus(s,(18,-9,-32))],WEIGHT,14);a.line3([plus(s,(-14,-15,32)),plus(s,(18,-9,32))],WEIGHT,14)
  a.plate((h[0]-36,h[1]+2),22);a.line3([plus(s,(10,20,-29)),plus(s,(20,8,-29))],STEEL,7);a.line3([plus(s,(10,20,29)),plus(s,(20,8,29))],STEEL,7)
  a.body(h,s,kink_legs(h,(*k,0),f),[(shoulder(s,z),plus(s,(23,37,z)),plus(s,(20,8,z))) for z in(-19,19)])
 elif scene in ('stepup2','boxjump2'):
  a.rect((280,290,387,350),'#526872',4);a.rect((280,290,387,297),'#82969b',2)
  fx,fy,rx,ry,hx,hy=step_pose(t,scene=='boxjump2');h=(hx,hy,0);s=plus(h,(10 if hy>210 else 0,-82,0));legs=[]
  for z,f in [(-14,(rx,ry,-14)),(14,(fx,fy,14))]:
   k=ik(h[:2],f[:2],77,74,-1);legs.append((shoulder(h,z),(*k,z),f))
  if scene=='stepup2':arms=[(shoulder(s,z),plus(s,(0,46,z)),plus(s,(0,89,z))) for z in(-19,19)]
  else:
   ang,=phase(t,[(0,0),(.14,-28),(.28,124),(.36,60),(.45,0),(1,0)])
   arms=[(shoulder(s,z),plus(s,(*angle(ang,46),z)),plus(s,(*angle(ang,89),z))) for z in(-19,19)]
  a.body(h,s,legs,arms)
  if scene=='stepup2':
   for ar in arms:a.dumbbell(ar[2])
 elif scene=='slbridge2':
  a.mat(75,377);s=(286,329,0);ang=(2+32*p)*pi/180;h=(s[0]-81*cos(ang),s[1]-81*sin(ang),0);f=(144,338,19)
  k=ik(h[:2],f[:2],77,74,-1)
  if k[1]>h[1]:k=ik(h[:2],f[:2],77,74,1)
  # Free thigh folds toward chest in depth distinct from the planted shin; arms on mat.
  fk=plus(h,(39,-65,-20));ff=plus(fk,(-70,-20,0))
  a.body(h,s,[(shoulder(h,-18),fk,ff),(shoulder(h,19),(*k,19),f)],[(shoulder(s,z),plus(s,(-43,7,z)),plus(s,(-86,7,z))) for z in(-20,20)],head=(315,327,0))
 elif scene=='clam2':
  a.mat(86,368,48);h=(203,325,0);s=(284,325,0);foot=(131,336,0);k0=(158,283,-13);k1=(158,283-13*p,13+56*p)
  a.body(h,s,[(shoulder(h,-12),k0,foot),(shoulder(h,12),k1,foot)],[(shoulder(s,-12),(306,335,-12),(330,335,-12)),(shoulder(s,12),(270,337,12),(231,326,12))],head=(313,322,0))
 elif scene=='cossack2':
  q,sg=phase(t,[(0,0,1),(.25,1,1),(.45,0,1),(.55,0,-1),(.78,1,-1),(1,0,-1)])
  h=(240,190+46*q,sg*57*q);s=plus(h,(13*q,-82,0));legs=[]
  for side in(-1,1):
   f=(240,338,side*88);hip=shoulder(h,side*14)
   # sagittal component of bend visible as knee advances; extended side stays almost straight.
   kz,ky=ik((hip[2],hip[1]),(f[2],f[1]),77,74,side if side*sg>0 else -side)
   k=(240+24*q*(side*sg>0),ky,kz);legs.append((hip,k,f))
  a.body(h,s,None,[(shoulder(s,z),plus(s,(26,31,z)),plus(s,(53,20,z))) for z in(-19,19)])
  for i,(hh,k,f) in enumerate(legs):
   side=(-1,1)[i];toe=plus(f,(10,3,side*15));a.leg3(hh,k,f,i==0,toe=toe)
 elif scene=='barcurl':
  arms=[]
  for z in(-22,22):
   sh=shoulder(s,z);e=plus(sh,(0,46,0));w=plus(e,(*angle(4+151*p,43),0));arms.append((sh,e,w))
  a.body(h,s,standing(),arms);a.bar(arms[1][2][0],arms[1][2][1],137,16)
 elif scene=='seatbarpress':
  a.bench3(177,263,257,60);a.segment((179,251,0),(189,151,0),9,9,WEIGHT);support(a,192,260)
  h=(210,241,0);s=(214,159,0);legs=kink_legs(h,(265,276,0),(269,338,0));arms=[]
  for z in(-42,42):
   sh=shoulder(s,z*.55);w=(226-8*p,153-78*p,z)
   # elbows under the bar at bottom, extend in upper reach.
   e=m3((225,197,z),(215,116,z),p);arms.append((sh,e,w))
  a.body(h,s,legs,arms);a.bar(226-8*p,153-78*p,168,21)
 elif scene in ('twodbrow','kickback'):
  h=(189,195,0);s=(267,170,0);legs=kink_legs(h,(226,266,0),(220,338,0));arms=[]
  for z in(-21,21):
   sh=shoulder(s,z)
   if scene=='twodbrow':e=m3(plus(sh,(0,46,0)),plus(sh,(-43,12,0)),p);w=plus(e,(*angle(-2+24*p,43),0))
   else:e=plus(sh,(-44,12,0));w=plus(e,(*angle(-8-80*p,43),0))
   arms.append((sh,e,w))
  a.body(h,s,legs,arms)
  for ar in arms:a.dumbbell(ar[2],True)
 elif scene in ('seatlateral','bandlateral'):
  if scene=='seatlateral':
   a.bench3(205,260,258,75);h=(240,241,0);s=(240,159,0)
   legs=[(shoulder(h,z),(284,276,z),(284,338,z)) for z in(-24,24)]
  else:legs=standing()
  arms=[];ang=(4+83*p)*pi/180
  for sg in(-1,1):
   sh=shoulder(s,sg*23);e=plus(sh,(0,46*cos(ang),sg*46*sin(ang)));w=plus(e,(4,43*cos(ang-.10),sg*43*sin(ang-.10)));arms.append((sh,e,w))
   if scene=='bandlateral':a.line3([(240,345,sg*20),w],'#c25d43',5)
  a.body(h,s,legs,arms)
  for ar in arms:
   if scene=='seatlateral':a.dumbbell(ar[2],True)
   else:a.disk3(ar[2],5,WEIGHT)
  if scene=='bandlateral':a.line3([(240,345,-20),(240,345,20)],'#c25d43',5)
 elif scene in ('abductor','adductor'):
  a.bench3(190,255,260,65);a.segment((185,252,0),(192,153,0),10,10,WEIGHT)
  h=(225,242,0);s=(225,160,0);legs=[];ang=(9+45*(p if scene=='abductor' else 1-p))*pi/180
  arms=[(shoulder(s,z),(239,204,z),(236,244,z)) for z in(-21,21)]
  for sg in(-1,1):
   hip=shoulder(h,sg*14);k=plus(hip,(77*cos(ang),0,sg*77*sin(ang)));f=plus(k,(0,74,0));legs.append((hip,k,f))
   pad=plus(k,(0,-4,sg*(12 if scene=='abductor' else -12)))
   a.line3([(225,266,sg*12),plus(pad,(0,18,0)),pad],STEEL,7)
  a.body(h,s,legs,arms)
  for sg,leg in zip((-1,1),legs):
   pad=plus(leg[1],(0,-8,sg*(13 if scene=='abductor' else -13)))
   a.segment(plus(pad,(-12,-5,0)),plus(pad,(9,9,0)),9,9,WEIGHT)
 elif scene=='invrow':
  for z in(-70,70):a.line3([(305,193,z),(305,350,z)],STEEL,8)
  a.line3([(305,193,-70),(305,193,70)],WEIGHT,7)
  foot=(126,338,0);ang=(18+16*p)*pi/180
  k=plus(foot,(74*cos(ang),-74*sin(ang),0));h=plus(k,(77*cos(ang),-77*sin(ang),0));s=plus(h,(82*cos(ang),-82*sin(ang),0))
  arms=[constarm(s,(305,193,z),z,-1) for z in(-27,27)]
  a.body(h,s,kink_legs(h,k,foot),arms)
 elif scene in ('glutekick','ham90'):
  if scene=='glutekick':
   a.mat(92,386);h=(187,256,0);s=(269,256,0);k=(187,333,0);f=(113,333,0)
   th=(0-90*p)*pi/180;near_k=plus(h,(77*sin(th),77*cos(th),18));near_f=plus(near_k,(-74*cos(th),74*sin(th),0))
   arms=[(shoulder(s,z),(270,298,z),(275,341,z)) for z in(-18,18)]
   a.body(h,s,[(shoulder(h,-18),shoulder(k,-18),shoulder(f,-18)),(shoulder(h,18),near_k,near_f)],arms)
  else:
   a.mat(75,380);h=(225,329,0);s=(307,329,0);k=(225,252,0)
   f=plus(k,(*angle(-90-89*p,74),0));arms=[(shoulder(s,z),(274,303,z),(232,260,z)) for z in(-16,16)]
   a.body(h,s,[(shoulder(h,-12),(148,330,-12),(74,330,-12)),(shoulder(h,12),shoulder(k,12),shoulder(f,12))],arms,head=(338,327,0))
 elif scene=='jerkdip':
  f=(240,338,0);k=plus(f,(*angle(180-25*p,74),0));hy=k[1]-sqrt(max(0,77**2-(k[0]-240)**2));h=(240,hy,0);s=plus(h,(0,-82,0));arms=[]
  for z in(-30,30):
   sh=shoulder(s,z);w=plus(s,(9,-5,z));e=plus(s,(41,15,z));arms.append((sh,e,w))
  a.body(h,s,kink_legs(h,k,f),arms);a.bar(s[0]+9,s[1]-5,160,21)
 elif scene=='revnordic':
  a.mat(108,366);k=(235,336,0);f=(159,336,0);th=(180+38*p)
  h=plus(k,(*angle(th,77),0));s=plus(h,(*angle(th,82),0))
  a.body(h,s,kink_legs(h,k,f),[(shoulder(s,z),plus(s,(28,31,z)),plus(s,(8,7,-z))) for z in(-18,18)])
 elif scene=='tke':
  a.rect((357,168,368,350),STEEL,3);f=(240,338,0);k=(240+22*(1-p),338-sqrt(74**2-(22*(1-p))**2),0)
  h=(240,k[1]-sqrt(77**2-(k[0]-240)**2),0);s=plus(h,(0,-82,0));arms=[(shoulder(s,z),plus(s,(0,46,z)),plus(s,(0,89,z))) for z in(-17,17)]
  a.line3([(357,268,8),plus(k,(-7,0,8)),plus(k,(-9,0,28)),(357,268,28)],'#c25d43',5)
  rear=(205,338,-18);rk=ik(h[:2],rear[:2],77,74,-1)
  a.body(h,s,[(shoulder(h,-18),(*rk,-18),rear),(shoulder(h,18),shoulder(k,18),shoulder(f,18))],arms);a.line3([plus(k,(-9,0,28)),(357,268,28)],'#c25d43',4)
 elif scene=='standrow':
  anchor=(402,150,0);a.tower(a.p(anchor)[0],52,lift=14*p);arms=[]
  for z in(-21,21):
   sh=shoulder(s,z);w=(328-67*p,145,z*.5);e=m3((286,126,z),(222,151,z),p);arms.append((sh,e,w))
  a.line3([anchor,arms[1][2]],STEEL,2);a.body(h,s,standing(),arms)
  a.line3([arms[0][2],arms[1][2]],WEIGHT,5)
 else:raise ValueError(scene)
 if scene in ('slbridge2','clam2','glutekick','ham90','invrow'):return crop(a,(25,65,455,395))
 return crop(a)
def render4(row):
 id,scene,ver,dur,cam,cue=row;stem=id.replace(':','--')+f'-v{ver}';path=ROOT/'media'/(stem+'.mp4');poster=ROOT/'media'/(stem+'.jpg');n=dur*24
 if path.exists() or poster.exists():raise RuntimeError('Version exists: '+stem)
 proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-an','-c:v','libx264','-threads','2','-preset','fast','-crf','23','-pix_fmt','yuv420p','-profile:v','baseline','-level','3.0','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
 for i in range(n):
  im=draw4(scene,i/n)
  if i==0:im.save(poster,quality=84,optimize=True)
  proc.stdin.write(im.tobytes())
 proc.stdin.close()
 if proc.wait():raise RuntimeError(path)
 print(stem,path.stat().st_size,flush=True)
if __name__=='__main__':
 for row in ASSETS4:
  if not sys.argv[1:] or row[1] in sys.argv[1:]:render4(row)
