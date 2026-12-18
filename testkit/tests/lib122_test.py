"""Library 1.2.2 (mocked data, no network): backup protection, prescription vs performance metadata, history-tagging review."""
import sys,json
from p20_common import *
from lib122_seed import *
srv,B=serve();chk=Checks()
def coach(b):
    ctx,pg,errs=open_app(b,B,'coach');K='coach: ';ev=pg.evaluate;ev(TC)
    J=lambda x:json.loads(ev("JSON.stringify(("+x+")())"))
    # ===== A. backups must be saved and read back before anything is changed =====
    MODES=[('throw','storage refuses every write'),('quota','not enough storage for the copy'),('silent','storage accepts the write but keeps nothing'),('corrupt','the saved copy cannot be read back'),('gone','storage unavailable')]
    state=lambda:ev("JSON.stringify([db,pref.vtag||null,pref.exmig||null,pref.alias||null])")
    BK='backup could not be saved'
    def tagsetup():
        ev(SEEDJS);ev("vtOpen('A','Squat')");ev("vtSet('v','low-bar')");ev("vtBulk('all')")
    for mode,desc in MODES:
        # tagging
        tagsetup();s0=state();n0=ev("snaps().length");ev("(m)=>0",None) if False else None;pg.evaluate("("+FAILJS+")",mode)
        r=ev("vtApply(vtChosen(),'Squat','low-bar','Low bar')");s1=state();toast=ev("(document.querySelector('.toast')||{innerText:''}).innerText")
        chk(K+'A1 tagging, '+desc+': refused with a clear message, records untouched, no tag log written',r.get('ok')==False and BK in (r.get('err') or '') and s1==s0 and BK in toast,(r,toast))
        ev(OKJS)
        n2=ev("snaps().length");r=ev("vtApply(vtChosen(),'Squat','low-bar','Low bar')")
        chk(K+'A2 tagging, storage restored: the same action now works and the backup is on top ('+mode+')',r.get('ok')==True and r.get('n')==3 and ev("snaps()[0].why")=='Before tagging Squat history as Low bar',r)
        # undo of tagging
        pg.evaluate("("+FAILJS+")",mode);bid=ev("pref.vtag.at(-1).id");s0=state();r=ev("vtUndo('%s')"%bid);s1=state()
        chk(K+'A3 undoing a tagging, '+desc+': refused, tags and records exactly as they were',r.get('ok')==False and BK in (r.get('err') or '') and s1==s0 and ev("db.clients[0].sessions.flatMap(s=>s.ex).filter(e=>e.tg).length")==3,r)
        ev(OKJS);r=ev("vtUndo('%s')"%bid);chk(K+'A4 undo works once storage is back ('+mode+')',r.get('ok')==True and r.get('restored')==3,r)
        # library update: rollback and apply
        ev(SEEDJS);ev(MIGJS);ev("exMigOpen();shClose()");s0=state();pg.evaluate("("+FAILJS+")",mode);r=ev("exMigApply(EXSEL)");s1=state()
        chk(K+'A5 library update, '+desc+': not applied, nothing changed',r.get('ok')==False and s1==s0,r)
        ev(OKJS);r=ev("exMigApply(EXSEL)");chk(K+'A6 library update applies once storage is back ('+mode+')',r.get('ok')==True and r.get('n',0)>0,r)
        s0=state();pg.evaluate("("+FAILJS+")",mode);r=ev("exMigUndo()");s1=state()
        chk(K+'A7 rolling back a library update, '+desc+': refused, names, labels and settings exactly as they were',r.get('ok')==False and BK in (r.get('err') or '') and s1==s0,r)
        ev(OKJS);r=ev("exMigUndo()");chk(K+'A8 rollback works once storage is back ('+mode+')',r.get('ok')==True and r.get('restored',0)>0,r)
    # the confirm dialogs themselves: a refused backup shows the message and leaves the sheet usable
    tagsetup();pg.evaluate("("+FAILJS+")",'throw');ev("vtGo()");pg.wait_for_timeout(250);pg.click(".dlgb button:has-text('Tag')");pg.wait_for_timeout(400)
    chk(K+'A9 through the real confirm dialog: error toast shown, nothing tagged',BK in ev("(document.querySelector('.toast')||{innerText:''}).innerText") and ev("db.clients[0].sessions.flatMap(s=>s.ex).filter(e=>e.tg||e.v).length")==0)
    ev(OKJS)
    # an existing identical backup is accepted, not duplicated; older backups are not lost by a successful new one
    ev(SEEDJS);ev("snap('Before tagging Squat history as Low bar')");k=ev("snaps().length");ev("vtOpen('A','Squat');vtSet('v','low-bar');vtBulk('all')");r=ev("vtApply(vtChosen(),'Squat','low-bar','Low bar')")
    chk(K+'A10 a matching backup that already exists counts as saved (no duplicate)',r.get('ok')==True and ev("snaps().length")==k)
    # ===== B. prescription vs performance =====
    def seedB():
        ev(SEEDJS)
        ev("""()=>{const c=db.clients[0],D=n=>ymd(new Date(Date.now()-n*864e5));
        c.prg={id:'pg1',name:'P',start:D(40),days:[{id:'d1',name:'A',ex:[{id:'e1',n:'Bench Press',s:'3',r:'5',w:'100'},{id:'e2',n:'Squat',s:'3',r:'5',w:'200',v:'high-bar'},{id:'e3',n:'Dumbbell Shoulder Press',s:'3',r:'8-10',w:'40',v:'seated'}]}]};sv()}""")
    seedB()
    ev("""()=>{window.MK=(id,n,o)=>{const c=db.clients[0];const e={n,s:'3',r:'5',w:'100',sl:[0,1,2].map(()=>({w:'100',r:'5',d:true})),...o};const s={id,date:ymd(new Date(Date.now()-3*864e5)),name:'W',fin:true,pid:'pg1',pdi:'d1',ex:[e]};c.sessions=c.sessions.filter(x=>x.id!=id);c.sessions.push(s);return pfTgt(c,s,e)}}""")
    T=lambda id,n,o:json.loads(ev("JSON.stringify(MK(%s,%s,%s))"%(json.dumps(id),json.dumps(n),json.dumps(o))))
    t1=T('b1','Bench Press',{'pv':''});t2=T('b2','Bench Press',{'pv':'','v':'paused'});t3=T('b3','Squat',{'pv':'high-bar','w':'200'});t4=T('b4','Squat',{'pv':'high-bar','v':'high-bar'})
    chk(K+'B1 prescribed "no variation" (pv empty) and performed with none: same variation, target 3 × 5 @ 100',t1 and t1['w']==100 and t1['pv']=='' and t1['diff']==False,t1)
    chk(K+'B2 prescribed "no variation" but performed Paused: the original prescription is kept (pv empty, 100 lb) and flagged as different',t2 and t2['pv']=='' and t2['diff']==True and t2['w']==100,t2)
    chk(K+'B3 prescribed High bar, performed unspecified: prescription kept (pv high-bar), flagged different',t3 and t3['pv']=='high-bar' and t3['diff']==True and t3['w']==200,t3)
    chk(K+'B4 prescribed High bar, performed High bar: same, not flagged',t4 and t4['diff']==False and t4['pv']=='high-bar',t4)
    t5=T('b5','Bench Press',{});t6=T('b6','Squat',{'v':'high-bar'});t7=T('b7','Squat',{'v':'paused'})
    chk(K+'B5 an older workout with no prescription record and no variation still finds the program target, exactly as before (no pv / diff fields)',t5 and t5['w']==100 and 'pv' not in t5 and 'diff' not in t5 and 'unk' not in t5,t5)
    chk(K+'B6 an older workout with no prescription record, High bar: the program\'s High bar line is used (an exact variation match)',t6 and t6['w']==200 and 'diff' not in t6,t6)
    chk(K+'B7 an older workout, Paused: the program has no Paused line, so there is NO target (never another variation\'s)',t7 is None,t7)
    t8=T('b8','Bench Press',{'v':'paused','pt':{'s':3,'r':'5','w':100}});t9=T('b9','Bench Press',{'pt':{'s':3,'r':'5','w':100}});t10=T('b10','Bench Press',{'pv':'','v':'paused','pt':{'s':3,'r':'5','w':100}})
    chk(K+'B8 an older stamped workout whose variation was added later: the prescribed variation is unknown, so it is marked "not recorded" and not compared',t8 and t8.get('unk') is True and t8.get('diff') is True and 'pv' not in t8,t8)
    chk(K+'B9 an older stamped workout with no variation compares as before',t9 and t9['w']==100 and 'unk' not in t9 and 'diff' not in t9,t9)
    chk(K+'B10 an explicit "no variation" prescription (pv empty) plus a stamp, performed Paused: known difference, not "unknown"',t10 and t10['diff']==True and t10['pv']=='' and 'unk' not in t10,t10)
    V=J("()=>{const c=db.clients[0],mk=(id,o)=>{MK(id,'Bench Press',o);const s=c.sessions.find(x=>x.id==id);return pfExs(c,'Bench Press',o.v||'').sess.find(x=>x.id==id)};const a=mk('c1',{pv:'',v:'paused'}),b=mk('c2',{v:'paused',pt:{s:3,r:'5',w:100}}),d=mk('c3',{pv:''});return{a:[pfMet(a),pfLow(a)],b:[pfMet(b),pfLow(b)],d:[pfMet(d),pfLow(d)],ca:pfCmp({v:'paused'},a,'Bench Press'),cb:pfCmp({v:'paused'},b,'Bench Press'),cd:pfCmp({v:''},d,'Bench Press')}}")
    chk(K+'B11 no met / below verdict for a known difference or an unknown prescribed variation; the matching one still gets a verdict',V['a']==[None,None] and V['b']==[None,None] and V['d'][0] is not None,V)
    chk(K+'B12 the wording tells the two cases apart: "prescribed no variation … performed as Paused" vs "does not record which variation was prescribed"',('prescribed no variation' in V['ca'] and 'performed as Paused' in V['ca']) and ('does not record which variation was prescribed' in V['cb']) and ('last workout' in V['cd']),V)
    # no "beating the targets" alert for a different variation or an unknown one
    ev("""()=>{const c=db.clients[0],D=n=>ymd(new Date(Date.now()-n*864e5));window.ST=(tag,o,w)=>{c.sessions=c.sessions.filter(s=>!/^x|^a4|^b\\d|^c\\d/.test(s.id));[9,5].forEach((d,i)=>c.sessions.push({id:'x'+i,date:D(d),name:'W',fin:true,pid:'pg1',pdi:'d1',ex:[{n:'Bench Press',...o,s:'3',r:'5',w:String(w),sl:[0,1,2].map(()=>({w:String(w),r:'8',d:true}))}]}));return pfIns(c).map(i=>i.title).filter(t=>/beating/i.test(t)).length}}""")
    same=ev("ST('same',{pv:''},130)");diff=ev("ST('diff',{pv:'',v:'paused'},130)");unk=ev("ST('unk',{v:'paused',pt:{s:3,r:'5',w:100}},130)")
    chk(K+'B13 control: same variation well above target raises "beating the targets" (1); a known difference (0) and an unknown prescribed variation (0) raise nothing',same>=1 and diff==0 and unk==0,(same,diff,unk))
    # the two fields move independently
    seedB();ev("view={t:'client',id:'A',tab:'train'};R();startP(0)");pg.wait_for_timeout(300)
    s=J("()=>db.clients[0].sessions.at(-1)")
    got={e['n']:(e.get('v'),e.get('pv')) for e in s['ex']}
    chk(K+'B14 trainer-created workout: pv is recorded for every program exercise, including "no variation" (empty), and v starts equal to it',got=={'Bench Press':(None,''),'Squat':('high-bar','high-bar'),'Dumbbell Shoulder Press':('seated','seated')},got)
    ev("(id)=>{const s=db.clients[0].sessions.at(-1);vSet(s.id,0,'low-bar');vSet(s.id,1,'');vSet(s.id,2,'standing')}") if False else None
    sid=s['id'];ev("(()=>{vSet('%s',0,'low-bar');vSet('%s',1,'');vSet('%s',2,'standing')})()"%(sid,sid,sid))
    s2=J("()=>db.clients[0].sessions.at(-1)");got={e['n']:(e.get('v'),e.get('pv')) for e in s2['ex']}
    chk(K+'B15 changing the performed variation never changes the prescribed one (Bench none→Low bar, Squat High bar→unspecified, DB press Seated→Standing)',got=={'Bench Press':('low-bar',''),'Squat':(None,'high-bar'),'Dumbbell Shoulder Press':('standing','seated')},got)
    ev("(()=>{const c=db.clients[0],s=c.sessions.at(-1);s.fin=true;s.ex.forEach(e=>e.sl.forEach(x=>{if(!x.wu){x.d=true;x.w=x.w||'50'}}));sv()})()")
    before=J("()=>db.clients[0].sessions.at(-1).ex.map(e=>e.pv)")
    # history tagging of an untagged record keeps pv; rollback does too
    ev(SEEDJS);ev(MIGJS);ev("db.clients[0].sessions[0].ex[0].pv='';db.clients[0].sessions[1].ex[1].pv='';sv()");ev("exMigOpen();shClose()");ev("exMigApply(EXSEL)");mid=J("()=>db.clients[0].sessions.flatMap(s=>s.ex).map(e=>[e.n,e.pv])");ev("exMigUndo()");aft=J("()=>db.clients[0].sessions.flatMap(s=>s.ex).map(e=>[e.n,e.pv])")
    chk(K+'B16 a library update and its rollback never touch the prescribed variation (pv empty stays empty, missing stays missing)',[x[1] for x in mid]==[x[1] for x in aft] and mid[0][1]=='' and mid[1][1] is None,(mid,aft))
    ev(SEEDJS);ev("db.clients[0].sessions[0].ex[0].pv='';sv()");ev("vtOpen('A','Squat');vtSet('v','low-bar');vtBulk('all');vtApply(vtChosen(),'Squat','low-bar','Low bar')");a=J("()=>db.clients[0].sessions.map(s=>[s.ex[0].v||'',s.ex[0].pv===undefined?'missing':s.ex[0].pv])")
    chk(K+'B17 history tagging sets v only: a record with an empty prescription keeps it, one with none stays "missing"',a[0]==['low-bar',''] and a[1]==['low-bar','missing'],a)
    # ===== C. history tagging: every record can be reviewed and excluded =====
    def big(n,cids=('A',)):
        ev("()=>{while(SH.length)shClose()}");pg.wait_for_timeout(450)
        ev("""(args)=>0""") if False else None
        ev("""()=>{const D=k=>ymd(new Date(Date.now()-k*864e5));db.clients=[{id:'A',name:'Ann',goal:'',inj:'',bw:[],gd:3,sessions:[]},{id:'B',name:'Ben',goal:'',inj:'',bw:[],gd:3,sessions:[]}];pref.vtag=[];
        window.FILL=(c,n,o)=>{for(let i=0;i<n;i++)c.sessions.push({id:c.id+'s'+i,date:D(i+1+(o||0)),name:'W',fin:true,ex:[{n:'Squat',s:'3',r:'5',w:String(100+i),sl:[{w:String(100+i),r:'5',d:true}]}]})}}""")
        ev("FILL(db.clients[0],%d,0)"%n);ev("FILL(db.clients[1],%d,300)"%min(n,12));ev("sv();R()")
    big(130)
    ev("vtOpen('A','Squat')");ev("vtSet('v','low-bar')");h=ev("LSH().innerText")
    chk(K+'C1 a long history (130) starts with nothing selected, says why, and shows 25 records per page',ev("VT.sel.size")==0 and ('Page 1 of 6' in h) and ('nothing is selected until you choose' in h) and ev("LSH().querySelectorAll('.pqi-list input[type=checkbox]').length")==25,h[:500])
    keys=set();pages=0
    for i in range(6):
        ks=ev("[...LSH().querySelectorAll('.pqi-list input[type=checkbox]')].map(x=>/vtTog\\('([^']+)'/.exec(x.getAttribute('onchange'))[1])");keys|=set(ks);pages+=1;ev("vtPg(1)")
    chk(K+'C2 paging reaches every one of the 130 records exactly once (6 pages, none skipped)',len(keys)==130 and pages==6,(len(keys),pages))
    ev("VT.page=0;shR()");pg.screenshot(path=str(OUT/'r122_tag_pages.png'))
    ev("vtBulk('pon')");chk(K+'C3 "Select this page" selects exactly the 25 shown; the preview says 25 of 130',ev("VT.sel.size")==25 and ('25 of 130 untagged' in ev("LSH().innerText")))
    ev("vtPg(1)");ev("vtBulk('pon')");k3=ev("[...LSH().querySelectorAll('.pqi-list input[type=checkbox]')].map(x=>/vtTog\\('([^']+)'/.exec(x.getAttribute('onchange'))[1])")
    ev("vtTog('%s',false)"%k3[3]);chk(K+'C4 after selecting pages 1 and 2, a single record on page 2 can be excluded: 49 of 130 selected',ev("vtChosen().length")==49 and ev("VT.sel.has('%s')"%k3[3])==False)
    ev("vtGo()");pg.wait_for_timeout(250);d=ev("document.querySelector('.dlgb')?document.querySelector('.dlgb').innerText:''");chk(K+'C5 the confirmation names the exact count (49)',d.startswith('Tag 49 records') or 'Tag 49 records' in d,d[:120])
    pg.click(".dlgb button:has-text('Tag')");pg.wait_for_timeout(400)
    tg=J("()=>db.clients[0].sessions.filter(s=>s.ex[0].tg).length");un=J("()=>db.clients[0].sessions.filter(s=>!s.ex[0].v).length")
    chk(K+'C6 exactly the 49 chosen records were tagged; the other 81 (including the excluded one on page 2) stay unspecified; Ben is untouched',tg==49 and un==81 and J("()=>db.clients[1].sessions.filter(s=>s.ex[0].v).length")==0,(tg,un))
    ev("vtOpen('A','Squat');vtSet('v','high-bar')");chk(K+'C7 after tagging, only the 81 unspecified records are offered again',ev("vtSel().length")==81)
    big(40);ev("vtOpen('A','Squat')");ev("vtSet('v','low-bar')");chk(K+'C8 a single client with 40 records (2 pages) starts with all selected and every record still individually removable',ev("vtChosen().length")==40 and ev("document.body.innerText.indexOf('Page 1 of 2')")>=0)
    ev("vtPg(1)");k=ev("[...LSH().querySelectorAll('.pqi-list input[type=checkbox]')].map(x=>/vtTog\\('([^']+)'/.exec(x.getAttribute('onchange'))[1])");ev("vtTog('%s',false)"%k[-1]);chk(K+'C9 the last record on the last page can be excluded (39 of 40)',ev("vtChosen().length")==39)
    big(40);ev("vtOpen('A','Squat');vtSet('cid','');vtSet('n','Squat');vtSet('v','low-bar')");chk(K+'C10 "All clients" never starts selected (explicit selection): nothing is selected, the tag button is disabled',ev("VT.sel.size")==0 and ev("[...LSH().querySelectorAll('button.stc.pr')].every(b=>b.disabled)"))
    # default client
    ev("view={t:'client',id:'B',tab:'train'};R();vtOpen()");c1=ev("VT.cid");ev("shClose();view={t:'home'};R();vtOpen()");c2=ev("VT.cid");ev("shClose();view={t:'client',id:'B',tab:'train'};R();vtOpen('A','Squat')");c3=ev("VT.cid")
    chk(K+'C11 default client: opened from a client\'s page it is that client; from the home screen it is "All clients"; an explicit client wins',(c1,c2,c3)==('B','','A'),(c1,c2,c3))
    ev("shClose()")
    # never automatic
    big(30);before=ev("JSON.stringify(db)");ev("applyAlias();USN=null;R();exMigOpen();shClose();snapAuto()");chk(K+'C12 nothing is tagged by loading, alias passes, opening the library update screen or the automatic copy',ev("JSON.stringify(db)")==before and ev("db.clients.flatMap(c=>c.sessions.flatMap(s=>s.ex)).filter(e=>e.v||e.tg).length")==0)
    chk(K+'E0 no page errors',not errs,errs)
    ctx.close()
