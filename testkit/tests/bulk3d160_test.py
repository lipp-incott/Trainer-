"""1.6.0 bulk import of 3D demonstrations: mapping, review queue, candidates, thumbnails made from the motions, and the lookup in both apps.
Checks: every pair is an exact name and id of the app; the queue and the rejected ones never show a motion; old rows and the approval are untouched; the private ranking never gets into the
repository; names the owner confirmed as the same exercise lead to the motion without changing a record; nothing loads before it is asked for; motions of every kind of equipment play, right and wrong."""
import json,re,subprocess,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p20_common import *
chk=Checks()
D=ROOT/'tools/demo3d';sys.path.insert(0,str(D));import embed as E,import_bulk as B
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
C=read(D/'candidates.json')['motions'];M=read(D/'mapping.json')['rows'];Q=read(D/'review-queue.json')['rows'];A=read(D/'approvals.json')['approved'];TH=read(ROOT/'tools/thumbnails/mapping.json')['map']
key=lambda m:(m['name'],m['variation']);names=lambda m:[m['name'],*m.get('also',[])];al={key(m):m for m in C[:23]+M};reused={(a,b):c for a,b,c in read(D/'reused.json')['rows']};from motions.retime import SPECS;retimed={(n,v):(base,review,profile) for n,v,base,review,profile in SPECS}
N=len(list((E.DIR/'clips').glob('*.bin')));chk('B1 at least 271 different movements are imported, and every clip belongs to one',N>=271 and len({m['motion'] for m in C})==N,len({m['motion'] for m in C}))
chk('B2 each exercise and variation is listed once, in the candidates and in the mapping',len({key(m) for m in C})==len(C) and len({key(m) for m in M})==len(M))
chk('B3 nothing is both matched and in the review queue',not {key(m) for m in C+M}&{key(q) for q in Q},{key(m) for m in C+M}&{key(q) for q in Q})
chk('B4 every row in the queue has a reason, and a similar motion where it is only questionable',all(q['reason'].strip() and q['status'] in('questionable','unmatched') and (q['nearest'] or q['status']=='unmatched') for q in Q))
chk('B5 every imported row comes from the verified mapping, first 23, declared timing variants, later matches of reused.json or Trainer Log originals',all(reused.get(key(m))==m['motion'] or (al.get(key(m),{}).get('motion')==m['motion'] and al[key(m)]['id']==m['id']) or (retimed.get(key(m))==(m['motion'],m.get('review'),m.get('timing'))) or (m['motion'].endswith('-tl1') and m['motion'] in E.C['own'] and (m['id'] in E.ids or m['id']=='name:'+E.exkey(m['name']))) for m in C))
chk('B6 source motions have distinct mistakes; newly authored timing variants are correct-form-only',all((not m['mistakes'] if key(m) in retimed else len(m['mistakes'])>=2) and len({x[0] for x in m['mistakes']})==len(m['mistakes']) for m in C))
T=E.table(C);r=subprocess.run([sys.executable,str(D/'embed.py'),'--check'],capture_output=True,text=True);chk('B7 all files of all candidates are there and belong together, the app has the current table',len(T)>=200 and r.returncode==0,[len(T),r.stderr])
ck=read(D/'review/checked.json');nl=len(ck['movements']);ck={**ck['movements'],**{k:v for x in ck['more'] for k,v in x['movements'].items()}};chk('B8 the import approves nothing: every approval is either the owner\'s own review or on a list the owner approved, and the lists hold nothing that is not imported',all(a['owner'].startswith(('2026-12-30 04:45 UTC','2026-12-31 ','2027-01-01 07:45 UTC: "Yes, except ones I flag as doubtful"','2027-01-01 18:55 UTC: "Yes, approve on your check"','2027-01-01 19:15 UTC: "Yes, all three"','2027-01-01 19:42 UTC: "Yes, back foot on a bench"','2027-01-01 18:','2027-01-01 21:','2027-01-01 22:')) and (a['motion'] in ck or next(m for m in C if key(m)==(a['name'],a['variation'])).get('review') in ck or 'approved in the review page' in a['owner'] or a['motion']=='barbell-deadlift-tl1') for a in A) and set(ck)<={m.get('review',m['motion']) for m in C} and (nl,len(ck))==(190,636) and next(m for m in C if key(m)==('Deadlift',''))['motion']=='barbell-deadlift-tl1')
used={p.name[:-len('-male.bin')] for p in (E.DIR/'clips').glob('*.bin')};chk('B9 no motion file without a candidate',used=={m['motion'] for m in C},used^{m['motion'] for m in C})
allowed={'name','variation','id','motion','also'};chk('B10 mapping and queue hold names, ids and reasons only: no counts, no dates, no rank',all(set(r)<=allowed for r in M) and all(set(r)=={'name','variation','nearest','status','reason'} for r in Q))
with tempfile.TemporaryDirectory() as t:
    run=lambda *a:subprocess.run([sys.executable,'-I',str(D/'import_bulk.py'),*a],capture_output=True,text=True)
    r=run('--report');chk('B11 the progress report runs',r.returncode==0 and 'imported movements' in r.stdout and str(N) in r.stdout,r.stderr)
    r=run(t);chk('B12 another checkout than the pinned commit is refused',r.returncode!=0 and 'pinned' in r.stderr,r.stderr)
