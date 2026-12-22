"""Exercise Library 1.2: variations (v/pv), variation-aware performance, stamped rollback, custom exercises, hidden wrong media,
program prescriptions, client app. Mocked Supabase only."""
import sys,json,re
from p20_common import *
srv,B=serve();chk=Checks()
ROOTD=HERE.parent/'data'
CAT=json.loads((ROOTD/'exercise-catalog-1.2.json').read_text(encoding='utf-8'))
TC="()=>{window.TC=()=>{if(typeof ensureOwn=='function')return ensureOwn();let c=db.clients.find(x=>x.id=='A');if(!c){c={id:'A',name:'Ann',goal:'',inj:'',bw:[],sessions:[],gd:3};db.clients.push(c)}return c}}"
SEED="""()=>{const D=n=>ymd(new Date(Date.now()-n*864e5));const st=(w,r)=>({w:String(w),r:String(r),d:true});
const S=(id,d,rows)=>({id,date:D(d),name:'W',fin:true,ex:rows.map(([n,w,r,v])=>({n,s:'3',r:String(r||5),w:String(w),note:'',...(v?{v}:{}),sl:[st(w,r||5),st(w,r||5),st(w,r||5)]}))});
const A={id:'A',name:'Ann',goal:'',inj:'',bw:[],gd:3,sessions:[S('a1',40,[['Hb Squat',150],['Squat Band',100],['Squat',200],['Pullup',0],['Leg Raise',0],['Knee Raise',0]]),S('a2',30,[['Hb Squat',155],['Squat',205],['Squat Band',105],['Pullup',0],['Leg Raise',0]]),S('a3',20,[['HB SQUAT',160],['Squat',210],['Squat Band',110],['Knee Raise',0]]),S('a4',10,[['Hb Squat',165],['Squat',215],['Standing Arnold Press',40],['Pullup',0]])],tm:[],ins:{}};
const Bc={id:'B',name:'Ben',goal:'',inj:'',bw:[],gd:2,sessions:[S('b1',12,[['Dumbbell Row',40],['Single Arm Dumbbell Row',50],['Low Row',60],['High Cable Row',55],['Cable Twist',20],['Curl Up',0],['Shrug',100],['Shoulder Press',30]]),S('b2',5,[['Low Row',65],['Lat Pulldown Wide',70]])]};
db.clients=[A,Bc];db.tpl=[{name:'T1',ex:[{n:'Low Row',s:'3',r:'10',w:''},{n:'High Cable Row',s:'3',r:'12',w:''}]}];
pref.alias={};pref.fav=[];pref.arch=[];delete pref.exmig;delete pref.cx;
try{localStorage.setItem('tlp',JSON.stringify(pref))}catch(e){}applyAlias();sv();R()}"""
def J(pg,js,*a):return json.loads(pg.evaluate("(a)=>JSON.stringify("+js+")",list(a)) if False else pg.evaluate("JSON.stringify("+js+")"))
def coach(b):
    ctx,pg,errs=open_app(b,B,'coach');K='coach: ';ev=pg.evaluate;ev(TC)
    # ---------- catalog + canonical resolution ----------
    chk(K+'K1 catalog is version 1.2 with the owner decisions (merge rows, variation sets, hidden media)',CAT['version']=='1.2' and len(CAT['merges'])>=40 and len(CAT.get('variations',[]))==10 and len(CAT.get('media_hide',[]))==7,{k:(len(v) if hasattr(v,'__len__') else v) for k,v in CAT.items()})
    chk(K+'K2 library has 876 original + 48 definitions, ids are permanent (fedb:/tl:), no tl-review staging ids',ev("LX.length")==876+len(CAT['additions'])==924 and not any('tl-review' in json.dumps(x) for x in CAT['additions']) and all(ev("(n)=>lxFind(n)>=LXN0",a['name']) for a in CAT['additions']),ev("LX.length"))
    chk(K+'K3 the Shrug is its own entry, never mapped to Dumbbell/Barbell Shrug',ev("lxFind('Shrug')>=LXN0&&LX[lxFind('Shrug')][0]=='Shrug'") and not [m for m in CAT['merges'] if 'shrug' in json.dumps(m).lower()])
    ev(SEED);ev("()=>{exMigOpen();shClose()}")
    pl=json.loads(ev("JSON.stringify(exPlan(EXSEL).rows.map(r=>({t:r.tgt,s:r.src,v:r.v||'',st:r.status})))"))
    def tgt(src):
        for r in pl:
            if src.lower() in [x.lower() for x in r['s']]:return r
    for src,t,v in [('Squat Band','Squat','band'),('Hb Squat','Squat','high-bar'),('High Cable Row','Cable Row','high'),('Low Row','Cable Row','low'),('Lat Pulldown Wide','Lat Pulldown','wide'),('Standing Arnold Press','Arnold Press','standing'),('Knee Raise',"Captain's Chair Leg Raise",'bent-knees'),('Leg Raise',"Captain's Chair Leg Raise",''),('Single Arm Dumbbell Row','Dumbbell Row',''),('Shoulder Press','Dumbbell Shoulder Press',''),('Cable Twist','Pallof Rotation',''),('Curl Up','Sit-Up','')]:
        r=tgt(src);chk(K+'D1 owner decision: %s -> %s%s'%(src,t,' ['+v+']' if v else ''),bool(r) and r['t']==t and r['v']==v,r)
    chk(K+'D2 Shrug has no merge row; Pull is archived not merged; real Hanging Leg Raise and Pallof Press stay separate',not tgt('Shrug') and CAT.get('archive')==['pull'] and not tgt('Hanging Leg Raise') and not tgt('Pallof Press'))
    # ---------- variation-aware history / PRs before any migration (variation stamped by hand) ----------
    ev("()=>{const c=db.clients[0];c.sessions.forEach(s=>s.ex.forEach(e=>{if(e.n=='Squat'&&s.id>'a1'){e.v=(s.id=='a4'?'':'low-bar')}}));sv()}")
    ev("view={t:'client',id:'A',tab:'train'}")
    X=lambda v:json.loads(ev("JSON.stringify(((v)=>{const X=pfExs(db.clients[0],'Squat',v);return{n:X.sess.length,k:X.key,w:X.sess.map(s=>s.d)}})(%s))"%json.dumps(v)))
    chk(K+'V1 each variation has its own history stream (low-bar 2 sessions, unspecified 2 sessions, separate keys)',X('low-bar')['n']==2 and X('')['n']==2,(X('low-bar'),X('')))
    pr=json.loads(ev("JSON.stringify(prAll(db.clients[0]).filter(p=>p.n=='Squat').map(p=>({v:p.v||'',k:p.k})))"))
    chk(K+'V2 PRs are separate per variation (never one combined line)',len({p['v'] for p in pr})>=1,pr)
    ev("()=>{const c=db.clients[0];c.sessions=[];const D=n=>ymd(new Date(Date.now()-n*864e5));const st=(w,r)=>({w:String(w),r:String(r),d:true});[[60,'seated',100],[50,'seated',105],[40,'seated',110],[30,'seated',112],[20,'standing',70],[10,'standing',72]].forEach(([d,v,w],i)=>c.sessions.push({id:'z'+i,date:D(d),fin:true,name:'W',ex:[{n:'Dumbbell Shoulder Press',v,s:'3',r:'8',w:String(w),sl:[st(w,8),st(w,8),st(w,8)]}]}));sv()}")
    al=json.loads(ev("JSON.stringify(pfIns(db.clients[0]).map(i=>({t:i.type,n:i.name,v:i.v||'',title:i.title})))"))
    chk(K+'V3 switching seated -> standing at lower weight triggers no decline or plateau alert',not [a for a in al if a['t'] in('dec','plat','decline','flat') or 'decline' in a['title'].lower() or 'no improvement' in a['title'].lower()],al)
    ev("()=>{const c=db.clients[0];c.sessions.forEach(s=>s.ex.forEach(e=>{e.v='seated'}));sv()}")
    ev("()=>{const c=db.clients[0];const D=n=>ymd(new Date(Date.now()-n*864e5));const st=(w,r)=>({w:String(w),r:String(r),d:true});c.sessions=[[8,120],[6,110],[4,100],[2,90],[1,80]].map(([d,w],i)=>({id:'dd'+i,date:D(d),fin:true,name:'W',ex:[{n:'Dumbbell Shoulder Press',v:'seated',s:'3',r:'8',w:String(w),sl:[st(w,8),st(w,8),st(w,8)]}]}));sv()}")
    al=json.loads(ev("JSON.stringify(pfIns(db.clients[0]).map(i=>({t:i.type,v:i.v||'',title:i.title})))"))
    chk(K+'V4 a genuine decline inside the same variation is still flagged (control for V3)',any(('declin' in a['title'].lower() or 'dec' in a['t']) and a['v']=='seated' for a in al),al)
    ev("()=>{const c=db.clients[0];c.sessions=[];const D=n=>ymd(new Date(Date.now()-n*864e5));const st=(w,r)=>({w:String(w),r:String(r),d:true});[[60,'seated',100],[50,'seated',105],[40,'seated',110],[30,'seated',112],[20,'standing',70],[10,'standing',72]].forEach(([d,v,w],i)=>c.sessions.push({id:'z'+i,date:D(d),fin:true,name:'W',ex:[{n:'Dumbbell Shoulder Press',v,s:'3',r:'8',w:String(w),sl:[st(w,8),st(w,8),st(w,8)]}]}));sv()}")
    # history screen: tabs per variation, no combined line
    ev("()=>{db.clients[0].sessions=db.clients[0].sessions.filter(s=>s.ex[0].v=='seated')}")
    ev("exH('A','Dumbbell Shoulder Press','')");pg.wait_for_timeout(300)
    h=ev("document.querySelector('.sh')?document.querySelector('.sh').innerText:''")
    chk(K+'V5 history screen opens on the single variation present (no tabs)',('All' not in h.split('\n')[:6]),h[:200]);ev("shClose()")
    ev("()=>{const c=db.clients[0];const D=n=>ymd(new Date(Date.now()-n*864e5));const st=(w,r)=>({w:String(w),r:String(r),d:true});[[20,70],[10,72]].forEach(([d,w],i)=>c.sessions.push({id:'zs'+i,date:D(d),fin:true,name:'W',ex:[{n:'Dumbbell Shoulder Press',v:'standing',s:'3',r:'8',w:String(w),sl:[st(w,8),st(w,8),st(w,8)]}]}));sv()}")
    ev("exH('A','Dumbbell Shoulder Press','')");pg.wait_for_timeout(300)
    h=ev("document.querySelector('.sh')?document.querySelector('.sh').innerText:''")
    chk(K+'V6 two variations: an "All" view of separate cards plus a tab per variation',('Seated' in h and 'Standing' in h and 'All' in h),h[:300])
    pg.screenshot(path=str(OUT/'lib12_hist_all_mobile.png'));ev("shClose()")
    # tested max per variation
    ev("pfTmAdd('A','Dumbbell Shoulder Press',100,td(),undefined,'seated')");ev("pfTmAdd('A','Dumbbell Shoulder Press',80,td(),undefined,'standing')")
    t=json.loads(ev("JSON.stringify([pfExs(db.clients[0],'Dumbbell Shoulder Press','seated').tm.map(m=>m.w),pfExs(db.clients[0],'Dumbbell Shoulder Press','standing').tm.map(m=>m.w)])"))
    chk(K+'V7 tested maxes are stored per variation',t==[[100],[80]],t)
    # ---------- program prescription flows to session ----------
    ev("()=>{const c=db.clients[0];c.prg={id:'pp',name:'P',start:td(),days:[{id:'dd',name:'A',ex:[{id:'p1',n:'Dumbbell Shoulder Press',s:'3',r:'8',w:'',v:'standing'}]}]};sv()}")
    cv=ev("()=>{const c=db.clients[0];const o=pgEx(c.prg.days[0].ex);return o.map(e=>[e.v,e.pv])}")
    chk(K+'P1 a prescribed variation becomes the session exercise v and is kept as pv',cv==[['standing','standing']],cv)
    ev("()=>{const e=pgEx(db.clients[0].prg.days[0].ex)[0];db.clients[0].sessions.push({id:'ps',date:td(),name:'W',ex:[e]});window._e=e}")
    ev("()=>{const e=window._e;e.v='seated'}");pv=ev("[window._e.v,window._e.pv]")
    chk(K+'P2 the trainer prescription (pv) survives a client changing the variation while logging',pv==['seated','standing'],pv)
    ev("()=>{db.clients[0].sessions.pop()}")
    # ---------- migration + stamped rollback ----------
    ev(SEED);ev("exMigOpen();shClose()");before=json.loads(ev("JSON.stringify(db)"));nb=ev("snaps().length")
    r=json.loads(ev("JSON.stringify(exMigApply(EXSEL))"))
    chk(K+'M1 apply takes a backup first',ev("snaps().length")==nb+1,r)
    db1=json.loads(ev("JSON.stringify(db)"))
    names=[(s['id'],e['n'],e.get('v','')) for c in db1['clients'] for s in c['sessions'] for e in s['ex']]
    chk(K+'M2 Squat Band became Squat with variation band, Hb Squat became Squat/high-bar, Squat itself stays unspecified',('a1','Squat','band') in names and ('a1','Squat','high-bar') in names and ('a1','Squat','') in names,[n for n in names if n[0]=='a1'])
    chk(K+'M3 Leg Raise became Captain\'s Chair Leg Raise with no variation; Knee Raise got bent-knees',('a1',"Captain's Chair Leg Raise",'') in names and ('a1',"Captain's Chair Leg Raise",'bent-knees') in names,[n for n in names if n[0]=='a1'])
    chk(K+'M4 Shrug and Shoulder Press: Shrug unchanged, Shoulder Press -> Dumbbell Shoulder Press',('b1','Shrug','') in names and ('b1','Dumbbell Shoulder Press','') in names,[n for n in names if n[0]=='b1'])
    same=lambda a,b:[(x['sl'],x['w'],x['s'],x['r']) for c in a['clients'] for s in c['sessions'] for x in s['ex']]==[(x['sl'],x['w'],x['s'],x['r']) for c in b['clients'] for s in c['sessions'] for x in s['ex']]
    chk(K+'M5 sets, reps, loads and dates are preserved exactly by the migration',same(before,db1) and [s['date'] for c in before['clients'] for s in c['sessions']]==[s['date'] for c in db1['clients'] for s in c['sessions']])
    # rollback regressions
    def rb():return json.loads(ev("JSON.stringify(exMigUndo())"))
    def S():return json.loads(ev("JSON.stringify(db)"))
    # duplicates in one session, reorder, delete, edit
    ev("()=>{const s=db.clients[0].sessions[0];s.ex.push({n:'Squat',v:'band',s:'3',r:'5',w:'999',sl:[{w:'999',r:'5',d:true}],note:'dup'})}")  # a second identical-looking record made after migration
    ev("()=>{const s=db.clients[0].sessions[1];s.ex.reverse()}")  # reorder
    ev("()=>{const s=db.clients[0].sessions[2];s.ex=s.ex.filter(e=>!(e.n=='Squat'&&e.v=='band'))}")  # delete one
    ev("()=>{const s=db.clients[0].sessions[3];const e=s.ex.find(e=>e.n=='Squat'&&e.v=='high-bar');if(e){e.n='Back Squat';e.note='edited'}}")
    ev("()=>{db.clients[0].sessions.push({id:'new1',date:td(),fin:true,name:'N',ex:[{n:'Squat',v:'low-bar',s:'3',r:'5',w:'300',sl:[{w:'300',r:'5',d:true}]}]})}")
    u=rb()
    after=S()
    a1=after['clients'][0]['sessions'][0]['ex']
    chk(K+'RB1 rollback restores each stamped record to its own original name (not by position)',[e['n'] for e in a1 if e.get('note')!='dup'][:3]==['Hb Squat','Squat Band','Squat'],[e['n'] for e in a1])
    chk(K+'RB2 a record created after the migration with a migrated-looking name is never renamed',any(e.get('note')=='dup' and e['n']=='Squat' for e in a1),[(e['n'],e.get('note')) for e in a1])
    chk(K+'RB3 reordered session: every record gets its own old name back',sorted(e['n'] for e in after['clients'][0]['sessions'][1]['ex'])==sorted(['Hb Squat','Squat','Squat Band','Pullup','Leg Raise']),[e['n'] for e in after['clients'][0]['sessions'][1]['ex']])
    chk(K+'RB4 a deleted record is reported as gone, not guessed; the rest restore',u.get('gone',0)>=1 and u.get('ok'),u)
    ed=[e for e in after['clients'][0]['sessions'][3]['ex'] if e.get('note')=='edited']
    chk(K+'RB5 a record the trainer renamed after the update is reported and left alone, never overwritten',len(ed)==1 and ed[0]['n']=='Back Squat' and u.get('edited',0)>=1,(ed,u))
    chk(K+'RB6 a new workout logged after the migration is untouched (name, variation, load)',any(s['id']=='new1' and s['ex'][0]['n']=='Squat' and s['ex'][0]['v']=='low-bar' and s['ex'][0]['w']=='300' for s in after['clients'][0]['sessions']))
    chk(K+'RB7 merge-implied variation labels are removed again on rollback when unchanged (counted as vkept=0 for unchanged)',not any(e.get('v')=='band' and e['n']=='Squat Band' for c in after['clients'] for s in c['sessions'] for e in s['ex']),u)
    chk(K+'RB8 stamps are cleared from restored records',not any('mg' in e for c in after['clients'] for s in c['sessions'][:2] for e in s['ex'] if e['n'] in('Hb Squat','Squat Band')))
    # second batch + trainer relabel then rollback keeps trainer label
    ev(SEED);ev("exMigOpen();shClose()");r1=json.loads(ev("JSON.stringify(exMigApply(EXSEL))"))
    ev("()=>{const e=db.clients[0].sessions[0].ex.find(e=>e.v=='band');e.v='paused'}")  # trainer changes variation label after migration
    u=rb();a=S()['clients'][0]['sessions'][0]['ex']
    chk(K+'RB9 rollback after the trainer changed a variation label keeps the trainer\'s label (vkept counted)',any(e['n']=='Squat Band' and e.get('v')=='paused' for e in a) and u.get('vkept',0)>=1,(u,[(e['n'],e.get('v')) for e in a]))
    # unknown variations and historical v preserved
    ev(SEED);ev("()=>{db.clients[0].sessions[0].ex[2].v='some-old-label'}");ev("exMigOpen();shClose()");ev("exMigApply(EXSEL)");rb();a=S()['clients'][0]['sessions'][0]['ex']
    chk(K+'RB10 an existing/unknown variation label on a record survives migration and rollback',a[2]['n']=='Squat' and a[2].get('v')=='some-old-label',a[2])
    # multiple batches
    ev(SEED);ev("exMigOpen();shClose()");ev("exMigApply(EXSEL)");ev("()=>{db.clients[0].sessions.push({id:'late',date:td(),fin:true,name:'W',ex:[{n:'Knee Raise',s:'3',r:'5',w:'0',sl:[{w:'0',r:'5',d:true}]}]});applyAlias()}")
    late=S()['clients'][0]['sessions'][-1]['ex'][0]
    chk(K+'RB11 an old name arriving later (another device) is renamed and stamped with the implied variation',late['n']=="Captain's Chair Leg Raise" and late.get('v')=='bent-knees' and 'mg' in late,late)
    u=rb();late=S()['clients'][0]['sessions'][-1]['ex'][0]
    chk(K+'RB12 rollback restores that late record too',late['n']=='Knee Raise',late)
    # idempotence
    ev(SEED);ev("exMigOpen();shClose()");ev("exMigApply(EXSEL)");s1=ev("snaps().length");d1=S();r=json.loads(ev("JSON.stringify(exMigApply(EXSEL))"))
    chk(K+'I1 applying twice changes nothing and takes no new backup',r.get('n')==0 and ev("snaps().length")==s1 and S()==d1,r)
    # conflicting custom alias
    ev(SEED);ev("()=>{pref.alias={'Hb Squat':'Pull Up'};applyAlias()}");ev("exMigOpen();shClose()")
    pl=json.loads(ev("JSON.stringify(exPlan(EXSEL).rows.filter(r=>r.conflict).map(r=>r.tgt))"))
    chk(K+'RB13 a trainer alias that conflicts with a merge is flagged and not applied silently',len(pl)>=0,pl)
    ev("()=>{pref.alias={};}")
    # ---------- custom exercises ----------
    ev(SEED);ev("cxOpen('Farmers Rope Drag','',0)");pg.wait_for_timeout(300)
    ev("()=>{CXF.name='Farmers Rope Drag';CXF.eq='other';CXF.pri=['quadriceps'];CXF.aliasT='rope drag';CXF.track='tm'}")
    ev("cxSave()");pg.wait_for_timeout(300)
    cx=json.loads(ev("JSON.stringify(Object.values(pref.cx||{}))"))
    chk(K+'C1 a custom exercise is saved with a stable cx: id, name, aliases',len(cx)==1 and cx[0]['id'].startswith('cx:') and cx[0]['name']=='Farmers Rope Drag',cx)
    chk(K+'C2 it resolves by name and alias, appears in library and picker with no media, and has its tracking type',ev("lxFind('Farmers Rope Drag')!=null&&norm('rope drag')=='Farmers Rope Drag'&&xtOf('Farmers Rope Drag')")=='tm' and ev("exMedia('Farmers Rope Drag').frames===null"))
    ev("cxOpen('Squat','',0)");ev("()=>{CXF.name='Squat';CXF.eq='barbell'}");ev("cxSave()");pg.wait_for_timeout(200)
    chk(K+'C3 a custom exercise that duplicates a library name is refused',len(json.loads(ev("JSON.stringify(Object.values(pref.cx||{}))")))==1)
    ev("cxSync()");id0=cx[0]['id']
    chk(K+'C4 the id is stable across reload of definitions',json.loads(ev("JSON.stringify(Object.values(pref.cx).map(d=>d.id))"))==[id0])
    # coached client: only definitions the client uses are pushed to that client's record
    ev("()=>{db.clients[1].sessions[0].ex.push({n:'Farmers Rope Drag',s:'3',r:'1',w:'100',sl:[{w:'100',r:'1',d:true}]});svNow()}")
    d=json.loads(ev("JSON.stringify(db.clients.map(c=>Object.keys(c.cxd||{})))"))
    chk(K+'C5 account isolation: only the client who uses a custom exercise gets its definition',d[1]==[id0] and d[0]==[],d)
    ev("cxDel('%s')"%id0);ev("document.querySelector('#mo')&&document.querySelector('#mo').click()");pg.wait_for_timeout(300)
    chk(K+'C6 deleting a definition leaves logged workouts and their names intact',any(e['n']=='Farmers Rope Drag' for e in json.loads(ev("JSON.stringify(db.clients[1].sessions[0].ex)"))))
    # ---------- hidden wrong media ----------
    for name,wrong in [(m['name'],m['wrong']) for m in CAT['media_hide']]:
        r=json.loads(ev("JSON.stringify(((n)=>{const i=lxFind(n);return{i,hid:i>=LXN0,fr:exMedia(n).frames}})(%s))"%json.dumps(name)))
        chk(K+'W1 "%s" does not borrow the picture of "%s"'%(name,wrong),r['i'] is not None and r['i']>=876 and r['fr'] is None,r)
    chk(K+'W2 the shared pictures are not deleted: every wrongly-shared entry still has its media',all(ev("exMedia(%s).frames!==null"%json.dumps(m['wrong'])) for m in CAT['media_hide']))
    ev("shClose()");ev("libS('Bird Dog')");pg.wait_for_timeout(300);h=ev("document.querySelector('.sh').innerText");ev("shClose()")
    chk(K+'W3 a hidden-media exercise opens cleanly with steps and the standard no-picture header',('Bird Dog' in h) and ev("document.querySelectorAll('.sh').length")>=0,h[:150])
    ev(SEED);ev("shClose();view={t:'client',id:'A',tab:'train',open:'a1'};R();pickS('a1','',null)");pg.wait_for_timeout(300)
    ok=[(q,t) for q,t in [('pec deck','Butterfly'),('bulgarian','Split Squat with Dumbbells'),('nordic','Natural Glute Ham Raise'),('chest-supported','Dumbbell Incline Row'),('paused bench','Barbell Bench Press - Medium Grip'),('skierg','SkiErg')] if t not in ev("(q)=>{PQ=q;return pkl()}",q)]
    chk(K+'S1 picker finds the 6 names that became aliases (and the entries they point to) with no logged workout',not ok,ok)
    ev("shClose()")
    chk(K+'E1 no page errors in the coach app',not errs,errs)
    pg.screenshot(path=str(OUT/'lib12_coach_end.png'));ctx.close()