def client(b):
    ctx,pg,errs=open_app(b,B,'client');K='client: ';ev=pg.evaluate;ev(TC)
    ev("()=>{const c=TC(),D=n=>ymd(new Date(Date.now()-n*864e5));c.sessions=Array.from({length:120},(_,i)=>({id:'z'+i,date:D(i+1),name:'W',fin:true,ex:[{n:'Squat',s:'3',r:'5',w:'100',sl:[{w:'100',r:'5',d:true}]}]}));sv();R()}")
    ev("vtOpen('x','Squat');vtSet('v','low-bar')")
    chk(K+'T1 solo client: own history only, 120 records start unselected, 5 pages, and the confirmation needs an explicit selection',ev("VT.cid")==ev("TC().id") and ev("VT.sel.size")==0 and 'Page 1 of 5' in ev("LSH().innerText"))
    ev("vtBulk('all')");ev("vtGo()");pg.wait_for_timeout(250);pg.click(".dlgb button:has-text('Tag')");pg.wait_for_timeout(400)
    chk(K+'T2 after Select all and confirmation, all 120 are tagged and a backup exists',ev("TC().sessions.filter(s=>s.ex[0].v=='low-bar').length")==120 and 'Before tagging Squat' in ev("snaps()[0].why"))
    ev(OKJS);ev("vtUndo(pref.vtag.at(-1).id)");ev("vtOpen('x','Squat');vtSet('v','low-bar')");pg.evaluate("("+FAILJS+")",'throw');ev("vtBulk('all')");r=ev("vtApply(vtChosen(),'Squat','low-bar','Low bar')")
    chk(K+'T3 client app: failed backup refuses the tagging, nothing changes',r.get('ok')==False and ev("TC().sessions.filter(s=>s.ex[0].v).length")==0,r)
    ev(OKJS);chk(K+'E1 no page errors',not errs,errs);ctx.close()
with sync_playwright() as p:
    b=p.chromium.launch();coach(b);client(b);b.close()
sys.exit(chk.done())
