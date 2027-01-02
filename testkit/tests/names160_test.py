"""1.6.0: the owner's own exercise names in the built-in library (D-057). 30 definitions, three more names that lead to an existing exercise, a picture for each,
a 3D movement that stays off until it is approved. An account that already has its own exercise with such a name keeps it. Mocked Supabase only."""
import json,sys
from p20_common import *
srv,B=serve();chk=Checks()
CAT=json.loads((HERE.parent/'data'/'exercise-catalog-1.2.json').read_text(encoding='utf-8'));NEW=[a for a in CAT['additions'] if a.get('since')=='1.6.0'];N=[a['name'] for a in NEW];LED=['Bosu Crunch','Dumbbell Cleans','Underhand Machine']
C=json.loads((HERE.parents[1]/'tools/demo3d/candidates.json').read_text(encoding='utf-8'))['motions'];AP={(a['name'],a['variation']) for a in json.loads((HERE.parents[1]/'tools/demo3d/approvals.json').read_text(encoding='utf-8'))['approved']}
SEED="""(n)=>{const D=n=>ymd(new Date(Date.now()-n*864e5)),st=()=>({w:'20',r:'8',d:true});let c=db.clients.find(x=>x.id=='A');if(!c){c={id:'A',name:'Ann',goal:'',inj:'',bw:[],sessions:[],gd:3};db.clients.push(c)}
c.sessions=[{id:'s1',date:D(3),name:'W',fin:true,ex:n.map(x=>({n:x,s:'1',r:'8',w:'20',note:'',sl:[st()]}))}];MUC.clear();return JSON.stringify(c.sessions)}"""
def run(b,app):
    ctx,pg,errs=open_app(b,B,app);K=app+': ';ev=pg.evaluate
    r=ev("L=>L.map(n=>({n,x:LX[lxFind(n)]&&LX[lxFind(n)][0],id:exId(n),t:xtFile(n,''),m:Object.keys(mus(n)).length,tr:xtOf(n),s:(LX[lxFind(n)]||[])[8]}))",N)
    chk(K+'N1 30 names are built-in exercises under exactly the owner\'s spelling, each with a permanent id, muscles, steps and a picture',len(N)==30 and all(x['n']==x['x'] and x['id']==a['id'] and x['t'] and x['m'] and len(a['steps'])>=4 and x['s']=='\n'.join(a['steps']) for x,a in zip(r,NEW)),[x for x in r if x['n']!=x['x'] or not x['t']])
    chk(K+'N2 the way a set is logged (weight, body weight, time) is what the app used for the name before',{x['n'] for x in r if x['tr']=='bw'}=={'Clapping Push ups','Machine Crunch','Side Crunches'} and {x['n'] for x in r if x['tr']=='tm'}=={'Rotating Plank'} and all(x['tr'] in('w','bw','tm') for x in r),[(x['n'],x['tr']) for x in r])
    chk(K+'N3 three more names already lead to an exercise and have its picture',ev("L=>L.map(n=>xtFile(n,''))",LED)==['bosu-ball-crunch','m3d-dumbbell-clean-tl1','underhand-lat-pulldown-machine'],ev("L=>L.map(n=>xtFile(n,''))",LED))
    cand={c['name'] for c in C};on=ev("L=>L.filter(n=>d3Find(n,''))",N+LED[:2]);chk(K+'N4 each has a movement; without the owner\'s approval of that very name no 3D is offered',set(N+LED[:2])<=cand and set(on)=={n for n in N+LED[:2] if (n,'') in AP},on)
    if app=='coach':
        a=ev(SEED,N[:6]+LED);ev("()=>{sv();R()}");chk(K+'N5 logged workouts keep every name and number',ev("()=>JSON.stringify(db.clients.find(x=>x.id=='A').sessions)")==a)
        o=json.loads(ev("""()=>{const n='Jumping Lunge',d={id:'cx:own1',name:n,eq:'dumbbell',track:'w',pri:['chest'],sec:[],aliases:['jl own'],pattern:'',vars:[],steps:['Mine.']};const L=LX.length,A=CATA.length;pref.cx={'cx:own1':d};cxSync();const q=()=>({id:exId(n),m:mus(n),s:LX[lxFind(n)][8],own:cxOwn(exKey(n)),d3:!!d3Find(n,''),rows:lxLive().filter(x=>exKey(x[0])===exKey(n)).length,cat:CATA.filter(x=>exKey(x.name)===exKey(n)).length});
          const a=q();cxSync();const b=q();return JSON.stringify({a,b,len:LX.length-L,cata:CATA.length-A,other:exId('Bosu Ball Lunge'),base:(()=>{pref.cx={'cx:own1':d,'cx:own2':{...d,id:'cx:own2',name:'Cossack Squat',aliases:[]}};cxSync();return exId('Cossack Squat')})()})}"""))
        w={'id':'cx:own1','m':{'chest':1},'s':'Mine.','own':True,'d3':False,'rows':1,'cat':1};chk(K+'N6 an own exercise with such a name stays the own one (id, muscles, steps), appears once, and older library names behave as before',o['a']==w and o['b']==w and o['len']==0 and o['cata']==0 and o['other']=='tl:bosu-ball-lunge' and o['base']=='tl:cossack-squat',o)
    chk(K+'N7 no page errors',not errs,errs);ctx.close()
with sync_playwright() as p:
    b=p.chromium.launch()
    for app in('coach','client'):run(b,app)
    b.close()
sys.exit(chk.done())
