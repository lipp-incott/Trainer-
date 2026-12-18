"""Batch 3: additional exact-definition original procedural motion assets.
Uses existing illustration primitives, fixed cameras and versioned media names.
"""
from render_batch2 import *
ASSETS3=[
('fedb:band-pull-apart','band3',3,4,'near-front oblique','Start with arms reaching forward; spread the band to chest level and return.'),
('fedb:band-assisted-pull-up','assisted2',2,4,'near-front oblique','Secure one bent knee in the anchored band; pull up and lower under control.'),
('fedb:barbell-incline-bench-press-medium-grip','inclinebar',1,4,'three-quarter','On an inclined bench lower the bar toward upper chest and press upward.'),
('fedb:good-morning','gm',1,4,'three-quarter','Brace with the bar on the rear shoulders; push hips back and stand.'),
('fedb:dips-triceps-version','dips',1,4,'three-quarter','Keep torso upright and elbows close; lower and press back up.'),
('fedb:dumbbell-flyes','fly',1,4,'near-front oblique','Lie on the bench; open arms with soft elbows and bring dumbbells together above chest.'),
('fedb:reverse-flyes','revfly',1,4,'three-quarter','Chest supported against an incline bench; raise arms out to sides.'),
('fedb:ez-bar-skullcrusher','skull',1,4,'three-quarter','Upper arms steady; flex elbows to lower the EZ bar near forehead, then extend.'),
('fedb:preacher-curl','preacher',1,4,'three-quarter','Upper arms rest on pad; curl EZ bar and lower with control.'),
('fedb:concentration-curls','concurl',1,4,'front oblique','Brace upper arm against inner thigh; curl dumbbell without swinging.'),
('fedb:cable-crossover','crossover',1,4,'near-front oblique','Step in front of high pulleys; bring hands together down and forward.'),
('fedb:pallof-press','pallof',1,4,'three-quarter','Stand side-on to cable; press handle straight forward while resisting rotation.'),
('fedb:straight-arm-pulldown','straightarm',1,4,'three-quarter','Hold elbow angle; pull high bar in an arc down toward thighs.'),
('fedb:v-bar-pulldown','vbar',1,4,'three-quarter','Sit and draw the close neutral handle toward upper chest; return slowly.'),
('fedb:one-arm-lat-pulldown','singlelat',1,4,'front','Pull one handle down toward shoulder, elbow to side; return.'),
('fedb:seated-leg-curl','seatedcurl',1,4,'side','Keep thighs held by the lap pad; curl the shin roller down and back.'),
('fedb:hack-squat','hack',1,4,'side','Keep back on the moving pad; lower with knees bending and press up.'),
('fedb:dumbbell-step-ups','stepup',1,5,'side','Plant leading foot on the box; step up with control and step down.'),
('fedb:hyperextensions-back-extensions','backext',1,4,'side','Hinge over thigh pad; rise to a straight body line without hyperextending.'),
('fedb:single-leg-glute-bridge','slbridge',1,4,'three-quarter','Hug one knee toward chest; drive planted heel to raise hips.'),
('fedb:front-box-jump','boxjump',1,5,'side','Countermove, jump onto the box, absorb landing, stand and step down.'),
('fedb:knee-tuck-jump','tuckjump',1,3,'side','Jump vertically, bring knees toward hands, land softly and reset.'),
('tl:single-leg-dumbbell-romanian-deadlift','slrdl',1,4,'three-quarter','Hinge on the planted leg with free leg reaching behind; keep hips square.'),
('tl:banded-lateral-walk','bandwalk',1,5,'front','Maintain quarter squat and band tension; step sideways then return.'),
('tl:clamshells','clam',1,4,'three-quarter','Keep feet together and hips stacked; open top knee, then lower.'),
('tl:cossack-squat','cossack',1,5,'front','Shift into one bent leg while the other stays straight; return through center.'),
('tl:landmine-press','landmine',1,4,'side','Press one end of an anchored bar up and forward from the shoulder.'),
('tl:wall-supported-tibialis-raise','tibialis',1,4,'side','Lean against wall; raise toes toward shins while heels stay grounded.'),
('tl:single-leg-calf-raise','slcalf',1,4,'side','Balance on the ball of one foot on step; raise heel and lower slowly.'),
('fedb:push-press','pushpress',1,4,'three-quarter','Dip through knees, drive bar overhead, stand and lower under control.'),
('fedb:clean-pull','cleanpull',1,4,'three-quarter','Pull from floor, extend hips and knees, shrug with straight arms and reset.'),
('fedb:snatch-pull','snatchpull',1,4,'three-quarter','Use a wide grip; pull from floor and finish with strong extension, then reset.'),
]
def arcpoint(a,b,L,sign=1):
 return ik(a[:2],b[:2],L,L,sign)