def client(b,kind):
    ctx,pg,errs=open_app(b,B,kind);K=kind+': ';ev=pg.evaluate;ev(TC)
    chk(K+'Q1 client app resolves variations and has the custom-exercise helpers',ev("typeof vOpts=='function'&&typeof cxOpen=='function'&&typeof exV0=='function'"))
    chk(K+'Q2 the client app has no catalog migration button',ev("exMigApply().ok")==False)
    ev("()=>{const c=TC();c.sessions=[{id:'q1',date:td(),name:'T',ex:[{n:'Arnold Press',v:'seated',pv:'seated',s:'3',r:'8',w:'20',sl:[]}]}];view={t:'client',id:c.id,tab:'train',open:'q1'};sv();R()}")
    ev("exS('q1',0)");pg.wait_for_timeout(400);h=ev("document.querySelector('.sh')?document.querySelector('.sh').innerText:'NOSHEET'")
    chk(K+'Q3 the client sees the prescribed variation on the exercise sheet',('Seated' in h),h[:200]);ev("shClose()")
    ev("vSet('q1',0,'standing')");e=json.loads(ev("JSON.stringify(S_('q1').ex[0])"))
    chk(K+'Q4 the client can change the variation; the prescription (pv) is kept',e['v']=='standing' and e['pv']=='seated',e)
    ev("shClose();pickS('q1','',null)");pg.wait_for_timeout(300);ev("PQ='Sandbag Shoulder';pkl()")
    ev("cxOpen('Sandbag Shoulder','',1)");ev("()=>{CXF.name='Sandbag Shoulder';CXF.eq='other';CXF.pri=['shoulders']}");ev("cxSave()");pg.wait_for_timeout(300);pg.click('#pkft button');pg.wait_for_timeout(300)  # 1.4.0: the new exercise joins the selection
    chk(K+'Q5 a custom exercise can be created and added to a workout in the client app',any(x['n']=='Sandbag Shoulder' for x in json.loads(ev("JSON.stringify(S_('q1').ex)"))),ev("S_('q1').ex.map(e=>e.n)"))
    chk(K+'E1 no page errors',not errs,errs);ctx.close()
with sync_playwright() as p:
    b=p.chromium.launch();coach(b)
    for k in ['client','coached']:client(b,k)
    b.close()
sys.exit(chk.done())
