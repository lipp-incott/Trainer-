"""Original, procedural exercise illustration. Python 3 + Pillow + ffmpeg.
No external art, mocap, proprietary models or downloaded demonstrations.
Coordinates are sagittal/frontal screen-space joint centers, in a 480x400 canvas.
"""
import math, subprocess, pathlib, json, sys, hashlib
from PIL import Image, ImageDraw
from math import sin,cos,pi,sqrt
ROOT=pathlib.Path(__file__).parent
W,H=480,400
S=2
F=350
BG='#e9eef0'; FLOOR='#dce4e7'; SKIN='#c99570'; SKINL='#e4b28b'; DARKSKIN='#a8795b'
TOP='#287d7e'; TOPD='#205c61'; PANTS='#344758'; PANTD='#253644'; SHOE='#26343d'; SOLE='#f7f7f3'; STEEL='#53636d'; WEIGHT='#27343e'; ACC='#b9d2d1'
def add(a,b):return(a[0]+b[0],a[1]+b[1])
def sub(a,b):return(a[0]-b[0],a[1]-b[1])
def mul(a,s):return(a[0]*s,a[1]*s)
def mag(a):return math.hypot(*a)
def unit(a):return mul(a,1/max(mag(a),.0001))
def rot(a):return(-a[1],a[0])
def angle(a,l):return(l*sin(math.radians(a)),l*cos(math.radians(a)))
def mix(a,b,t):return add(mul(a,1-t),mul(b,t))
def ik(a,b,L,M,side=1):
    v=sub(b,a); d=mag(v); u=unit(v); d=max(abs(L-M)+.01,min(d,L+M-.01))
    h=(L*L-M*M+d*d)/(2*d)
    return add(add(a,mul(u,h)),mul(rot(u),side*sqrt(max(0,L*L-h*h))))
def ease(x):return x*x*(3-2*x)
def pulse(t): # holds at both ends, consistent seam
    if t<.12 or t>=.92:return 0
    if t<.48:return ease((t-.12)/.36)
    if t<.58:return 1
    return 1-ease((t-.58)/.34)
