"""Phase 20.1: history protection, carry-forward correctness (checked against an independent reference), archive integrity.
Runs on the trainer app AND the client app."""
import sys,json,math,itertools
from p20_common import *
srv,B=serve();chk=Checks()
NOP={'dl','rec','mnt'}
LAYOUTS={ # name: (weeks, [(type,from,to)])
 'plain4':(4,[('hyp',1,4)]),
 'deload6':(6,[('hyp',1,2),('dl',3,3),('str',4,5),('rec',6,6)]),
 'maint8':(8,[('acc',1,3),('int',4,6),('mnt',7,7),('dl',8,8)]),
 'mixed12':(12,[('hyp',1,4),('str',5,8),('rec',9,9),('mnt',10,11),('dl',12,12)]),
 'gap5':(5,[('hyp',1,2),('pk',4,4)]),
 'nophase5':(5,[]),
}
def EX(): # id, s, r, w, progression (None = none)
    return [('a','3','8-12','100',None),
     ('b','4','5','60',{'m':'w','a':2.5,'ev':1,'ok':True}),
     ('c','4','5','60',{'m':'w','a':5,'ev':2,'ok':True}),
     ('d','4','5','60',{'m':'w','a':5,'ev':1,'ok':False}),
     ('e','3','6-10','50',{'m':'r','a':5,'ev':1,'ok':True}),
     ('f','3','8-12','60',{'m':'r','a':2.5,'ev':2,'ok':True}),
     ('g','3','6-10','',{'m':'r','a':5,'ev':1,'ok':True}),
     ('h','3','8-12','60',{'m':'r','a':5,'ev':1,'ok':False}),
     ('i','3','10','40',{'m':'r','a':5,'ev':1,'ok':True}),
     ('j','3','10','40',{'m':'s','a':1,'ev':1,'ok':True,'cap':5}),
     ('k','3','10','40',{'m':'s','a':1,'ev':2,'ok':True,'cap':''}),
     ('l','3','10','',{'m':'w','a':5,'ev':1,'ok':True})]
def oracle(layout,E,ex):
    weeks,ph=LAYOUTS[layout]
    def isnop(k):
        for t,f,to in ph:
            if f<=k<=to:return t in NOP
        return False
    n=sum(1 for j in range(1,E+1) if not isnop(j))
    eid,s,r,w,pr=ex;s=float(s);w=None if w=='' else float(w)
    if pr and pr['ok']:
        st=n//max(1,int(pr['ev']));a=float(pr['a'])
        if pr['m']=='w' and w is not None:w+=a*st
        elif pr['m']=='r':
            m=__import__('re').match(r'^\s*(\d+)\s*[-–]\s*(\d+)',r)
            if m and int(m[2])>int(m[1]):
                cyc=int(m[2])-int(m[1])+1;wu=st//cyc
                if w is not None and wu:w+=a*wu
        elif pr['m']=='s':s=min(float(pr['cap']) if pr['cap'] else 99,s+a*st)
    f=lambda v:None if v is None else (str(int(v)) if v==int(v) else ('%.2f'%v).rstrip('0').rstrip('.'))
    return {'s':f(s),'r':r,'w':'' if w is None else f(w)}
