"""Library 1.2 catalog: starts from the reviewed 1.1 catalog, applies the owner's final decisions and the reconciliation with the
ChatGPT catalog review. Writes data/exercise-catalog-1.2.json (embedded in the app as EXCAT) and data/reconciliation-log.json.
Instruction text is original Trainer Log text (not RepDB, not Free Exercise DB)."""
import json
from pathlib import Path
H=Path(__file__).parent
c=json.load(open(H/'exercise-catalog.json'))
cr=json.load(open(H/'review/catalog-review.json')) if (H/'review/catalog-review.json').exists() else []
LOG=[]
def log(item,source,decision,why):LOG.append(dict(item=item,source=source,decision=decision,reason=why))

# ---- 1. additions that duplicated an existing library entry become aliases (never separate definitions)
DUP={'tl:pec-deck':('Butterfly',['Pec Deck','Pec Deck Fly','Machine Fly'],'Same seated machine fly (review group: alias recommended, rows 108 and 894). Existing library name kept so history and pictures stay valid.'),
 'tl:bulgarian-split-squat':('Split Squat with Dumbbells',['Bulgarian Split Squat','Rear Foot Elevated Split Squat','RFESS'],'Owner decision: same exercise (rows 735 and 876).'),
 'tl:nordic-hamstring-curl':('Natural Glute Ham Raise',['Nordic Hamstring Curl','Nordic Curl','Nordics'],'Review group: alias recommended (rows 274, 477, 881). The GHD version (#299) stays separate.'),
 'tl:chest-supported-db-row':('Dumbbell Incline Row',['Chest-Supported Dumbbell Row','Chest Supported Dumbbell Row'],'Review group: alias recommended (rows 227, 335, 889). Elbow path and grip to be confirmed when the animation is made.'),
 'tl:paused-bench-press':('Barbell Bench Press - Medium Grip',['Paused Bench Press'],'Owner variation architecture: Paused is a variation label, not a separate exercise.')}
ALIASES=[];keep=[]
for a in c['additions']:
    if a['id'] in DUP:
        to,names,why=DUP[a['id']];x=dict(to=to,names=names,note=why)
        if a['id']=='tl:paused-bench-press':x['v']={'paused bench press':'paused'}
        ALIASES.append(x);log(a['name'],'Library 1.1 addition','converted to alias of "%s"'%to,why)
    else:keep.append(a)
ALIASES.append(dict(to='SkiErg',names=['Ski Machine','Ski Erg'],note='The owner logs this as "ski machine"; it was shown a rowing machine.'))

# ---- 2. metadata corrections accepted from the catalog review (others declined, with reasons)
def fix(name,**kw):
    for a in keep:
        if a['name']==name:
            a.update(kw);return
fix('Copenhagen Plank',primary=['adductors','abdominals'],secondary=['glutes'],equipment='bench');log('Copenhagen Plank','catalog review','accepted: primary adductors + abdominals, secondary glutes','Review correction matches the movement.')
fix('Kettlebell Rack Hold',primary=['abdominals','shoulders']);log('Kettlebell Rack Hold','catalog review','accepted in part: shoulders added to primary','Rack holds load the shoulder girdle and trunk.')
fix('Landmine Press',primary=['shoulders','chest'],secondary=['triceps']);log('Landmine Press','catalog review','accepted: chest added to primary','Angled press loads the upper chest.')
fix('SkiErg',primary=['lats','abdominals','triceps']);log('SkiErg','catalog review','accepted: abdominals added to primary','Trunk flexion drives the pull.')
fix('Sandbag Carry',secondary=['middle back','glutes','quadriceps']);log('Sandbag Carry','catalog review','accepted in part: glutes and quadriceps added as secondary','Whole-body carry.')
for n,why in [('Cossack Squat','kept adductors as primary (lateral pattern)'),('Heel-Elevated Squat','kept quadriceps only as primary (heel wedge emphasises quads)'),('Banded Lateral Walk','kept abductors (gluteus medius is an abductor)'),('Clamshells','kept abductors'),('Toes to Bar','kept abdominals only: the vocabulary has no hip flexors'),('Bench Hollow Hold','kept abdominals only (not a quadriceps exercise)')]:log(n,'catalog review','declined: '+why,'Own review of the movement.')
log('Tracking labels (293 rows "needs review")','catalog review','not adopted wholesale','They are suggestions, not data. Only explicit corrections were used. Types come from catalog data.')
log('Loaded carries / holds (load + distance or duration)','catalog review','limitation recorded','The Time type records time + weight, the Distance type records distance + time (no load). Loaded carries need the load typed in the exercise note until a load field is added. Needs owner decision.')
log('Band resistance level','catalog review','limitation recorded','Banded exercises use Bodyweight reps; the band level can be typed in the + Weight field or note. A real band-level field needs owner decision.')