class Art:
 def __init__(self):
    self.im=Image.new('RGB',(W*S,H*S),BG);self.d=ImageDraw.Draw(self.im)
    self.rect((0,F,W,H),FLOOR);self.line([(28,F),(452,F)],'#acbfc3',1)
 def xy(self,p):return tuple(round(x*S) for x in p)
 def poly(self,pts,c):self.d.polygon([self.xy(p) for p in pts],fill=c)
 def rect(self,box,c,r=0):
    b=self.xy(box)
    if r:self.d.rounded_rectangle(b,radius=r*S,fill=c)
    else:self.d.rectangle(b,fill=c)
 def ellipse(self,box,c):self.d.ellipse(self.xy(box),fill=c)
 def disk(self,p,r,c):self.ellipse((p[0]-r,p[1]-r,p[0]+r,p[1]+r),c)
 def line(self,pts,c,w):self.d.line([self.xy(p) for p in pts],fill=c,width=max(1,round(w*S)),joint='curve')
 def limb(self,a,b,r1,r2,c,highlight=None):
    u=rot(unit(sub(b,a)));self.poly([add(a,mul(u,r1)),add(b,mul(u,r2)),add(b,mul(u,-r2)),add(a,mul(u,-r1))],c)
    self.disk(a,r1,c);self.disk(b,r2,c)
    if highlight:self.line([add(a,mul(u,-r1*.42)),add(b,mul(u,-r2*.42))],highlight,2)
 def shadow(self,x=240,w=115):self.ellipse((x-w/2,F-5,x+w/2,F+6),'#b9cacc')
 def shoe(self,a,direction=1,tip=None):
    if tip is None:tip=add(a,(direction*22,3))
    heel=add(a,(-direction*9,6));self.limb(heel,tip,6,6,SHOE);self.line([add(heel,(0,5)),add(tip,(0,5))],SOLE,3)
 def leg(self,h,k,a,far=False,shoe=True,tip=None):
    c=PANTD if far else PANTS
    self.limb(h,k,15,10,c);self.limb(k,a,10,6,c,'#435568' if not far else None)
    if shoe:self.shoe(a,tip=tip)
 def arm(self,s,e,w,far=False):
    c=DARKSKIN if far else SKIN
    self.limb(s,e,10,7,c);self.limb(e,w,7,5,c,SKINL if not far else None)
    self.limb(s,mix(s,e,.27),12,10,TOPD if far else TOP)
    self.disk(w,6,c)
 def torso(self,h,s,front=False):
    u=unit(sub(s,h));v=rot(u)
    self.poly([add(h,mul(v,17 if front else 13)),add(mix(h,s,.55),mul(v,19 if front else 15)),add(s,mul(v,25 if front else 16)),add(s,mul(v,-25 if front else -17)),add(mix(h,s,.55),mul(v,-18 if front else -13)),add(h,mul(v,-17 if front else -14))],TOP)
    self.limb(h,mix(h,s,.16),15,15,PANTS)
    self.line([add(mix(h,s,.25),mul(v,10)),add(mix(h,s,.82),mul(v,12))],TOPD,2)
    neck=add(s,mul(u,13));head=add(s,mul(u,30))
    self.limb(s,neck,7,8,SKIN);self.ellipse((head[0]-12,head[1]-15,head[0]+12,head[1]+15),SKINL)
    if not front:
        self.poly([(head[0]+8,head[1]-5),(head[0]+15,head[1]+2),(head[0]+9,head[1]+5)],SKINL)
        self.disk((head[0]+7,head[1]-3),1.4,'#5c463d');self.disk((head[0]-5,head[1]+1),3,SKIN)
    else:
        for x in [-5,5]:self.disk((head[0]+x,head[1]-2),1.3,'#5c463d')
    self.d.pieslice(self.xy((head[0]-13,head[1]-17,head[0]+13,head[1]+10)),180,352,fill='#35454b')
 def db(self,p,vertical=False):
    u=(0,1) if vertical else (1,0);v=rot(u)
    self.line([add(p,mul(u,-13)),add(p,mul(u,13))],STEEL,5)
    for k in [-1,1]:
      q=add(p,mul(u,k*12));self.poly([add(add(q,mul(u,-5)),mul(v,-9)),add(add(q,mul(u,5)),mul(v,-9)),add(add(q,mul(u,5)),mul(v,9)),add(add(q,mul(u,-5)),mul(v,9))],WEIGHT)
 def plate(self,p,r=32):
    self.disk(p,r,WEIGHT);self.disk(p,r-5,'#465a64');self.disk(p,r-9,WEIGHT);self.disk(p,5,'#a0b4bd');self.disk(p,2,'#e1e9eb')
 def kb(self,p):
    self.limb(add(p,(-9,0)),add(p,(-9,10)),3,3,STEEL);self.limb(add(p,(9,0)),add(p,(9,10)),3,3,STEEL);self.line([add(p,(-9,0)),add(p,(9,0))],STEEL,5);self.disk(add(p,(0,17)),13,WEIGHT);self.disk(add(p,(-4,13)),4,'#475965')
 def bench(self,x0,x1,y):
    self.rect((x0,y,x1,y+10),WEIGHT,4)
    for x in (x0+15,x1-15):self.rect((x-4,y+10,x+4,F),STEEL,2);self.rect((x-19,F-5,x+19,F),STEEL,2)
 def tower(self,x,top=47,lift=0):
    self.rect((x-13,top,x+13,F),STEEL,4);self.rect((x-9,top+35,x+9,F-12),'#84959f',2)
    for i,y in enumerate(range(F-80,F-14,10)):
      yy=y-lift if i<3 else y;self.rect((x-12,yy,x+12,yy+7),WEIGHT,1)
    self.rect((x-30,F-5,x+30,F),STEEL,2)
 def side(self,h,s,k,a,e,w,far=True,farshoe=None, equipment=None,tip=None):
    off=(-10,-5)
    if far:
      self.leg(add(h,off),add(k,off),add(a,off),True,tip=farshoe)
      self.arm(add(s,off),add(e,off),add(w,off),True)
    self.leg(h,k,a,tip=tip);self.torso(h,s);self.arm(s,e,w)
    if equipment=='db':self.db(w)
    if equipment=='bar':self.plate(w)
    if equipment=='kb':self.kb(w)
 def finish(self):return self.im.resize((W,H),Image.Resampling.LANCZOS)