r=(D/'import_bulk.py').read_text();chk('B13 a priority list inside the repository is refused','if ROOT in f.parents:sys.exit' in r)
def rgb(f):
    from PIL import Image
    im=Image.open(f);return im.format,im.size
mine=sorted({a for _,_,a in TH if a.startswith('m3d-')});motions={m['motion'] for m in C};gone={m['motion'] for m in read(D/'candidates.json')['rejected']}
chk('B14 pictures made from motions: 512 px WebP, small, each from an imported motion, or from one the owner took out (a logged workout keeps its picture)',mine and all(rgb(ROOT/f'media/thumbs/{a}.webp')==('WEBP',(512,512)) and (ROOT/f'media/thumbs/{a}.webp').stat().st_size<40000 and (a[4:] in motions or a[4:] in gone) for a in mine),len(mine))
REV=json.dumps(T);S=B.same();srv,base=serve()
GL=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--ignore-gpu-blocklist']
SEED="""()=>{const c=OWN();c.sessions.push({id:'b1',date:td(),name:'Bulk day',ex:['Bench','Hip Thrust','Kettlebell Swings','Curl','Ab Wheel'].map(n=>({n,sl:[{w:'100',r:'5',d:1}],id:'x'+n}))});const s=JSON.stringify(db)+JSON.stringify(pref);return s}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=GL)
    for app in('coach','client'):
        T_=lambda s:f'[{app}] {s}';ctx,pg,errs=open_app(b,base,app);ev=pg.evaluate;req=[];pg.on('request',lambda r:req.append(r.url))
        ks=sorted({n for m in C+M for n in names(m)}|{q['name'] for q in Q}|set(S)|{'KB Rows','DB Bench Presses','T.Bar/Row','Pull-ups','  Rdl '});a=ev("L=>L.map(exKey)",ks);chk(T_('C1 the import reads names as the app does'),a==[B.exkey(k) for k in ks],[(k,x,B.exkey(k)) for k,x in zip(ks,a) if x!=B.exkey(k)][:5])
        a=ev("()=>{const o={};for(const r of XC){for(const n of r.same||[])o[exKey(n)]=[exKey(r.to),''];for(const v of Object.keys(r.vr||{}))for(const n of r.vr[v])o[exKey(n)]=[exKey(r.to),v]}return o}");chk(T_('C2 and the table of other names'),a=={k:list(v) for k,v in S.items()})
        a=ev("L=>L.map(n=>exId(n)||'name:'+exKey(n))",[n for m in C+M for n in names(m)]);w=[m['id'] for m in C+M for n in names(m)];chk(T_('C3 every row carries the id the app uses'),a==w,[x for x in zip(w,a) if x[0]!=x[1]][:5])
        a=ev("L=>L.filter(([n,v])=>v&&!vOpts(n).some(o=>o[0]===v))",[[m['name'],m['variation']] for m in C+M if m['name'] not in('Leg Extension','Bench Press')]);chk(T_('C4 every variation exists in the app'),not a,a)
        a=ev("L=>L.filter(([n,v])=>d3Find(n,v))",[list(key(m)) for m in C]);own={tuple(x) for x in a};w={(x['name'],x['variation']) for x in A};chk(T_('C5 release: exactly the approved exercises and variations have a 3D button'),own==w,sorted(own^w));ev(D3ONE)
        a=ev("()=>[['Barbell Deadlift',''],['Conventional Deadlift',''],['Deficit Deadlift',''],['Pause Deadlift',''],['Deadlift','paused'],['Romanian Deadlift',''],['SSB Squat','']].map(([n,v])=>(d3Find(n,v)||{}).m||'')");chk(T_('C6 with only the Deadlift approved: its confirmed other names lead to it, its variations do not'),a==['barbell-deadlift-tl1','barbell-deadlift-tl1','','','','',''],a)
        ev("t=>{window.TL_D3_REVIEW=JSON.parse(t)}",REV);before=ev(SEED)
        a=ev("L=>L.map(([n,v])=>(d3Find(n,v)||{}).m||'')",[[n,m['variation']] for m in C for n in names(m)]);w=[m['motion'] for m in C for n in names(m)];chk(T_('C7 review copy: every candidate opens its own motion'),a==w,[x for x in zip(w,a) if x[0]!=x[1]][:5])
        a=ev("L=>L.filter(([n,v])=>d3Find(n,v))",[[q['name'],q['variation']] for q in Q]);chk(T_('C8 nothing in the review queue has a motion'),not a,a)
        a=ev("()=>[['Bench',''],['Close Grip Bench',''],['CG Bench','paused'],['Pause Bench',''],['Curl',''],['Lawn Mower',''],['Incline',''],['Tempo Squat',''],['Hb Squat',''],['Underhand Machine',''],['Tricep','rope'],['Neutral Grip Lat Pulldown',''],['Bench','close-grip'],['Dumbbell Bench Press with Neutral Grip',''],['Chest Fly',''],['Shoulder Press','standing']].map(([n,v])=>(d3Find(n,v)||{}).m||'')")
        w=['barbell-bench-press','barbell-close-grip-bench-press','','barbell-bench-press','dumbbell-curl','dumbbell-single-arm-row','','','','machine-underhand-pulldown-tl1','cable-rope-pushdown','neutral-grip-lat-pulldown','barbell-close-grip-bench-press','neutral-grip-dumbbell-bench-press','machine-pec-fly',''];chk(T_('C9 logged names lead to the exercise the owner confirmed, never to another variation, and names nobody confirmed (Incline, Shoulder Press) lead nowhere'),a==w,list(zip(w,a)))
        # every name of the table XC, with every variation: a motion only for confirmed ones, and always the one of that exercise and variation
        W={(E.exkey(n),v):m['motion'] for m in C for n in names(m) for v in [m['variation']]};bad=[];con={};opn=set()
        for k,v,n,ok in E.reach():(con.__setitem__(n,(k,v)) if ok else opn.add(n))
        own={E.exkey(n) for m in C for n in names(m)};L=[n for n in [*con,*opn] if E.exkey(n) not in own];a=ev("L=>L.map(n=>(d3Find(n,'')||{}).m||'')",L)
        for n,x in zip(L,a):
            if x!=(W.get(con[n],'') if n in con else ''):bad.append([n,x])
        chk(T_('C9b all %d other names: %d confirmed ones open their own motion, %d open ones nothing'%(len(L),sum(n in con for n in L),sum(n not in con for n in L))),not bad and len(L)>100,bad[:5])
        a=ev("L=>L.map(([n,v])=>vLab(n,v))",[list(key(m)) for m in C]);w=[E.label(*key(m)) for m in C];chk(T_('C9c the label an approval is pinned to is the one the app shows'),a==w,[x for x in zip(w,a) if x[0]!=x[1]][:5])
        # wrong equipment and near names, with every candidate switched on
        a=ev("L=>L.filter(([n,v])=>d3Find(n,v)).map(x=>[...x,d3Find(...x).m])",[[n,v] for n in('Trap Bar Deadlift 2','Dumbbell Deadlifts Slow','Kettlebell Deadlift','Smith Machine Deadlift','Machine Squat','Dumbbell Pulldown','Band Bench Press','Cable Bench','Kettlebell Bench Press','Machine Deadlift','Barbell Pulldown','Delt Fly wCable','Kettlebell Front Box Squat','Band Deadlift','EZ Bar Bench Press') for v in('','paused','close-grip')]+[['Squat','close-grip'],['Deadlift','close'],['Deadlift','wide'],['Leg Press','rope'],['Bench Press','dumbbell'],['Reverse Fly','rope'],['Barbell Deadlift','deficit ']]);chk(T_('C9d another equipment, a similar name or a variation of another exercise gets nothing'),not a,a)
        a=ev("()=>{const o=[],f=n=>!!d3Find(n,'');const t=n=>{const k=exKey(n),b=CATNK[k];CATNK[k]={id:'cx:t',name:n,custom:1};o.push(f(n));if(b)CATNK[k]=b;else delete CATNK[k]};t('Deadlift');t('Conventional Deadlift');t('Bench');o.push(f('Deadlift'),f('Conventional Deadlift'),f('Bench'));return o}");chk(T_('C9e an own exercise with the name or another name of an approved one gets nothing'),a==[False]*3+[True]*3,a)
        a=ev("()=>{const o=[],t=(k,v)=>{const b=pref[k],q=pref.exmid;pref[k]={...(b||{}),...v};o.push(!!d3Find('Bench',''));if(b===undefined)delete pref[k];else pref[k]=b;if(q===undefined)delete pref.exmid;else pref.exmid=q};t('gmap',{'Bench Press':'x'});t('exmap',{'Bench Press':5});t('gmap',{Bench:'x'});t('alias',{Bench:'My press'});o.push(!!d3Find('Bench',''));return o}");chk(T_('C10 an own picture, match or rename of either name turns that off'),a==[False]*4+[True],a)
        a=ev("L=>L.filter(([n,v])=>!xtFile(n,v))",[[n,m['variation']] for m in C for n in names(m)]);chk(T_('C11 every imported exercise has a thumbnail'),not a,a)
        a=ev("()=>['Bench Press','Squat','Lunge','Leg Press','Curl','Deadlift','Bicep Curl','Hip Thrust','Lat Pulldown','Reverse Fly'].map(n=>xtFile(n,''))");chk(T_('C12 approved thumbnails stay in front'),not any(x.startswith('m3d-') or not x for x in a),a)
        a=ev("()=>['Reverse Crunch','Calf Press On The Leg Press Machine','Leverage Decline Chest Press','Calf-Machine Shoulder Shrug','Conan\\'s Wheel','Atlas Stones','Sledgehammer Swings','Kipping Muscle Up','Kettlebell Figure 8','Kneeling Jump Squat','Balance Board','Isometric Neck Exercise - Front And Back','Brachialis-SMR','All Fours Quad Stretch','Linear 3-Part Start Technique','Rope Climb','Skating'].map(n=>{const c=OWN(),k=c.sessions.length,offered=()=>{LQ=n;const r=libF().some(x=>x.n===n);LQ='';return r};c.sessions.push({id:'rt',date:'2026-01-02',name:'Old',fin:1,ex:[{n,s:'1',r:'10',w:'50',sl:[{r:'10',w:'50',d:true}]}]});const o=[exRetired(n),offered(),libData().find(x=>x.n===n).u,c.sessions[k].ex[0].n===n,exHowP(n).includes('<li>')];c.sessions.splice(k,1);o.push(offered());o.push(['Decline Reverse Crunch','Cable Reverse Crunch','Calf Press','Leverage Chest Press','Dumbbell Shrug'].some(exRetired));return o})");chk(T_('C14 the seventeen exercises the owner no longer wants are not offered; a logged one keeps its name, its count and its How-To; similar exercises stay'),a==[[True,False,1,True,True,False,False]]*17,a)
        chk(T_('C13 nothing of this loads or stores anything'),not [u for u in req if 'demo3d' in u] and ev("()=>JSON.stringify(db)+JSON.stringify(pref)")==before,[u for u in req if 'demo3d' in u][:3])
        if app=='coach':pick=[m for i,m in enumerate(C) if i%12==5][:18]
        else:pick=[m for i,m in enumerate(C) if i%40==11]
        bad=[]
        for m in pick:
            ev("([n,v])=>d3Open(n,v)",list(key(m)))
            try:
                pg.wait_for_function("()=>D3&&(D3.st=='on'||D3.st=='err')",timeout=60000)
                r=ev("()=>[D3.st,D3.demo.forms.length,D3.el.querySelectorAll('.d3x button').length,D3.el.querySelectorAll('.d3g button').length]");x=None
                if m['mistakes']:
                    ev("()=>d3Form(1)");pg.wait_for_function("()=>D3.demo.state.wrong&&D3.demo.state.mistake",timeout=8000);x=ev("()=>D3.demo.state.mistake")
                if r!=['on',len(m['mistakes']),len(m['mistakes']),len(m['muscles'])+1] or x!=(m['mistakes'][0][0] if m['mistakes'] else None):bad.append([m['motion'],r,x])
            except Exception as e:bad.append([m['motion'],str(e)[:120]])
            ev("()=>shClose()");pg.wait_for_function("()=>!D3",timeout=8000)
        chk(T_(f'C14 {len(pick)} motions across the list play, with muscles, correct and incorrect form'),not bad,bad)
        chk(T_('C15 watching changes no record'),ev("()=>JSON.stringify(db)+JSON.stringify(pref)")==before)
        chk(T_('C16 no page errors'),not errs,errs[:3]);ctx.close()
    b.close()
sys.exit(chk.done())