# ---- 3. new definitions (original text). id, name, aliases, equipment detail, eq group, pattern, primary, secondary, force, mechanic, level, track, steps
N=[
("captains-chair-leg-raise","Captain's Chair Leg Raise",["captains chair leg raise","vertical knee raise station"],"captain's chair (forearm pads)","machine","Hip flexion, trunk",["abdominals"],["quadriceps","forearms"],"pull","compound","intermediate","bw",
 ["Stand in the chair with your forearms on the pads and your back flat against the backrest.","Let your legs hang without swinging.","Raise your knees (or straight legs) toward your chest while curling your pelvis up.","Lower slowly until the legs hang straight, then repeat."]),
("shrug","Shrug",["shrugs"],"barbell or dumbbells","other","Scapular elevation",["traps"],["forearms"],"pull","isolation","beginner","w",
 ["Stand tall holding the load at your sides with arms straight.","Lift your shoulders straight up toward your ears without rolling them.","Pause briefly at the top.","Lower slowly to a full stretch and repeat. Choose Barbell or Dumbbell as the variation if you want them tracked separately."]),
("bird-dog","Bird Dog",["birddog"],"bodyweight","body only","Quadruped, anti-rotation",["abdominals","lower back"],["glutes","shoulders"],"static","isolation","beginner","bw",
 ["Start on hands and knees with hands under shoulders and knees under hips.","Brace your trunk and keep your back flat.","Reach one arm forward and the opposite leg back until both are level with your body.","Hold a moment without twisting, return, and switch sides."]),
("dumbbell-romanian-deadlift","Dumbbell Romanian Deadlift",["db rdl","dumbbell rdl"],"dumbbells","dumbbell","Hip hinge",["hamstrings","glutes"],["lower back","forearms"],"pull","compound","beginner","w",
 ["Stand holding dumbbells in front of your thighs with soft knees.","Push your hips back and slide the dumbbells down your legs, keeping your back flat.","Lower until you feel a strong hamstring stretch.","Drive your hips forward to stand tall."]),
("single-leg-dumbbell-romanian-deadlift","Single-Leg Dumbbell Romanian Deadlift",["single leg romanian deadlift","single leg rdl","one leg rdl"],"dumbbell(s)","dumbbell","Hip hinge, single leg",["hamstrings","glutes"],["lower back","abductors"],"pull","compound","intermediate","w",
 ["Stand on one leg holding a dumbbell in the opposite hand or both hands.","Hinge at the hip, sending the free leg straight back as your torso lowers.","Keep your hips square to the floor and your back flat.","Return to standing by driving the hip forward. Finish all reps on one side, then switch."]),
("single-leg-press","Single-Leg Leg Press",["single leg press","one leg press"],"leg press machine","machine","Squat, single leg",["quadriceps","glutes"],["hamstrings"],"push","compound","beginner","w",
 ["Sit in the leg press and place one foot centered on the platform.","Release the safeties and lower the sled until the knee is well bent.","Keep your hips down on the seat.","Press back up without locking the knee. Finish one side, then switch."]),
("overhead-lunge","Overhead Lunge",["overhead walking lunge"],"barbell or plate held overhead","barbell","Lunge, overhead",["quadriceps","glutes"],["shoulders","abdominals","hamstrings"],"push","compound","advanced","w",
 ["Hold the load overhead with locked arms and ribs down.","Step forward into a lunge, keeping your trunk upright.","Lower until both knees are bent about ninety degrees.","Push through the front foot to stand or step into the next rep. Confirm in the note whether you walk or stay in place."]),
("barbell-split-squat","Barbell Split Squat (Stationary)",["barbell split squat","stationary barbell split squat"],"barbell, rack","barbell","Split squat",["quadriceps","glutes"],["hamstrings","adductors"],"push","compound","intermediate","w",
 ["Set the bar on your upper back and take a long stride, feet staying in place.","Brace and lower your back knee straight down toward the floor.","Keep your front heel flat and your torso upright.","Drive up through the front foot. Finish one side, then switch. This is not the jumping version."]),
("pendlay-row","Pendlay Row",[],"barbell","barbell","Pull, horizontal",["middle back","lats"],["biceps","lower back","forearms"],"pull","compound","intermediate","w",
 ["Set up over a barbell on the floor with your back flat and torso close to parallel.","Grip just outside your knees.","Pull the bar explosively to your lower chest or upper stomach.","Lower it to the floor and reset fully before each rep."]),
("dumbbell-snatch","Dumbbell Snatch",["single arm dumbbell snatch"],"dumbbell","dumbbell","Olympic, single arm",["shoulders","glutes"],["hamstrings","traps","quadriceps"],"pull","compound","advanced","w",
 ["Stand over a dumbbell on the floor with a flat back and one hand on it.","Drive through your legs and hips, pulling the dumbbell close to your body.","Punch it overhead in one motion and lock your arm.","Lower under control and reset. Finish one arm, then switch."]),
("two-hand-kettlebell-swing","Two-Hand Kettlebell Swing",["kettlebell swing","two hand kb swing","american kettlebell swing"],"kettlebell","kettlebells","Hip hinge, ballistic",["glutes","hamstrings"],["lower back","shoulders","abdominals"],"pull","compound","intermediate","w",
 ["Stand with feet a bit wider than your hips and hold the kettlebell in both hands.","Hike it back between your legs, hinging at the hips.","Snap your hips forward so the bell floats to chest height.","Let it fall back and hinge again. Your arms guide the bell, they do not lift it."]),
("trap-bar-carry","Trap Bar Carry",["trap bar farmer carry"],"trap bar","barbell","Carry",["forearms","traps"],["glutes","abdominals","quadriceps"],"pull","compound","beginner","ds",
 ["Load the trap bar and stand inside it, then lift using your legs.","Stand tall with shoulders back and the bar level.","Walk with short steady steps for the set distance.","Set the bar down under control. Note the load in the exercise note."]),
("assisted-dip","Assisted Dip",["assisted dips","dip machine assisted"],"assisted dip machine or band","machine","Push, vertical",["triceps","chest"],["shoulders"],"push","compound","beginner","as",
 ["Set the assistance (more assistance = easier) and grip the handles.","Step on the support and lift your body with straight arms.","Lower until your upper arms are about parallel to the floor.","Press back up. Log the assistance in the weight field."]),
("wall-supported-tibialis-raise","Wall-Supported Tibialis Raise",["tibialis raise","wall tib raise"],"wall","body only","Ankle dorsiflexion",["calves"],[],"pull","isolation","beginner","bw",
 ["Lean your back against a wall with your feet a step in front of you.","Keep your legs straight and heels on the floor.","Pull your toes up toward your shins as far as you can.","Lower slowly and repeat."]),
("reverse-nordic-curl","Reverse Nordic Curl",["reverse nordic"],"padded surface","body only","Knee extension, eccentric",["quadriceps"],["abdominals"],"push","isolation","advanced","bw",
 ["Kneel on a pad with hips extended and your body upright.","Lean back slowly from the knees, keeping hips forward and trunk straight.","Go only as far as you can control.","Pull back up to the start with your thighs."]),
("single-leg-calf-raise","Single-Leg Calf Raise",["one leg calf raise"],"step or platform","body only","Calf raise",["calves"],[],"push","isolation","beginner","bw",
 ["Stand on one foot with the ball of that foot on a step, holding something for balance.","Lower the heel below the step for a stretch.","Rise as high as you can on the toes.","Lower slowly. Finish one side, then switch. Add a dumbbell in the + Weight field if needed."]),
("depth-drop","Depth Drop",["drop landing","landing drill"],"low box","other","Landing mechanics",["quadriceps","glutes"],["calves","hamstrings"],"","compound","intermediate","bw",
 ["Stand tall on a low box, toes near the edge.","Step off (do not jump) and land on both feet.","Absorb the landing by bending hips and knees, chest up.","Hold the landing for a second, then step back up. This is a landing drill, not a jump."]),
("bosu-ball-squat","BOSU Ball Squat",["bosu squat"],"BOSU ball","other","Squat, unstable surface",["quadriceps","glutes"],["hamstrings","abdominals"],"push","compound","intermediate","bw",
 ["Stand on the BOSU (dome up or flat side up, note which in the exercise note) with feet hip width apart.","Brace and sit your hips back and down.","Keep your knees tracking over your toes.","Stand back up without letting the BOSU tilt."]),
("bosu-ball-push-up","BOSU Ball Push-Up",["bosu push up","bosu pushup"],"BOSU ball","other","Push, horizontal, unstable",["chest","triceps"],["shoulders","abdominals"],"push","compound","intermediate","bw",
 ["Place your hands on the BOSU (note dome up or down in the exercise note) in a plank.","Keep your body in a straight line.","Lower your chest toward the BOSU.","Press back up without letting the BOSU wobble."]),
("bosu-ball-crunch","BOSU Ball Crunch",["bosu crunch"],"BOSU ball","other","Trunk flexion",["abdominals"],[],"pull","isolation","beginner","bw",
 ["Sit then lie back with the BOSU dome under your lower back, feet on the floor.","Place your hands by your head or across your chest.","Curl your shoulders up off the BOSU.","Lower with control, keeping the BOSU steady."]),
("wagon-romanian-deadlift","Wagon Romanian Deadlift",["wagon rdl"],"wagon / plate-loaded rig","other","Hip hinge",["hamstrings","glutes"],["lower back"],"pull","compound","intermediate","w",
 ["Set up the rig as you use it with the load stable and your feet planted.","Hinge at the hips with a flat back.","Lower until you feel a hamstring stretch.","Drive your hips forward to stand. Describe the rig in the exercise note so the exercise can be demonstrated correctly."]),
("cable-lat-pullover","Cable Lat Pullover",["lat pullover","cable pullover","straight arm pulldown"],"cable, rope or bar","cable","Straight-arm pull",["lats"],["triceps","abdominals","shoulders"],"pull","isolation","beginner","w",
 ["Stand facing a high cable and hold the attachment with straight arms.","Hinge slightly forward and keep your arms nearly straight.","Sweep the attachment down to your thighs by driving your upper arms back.","Return slowly overhead until you feel a lat stretch."]),
("standing-cable-row","Standing Cable Row",["standing row cable"],"cable","cable","Pull, horizontal, standing",["middle back","lats"],["biceps","abdominals"],"pull","compound","beginner","w",
 ["Stand facing a cable station with feet hip width apart and a slight hinge.","Hold the handle with arms extended.","Row the handle to your ribs without leaning back.","Return slowly and keep your trunk still."]),
]
GAP_ADD={x[1] for x in N}
for x in N:
    a=dict(id='tl:'+x[0],name=x[1],aliases=x[2],equipment=x[3],eq=x[4],pattern=x[5],primary=x[6],secondary=x[7],force=x[8],mechanic=x[9],level=x[10],category='strength',track=x[11],steps=x[12])
    keep.append(a);log(x[1],'catalog review / owner decision','added definition (no media)','Review gap list, owner decision, or correction for a wrong media association. Original text.')

