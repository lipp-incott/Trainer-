"""1.4.7 isometric holds: a variation with its own tracking type. Seconds and reps never meet: totals, records, charts, recovery,
merge, undo, late logs, imports and switching. Made-up data only. Coach app and client app."""
import sys,json,os
sys.argv=sys.argv[:1]
from p121_backend import *
from p20_common import open_app
R=[]
def chk(n,c,i=''):
    R.append(bool(c));print(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+(i if isinstance(i,str) else json.dumps(i))[:900]),flush=True)
H='c-isometric-hold'
# four weeks of machine sets (100 lb x 10, rising) and holds (30 to 45 s, one of them with 150 lb)
SEED="""()=>{const D=n=>ymd(new Date(Date.now()-n*864e5)),S=(w,r)=>({w:String(w),r:String(r),d:true});
db.clients=[{id:'A',name:'Ann',goal:'',inj:'',nt:'',bw:[],gd:3,tm:[],sessions:[0,1,2,3].flatMap(i=>[
 {id:'m'+i,date:D(30-i*7),name:'M',fin:true,ex:[{n:'Adductor Machine',s:'2',r:'10',w:String(100+i*5),note:'',rpe:'',sl:[S(100+i*5,10),S(100+i*5,9)]}]},
 {id:'h'+i,date:D(28-i*7),name:'H',fin:true,ex:[{n:'Adductor Hold',s:'2',r:'30',w:'',note:'slow',rpe:'',sl:[S(i==3?150:'',30+i*5),S('',20)]},{n:'Abductors Holds',s:'1',r:'40',w:'',note:'',rpe:'',sl:[S('',40)]}]}])}];
db.clients[0].prg={id:'pg',name:'P',start:D(5),days:[{id:'d1',name:'D',ex:[{id:'e0',n:'Adductor Hold',s:'3',r:'30s',w:''}]}]};
db.tpl=[];['alias','aliasMerge','exmig','nope','vx','fav','arch','log','exmap','xt','vtag'].forEach(x=>delete pref[x]);USN=null;MUC.clear();XCN.k=null;localStorage.setItem('tlp',JSON.stringify(pref));sv();R()}"""
# every number the app derives, once per place that reads sets
NUM="""()=>{const c=db.clients[0],T=a=>JSON.parse(JSON.stringify(a));return T({vol:c.sessions.map(s=>[sVol(s),vol(s)]),st:c.sessions.map(s=>{const x=sStats(c,s);return[x.sets,x.reps,x.vol]}),
 agg:agg(c.sessions),txt:c.sessions.map(s=>s.ex.map(e=>schD(s,e))),top:c.sessions.filter(s=>s.id[0]=='m').map(s=>s.ex.map(e=>topW(s,e))),
 rec:rcSets(c).map(x=>[x.date,x.w,x.r,x.int,x.load])})}"""
