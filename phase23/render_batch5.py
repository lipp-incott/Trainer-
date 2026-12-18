"""Refinement-only batch: dedicated 3D elbow/knee IK, continuous phases and equipment.
Original procedural artwork; no external media. Every old version is retained.
"""
from render_batch4 import *
ASSETS5=[
 ('fedb:kettlebell-halo','halo2',2,5,'elevated three-quarter','Hold bell by horns; circle close around head with ribs still.'),
 ('fedb:kettlebell-halo-with-overhead-extension','haloext2',2,6,'elevated three-quarter','Circle behind head, extend the elbows overhead, lower and complete the circle.'),
 ('fedb:power-clean','pclean2',2,6,'three-quarter','Pull close from floor, extend, turn elbows through to partial front squat, stand and reset.'),
 ('fedb:power-snatch','psnatch2',2,6,'three-quarter','Wide grip, extend, turn under to overhead partial squat, stand and lower.'),
 ('fedb:front-box-jump','boxjump3',3,6,'side','Countermove, jump onto box, absorb landing, stand, step down individually.'),
 ('fedb:knee-tuck-jump','tuckjump2',2,4,'side','Jump vertically, bring knees toward chest, extend legs before landing and absorb.'),
 ('tl:clamshells','clam3',3,4,'side elevated oblique','Keep pelvis stacked and feet touching; rotate top thigh open, then close.'),
 ('tl:cossack-squat','cossack3',3,5,'front oblique','Shift into one leg, allow loaded knee to track toward toes and keep other leg long.'),
 ('tl:landmine-press','landmine2',2,4,'side oblique','Hold sleeve end at shoulder; press up and forward along arc, return.'),
 ('fedb:push-press','pushpress2',2,4,'three-quarter','Dip vertically, drive legs tall, finish press overhead and lower to rack.'),
 ('fedb:clean-pull','cleanpull2',2,4,'three-quarter','Extend legs and hips with straight arms and close bar path; shrug at finish, return.'),
 ('fedb:snatch-pull','snatchpull2',2,4,'three-quarter','With wide grip pull close, extend hips and knees, shrug without pulling under.'),
 ('tl:banded-terminal-knee-extension','tke2',2,4,'side oblique','Secure loop behind one knee on a fixed anchor in front; keep working foot grounded and straighten knee.'),
]
def vsub(a,b):return tuple(x-y for x,y in zip(a,b))
def vmul(a,n):return tuple(x*n for x in a)
def vd(a,b):return sum(x*y for x,y in zip(a,b))
def vn(a):return sqrt(vd(a,a))
def vu(a):return vmul(a,1/max(vn(a),1e-7))
def vc(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def joint3(a,b,L,M,pole):
 """Solve for a middle joint in a bend plane with actual 3D link lengths."""
 delta=vsub(b,a);u=vu(delta);dist=min(L+M-.001,max(abs(L-M)+.001,vn(delta)))
 v=vsub(pole,vmul(u,vd(pole,u)))
 if vn(v)<.01:v=vc(u,(0,0,1)) if abs(u[2])<.95 else vc(u,(1,0,0))
 x=(L*L-M*M+dist*dist)/(2*dist);y=sqrt(max(0,L*L-x*x))
 return plus(plus(a,vmul(u,x)),vmul(vu(v),y))
class FitRig(Rig):
 def __init__(self,cam=46,scale=.85,elev=.23):super().__init__(cam);self.fit=scale;self.elev=elev
 def p(self,p):
  x,y,z=p;theta=math.radians(self.cam)
  a=240+(x-240)*cos(theta)+z*sin(theta);b=y+z*cos(theta)*self.elev-(x-240)*sin(theta)*.12
  return (240+(a-240)*self.fit,350+(b-350)*self.fit)
 def bar(self,x,y,width=132,plate_r=23,z0=0,small=False,shaft=True):return super().bar(x,y,width,plate_r*self.fit,z0,small,shaft)
def hands_bar(a,s,bx,by,spread,pole,L=50,M=48):
 arms=[]
 for sg in(-1,1):
  sh=shoulder(s,sg*23);w=(bx,by,sg*spread);e=joint3(sh,w,L,M,pole);arms.append((sh,e,w))
 return arms
def olysquat(hx,hy,tilt,heel,stance=19):
 h=(hx,hy,0);s=plus(h,(*angle(180-tilt,82),0));f=(240,338-heel,0)
 legs=[]
 for z in(-19,19):
  hp=shoulder(h,z);foot=shoulder(f,stance*(1 if z>0 else -1));k=joint3(hp,foot,77,74,(1,0,0))
  legs.append((hp,k,foot))
 return h,s,legs
def limit_bar(s,x,y,spread):
 # The two grips remain on a common rigid transverse shaft. Constrain within arm reach.
 dz=spread-23;dx=x-s[0];dy=y-s[1];limit=sqrt(max(0,97.8**2-dz**2))
 r=math.hypot(dx,dy)
 if r>limit:x=s[0]+dx*limit/r;y=s[1]+dy*limit/r
 return x,y
def draw_oly(scene,t):
 a=FitRig(46,.82);a.shadow()
 sn=scene in ('psnatch2','snatchpull2');spread=64 if sn else 32;radius=44 if sn else 40
 if scene in ('cleanpull2','snatchpull2','pclean2','psnatch2'):
  if scene.endswith('pull2'):
   hx,hy,tilt,heel,shr=phase(t,[(0,204,260,54,0,0),(.10,204,260,54,0,0),(.30,210,222,54,0,0),(.43,232,199,15,0,0),(.53,240,180,0,10,1),(.60,240,180,0,10,1),(.69,240,190,0,0,0),(.92,204,260,54,0,0),(1,204,260,54,0,0)])
   h,s,legs=olysquat(hx,hy,tilt,heel);ss=plus(s,(0,-5*shr,0))
   bx=249+3*(1-abs(tilt)/54);dy=sqrt(max(0,97.5**2-(spread-23)**2-(bx-ss[0])**2));by=ss[1]+dy
   arms=hands_bar(a,ss,bx,by,spread,(0,1,0))
  else:
   # Continuous staged bar trajectory with dedicated turnover elbow pole; each wrist remains attached.
   # Keyframes: floor, knee, power position, extension, turnover, partial catch, stand, controlled reset.
   start=212+sqrt(97.5**2-(spread-23)**2-20**2)
   vals=[(0,204,260,54,0,249,start,0),(.08,204,260,54,0,249,start,0),(.23,210,222,54,0,249,257,0),(.34,232,199,15,0,251,213,0),(.42,240,180,0,10,251,181,0),(.49,238,198,8,0,252,113 if sn else 148,.5),(.56,223,225,12,0,241,54 if sn else 143,1),(.69,240,190,0,0,240,19 if sn else 103,1),(.76,240,190,0,0,240,19 if sn else 103,1),(.86,235,199,8,0,251,176,.15),(.95,204,260,54,0,249,start,0),(1,204,260,54,0,249,start,0)]
   hx,hy,tilt,heel,bx,by,turn=phase(t,vals);h,s,legs=olysquat(hx,hy,tilt,heel,19+7*turn);bx,by=limit_bar(s,bx,by,spread)
   pole=(1,0,0) if not sn else (0,-1,1)
   pole=m3((-1,1,0),pole,turn);arms=hands_bar(a,s,bx,by,spread,pole)
 else:
  # No second dip or receiving squat: this is a push press, not a jerk.
  hx,hy,tilt,heel,bx,by,turn=phase(t,[(0,240,190,0,0,250,105,0),(.20,240,213,0,0,250,128,0),(.32,240,190,0,0,250,105,0),(.43,240,182,0,8,249,49,.7),(.52,240,190,0,0,243,12,1),(.63,240,190,0,0,243,12,1),(.87,240,190,0,0,250,105,0),(1,240,190,0,0,250,105,0)])
  h,s,legs=olysquat(hx,hy,tilt,heel);bx,by=limit_bar(s,bx,by,spread);arms=hands_bar(a,s,bx,by,spread,m3((1,.25,0),(0,-1,0),turn));radius=27
 # Ground contact: heels rise around planted forefoot during extension, no jump.
 a.body(h,s,None,arms)
 for i,(hip,k,f) in enumerate(legs):a.leg3(hip,k,f,i==0,toe=(f[0]+22,341,f[2]))
 a.bar(bx,by,194 if sn else 164,radius)
 for sg in(-1,1):a.disk3((bx,by,sg*spread),4.5,SKIN if sg>0 else DARKSKIN)
 return crop(a)
def draw_halo(scene,t):
 # Camera is 3/4 with lifted view showing behind-head path; bell held by both horns.
 a=FitRig(72,.90,.50);a.shadow();h=(240,190,0);s=(240,108,0)
 if scene=='halo2':th=2*pi*ease(min(1,t/.94));ext=0
 else:
  th,ext=phase(t,[(0,0,0),(.34,pi,0),(.48,pi,1),(.57,pi,1),(.69,pi,0),(.95,2*pi,0),(1,2*pi,0)])
 # Horizontal orbit with rise behind head; bell center outside skull radius.
 cx=240+50*cos(th)*(1-ext);cz=50*sin(th)*(1-ext);cy=127-55*abs(sin(th))-36*(1-cos(th))/2-69*ext
 # Horns perpendicular to radial axis, actual two hand positions and handle connection.
 tangent=vu((.72*sin(th),0,1));center=(cx,cy,cz);horns=[plus(center,vmul(tangent,sg*12)) for sg in(-1,1)]
 arms=[]
 for sg,w in zip((-1,1),horns):
  sh=shoulder(s,sg*21);pole=(cos(th),1-ext,sin(th)+sg*.7);e=joint3(sh,w,46,43,pole);arms.append((sh,e,w))
 # Bell body in radial direction; at overhead extension bell sits above grip.
 outward=vu((.68*cos(th)*(1-ext)*abs(sin(th)),-cos(th)*(1-ext)-ext,.68*sin(th)*(1-ext)))
 body=plus(center,vmul(outward,20));behind=cos(th)<0
 def bell():
  a.line3([horns[0],plus(horns[0],vmul(outward,9)),plus(horns[1],vmul(outward,9)),horns[1]],STEEL,6)
  a.disk3(body,13,WEIGHT);a.disk3(plus(body,(-3,-4,0)),4,'#50636a')
 if behind:bell()
 a.body(h,s,standing(),arms)
 if not behind:bell()
 # Synchronized overhead projection shows otherwise naturally occluded path.
 im=crop(a,(89,0,391,252))
 d=ImageDraw.Draw(im);d.rounded_rectangle((5,242,152,393),radius=8,fill='#dce5e6',outline='#98b0b3',width=1)
 def top(v):return (78+v[2]*.81,316-(v[0]-240)*.81)
 def tl(pts,c,w):d.line([top(x) for x in pts],fill=c,width=w,joint='curve')
 def td(v,r,c):
  x,y=top(v);d.ellipse((x-r,y-r,x+r,y+r),fill=c)
 tl([(240,0,-23),(240,0,23)],TOP,17);td((240,0,0),12,'#35454b')
 for j,(sh,e,w) in enumerate(arms):tl([sh,e,w],SKIN if j else DARKSKIN,7);td(w,4,SKIN if j else DARKSKIN)
 tl([horns[0],plus(horns[0],vmul(outward,9)),plus(horns[1],vmul(outward,9)),horns[1]],STEEL,4);td(body,9,WEIGHT)
 d.text((12,248),'Overhead view',fill='#27343e')
 return im
def draw5(scene,t):
 if scene in ('halo2','haloext2'):return draw_halo(scene,t)
 if scene in ('pclean2','psnatch2','pushpress2','cleanpull2','snatchpull2'):return draw_oly(scene,t)
 p=pulse(t);cam=0
 if scene=='clam3':cam=34
 if scene=='cossack3':cam=76
 if scene in ('landmine2','tke2'):cam=24
 a=FitRig(cam,.81 if scene in ('boxjump3','tuckjump2') else .98,.43 if scene=='clam3' else .23);a.shadow();h=(240,190,0);s=(240,108,0)
 if scene=='clam3':
  # Body lies on side, separate vertical hip stack, closed top foot stays on bottom foot.
  a.mat(85,377,65);h=(195,321,0);s=(277,321,0);lohip=(195,328,0);uphip=(195,310,0)
  lf=(127,336,9);uf=(127,330,9);lk=joint3(lohip,lf,77,74,(0,0,1))
  theta=math.radians(10+63*p);uk=joint3(uphip,uf,77,74,(0,-sin(theta),cos(theta)))
  arms=[((277,329,0),(301,337,8),(330,337,8)),((277,307,0),(261,327,22),(230,329,22))]
  # Side-lying pose head supported, hip stack visible behind moving thigh.
  a.body(h,s,None,arms,head=(309,318,0));a.leg3(lohip,lk,lf,True,toe=(113,339,9));a.leg3(uphip,uk,uf,False,toe=(113,333,9))
 elif scene=='cossack3':
  q,sg=phase(t,[(0,0,1),(.25,1,1),(.46,0,1),(.54,0,-1),(.78,1,-1),(1,0,-1)])
  h=(240-12*q,205+50*q,sg*52*q);s=plus(h,(12*q,-82,0));legs=[]
  for side in(-1,1):
   hip=shoulder(h,side*14);foot=(240,338,side*84)
   # Knee bends in the sagittal plane instead of folding toward center; extended leg stays nearly straight.
   knee=joint3(hip,foot,77,74,(1,0,0));legs.append((hip,knee,foot))
  arms=[(shoulder(s,z),plus(s,(30,35,z)),plus(s,(49,13,z))) for z in(-19,19)]
  a.body(h,s,None,arms)
  for i,(hip,k,f) in enumerate(legs):
   side=(-1,1)[i];toe=plus(f,(18,3-9*q*(side*sg<0),side*11));a.leg3(hip,k,f,i==0,toe=toe)
 elif scene=='landmine2':
  anchor=(390,343,18);a.rect((377,336,407,350),STEEL,4);a.disk3(anchor,9,WEIGHT)
  th=math.radians(218-15*p);r=280;w=(anchor[0]+r*sin(th),anchor[1]+r*cos(th),18)
  h=(186,190,0);s=(191,108,0);u=vu(vsub(anchor,w));plate=plus(w,vmul(u,22))
  a.line3([anchor,w],STEEL,7)
  # Plate normal follows bar shaft. Plate rendered as sagittal oriented short disk, grip beyond plate.
  pc=a.p(plate);vec=unit(sub(a.p(anchor),a.p(w)));perp=rot(vec)
  a.limb(add(pc,mul(perp,-18)),add(pc,mul(perp,18)),6,6,WEIGHT);a.disk(pc,4,STEEL)
  a.line3([plate,w], '#9bafb3',8)
  arms=[(shoulder(s,-17),plus(s,(0,46,-17)),plus(s,(0,89,-17))),constarm(s,w,18,1)]
  a.body(h,s,kink_legs(h,(191,264,0),(191,338,0)),arms)
 elif scene=='tke2':
  anchor=(356,265,27);a.rect((351,130,364,350),STEEL,4)
  f=(240,338,27);k=(240+23*(1-p),338-sqrt(74**2-(23*(1-p))**2),27)
  h=(240,k[1]-sqrt(77**2-(k[0]-240)**2),0);s=plus(h,(0,-82,0))
  other=(220,335,-27);otherhip=shoulder(h,-19);rk=joint3(otherhip,other,77,74,(1,0,0))
  floorlegs=[(otherhip,rk,other),(shoulder(h,19),k,f)]
  # Band loops only working knee, posterior line visible, anchor in front.
  back=(k[0]-12,k[1],k[2]);loop=[plus(anchor,(0,0,-7)),plus(back,(0,0,-11)),plus(back,(-4,0,0)),plus(back,(0,0,11)),plus(anchor,(0,0,7))]
  a.line3(loop,'#c25d43',5);a.body(h,s,floorlegs,[(shoulder(s,z),plus(s,(0,46,z)),plus(s,(0,89,z))) for z in(-18,18)])
  a.line3(loop[2:],'#c25d43',5)
 elif scene=='boxjump3':
  # scaled screen-space platform follows same projection as athlete
  x0,y0=a.p((290,290,0));x1,y1=a.p((390,350,0));a.rect((x0,y0,x1,y1),'#526872',4);a.rect((x0,y0,x1,y0+6),'#82969b',2)
  if t<.16:
   q=ease(t/.16);fx,fy=205,338;hx,hy=205-26*q,190+54*q;rx,ry=fx,fy;arm=-55*q
  elif t<.24:
   q=ease((t-.16)/.08);fx,fy=205,338-7*q;hx,hy=179+26*q,244-61*q;rx,ry=fx,fy;arm=-55+120*q
  elif t<.40:
   u=(t-.24)/.16;fx=205+116*u;fy=331-53*u-64*4*u*(1-u);rx,ry=fx,fy
   bend=min(1,ease(u)+.25*sin(pi*u));hx=fx-17*bend;hy=fy-149+46*bend;arm=65+48*sin(pi*u)
  elif t<.56:
   q=ease((t-.40)/.16);fx,fy=321,278;rx,ry=321,278;hx=321-17*(1-q);hy=278-149+46*(1-q);arm=65*(1-q)
  else:
   # Step back with trailing foot first. Ankle clears front edge before dropping.
   fx,fy,rx,ry,hx,hy=phase(t,[(.56,321,278,321,278,321,129),(.64,321,278,270,260,298,140),(.76,321,278,218,338,250,190),(.86,252,255,218,338,223,193),(.96,205,338,205,338,205,190),(1,205,338,205,338,205,190)]);arm=0
  h=(hx,hy,0);s=plus(h,(17*max(0,min(1,(hy-190)/54)),-81,0))
  legs=[]
  for z,x,y in [(-18,rx,ry),(18,fx,fy)]:
   hip=shoulder(h,z);foot=(x,y,z);k=joint3(hip,foot,77,74,(1,0,0));legs.append((hip,k,foot))
  arms=[(shoulder(s,z),plus(s,(*angle(arm,46),z)),plus(s,(*angle(arm,89),z))) for z in(-18,18)]
  a.body(h,s,legs,arms)
 elif scene=='tuckjump2':
  thigh,shin,arm,lift=phase(t,[(0,0,0,0,0),(.20,43,-28,-45,0),(.29,0,0,60,4),(.43,125,-48,75,58),(.55,58,-20,45,29),(.65,28,-18,10,0),(.80,0,0,0,0),(1,0,0,0,0)])
  # When grounded, derive hip height from foot contact. In flight hold hip ballistic trajectory; constant limb lengths.
  airborne=.29<t<.65
  if airborne:
   u=(t-.29)/(.65-.29);endhy=338-angle(28,77)[1]-angle(-18,74)[1];endhx=240-angle(28,77)[0]-angle(-18,74)[0];hy=184+(endhy-184)*u-64*4*u*(1-u);hx=240+(endhx-240)*u
  else:hy=338-angle(thigh,77)[1]-angle(shin,74)[1]-lift;hx=240-angle(thigh,77)[0]-angle(shin,74)[0]
  h=(hx,hy,0);s=plus(h,(12*sin(math.radians(min(thigh,90))),-82,0));k=plus(h,(*angle(thigh,77),0));f=plus(k,(*angle(shin,74),0));arms=[(shoulder(s,z),plus(s,(*angle(arm,46),z)),plus(s,(*angle(arm-10,89),z))) for z in(-18,18)]
  a.body(h,s,kink_legs(h,k,f),arms)
 else:raise ValueError(scene)
 if scene=='clam3':return crop(a,(25,68,455,395))
 return crop(a)
def render5(row):
 id,scene,ver,dur,cam,cue=row;stem=id.replace(':','--')+f'-v{ver}';path=ROOT/'media'/(stem+'.mp4');poster=ROOT/'media'/(stem+'.jpg');n=dur*24
 if path.exists() or poster.exists():raise RuntimeError('Version exists: '+stem)
 proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-an','-c:v','libx264','-threads','2','-preset','fast','-crf','23','-pix_fmt','yuv420p','-profile:v','baseline','-level','3.0','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
 for i in range(n):
  im=draw5(scene,i/n)
  if i==0:im.save(poster,quality=84,optimize=True)
  proc.stdin.write(im.tobytes())
 proc.stdin.close()
 if proc.wait():raise RuntimeError(path)
 print(stem,path.stat().st_size,flush=True)
if __name__=='__main__':
 for row in ASSETS5:
  if not sys.argv[1:] or row[1] in sys.argv[1:]:render5(row)