# ---- 4. variation registry: canonical exercise (by canonical key list) -> options
V=[
 dict(keys=['squat','barbell squat','back squat','barbell full squat','olympic squat'],opts=[['high-bar','High bar'],['low-bar','Low bar'],['band','Band-resisted'],['paused','Paused']]),
 dict(keys=['arnold press','arnold dumbbell press'],opts=[['seated','Seated'],['standing','Standing']]),
 dict(keys=['cable row','seated cable row'],opts=[['low','Low row'],['high','High row'],['standing','Standing']]),
 dict(keys=['lat pulldown','lat pulldown machine'],opts=[['wide','Wide grip'],['close','Close grip'],['neutral','Neutral grip'],['underhand','Underhand']]),
 dict(keys=["captain's chair leg raise","captains chair leg raise"],opts=[['bent-knees','Bent knees'],['straight-legs','Straight legs']]),
 dict(keys=['dumbbell shoulder press'],opts=[['seated','Seated'],['standing','Standing']]),
 dict(keys=['bench','bench press','barbell bench press medium grip'],opts=[['paused','Paused']]),
 dict(keys=['shrug'],opts=[['barbell','Barbell'],['dumbbell','Dumbbell']]),
 dict(keys=['pallof press'],opts=[['standing','Standing'],['half-kneeling','Half-kneeling']]),
 dict(keys=['landmine press'],opts=[['standing','Standing'],['half-kneeling','Half-kneeling']]),
]