def legs2(h,k,f,z=17):return kink_legs(h,k,f)
def ezbar(a,x,y,width=100,z0=0):
 pts=[(x,y,z0-width/2),(x,y,z0-24),(x+7,y,z0-14),(x-3,y,z0),(x+7,y,z0+14),(x,y,z0+24),(x,y,z0+width/2)]
 a.line3(pts,STEEL,5);a.bar(x,y,width,13,shaft=False)
def phase(t,keys):
 for j in range(len(keys)-1):
  aa,bb=keys[j:j+2]
  if aa[0]<=t<=bb[0]:
   q=ease((t-aa[0])/(bb[0]-aa[0]));return [aa[i]+(bb[i]-aa[i])*q for i in range(1,len(aa))]
 return list(keys[-1][1:])
def draw3(scene,t):
 p=pulse(t)
 cam=46 if scene in ('gm','dips','inclinebar','fly','revfly','skull','preacher','concurl','pallof','straightarm','vbar','slbridge','slrdl','clam','pushpress','cleanpull','snatchpull') else 0
 if scene in ('band3','assisted2','crossover','fly'):cam=72
 if scene in ('singlelat','bandwalk','cossack'):cam=90
 a=Rig(cam);a.shadow();h=(240,190,0);s=(240,108,0)
 if scene=='band3':
    theta=(7+82*p)*pi/180;arms=[]
    for sg in (-1,1):
      sh=(240,108,sg*23);u=(cos(theta),0,sg*sin(theta));arms.append((sh,plus(sh,tuple(44*v for v in u)),plus(sh,tuple(88*v for v in u))))
    a.body(h,s,standing(),arms);a.line3([arms[0][2],arms[1][2]],'#c25d43',6)
 elif scene=='assisted2':
    ybar=53;a.line3([(240,ybar,-128),(240,ybar,128)],WEIGHT,6)
    for z in (-128,128):a.line3([(240,ybar,z),(240,350,z)],STEEL,8)
    sy=134-72*p;s=(240,sy,0);h=(240,sy+82,0);arms=[]
    for sg in (-1,1):
      sh=shoulder(s,sg*24);w=(240,ybar,sg*62);ey,ez=ik((sh[2],sh[1]),(w[2],w[1]),46,43,sg);arms.append((sh,(240,ez,ey),w))
    # one knee flexed forward with loop visibly passing beneath and around it.
    legs=[(shoulder(h,-17),(240,h[1]+64,-18),(240,h[1]+106,-18)),(shoulder(h,17),(284,h[1]+43,24),(251,h[1]+94,24))]
    knee=legs[1][1]
    a.line3([(240,ybar,0),(knee[0],knee[1]+11,8),(knee[0]+10,knee[1]+12,24),(knee[0],knee[1]+11,40),(240,ybar,0)],'#c25d43',5)
    a.body(h,s,legs,arms)
    # front strand remains visible on the outside edge of knee; never hide this equipment.
    a.line3([(240,ybar,0),(knee[0],knee[1]+11,40),(knee[0]+10,knee[1]+12,24)],'#c25d43',4)
 elif scene=='inclinebar':
    a.bench3(145,210,269,55);a.segment((213,269,0),(295,176,0),10,10,WEIGHT);a.line3([(283,191,0),(283,350,0)],STEEL,6)
    h=(212,246,0);s=(266,184,0)
    arms=[]
    for z in (-28,28):
      sh=shoulder(s,z);w=(255+13*p,164-66*p,z);e=(242+25*p,202-58*p,z);arms.append((sh,e,w))
    a.body(h,s,kink_legs(h,(170,285,0),(185,338,0)),arms);a.bar(255+13*p,164-66*p,150,21)
 elif scene=='gm':
    f=(235,338,0);k2=add(f[:2],angle(180-6*p,74));h2=add(k2,angle(180+30*p,77));s2=add(h2,angle(180-76*p,82));h=(*h2,0);s=(*s2,0)
    arms=[(shoulder(s,z),plus(s,(15,24,z)),plus(s,(-7,-5,z))) for z in (-26,26)]
    a.body(h,s,kink_legs(h,(*k2,0),f),arms);a.bar(s[0]-7,s[1]-6,157,22)
 elif scene=='dips':
    for z in (-35,35):
      a.line3([(180,177,z),(330,177,z)],WEIGHT,6);a.line3([(185,177,z),(185,350,z)],STEEL,7);a.line3([(325,177,z),(325,350,z)],STEEL,7)
    s=(245+6*p,90+54*p,0);h=plus(s,(0,82,0));arms=[]
    for z in (-35,35):
      sh=shoulder(s,z);w=(245,177,z);e=arm_ik2(sh,w,46,43,1);arms.append((sh,e,w))
    legs=[(shoulder(h,z),plus(h,(0,62,z)),plus(h,(-26,109,z))) for z in (-17,17)]
    a.body(h,s,legs,arms)
 elif scene in ('fly','revfly'):
    if scene=='fly':
      a.bench3(157,331,270,65);h=(211,251,0);s=(291,251,0);legs=kink_legs(h,(175,287,0),(188,338,0))
      arms=[];ang=math.radians(8+78*p)
      for sg in (-1,1):
        sh=shoulder(s,sg*22);e=plus(sh,(0,-47*cos(ang),sg*47*sin(ang)));w=plus(e,(3,-39*cos(ang-.10),sg*39*sin(ang-.10)));arms.append((sh,e,w))
    else:
      a.bench3(151,210,274,55);a.segment((200,265,0),(283,181,0),10,10,WEIGHT);a.line3([(267,198,0),(267,350,0)],STEEL,6)
      h=(197,253,0);s=(253,193,0);legs=kink_legs(h,(177,292,0),(159,338,0));arms=[]
      ang=math.radians(6+84*p)
      for sg in (-1,1):
        sh=shoulder(s,sg*22);e=plus(sh,(0,45*cos(ang),sg*45*sin(ang)));w=plus(e,(0,43*cos(ang-.08),sg*43*sin(ang-.08)));arms.append((sh,e,w))
    a.body(h,s,legs,arms,head=(320,249,0) if scene=='fly' else None)
    for ar in arms:a.dumbbell(ar[2],True)
 elif scene=='skull':
    a.bench3(155,331,270,55);h=(210,251,0);s=(290,251,0);arms=[]
    for z in (-20,20):
      sh=shoulder(s,z);e=plus(sh,(0,-46,0));th=math.radians(180+103*p);w=plus(e,(43*sin(th),43*cos(th),0))
      # Head lies toward +x. Flexion travels in that direction.
      w=(e[0]+abs(w[0]-e[0]),w[1],z);arms.append((sh,e,w))
    a.body(h,s,kink_legs(h,(174,287,0),(185,338,0)),arms,head=(319,249,0));ezbar(a,arms[1][2][0],arms[1][2][1],110)
 elif scene=='preacher':
    a.bench3(135,201,256,53);a.segment((235,183,0),(287,244,0),9,9,WEIGHT);a.line3([(270,224,0),(270,350,0)],STEEL,7)
    h=(176,238,0);s=(204,161,0);legs=kink_legs(h,(218,276,0),(227,338,0));arms=[]
    for z in (-19,19):
      sh=shoulder(s,z);e=(241,190,z);v=angle(57+105*p,43);w=plus(e,(*v,0));arms.append((sh,e,w))
    a.body(h,s,legs,arms);ezbar(a,arms[1][2][0],arms[1][2][1],110)
 elif scene=='concurl':
    a.bench3(200,278,257,66);h=(229,240,0);s=(254,171,0);legs=[((229,240,-17),(273,278,-40),(278,338,-42)),((229,240,17),(273,278,40),(278,338,42))]
    sh=shoulder(s,22);e=(273,218,28);v=angle(14+132*p,43);w=plus(e,(*v,0));arms=[(shoulder(s,-22),(260,218,-28),(273,260,-40)),(sh,e,w)]
    a.body(h,s,legs,arms);a.dumbbell(w)
 elif scene=='crossover':
    h=(244,190,0);s=(255,109,0);arms=[]
    for sg in (-1,1):
      anchor=(157,71,sg*118);a.tower(a.p(anchor)[0],45,lift=15*p)
      sh=shoulder(s,sg*24)
      # Shoulder horizontal adduction and downward arc; hands meet without crossing.
      e=m3((247,126,sg*68),(286,139,sg*22),p);w=m3((262,137,sg*107),(331,161,sg*8),p);arms.append((sh,e,w));a.line3([anchor,w],STEEL,2)
    a.body(h,s,standing(),arms)
    for ar in arms:a.disk3(ar[2],5,WEIGHT)
 elif scene=='pallof':
    anchor=(240,123,-151);a.tower(a.p(anchor)[0],62,lift=14*p)
    arms=[]
    for z in (-22,22):
      sh=shoulder(s,z);w=(264+57*p,128,z*.22);e=(256+24*p,154-20*p,z);arms.append((sh,e,w))
    a.line3([anchor,(264+57*p,128,0)],STEEL,2);a.body(h,s,standing(),arms);a.disk3((264+57*p,128,0),6,WEIGHT)
 elif scene=='straightarm':
    tower=(370,58,0);a.tower(a.p(tower)[0],45,lift=25*p);h=(229,190,0);s=(252,112,0);arms=[]
    theta=math.radians(117-108*p)
    for z in (-25,25):
      sh=shoulder(s,z);u=(sin(theta),cos(theta),0);e=plus(sh,tuple(46*v for v in u));w=plus(e,tuple(43*v for v in u));arms.append((sh,e,w))
    w=arms[1][2];a.line3([tower,(w[0],w[1],0)],STEEL,2);a.body(h,s,standing(h,s),arms);a.bar(w[0],w[1],98,4)
 elif scene in ('vbar','singlelat'):
    h=(240,245,0);s=(240,163,0)
    a.tower(a.p((240,32,0))[0],30,lift=23*p);a.bench3(205,265,261,57)
    # knee lap pad in front of hip, separate from handle.
    a.line3([(277,269,-45),(277,269,45)],WEIGHT,11)
    legs=[((240,245,z),(278,282,z*1.55),(278,338,z*1.55)) for z in (-18,18)]
    arms=[]
    for sg in (-1,1):
      sh=shoulder(s,sg*22)
      if scene=='singlelat' and sg<0:w=(270,270,-26);e=(260,220,-25)
      else:
        w=(260,78+102*p,sg*(12 if scene=='vbar' else 31));e=(252,112+95*p,sg*(44-10*p))
      arms.append((sh,e,w))
    target=arms[1][2];a.line3([(240,32,0),(target[0],target[1]-8,0 if scene=='vbar' else target[2])],STEEL,2);a.body(h,s,legs,arms)
    if scene=='vbar':a.line3([arms[0][2],(target[0],target[1]-13,0),arms[1][2]],WEIGHT,5)
    else:a.disk3(target,5,WEIGHT)
 elif scene=='seatedcurl':
    a.bench3(148,244,251,49);a.rect((137,155,151,253),WEIGHT,3);h=(171,236,0);s=(156,155,0);k=(246,244,0)
    f2=add(k[:2],angle(86-131*p,73));f=(*f2,0)
    a.line([k[:2],f2],STEEL,5);a.rect((213,231,257,239),WEIGHT,3)
    arms=[(shoulder(s,z),(181,203,z),(221,235,z)) for z in(-17,17)]
    a.body(h,s,kink_legs(h,k,f),arms);pad=mix(k[:2],f2,.8);a.disk(add(pad,(0,8)),10,WEIGHT)
 elif scene=='hack':
    # Body and sled move together along a fixed inclined axis; feet stay at platform.
    a.line([(118,328),(283,70)],STEEL,8);a.line([(142,339),(307,81)],STEEL,8)
    f=(281,337,0);h=(224-44*p,197+71*p,0);s=plus(h,(-35,-74,0));k=ik(h[:2],f[:2],77,74,-1)
    a.segment(plus(h,(-14,8,0)),plus(s,(-14,-8,0)),11,11,WEIGHT)
    a.line3([plus(s,(3,-5,-29)),plus(s,(3,-5,29))],WEIGHT,11)
    a.plate((h[0]-36,h[1]+10),21);a.rect((258,345,320,350),STEEL,2)
    arms=[(shoulder(s,z),plus(s,(15,31,z)),plus(s,(18,3,z))) for z in(-19,19)]
    a.body(h,s,kink_legs(h,(*k,0),f),arms)
 elif scene=='stepup':
    # Deliberate stepping cycle, no jump. Keep stance foot on elevated platform through ascent.
    a.rect((280,275,372,350),'#526872',4);a.rect((280,275,372,282),'#82969b',2)
    q,lead,trail=phase(t,[(0,0,0,0),(.18,0,1,0),(.39,1,1,.65),(.53,1,1,1),(.61,1,1,1),(.78,0,1,0),(.94,0,0,0),(1,0,0,0)])
    ff=(237+69*lead,338-70*lead,0);rf=(220+116*trail,338-70*trail,0)
    h=(233+83*q,190-69*q,0);s=plus(h,(8*(1-q)*lead,-82,0));legs=[]
    for sg,f in [(-1,rf),(1,ff)]:
      k=ik(h[:2],f[:2],77,74,-1);legs.append((shoulder(h,sg*10),(*k,sg*10),shoulder(f,sg*10)))
    arms=[(shoulder(s,z),plus(s,(0,46,z)),plus(s,(0,89,z))) for z in (-19,19)];a.body(h,s,legs,arms)
    for ar in arms:a.dumbbell(ar[2])
 elif scene=='backext':
    a.rect((151,293,173,350),STEEL,3);a.segment((165,302,0),(229,239,0),9,9,STEEL);a.segment((208,251,0),(241,230,0),13,13,WEIGHT)
    a.line([(145,302),(177,302)],WEIGHT,12);a.rect((143,330,183,337),STEEL,2)
    h=(244,228,0);s2=add(h[:2],angle(132-91*p,82));s=(*s2,0);legs=kink_legs(h,(204,290,0),(163,331,0))
    arms=[(shoulder(s,z),plus(s,(-12,17,z)),plus(s,(14,12,z))) for z in (-15,15)]
    a.body(h,s,legs,arms)
 elif scene=='slbridge':
    a.mat(85,371);s=(288,330,0);alpha=math.radians(2+31*p);h=(s[0]-81*cos(alpha),s[1]-81*sin(alpha),0);f=(145,338,15)
    k=ik(h[:2],f[:2],77,74,-1)
    if k[1]>h[1]:k=ik(h[:2],f[:2],77,74,1)
    legs=[(shoulder(h,-15),plus(h,(-40,-53,-15)),plus(h,(-77,-16,-15))),(shoulder(h,15),(*k,15),f)]
    arms=[(shoulder(s,z),plus(s,(-35,2,z)),plus(h,(-36,-42,z))) for z in (-13,13)]
    a.body(h,s,legs,arms,head=(315,328,0))
 elif scene in ('boxjump','tuckjump'):
    if scene=='boxjump':
      a.rect((305,269,398,350),'#526872',4);a.rect((305,269,398,276),'#82969b',2)
      x,y,q=phase(t,[(0,220,0,0),(.18,215,0,.7),(.25,220,0,0),(.40,310,112,.28),(.50,333,70,.7),(.60,333,70,0),(.70,333,70,0),(.80,278,0,.4),(.90,220,0,0),(1,220,0,0)])
      f=(x,338-y,0);k2=add(f[:2],angle(180-29*q,74));h2=add(k2,angle(180+75*q,77));s2=add(h2,angle(180-30*q,82));h=(*h2,0);s=(*s2,0)
      arms=[(shoulder(s,z),plus(s,(-15+36*q,42,z)),plus(s,(-15+61*q,79-60*q,z))) for z in(-15,15)]
      a.body(h,s,kink_legs(h,(*k2,0),f),arms)
    else:
      lift,q,tuck=phase(t,[(0,0,0,0),(.23,0,.6,0),(.32,12,0,0),(.48,60,0,1),(.59,25,0,.1),(.66,0,.65,0),(.84,0,0,0),(1,0,0,0)])
      h=(240-14*q,190+55*q-lift,0);s=plus(h,(17*q,-82,0));k=(240+49*tuck+29*q,264-lift-89*tuck,0);f=(240-12*tuck,338-lift-96*tuck,0)
      arms=[(shoulder(s,z),plus(s,(28,23,z)),plus(s,(53,31,z))) for z in (-19,19)]
      a.body(h,s,kink_legs(h,k,f),arms)
 elif scene=='slrdl':
    f=(240,338,18);k=(243,264,18);h=(240-26*p,190+12*p,0);s=plus(h,(79*p,-82+63*p,0))
    # Free leg counterbalances the hinge, extending from hip toward rear.
    far_k=plus(h,(-75*p,73*(1-p)-3*p,-15));far_f=plus(far_k,(-74*p,73*(1-p)-2*p,0))
    arms=[(shoulder(s,z),plus(s,(0,45,z)),plus(s,(0,88,z))) for z in(-20,20)]
    a.body(h,s,[(shoulder(h,-15),far_k,far_f),(shoulder(h,15),k,f)],arms);a.dumbbell(arms[0][2])
 elif scene=='bandwalk':
    # Two lateral steps out and return; each foot moves in succession.
    l,r=phase(t,[(0,-25,25),(.15,-25,78),(.30,25,78),(.43,25,131),(.56,78,131),(.70,25,131),(.82,25,78),(.91,-25,78),(1,-25,25)])
    center=(l+r)/2;h=(240,221,center);s=(249,139,center)
    legs=[(shoulder(h,-15),(240,272,l),(240,338,l)),(shoulder(h,15),(240,272,r),(240,338,r))]
    arms=[(shoulder(s,z),plus(s,(22,38,z)),plus(s,(47,27,z))) for z in(-19,19)]
    a.body(h,s,legs,arms)
    a.line3([(240,259,l),(240,259,r+3)],'#c25d43',6);a.line3([(233,263,l),(233,263,r)],'#a84636',4)
 elif scene=='clam':
    a.mat(110,370);h=(200,324,0);s=(282,324,0)
    # Side-lying lower leg fixed, top thigh rotates outward about hip; feet remain together.
    feet=(144,334,0);k0=(155,284,-5);k1=(156,284-32*p,5+30*p)
    arms=[(shoulder(s,-12),(305,335,-12),(328,335,-12)),(shoulder(s,12),(270,341,12),(232,331,12))]
    a.body(h,s,[(shoulder(h,-7),k0,feet),(shoulder(h,7),k1,feet)],arms,head=(311,324,0))
 elif scene=='cossack':
    # Alternate right/left within one loop; only working knee bends, opposite leg extends.
    q,sg=phase(t,[(0,0,1),(.25,1,1),(.46,0,1),(.54,0,-1),(.78,1,-1),(1,0,-1)])
    shift=sg*53*q;h=(240,190+63*q,shift);s=plus(h,(12*q,-82,0));legs=[]
    for side in(-1,1):
      f=(240,338,side*89);hip=shoulder(h,side*14);target=(f[2],f[1]);kz,ky=ik((hip[2],hip[1]),target,77,74,-side if side*sg>0 else side)
      legs.append((hip,(240,ky,kz),f))
    arms=[(shoulder(s,z),plus(s,(30,25,z)),plus(s,(48,22,z))) for z in(-19,19)]
    a.body(h,s,legs,arms)
 elif scene=='landmine':
    anchor=(380,342,0);a.disk3(anchor,10,WEIGHT)
    # End travels on fixed-radius arc about anchored end. Hand remains attached.
    th=math.radians(218-15*p);w=(anchor[0]+290*sin(th),anchor[1]+290*cos(th),17)
    h=(190,190,0);s=(200,108,0)
    arms=[(shoulder(s,-14),plus(s,(-2,47,-14)),plus(s,(1,88,-14))), (shoulder(s,17),arm_ik2(shoulder(s,17),w,46,43,1),w)]
    a.line3([anchor,w],STEEL,8);a.disk3(w,15,WEIGHT);a.body(h,s,kink_legs(h,(191,264,0),(191,338,0)),arms)
 elif scene=='tibialis':
    a.rect((171,53,184,350),'#82959a',2);h=(188,190,0);s=(187,108,0);f=(239,338,0);k=(213,265,0)
    arms=[(shoulder(s,z),plus(s,(0,45,z)),plus(s,(0,88,z))) for z in(-15,15)]
    a.body(h,s,None,arms)
    for i,z in enumerate((-12,12)):a.leg3(shoulder(h,z),shoulder(k,z),shoulder(f,z),i==0,toe=(261,341-19*p,z))
 elif scene=='slcalf':
    a.rect((270,333,316,350),'#87969d',2);a.rect((321,92,331,350),STEEL,3)
    lift=18*p;f=(248,338-lift,15);k=(248,264-lift,15);h=(248,190-lift,0);s=(248,108-lift,0)
    arms=[(shoulder(s,-16),plus(s,(0,46,-16)),plus(s,(0,88,-16))),(shoulder(s,16),(292,147-lift,16),(326,147-lift,16))]
    a.body(h,s,None,arms);a.leg3(shoulder(h,-14),(231,264-lift,-14),(203,316-lift,-14),True);a.leg3(shoulder(h,15),k,f,False,toe=(274,328,15))
 elif scene=='pushpress':
    q,y,catch=phase(t,[(0,0,104,0),(.25,.36,127,0),(.39,0,48,1),(.47,0,23,1),(.62,0,23,1),(.84,0,104,0),(1,0,104,0)])
    h,s,k,f=crouch(q,75);arms=[]
    for sg in (-1,1):
      z=sg*(28 if catch<.5 else 32);sh=shoulder(s,sg*24);w=(s[0]+8,y,z);e=(s[0]+31*(1-catch),s[1]+28*(1-catch)-45*catch,z);arms.append((sh,e,w))
    a.body(h,s,kink_legs(h,k,f),arms);a.bar(s[0]+8,y,158,20)
 elif scene in ('cleanpull','snatchpull'):
    q,y,shrug=phase(t,[(0,1,306,0),(.22,.7,265,0),(.38,.28,210,0),(.50,0,184,1),(.59,0,193,0),(.84,.82,291,0),(1,1,306,0)])
    h,s,k,f=crouch(q*.85,84);s=plus(h,(51*q,-82+39*q,0));arms=[]
    for sg in(-1,1):
      z=sg*(42 if scene=='cleanpull' else 64);sh=shoulder(s,sg*24);w=(245,y,z);e=m3(sh,w,.51);arms.append((sh,e,w))
    a.body(h,s,kink_legs(h,k,f),arms);a.bar(245,y,174 if scene=='snatchpull' else 148,31)
 else:raise ValueError(scene)
 if scene in ('slbridge','clam','backext','fly','skull','inclinebar','seatedcurl'):
    return crop(a,(27,60,453,395))
 return crop(a)
def render3(row):
 id,scene,ver,dur,cam,cue=row;stem=id.replace(':','--')+f'-v{ver}';path=ROOT/'media'/(stem+'.mp4');poster=ROOT/'media'/(stem+'.jpg');n=dur*24
 if path.exists() or poster.exists():raise RuntimeError('Version already exists; use a clean scratch copy or new version: '+stem)
 proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-an','-c:v','libx264','-threads','2','-preset','fast','-crf','23','-pix_fmt','yuv420p','-profile:v','baseline','-level','3.0','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
 for i in range(n):
    im=draw3(scene,i/n)
    if i==0:im.save(poster,quality=84,optimize=True)
    proc.stdin.write(im.tobytes())
 proc.stdin.close()
 if proc.wait():raise RuntimeError(path)
 print(stem,path.stat().st_size,flush=True)
if __name__=='__main__':
 for row in ASSETS3:
  if not sys.argv[1:] or row[1] in sys.argv[1:]:render3(row)