# (definition ID, scene, duration seconds, coaching cue, camera)
ASSETS=[
('fedb:bodyweight-squat','squat',4,'Feet stay planted; knees and hips bend together; stand tall.','side'),
('fedb:barbell-squat','backsquat',4,'Bar stays over the midfoot; descend under control and drive up.','side'),
('fedb:goblet-squat','goblet',4,'Keep the bell close to the chest; sit between the hips.','side'),
('fedb:romanian-deadlift','rdl',4,'Soft knees, hips travel back; bar follows the legs.','side'),
('tl:dumbbell-romanian-deadlift','dbrdl',4,'Hinge at the hips with dumbbells close to the legs.','side'),
('fedb:barbell-deadlift','deadlift',4,'Start with the bar over the midfoot; drive through the floor, then hinge down.','side'),
('fedb:pushups','pushup',4,'Keep shoulders, hips and heels aligned; lower the chest and press.','side'),
('fedb:barbell-bench-press-medium-grip','bench',4,'Wrists stack over elbows; lower to chest and press back over shoulders.','side'),
('fedb:dumbbell-bench-press','dbbench',4,'Lower dumbbells beside chest; press without bouncing.','side'),
('fedb:dumbbell-bicep-curl','curl',4,'Keep elbows near sides; curl without swinging.','side'),
('fedb:side-lateral-raise','lateral',4,'Raise arms out with soft elbows; lower slowly.','front'),
('fedb:band-pull-apart','band',4,'Keep hands at shoulder level; pull band apart without leaning back.','front'),
('fedb:triceps-pushdown','pushdown',4,'Keep upper arms still; straighten elbows against the cable.','side'),
('fedb:seated-cable-rows','row',4,'Maintain a tall torso; draw handle toward lower ribs.','side'),
('fedb:leg-extensions','legext',4,'Keep hips seated; extend the knees then lower with control.','side'),
('fedb:plank','plank',3,'Hold a straight line from shoulders to heels; breathe.','side'),
('tl:dead-hang','hang',3,'Hold the bar with arms long and feet off the floor.','front'),
('fedb:standing-dumbbell-calf-raise','calf',4,'Rise through the balls of the feet; lower heels under control.','side'),
('fedb:freehand-jump-squat','jump',3,'Load the hips and knees, jump, and land softly before resetting.','side'),
('fedb:dumbbell-squat','dbsquat',4,'Hold dumbbells by the sides; sit down and stand with control.','side'),
('fedb:clean-shrug','clean-shrug',3,'Hold the bar at mid-thigh and elevate the shoulders without bending the elbows.','side'),
('tl:two-hand-kettlebell-swing','swing',3,'Hike the bell between the legs; extend the hips to float it to chest level.','side'),
('tl:bird-dog','bird-dog',4,'From hands and knees, reach opposite arm and leg; return without twisting.','side'),
('fedb:crunches','crunch',4,'Curl the shoulders off the floor without pulling the head.','side'),
('fedb:barbell-glute-bridge','bridge',4,'Drive through the feet; lift hips without arching the lower back.','side'),
('fedb:front-squat-clean-grip','frontsquat',4,'Keep the bar on the front of the shoulders and elbows high.','side'),
('fedb:standing-military-press','press',4,'Press overhead without leaning back; lower to upper chest.','front'),
('fedb:wide-grip-lat-pulldown','pulldown',4,'Pull the bar toward upper chest; return with control.','front'),
]
def squatpose(p,jump=0):
    ankle=(240,338-jump);k=add(ankle,angle(180-29*p,74))
    h=add(k,angle(180+92*p,77));s=add(h,angle(180-32*p,82))
    return h,s,k,ankle