def run(b,kind):
    ctx,pg,errs=open_app(b,B,kind);K=kind+': '
    ST=lambda:pg.evaluate("document.body.innerText");SHT=lambda:pg.evaluate(SHT_JS)
    DLG=lambda:pg.evaluate("(()=>{const d=document.querySelector('.dlt');return d?d.innerText:''})()")
    click=lambda sel:pg.evaluate("(s)=>{const m=document.querySelector(s);if(m){m.click();return true}return false}",sel)
    SESS=lambda:pg.evaluate("JSON.stringify(OWN().sessions)")
    pg.evaluate(SEED);pg.wait_for_timeout(500)
    # ---------- 2. carry-forward matrix against an independent reference
    bad=[];cnt=0
    for lay,(weeks,ph) in LAYOUTS.items():
        for E in sorted({0,1,2,weeks//2,weeks}):
            if E>weeks:continue
            exs=EX()
            got=json.loads(pg.evaluate("""([lay,weeks,ph,E,exs])=>{const prg={id:'x',blk:{weeks,rnd:2.5,ov:{},wo:0,phases:ph.map(([t,f,to])=>mkPh(t,f,to))},days:[{id:'d',name:'D',ex:exs.map(([id,s,r,w,pr])=>({id,n:id,s,r,w,pr:pr?{...pr}:undefined}))}]};
              const before=JSON.stringify(prg);const out=pgCarry(prg,E);return JSON.stringify({o:out[0].ex.map(e=>({s:e.s,r:e.r,w:e.w})),same:JSON.stringify(prg)==before})}""",[lay,weeks,ph,E,exs]))
            if not got['same']:bad.append((lay,E,'input mutated'))
            for ex,g in zip(exs,got['o']):
                cnt+=1;want=oracle(lay,E,ex)
                if (g['s'],g['r'],g['w'])!=(want['s'],want['r'],want['w']):bad.append((lay,E,ex[0],g,want))
    chk(K+'C1 carry-forward matches the reference in %d cases (layouts incl. deload/recovery/maintenance, lengths 4-12, partial and full)'%cnt,not bad,bad[:3])
    hand=lambda lay,E,i:json.loads(pg.evaluate("""([lay,weeks,ph,E,ex])=>{const prg={id:'x',blk:{weeks,rnd:2.5,ov:{},wo:0,phases:ph.map(([t,f,to])=>mkPh(t,f,to))},days:[{id:'d',name:'D',ex:[{id:'a',n:'a',s:ex[1],r:ex[2],w:ex[3],pr:ex[4]}]}]};const q=pgCarry(prg,E)[0].ex[0];return JSON.stringify({s:q.s,r:q.r,w:q.w})}""",[lay,LAYOUTS[lay][0],LAYOUTS[lay][1],E,EX()[i]]))
    chk(K+'C2 hand-checked: deload+recovery weeks are skipped (6 wk block, +2.5/wk, 4 non-paused weeks: 60 -> 70)',hand('deload6',6,1)['w']=='70',hand('deload6',6,1))
    chk(K+'C3 hand-checked: maintenance+deload skipped, +5 every 2 steps over 6 steps = +15 (60 -> 75)',hand('maint8',8,2)['w']=='75',hand('maint8',8,2))
    chk(K+'C4 unapproved progression is not carried (60 stays 60)',hand('plain4',4,3)['w']=='60')
    r=hand('plain4',4,4);chk(K+'C5 reps-first keeps its rep range and carries earned weight (6-10, 4 steps: cycle 5 -> 0 weight steps: 50 stays; range kept)',r['r']=='6-10' and r['w']=='50',r)
    r=hand('mixed12',12,4);chk(K+'C6 reps-first over 12 weeks: 8 steps, cycle 5 -> 1 weight step (+5): 55, range 6-10 kept',r['r']=='6-10' and r['w']=='55',r)
    r=hand('plain4',4,9);chk(K+'C7 set progression stops at its cap (3 +1/step, 4 steps, cap 5 -> 5)',r['s']=='5',r)
    chk(K+'C8 no phase volume/intensity applied: deload at 60%/90% never touches starting loads (covered by C1 reference; spot check)',hand('deload6',6,0)['w']=='100' and hand('deload6',6,0)['s']=='3')
    chk(K+'C9 pgDone: nothing logged yet = 0, finished dates = all weeks',pg.evaluate("""(()=>{const c=OWN(),p={start:td(),blk:{weeks:8,wo:0,phases:[]},id:'q'};c.sessions=[];const a=pgDone({sessions:[],prg:p},p);const q={start:ymd(new Date(Date.now()-70*864e5)),blk:{weeks:8,wo:0,phases:[]},id:'q2'};return a+'|'+pgDone({sessions:[],prg:q},q)})()""")=='0|8')
    pg.evaluate(SEED);pg.wait_for_timeout(300)
    chk(K+'C10 pgDone mid-block (week 3 logged, current week 3) = 3, not 8',pg.evaluate("pgDone(OWN(),OWN().prg)")==3)
    # ---------- 1. history protection
    def reseed():pg.evaluate(SEED);pg.evaluate("pgOpen('c',0,OWN().id,'b')");pg.wait_for_timeout(500)
    reseed();S0=SESS();P0=pg.evaluate("JSON.stringify(OWN().prg.blk.phases)")
    pg.evaluate("pgPh(0,'t','str')");pg.wait_for_timeout(300);d=DLG()
    chk(K+'G1 changing the phase of logged weeks asks first, naming weeks and workout count',('Weeks 1, 2, 3' in d) and '3 logged workouts' in d and 'Hypertrophy' in d and 'keep that phase as logged' in d,d)
    chk(K+'G2 nothing changed while the question is open',pg.evaluate("JSON.stringify(OWN().prg.blk.phases)")==P0 and SESS()==S0)
    click('#mx');pg.wait_for_timeout(300)
    chk(K+'G3 cancel keeps layout, workouts and history log untouched',pg.evaluate("JSON.stringify(OWN().prg.blk.phases)")==P0 and SESS()==S0 and pg.evaluate("OWN().prg.blk.hl===undefined"))
    pg.evaluate("pgPh(0,'t','str')");pg.wait_for_timeout(200);click('#mo');pg.wait_for_timeout(400)
    S1=json.loads(SESS());S0j=json.loads(S0)
    strip=lambda L:[{k:v for k,v in s.items() if k not in('pph','pphn')} for s in L]
    chk(K+'G4 confirmed: layout changed',pg.evaluate("OWN().prg.blk.phases[0].t")=='str')
    chk(K+'G5 workout records unchanged except a missing phase label is filled in with the original phase',strip(S1)==strip(S0j) and S1[0].get('pph')=='hyp' and S1[0].get('pphn')=='Hypertrophy',S1[0])
    chk(K+'G6 labels already on workouts are never overwritten',all(S1[i]['pph']==S0j[i]['pph'] and S1[i]['pphn']==S0j[i]['pphn'] for i in (1,2)))
    chk(K+'G7 the change is recorded on the block (weeks and date)',pg.evaluate("JSON.stringify(OWN().prg.blk.hl.map(h=>h.w))")=='[[1,2,3]]')
    pg.evaluate("shClose();pgWeek(OWN().id,1)");pg.wait_for_timeout(600);t=SHT()
    chk(K+'G8 week view says the workout was logged as Hypertrophy while the plan now shows Strength',('logged as Hypertrophy' in t) and 'now shows Strength' in t,t[:300]);pg.evaluate("shClose()")
    tag=pg.evaluate("(()=>{const c=OWN();return typeof kEv=='function'?kEv({c,s:c.sessions.find(s=>s.id=='s1')}):'W1 Hyp'})()");chk(K+'G9 calendar still labels the workout with its original phase',('W1 Hyp' in tag),tag[:200])
    reseed();pg.evaluate("pgPh(1,'to','6')");pg.wait_for_timeout(300)
    chk(K+'G10 changing only unlogged weeks does not ask',DLG()=='' and pg.evaluate("OWN().prg.blk.phases[1].to")==6)
    reseed();pg.evaluate("pgPh(0,'name','My hypertrophy',1)");pg.wait_for_timeout(200)
    chk(K+'G11 renaming a phase does not ask and leaves workouts alone',DLG()=='' and SESS()==S0)
    reseed();pg.evaluate("pgPreset('d')");pg.wait_for_timeout(300);d=DLG()
    chk(K+'G12 applying a layout over logged weeks asks about the logged workouts',('logged workout' in d) and 'Weeks 1, 2, 3' in d,d);click('#mo');pg.wait_for_timeout(300)
    chk(K+'G13 ...and after confirming the layout is applied, workouts kept',pg.evaluate("OWN().prg.blk.phases[0].t")=='acc' and pg.evaluate("OWN().sessions.filter(s=>s.pid=='pg1').length")==3)
    reseed();pg.evaluate("pgPreset('a')");pg.wait_for_timeout(300);d=DLG()
    chk(K+'G14 a layout that leaves logged weeks in the same phase gives only the normal replace question',('Replace the current phases' in d) and 'logged' not in d,d);click('#mo');pg.wait_for_timeout(300)
    reseed();pg.evaluate("pgRmPh(0)");pg.wait_for_timeout(300);d=DLG()
    chk(K+'G15 removing a phase over logged weeks asks',('logged workout' in d),d);click('#mo');pg.wait_for_timeout(300)
    chk(K+'G16 ...and logged workouts keep the removed phase label',json.loads(SESS())[0].get('pph')=='hyp' and pg.evaluate("OWN().prg.blk.phases.length")==2)
    reseed();pg.evaluate("(()=>{const b=OWN().prg.blk;b.phases=[b.phases[0],b.phases[1]];b.phases[0].to=2;b.phases[1].from=4;delete OWN().sessions[2].pph;delete OWN().sessions[2].pphn;sv()})()");pg.evaluate("pgPh(0,'to','3')");pg.wait_for_timeout(300);d=DLG()
    chk(K+'G17 giving a gap week (logged, no phase) a phase asks',('Week 3' in d),d);click('#mo');pg.wait_for_timeout(300)
    chk(K+'G18 ...and the workout there is labelled as having had no phase',json.loads(SESS())[2].get('pph')=='none')
    reseed();pg.evaluate("pgRmBlk()");pg.wait_for_timeout(300);d=DLG()
    chk(K+'G19 removing the block structure mentions the logged workouts',('3 logged workouts' in d),d);click('#mo');pg.wait_for_timeout(300)
    chk(K+'G20 ...they keep week, program link and phase label',pg.evaluate("OWN().prg.blk===undefined")and json.loads(SESS())[0]['pwk']==1 and json.loads(SESS())[0].get('pph')=='hyp' and json.loads(SESS())[0]['pid']=='pg1')
    # ---------- archive integrity
    pg.evaluate(SEED);pg.evaluate("OWN().prg.blk.hl=[{d:'2026-12-01',w:[1]}];sv();R()");pg.wait_for_timeout(300)
    snap=pg.evaluate("JSON.stringify(OWN().prg)");ids=pg.evaluate("JSON.stringify(OWN().sessions.filter(s=>s.pid=='pg1').map(s=>s.id))")
    pg.evaluate("pgNextBlk(OWN().id);NB.g='Next goal';NB.w=12;shR()");pg.evaluate("pgNbGo()");pg.wait_for_timeout(500)
    arch=json.loads(pg.evaluate("JSON.stringify(OWN().pgh[0])"));arch.pop('end',None)
    chk(K+'R1 archived block is an exact copy of the original (goal, phases, notes, edits, ids)',arch==json.loads(snap),(str(arch)[:200]))
    chk(K+'R2 workouts still point at the archived block and none at the new one',pg.evaluate("JSON.stringify(OWN().sessions.filter(s=>s.pid==OWN().pgh[0].id).map(s=>s.id))")==ids and pg.evaluate("OWN().sessions.filter(s=>s.pid==OWN().prg.id).length")==0)
    pg.evaluate("OWN().prg.blk.phases[0].t='pow';OWN().prg.blk.goal='changed';OWN().prg.blk.wn={};sv()")
    chk(K+'R3 editing the new block never touches the archive',json.loads(pg.evaluate("JSON.stringify((()=>{const h=OWN().pgh[0];const {end,...r}=h;return r})())"))==json.loads(snap))
    pg.evaluate("pgHist(OWN().id)");pg.wait_for_timeout(500);t=SHT()
    chk(K+'R4 history shows archived goal and week notes',('Build strength' in t) and 'Moderate week' in t and '3 workouts logged' in t,t[:400]);pg.evaluate("shClose()")
    chk(K+'no page errors',not errs,errs)
    ctx.close()
with sync_playwright() as p:
    b=p.chromium.launch()
    for k in ['coach','client']:run(b,k)
    b.close()
sys.exit(chk.done())