# ---- 5. merge table (39 rows from 1.1, adjusted to the owner's final decisions) + new rows
M=[dict(m) for m in c['merges']]
byfrom={m['from']:m for m in M}
def setrow(f,**kw):
    byfrom[f].update(kw)
M=[m for m in M if m['from']!='shrug']   # owner: Shrug stays Shrug (generic), never auto-assigned to dumbbell shrug
log('shrug -> dumbbell shrug','owner decision','merge removed','Historical Shrug records stay unspecified; Barbell/Dumbbell are optional variations of Shrug.')
for m in M:
    f=m['from']
    if f=='leg raise':m.update(to="captain's chair leg raise",status='ready',note="Owner: Captain's Chair Leg Raise; straight legs only where confirmed, so the variation is left unspecified.",**{'class':'Naming inconsistency'})
    if f=='knee raise':m.update(to="captain's chair leg raise",status='ready',v='bent-knees',note='Owner: Bent knees variation of Captain\'s Chair Leg Raise. Hanging leg raises from a bar stay separate.',**{'class':'Variation of canonical exercise'})
    if f=='squat band':m.update(status='ready',v='band',note='Owner: Squat, Band-resisted variation.',**{'class':'Variation of canonical exercise'})
    if f=='hb squat':m.update(status='ready',v='high-bar',note='Owner: Squat, High bar variation.',**{'class':'Variation of canonical exercise'})
    if f=='high cable row':m.update(status='ready',v='high',note='Owner: Cable Row, High row variation.',**{'class':'Variation of canonical exercise'})
    if f=='low row':m.update(v='low',note='Owner answered cable row; the name records a low row.')
    if f=='lat pulldown wide':m.update(status='ready',v='wide',note='Owner: Lat Pulldown, Wide grip variation.',**{'class':'Variation of canonical exercise'})
    if f=='single arm dumbbell row':m.update(status='ready',note='Owner: "Dumbbell Row" means one arm at a time. Bilateral bent-over dumbbell rows stay separate.',**{'class':'Naming inconsistency'})
    if f=='standing arnold press':m.update(v='standing',note='Owner: one Arnold Press entry; Standing variation.',**{'class':'Variation of canonical exercise'})
    if f=='seated dumbbell shoulder press':m.update(v='seated',note='The name records seated.')
    if f=='curl up':m.update(to='Sit-Up',note='Owner: regular Sit-Up.')
    if f=='cable twist':m.update(note='Owner: Pallof Rotation (intentional torso rotation). Anti-rotation Pallof Press stays separate.')
    if f=='shoulder press':m.update(note='Owner: confirmed Dumbbell Shoulder Press.')
