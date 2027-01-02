"""1.4.3 hotfix: variations directly in the Exercise Library (view, count, search, add without a workout), kept after a restart and offered in the workout picker.
Both apps in Chromium at iPhone size, invented data, mocked cloud."""
from p20_common import *
chk=Checks();srv,B=serve()
SEED="""(own)=>{const D=n=>{const d=new Date();d.setDate(d.getDate()-n);return ymd(d)},X=(n,w,v)=>({n,s:'1',r:'5',w:String(w),rpe:'',note:'keep',...(v?{v}:{}),sl:[{r:'5',w:String(w),d:true}]});
 const c=own?OWN():(db.clients.push({id:'c1',name:'Ann Test',sessions:[],bw:[],ap:[]}),db.clients.find(x=>x.id=='c1'));
 c.sessions=[{id:'h1',date:D(20),fin:1,ex:[X('Bench Press',90,'close-grip'),X('Arnold Press',20),X('Old Wing Curl',15)]},{id:'h2',date:D(5),fin:1,ex:[X('Bench Press',95),X('Romanian Deadlift',120),X('Lat Pulldown',80)]}];
 c.tm=[{id:'t1',n:'Bench Press',v:'close-grip',w:100,d:D(5)}];
 c.prg={id:'pg1',name:'Block',start:D(3),days:[{id:'d1',name:'Push',ex:[{id:'e1',n:'Bench Press',v:'paused',s:'3',r:'5',w:'90'}]}]};
 prefSave();emChoose('Old Wing Curl','Arnold Press');R();return c.id}"""