def draw(scene,t):
 a=Art();p=pulse(t);a.shadow()
 if scene=='deadlift':p=1-p
 if scene in ('squat','backsquat','goblet','frontsquat','jump','dbsquat'):
    jump=0
    if scene=='jump':
      # countermovement, fast takeoff, ballistic flight, absorption, reset
      if t<.22:p=ease(t/.22)*.85
      elif t<.32:p=.85*(1-ease((t-.22)/.10))
      elif t<.60:
        u=(t-.32)/.28;jump=58*4*u*(1-u);p=.08*sin(pi*u)
      elif t<.72:p=.78*ease((t-.60)/.12)
      elif t<.94:p=.78*(1-ease((t-.72)/.22))
      else:p=0
    h,s,k,f=squatpose(p,jump)
    if scene=='frontsquat':
      k=add(f,angle(180-39*p,74));h=add(k,angle(180+92*p,77));s=add(h,angle(180-19*p,82))
    if scene in ('backsquat','frontsquat'):
      w=add(s,(-5,-4) if scene=='backsquat' else (13,2));e=add(s,(13,32) if scene=='backsquat' else (43,1))
      a.side(h,s,k,f,e,w);a.plate(w,26)
    elif scene=='goblet':
      w=add(s,(28,24));e=ik(s,w,44,40,1);a.side(h,s,k,f,e,w);a.kb(w)
    elif scene=='dbsquat':
      e=add(s,(0,46));w=add(e,(0,43));a.side(h,s,k,f,e,w,equipment='db')
    else:
      if scene=='jump':
        e=add(s,(18,25));w=add(s,(-5,13))
      else:e=add(s,angle(45+40*p,46));w=add(e,angle(55+42*p,43))
      a.side(h,s,k,f,e,w)
 elif scene in ('rdl','dbrdl','deadlift'):
    f=(235,338); kneeang=4+((16 if scene=='deadlift' else 9)*p)
    k=add(f,angle(180-kneeang,74));h=add(k,angle(180+(80 if scene=='deadlift' else 34)*p,77));s=add(h,angle(180-(64 if scene=='deadlift' else 88)*p,82))
    w=(s[0]+(8-6*p),min(s[1]+87,306)) if scene=='deadlift' else (249+6*p,s[1]+sqrt(max(0,87**2-(249+6*p-s[0])**2)))
    e=ik(s,w,45,43,-1)
    a.side(h,s,k,f,e,w,equipment='db' if scene=='dbrdl' else None)
    if scene!='dbrdl':a.plate(w,44 if scene=='deadlift' else 25)
 elif scene in ('pushup','plank'):
    # heel fixed; shoulder and hip move together along a rigid body line
    f=(125,338);s=(320,255+59*p) if scene=='pushup' else (290,307)
    u=unit(sub(s,f));h=add(f,mul(u,138));s=add(f,mul(u,211));k=add(f,mul(u,69))
    w=(320,343) if scene=='pushup' else (340,343)
    e=ik(s,w,46,43,1) if scene=='pushup' else (290,343)
    a.side(h,s,k,f,e,w,tip=(134,343))
 elif scene in ('bench','dbbench'):
    a.bench(148,355,269);h=(202,252);s=(282,245);k=(166,290);f=(181,338)
    w=(282-13*p,158+66*p);e=(w[0],w[1]+43-7*p)
    a.side(h,s,k,f,e,w, equipment='db' if scene=='dbbench' else None)
    if scene=='bench':a.plate(w,24)
 elif scene in ('curl','pushdown','calf'):
    lift=16*p if scene=='calf' else 0
    if scene=='calf':a.rect((252,338,292,350),'#87969d',2)
    f=(236,338-lift);k=(236,264-lift);h=(235,190-lift);s=(237,109-lift)
    if scene=='curl':
      e=add(s,angle(0,46));w=add(e,angle(135*p,43))
    elif scene=='pushdown':
      a.tower(345,lift=24*p);e=add(s,angle(12,46));w=add(e,angle(95*(1-p)+6,43));a.line([(345,56),w],STEEL,2)
    else:e=add(s,angle(0,46));w=add(e,angle(0,43))
    a.side(h,s,k,f,e,w,equipment='db' if scene!='pushdown' else None,tip=(259,331) if scene=='calf' else None,farshoe=(249,326) if scene=='calf' else None)
    if scene=='pushdown':a.line([add(w,(-8,3)),add(w,(8,3))],WEIGHT,5)
 elif scene=='row':
    a.tower(382,104,lift=20*p);a.bench(122,243,251);a.rect((294,281,317,329),STEEL,3)
    h=(173,235);s=(174+4*p,153);k=(245,256);f=(296,307)
    w=(262-71*p,171+40*p);e=ik(s,w,45,44,1)
    a.line([(382,185),w],STEEL,2);a.side(h,s,k,f,e,w);a.disk(w,5,WEIGHT)
 elif scene=='legext':
    a.bench(143,249,252);a.rect((139,166,149,256),WEIGHT,3);a.rect((241,243,251,267),STEEL,3);a.disk((247,243),8,STEEL);h=(172,236);s=(161,156);k=(247,243);f=add(k,angle(5+82*p,73));e=(180,202);w=(215,237)
    a.line([(247,243),f],STEEL,5);a.side(h,s,k,f,e,w);pad=mix(k,f,.84);a.disk(add(pad,(9,0)),10,WEIGHT)
 elif scene=='clean-shrug':
    f=(240,338);k=add(f,angle(176,74));h=add(k,angle(186,77));s=add(h,angle(172,82));s=add(s,(0,-12*p));e=add(s,(0,45));w=add(e,(0,43))
    a.side(h,s,k,f,e,w);a.plate(w,25)
 elif scene=='swing':
    # one cycle from hip hinge to hip extension, then backswing; no overhead swing
    q=1-p;f=(240,338);k=add(f,angle(180-8*q,74));h=add(k,angle(180+35*q,77));s=add(h,angle(180-78*q,82))
    e=add(s,angle(90-155*q,45));w=add(e,angle(90-155*q,43))
    a.side(h,s,k,f,e,w);a.kb(w)
 elif scene=='bird-dog':
    h=(174,273);s=(256,268);k=(174,338);f=(101,338)
    # far supporting arm and near supporting knee; opposite limbs reach.
    off=(-8,-5)
    a.leg(h,k,f);a.arm(add(s,off),(248,304),(248,343),True)
    k2=mix((164,338),(100,273),p);f2=mix((90,338),(28,273),p)
    a.leg(add(h,off),k2,f2,True,tip=add(f2,(-10,3)))
    a.torso(h,s);e=mix((256,305),(301,266),p);w=mix((256,343),(344,266),p);a.arm(s,e,w)
 elif scene in ('crunch','bridge'):
    f=(145,338);h=(211,333-48*p if scene=='bridge' else 333);k=ik(h,f,76,74,1)
    # knee bends upward, away from ground
    k=ik(h,f,76,74,-1) if k[1]>h[1] else k
    if scene=='bridge':
      s=(291,332);e=(253,343);w=(223,343)
    else:
      s=add(h,angle(90+24*p,80));e=add(s,(-16,-20));w=add(s,(21,-7))
    a.side(h,s,k,f,e,w)
    if scene=='bridge':a.plate(add(h,(0,-12)),26)
 elif scene in ('lateral','band','hang','press','pulldown'):
    sit=scene=='pulldown';hang=scene=='hang';h=(240,232 if sit else 180 if hang else 190);s=(240,h[1]-82)
    if sit:
      a.tower(240,25,lift=24*p);a.bench(188,292,246);a.rect((187,249,293,257),WEIGHT,3)
    if hang:
      a.rect((116,30,124,F),STEEL,3);a.rect((356,30,364,F),STEEL,3);a.line([(120,30),(360,30)],WEIGHT,5)
    for sign in (-1,1):
      hip=add(h,(sign*12,0));k=add(hip,(sign*15,63 if sit else 73));f=add(k,(sign*2,40 if sit else 71))
      a.leg(hip,k,f)
    a.torso(h,s,True)
    ws=[]
    for sign in (-1,1):
      sh=add(s,(sign*25,0))
      if scene=='lateral':
        e=add(sh,(sign*46*sin(p*pi/2),46*cos(p*pi/2)));w=add(e,(sign*43*sin(p*pi/2),43*cos(p*pi/2)+4*p))
      elif scene=='band':
        # front view projects forward reach to shorter horizontal spacing
        e=add(sh,(sign*45*sin(p*pi/2)+22*cos(p*pi/2),-5*cos(p*pi/2)));w=add(e,(sign*43*sin(p*pi/2)+21*cos(p*pi/2),-5*cos(p*pi/2)))
      elif hang:
        w=(240+sign*53,30);e=ik(sh,w,46,43,sign)
      elif scene=='press':
        w=(240+sign*(49-9*p),s[1]+10-93*p);e=ik(sh,w,46,43,sign)
      else:
        w=(240+sign*80,48+92*p);e=ik(sh,w,46,43,sign)
      a.arm(sh,e,w);ws.append(w)
      if scene=='lateral':a.db(w)
    if scene=='band':
      a.line(ws,'#bf6544',6)
    elif scene in ('press','pulldown'):
      a.line(ws,STEEL,5)
      if scene=='press':
        for w,sg in zip(ws,(-1,1)):
          x=w[0]+sg*23;a.rect((x-5,w[1]-21,x+5,w[1]+21),WEIGHT,2);a.line([w,(x,w[1])],STEEL,5)
      else:a.line([(240,25),(240,ws[0][1])],STEEL,2)
 im=a.finish()
 if scene in ('bench','dbbench','pushup','plank','row','legext','crunch','bridge','bird-dog'):
    im=im.crop((12 if scene=='bird-dog' else 50,74,392 if scene=='bird-dog' else 430,391)).resize((W,H),Image.Resampling.LANCZOS)
 return im

def render(row):
 id,scene,dur,cue,camera=row;stem=id.replace(':','--')+'-v1';path=ROOT/'media'/(stem+'.mp4');poster=ROOT/'media'/(stem+'.jpg')
 n=dur*24
 proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-an','-c:v','libx264','-threads','2','-preset','fast','-crf','23','-pix_fmt','yuv420p','-profile:v','baseline','-level','3.0','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
 for i in range(n):
    im=draw(scene,i/n)
    if i==0:im.save(poster,quality=84,optimize=True)
    proc.stdin.write(im.tobytes())
 proc.stdin.close()
 if proc.wait():raise RuntimeError(path)
 print(stem,path.stat().st_size,flush=True)
if __name__=='__main__':
 for row in ASSETS:
    if row[1] not in ('hang','plank') and (not sys.argv[1:] or row[1] in sys.argv[1:]):render(row)