def row(f,t,cl,st,note,v=None):
    r=dict({'from':f,'to':t,'class':cl,'status':st,'note':note})
    if v:r['v']=v
    M.append(r)
row('low bar squat','squat','Variation of canonical exercise','ready','Owner: Squat, Low bar variation.','low-bar')
row('high bar squat','squat','Variation of canonical exercise','ready','Owner: Squat, High bar variation.','high-bar')
row('pause squat','squat','Variation of canonical exercise','hold','Paused is a Squat variation label. Held: you did not list this name.','paused')
row('paused squat','squat','Variation of canonical exercise','hold','Paused is a Squat variation label. Held: you did not list this name.','paused')
row('standing cable row','cable row','Variation of canonical exercise','hold','Cable Row, Standing variation. Held: until you confirm the old entries really were standing rows.','standing')
log('Existing-vs-existing alias groups (5 of 9)','catalog review','recommended only, not applied','Hammer-grip incline DB, seated bench knee tuck, front dumbbell raise, seated DB press, overhead rope extension: each changes how existing library entries are listed. Listed in docs for per-group approval.')

# ---- 6. confirmed incorrect media associations (hidden per exercise name, assets untouched)
MH=[
 dict(name='bird dog',wrong='superman',why='Shows a Superman (prone back extension), not a quadruped bird dog.'),
 dict(name='lat pullover',wrong='straight arm dumbbell pullover',why='Shows a dumbbell pullover; the owner does this on a cable.'),
 dict(name='standing cable row',wrong='seated cable rows',why='Shows a seated row.'),
 dict(name='single leg romanian deadlift',wrong='romanian deadlift',why='Shows a two-leg RDL.'),
 dict(name='ski machine',wrong='rowing stationary',why='Shows a stationary rowing machine.'),
 dict(name='bosu ball crunch',wrong='exercise ball crunch',why='Shows a stability-ball crunch.'),
 dict(name='overhead lunge',wrong='barbell lunge',why='Shows a barbell lunge, not an overhead lunge (owner reported earlier).'),
]
cat=dict(version='1.2',note=c['note'].replace('1.1','1.2'),additions=keep,aliases=ALIASES,variations=V,merges=M,archive=c['archive'],media_hide=MH)
json.dump(cat,open(H/'exercise-catalog-1.2.json','w'),indent=1,ensure_ascii=False)
json.dump(LOG,open(H/'reconciliation-log.json','w'),indent=1,ensure_ascii=False)
print('additions',len(keep),'aliases',len(ALIASES),'merge rows',len(M),'targets',len({m['to'] for m in M}),'variation sets',len(V),'hide',len(MH),'log',len(LOG))