# everything that must never change: history, tested maxes, programs, aliases, merge records, built-in variations
KEEP="JSON.stringify([db.clients.map(c=>[c.id,c.sessions,c.tm,c.prg]),db.tpl,pref.alias,pref.aliasMerge,EXVAR])"
ROWS="[...document.querySelectorAll('#ll [data-n]:not(.d3i)')].map(e=>e.dataset.n)"
with sync_playwright() as p:
    exe=os.environ.get('TL_CHROMIUM');b=p.chromium.launch(**({'executable_path':exe} if exe else {}))
    for who in ['coach','client']:
        K=who+' ';ctx,pg,errs=open_app(b,B,who);ev=pg.evaluate;W=pg.wait_for_timeout;cid=ev(SEED,who!='coach');W(300)
        # a real merge through the app's own merge: the merged name must stay a variation of the target
        ev("()=>{EM.mode='var';EM.v='__new';EM.label='Old wing';emReview();emConfirm();while(SH.length)shClose()}");W(300)
        NK='tlp' if who=='coach' else 'tlcp';saved=lambda:ev("k=>JSON.parse(localStorage.getItem(k))",NK);k0=ev(KEEP);nse=ev("db.clients.reduce((a,c)=>a+c.sessions.length,0)")
        chk(K+'M0 the merged exercise is stored as a variation of its target',any(x['l']=='Old wing' for x in saved()['vx']['arnold press']) and ev("db.clients.find(c=>c.sessions.length).sessions[0].ex[2].n")=='Arnold Press',saved().get('vx'))
        ev("while(SH.length)shClose();go('lib')");W(400)
        def srch(q):pg.fill('#lq',q);W(80);return ev(ROWS)
        def add(l):
            pg.click('.lvs button');W(200);pg.fill('.dlgb input',l);pg.click('.dlgb button:has-text("Add")');W(250);ev("document.querySelectorAll('.dlgb').forEach(e=>e.remove())")
        def opn(n):ev("n=>{while(SH.length)shClose();libS(n)}",n);W(350)
        tags=lambda:ev("[...document.querySelectorAll('.lvt .vtag')].map(e=>e.textContent.replace(/ · 3D$/,''))")
        for m in ['list','grid']:
            ev("m=>setP('lv',m)",m);W(200);srch('bench press');t=ev("[...document.querySelectorAll('#ll [data-n]:not(.d3i)')].find(e=>e.dataset.n=='Bench Press').innerText")
            chk(K+'L1 '+m+' view: the row shows the number of variations','5 variations' in t,t)
        ev("setP('lv','list')");W(200)
        for q,want in [('close grip','Bench Press'),('Close-Grip','Bench Press'),('close grip bench','Bench Press'),('underhand','Lat Pulldown'),('old wing','Arnold Press')]:
            r=srch(q);chk(K+'L2 library search by variation: '+q,want in r,r[:8])
        r=srch('zzqx');chk(K+'L3 a search without a match stays empty',r==[],r)
        srch('close grip');pg.click('#ll [data-n="Bench Press"] b');W(400);chk(K+'L4 the exercise page lists its variations, no workout started',tags()==['Paused','Close Grip','Wide Grip','Tempo','Band Resisted'] and ev("db.clients.reduce((a,c)=>a+c.sessions.length,0)")==nse,tags())
        add('  Slingshot   heavy ');chk(K+'A1 added from the library: shown at once, stored in the existing model',tags()[-1]=='Slingshot heavy' and saved()['vx']['bench press']==[{'id':'c-slingshot-heavy','l':'Slingshot heavy'}],[tags(),saved()['vx']])
        n=len(tags());add('slingshot HEAVY');add('close grip');add('   ');chk(K+'A2 same name, built-in name and empty are not added',len(tags())==n and len(saved()['vx']['bench press'])==1,tags())
        add('<b>x</b>&"');chk(K+'A3 the label is shown as text',tags()[-1]=='<b>x</b>&"' and ev("!document.querySelector('.lvt b')"),tags())
        add('日本');add('中文');a=saved()['vx']['bench press'];chk(K+'A4 labels without Latin letters: both kept, each its own ID',len({x['id'] for x in a})==len(a)==4 and all(ev("i=>/^c-[a-z0-9-]{1,40}$/.test(i)",x['id']) for x in a),a)
        opn('Arnold Press');add('45° seat');add('45 seat!');a=saved()['vx']['arnold press'];chk(K+'A5 similar labels never share an ID; the merged variation is kept',a[0]['l']=='Old wing' and len({x['id'] for x in a})==len(a),a)
        opn('Romanian Deadlift');chk(K+'A6 an exercise without variations says so and offers the button','No variations yet.' in ev("document.querySelector('.lvs').innerText"));add('Snatch grip');chk(K+'A7 its first variation',tags()==['Snatch grip'],tags())
        bad=[]
        for w,h in [(320,568),(390,844),(430,932)]:
            pg.set_viewport_size({'width':w,'height':h});opn('Bench Press');r=ev("(()=>{const s=SH.at(-1).querySelector('.sb'),b=document.querySelector('.lvs button');return[s.scrollWidth-s.clientWidth,b.offsetHeight]})()")
            if r[0]>1 or r[1]<44:bad.append([w,r])
            if w==390:ev("document.querySelector('.lvs').scrollIntoView({block:'center'})");pg.screenshot(path=str(OUT/('v143-%s-detail.png'%who)))
        chk(K+'A8 fits 320 to 430 px, button at least 44 px',not bad,bad);pg.set_viewport_size({'width':390,'height':844})
        # storage full: nothing half-saved, no false confirmation
        opn('Romanian Deadlift');s0=saved()['vx'];ev("()=>{const o=Storage.prototype.setItem;window.__o=o;Storage.prototype.setItem=function(k,v){if(/^tlc?p$/.test(k))throw new DOMException('full','QuotaExceededError');return o.call(this,k,v)}}");add('No room');t=ev("document.body.innerText");ev("()=>{Storage.prototype.setItem=__o}")
        chk(K+'A9 no storage room: said so, not added, the others kept',tags()==['Snatch grip'] and saved()['vx']==s0 and 'no room to save this variation' in t,[tags(),t[-200:]])
        # restart
        ev("while(SH.length)shClose()");vx=saved()['vx'];pg.reload();W(2200);chk(K+'R1 custom variations are still there after a restart',saved()['vx']==vx and ev("vOpts('Bench Press').some(x=>x[1]=='Slingshot heavy')"))
        ev("go('lib')");W(300);r=srch('slingshot');chk(K+'R2 and searchable in the library',r==['Bench Press'],r);opn('Bench Press');chk(K+'R3 and listed on the exercise page','Slingshot heavy' in tags());ev("while(SH.length)shClose()")
        k1=ev(KEEP);chk(K+'H1 history, tested maxes, programs, merges and built-in variation IDs are unchanged',k1==k0)
        # workout picker
        ev("([c])=>{go('client',c);C().sessions.push({id:'now',date:td(),name:'Push',ex:[]});sv();pickS('now')}",[cid]);W(400)
        pg.fill('#pq','slingshot');W(100);r=ev("[...document.querySelectorAll('#pl .pkr')].map(e=>e.dataset.n)");chk(K+'P1 the workout picker finds the exercise by the new variation',r==['Bench Press'],r)
        pg.click('#pl .pkr[data-n="Bench Press"] .pki');W(150);ev('pkRv(1)');W(150);o=ev("[...document.querySelectorAll('.pkrw option')].map(e=>e.textContent)");chk(K+'P2 the selection offers it','Slingshot heavy' in o and 'Close Grip' in o,o)
        pg.screenshot(path=str(OUT/('v143-%s-picker.png'%who)));pg.select_option('.pkrw select','c-slingshot-heavy');pg.click('#pkft button.p');W(400)
        e=ev("(e=>[e.n,e.v,vLab(e.n,e.v)])(S_('now').ex[0])");chk(K+'P3 added to the workout with that variation',e==['Bench Press','c-slingshot-heavy','Slingshot heavy'],e)
        t=ev("(()=>{let n=0,s=performance.now();for(const q of ['c','cl','clo','close','close grip b'])LQ=q,n+=libF().length;LQ='';return(performance.now()-s)/5})()");chk(K+'P4 a library search takes under 150 ms here',t<150,t);print('   search ms',round(t,1))
        if who=='client':
            ev("()=>{window.__c=db.clients;db.clients=[{id:'x',name:'Sam',sessions:[],bw:[],vxd:{'leg press':[{id:'c-wide-feet',l:'Wide feet'}]}}];go('lib')}");opn('Leg Press');r=[tags(),ev("!!document.querySelector('.lvs button:not(.d3v3)')")];ev("libVarNew('Leg Press')");W(150)
            chk(K+'S1 without a personal profile: the coach\'s variations are readable, adding is not offered',r==[['Single Leg','Wide feet'],False] and ev("!document.querySelector('.dlgb')"),r)
        else:
            ev("()=>{while(SH.length)shClose();db.clients.push({id:'c2',name:'Bob',sessions:[],bw:[],vxd:{'leg press':[{id:'c-bob-only',l:'Bob only'}]}});go('lib')}");opn('Leg Press');chk(K+'S1 a label a client made for themselves stays with that client','Bob only' not in tags() and ev("vOpts('Leg Press').every(x=>x[1]!='Bob only')"),tags())
        chk(K+'Z1 no page errors',not errs,errs[:3]);ctx.close()
    b.close()
raise SystemExit(chk.done())