with sync_playwright() as p:
    exe=os.environ.get('TL_CHROMIUM');b=p.chromium.launch(**({'executable_path':exe} if exe else {}))
    ctx,pg,errs=open_app(b,B,'coach');ev=pg.evaluate
    ev(SEED);n0=ev(NUM);s0=ev("JSON.stringify(db)");m0=ev("(X=>({v:X.sess.map(x=>x.v),e:X.sess.map(x=>x.e1)}))(pfExs(C()||db.clients[0],'Adductor Machine'))");p0=ev("db.clients[0].sessions.map(s=>sPRs(db.clients[0],s).map(p=>[p.k,p.w||p.v]))")
    r=ev("xcApply(xcPlan().filter(r=>r.on&&!r.why).map(r=>r.id))");e=ev("db.clients[0].sessions.flatMap(s=>s.ex.map(e=>[e.n,e.v||'']))")
    chk('H1 both holds become the Isometric Hold variation of their machine',r['ok'] and r['n']==2 and sorted(map(tuple,e))==sorted([('Adductor Machine','')]*4+[('Adductor Machine',H)]*4+[('Abductor Machine',H)]*4),[r,e])
    n1=ev(NUM);chk('H2 every derived number is the same as before: volume, sets, reps, totals, texts in seconds, recovery load',n0==n1,{k:[n0[k],n1[k]] for k in n0 if n0[k]!=n1[k]})
    chk('H3 seconds are shown as seconds',any('45s @150' in x for t in n1['txt'] for x in t) and '30s, 20s' in n1['txt'][1][0],n1['txt'])
    chk('H4 records and trend of the machine are untouched, holds make no rep or 1RM record',ev("(X=>({v:X.sess.map(x=>x.v),e:X.sess.map(x=>x.e1)}))(pfExs(db.clients[0],'Adductor Machine'))")==m0 and ev("db.clients[0].sessions.map(s=>sPRs(db.clients[0],s).map(p=>[p.k,p.w||p.v]))")==p0 and ev("[pfExs(db.clients[0],'Adductor Machine','%s').kind,exSeries(db.clients[0],'Adductor Machine').length,anEx(db.clients[0]).length]"%H)==[None,4,1],ev("anEx(db.clients[0])"))
    chk('H5 the program entry follows with its label and target',ev("(e=>[e.n,e.v,e.r])(db.clients[0].prg.days[0].ex[0])")==['Adductor Machine',H,'30s'])
    ev("()=>{exH('A','Adductor Machine')}");pg.wait_for_timeout(200);t=pg.locator('.sh').last.inner_text() if pg.locator('.sh').count() else ev("SH.at(-1).innerText")
    card=t[t.index('Isometric Hold',t.index('Each variation')):] if 'Each variation' in t else t
    chk('H6 history, all variations: the hold card shows its longest time and no 1RM',('45s' in t) and '45 lb' not in t and 'LONGEST' in t.upper(),t[:900])
    ev("()=>{HX.v='%s';shR()}"%H);pg.wait_for_timeout(150);t=ev("SH.at(-1).innerText");pg.screenshot(path=str(OUT/'hold-history.png'))
    chk('H7 history of the hold: time chart, longest, no best set in reps',all(x in t.upper() for x in ['LONGEST TIME (S)','45S @150','30S']) and '× 45' not in t and 'EST. 1RM' not in t.upper(),t[:900])
    ev("()=>{HX.v='';shR()}");pg.wait_for_timeout(100);t=ev("SH.at(-1).innerText");chk('H8 history of the machine: weight and reps only',"115×10" in t and '45s' not in t and 'EST. 1RM' in t.upper(),t[:900]);ev("()=>{while(SH.length)shClose()}")
    # logging
    ev("()=>{const c=db.clients[0];c.sessions.push({id:'now',date:td(),name:'N',ex:[]});USN=null;view={t:'client',id:'A',tab:'train'};R();pickS('now');addX('Adductor Hold')}")
    chk('L1 choosing the old name adds the machine with the hold variation',ev("(e=>[e.n,e.v])(db.clients[0].sessions.at(-1).ex.at(-1))")==['Adductor Machine',H],ev("db.clients[0].sessions.at(-1).ex"))
    ev("()=>{while(SH.length)shClose();exS('now',0)}");pg.wait_for_timeout(250);t=ev("SH.at(-1).innerText");lab=ev("[...SH.at(-1).querySelectorAll('.fsets input')].slice(0,2).map(i=>i.getAttribute('aria-label'))");pg.screenshot(path=str(OUT/'hold-log.png'))
    chk('L2 the logger asks for time, not reps',lab==['Set 1 time','Set 1 weight'] and 'Isometric Hold' in t,[lab,t[:300]])
    ev("()=>{es('now',0,0,'r','50');S_('now').ex[0].sl[0].d=true;sv()}")
    chk('L3 a logged hold adds a set, no reps, no volume',ev("(x=>[x.sets,x.reps,x.vol])(sStats(db.clients[0],S_('now')))")==[1,0,0])
    ev("vSet('now',0,'')");pg.wait_for_timeout(150);q=ev("(document.querySelector('.dlgb')||{}).innerText||''");chk('L4 switching a logged hold to plain sets asks first and says what changes','read as reps' in q and ev("S_('now').ex[0].v")==H,q);pg.locator('.dlgb button',has_text='Cancel').last.click();pg.wait_for_timeout(100)
    chk('L5 cancel keeps the hold',ev("(e=>[e.v,e.sl[0].r])(S_('now').ex[0])")==[H,'50'])
    ev("()=>{while(SH.length)shClose();S_('now').ex.push({n:'Adductor Machine',s:'2',r:'10',w:'100',rpe:'',note:'',sl:[{r:'10',w:'100',d:false},{r:'10',w:'100',d:false}]});vSet('now',1,'%s')}"%H);chk('L6 planned reps do not turn into seconds when a hold is chosen',ev("(e=>[e.v,e.sl.map(x=>x.r),e.r])(S_('now').ex[1])")==[H,['',''],''],ev("S_('now').ex[1]"))
    ev("()=>{db.clients[0].sessions=db.clients[0].sessions.filter(s=>s.id!='now');USN=null;view={t:'hub'};R();sv()}")
    chk('L7 bulk tagging does not offer the hold for rep sets and refuses it',ev("()=>{vtOpen('A','Adductor Machine');const o=SH.at(-1).innerText.includes('Isometric Hold');shClose();const r=vtApply(vtRecs('A').filter(x=>x.e.n=='Adductor Machine'),'Adductor Machine','%s','x');return[o,r.ok]}"%H)==[False,False])
    ev("()=>{db.clients[0].sessions.push({id:'late',date:td(),name:'L',fin:true,ex:[{n:'Abductors Holds',s:'1',r:'33',w:'',sl:[{w:'',r:'33',d:true}]}]});USN=null;applyAlias()}")
    chk('L8 a phone that still logs the old name: lands in the hold, in seconds',ev("(s=>[s.ex[0].n,s.ex[0].v,schD(s,s.ex[0]),sStats(db.clients[0],s).reps])(db.clients[0].sessions.at(-1))")==['Abductor Machine',H,'33s',0]);ev("()=>{db.clients[0].sessions.pop();USN=null;sv()}")
    chk('L9 pasted history text keeps the variation',ev("(S=>S.flatMap(s=>s.ex.map(e=>[e.n,e.v||''])))((x=>Array.isArray(x)?x:x.S||x.sessions||x.ss)(parse('Ann\\n1/5\\nAdductor Hold 2x30\\nPause Bench 3x5 200\\nLeg Extension 3x10 90')))")==[['Adductor Machine',H],['Bench Press','paused'],['Leg Extension','']],ev("parse('Ann\\n1/5\\nAdductor Hold 2x30')"))
    r=ev("xcUndo()");chk('U1 undo restores every record exactly (the one miss is the late workout deleted above)',r['ok'] and r['miss']==1 and json.loads(ev("JSON.stringify(db)"))==json.loads(s0) and ev(NUM)==n0,r)
    # the owner's case: the first clean-up ran in 1.4.4 without the holds, the holds come later
    ev(SEED);ev("()=>{const c=db.clients[0];c.sessions.slice(0,2).forEach(s=>s.ex.forEach(e=>{if(e.n=='Adductor Machine')e.n='Adductor'}));db.clients[0].tm=[];USN=null;sv();xcApply(xcPlan().filter(r=>r.a=='Adductor').map(r=>r.id))}");s1=ev("JSON.stringify(db)");n1=ev(NUM)
    L=ev("xcPlan().map(r=>[r.a,r.b,r.v,r.why||'',r.on])");r=ev("xcApply(xcPlan().filter(r=>r.on&&!r.why).map(r=>r.id))")
    chk('U4 after an earlier clean-up only the holds are offered, and they merge',L==[['Adductor Hold','Adductor Machine',H,'',True],['Abductors Holds','Abductor Machine',H,'',True]] and r['ok'] and r['n']==2 and ev(NUM)==n1,[L,r])
    r=ev("xcUndo()");chk('U5 undoing the holds leaves the earlier clean-up in place',r['ok'] and r['n']==2 and json.loads(ev("JSON.stringify(db)"))==json.loads(s1) and ev("exMigCur().merge.a")=='Adductor',r)
    # an exercise set to weight and reps by hand is not time: it stays out of the hold
    ev("()=>{pref.xt={'Adductor Hold':'w'};MUC.clear();XCN.k=null}");r=ev("xcPlan().find(r=>r.a=='Adductor Hold')");chk('U2 a hold the coach logs as weight and reps is refused, with the reason','counted wrongly' in r['why'],r)
    ev("()=>{delete pref.xt}");chk('U3 no page errors (coach app)',not errs,errs);ctx.close()
    ctx,pg,errs=open_app(b,B,'client');ev=pg.evaluate
    r=ev("()=>{const c=OWN(),S=(w,r)=>({w:String(w),r:String(r),d:true});c.sessions=[{id:'z',date:ymd(new Date(Date.now()-864e5)),name:'T',fin:true,ex:[{n:'Adductor Machine',v:'%s',s:'1',r:'30',w:'50',sl:[S(50,30)]},{n:'Adductor Machine',s:'1',r:'10',w:'100',sl:[S(100,10)]}]}];USN=null;const s=c.sessions[0],x=sStats(c,s);return[x.sets,x.reps,x.vol,schD(s,s.ex[0]),vLab('Adductor Machine','%s')]}"%(H,H))
    chk('K1 client app: the same variation, in seconds, outside reps and volume',r==[2,10,1000,'30s @50','Isometric Hold'],r);chk('K2 no page errors (client app)',not errs,errs);b.close()
print('%d checks, %d failed'%(len(R),R.count(False)));print('ALL PASS' if all(R) else 'SOME FAILED');sys.exit(0 if all(R) else 1)
