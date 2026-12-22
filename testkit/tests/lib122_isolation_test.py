"""Library 1.2.2: two clients independently create custom exercises and variation labels with the SAME names but different definitions.
Each must resolve only inside that client's own views; nothing is shared with the other client, the trainer's library or the published programs."""
import sys,json,datetime
sys.argv=sys.argv[:1]
from p121_backend import *
import p121_backend as H
today=datetime.date.today();start=(today-datetime.timedelta(days=7)).isoformat()
D=lambda n:(today-datetime.timedelta(days=n)).isoformat()
NOW=datetime.datetime.now(datetime.UTC).isoformat().replace('+00:00','Z')
def chk(n,c,i=''):
    H.ok&=bool(c);H.res.append(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:600]));print(H.res[-1],flush=True)
ROPE={'id':'cx:rope01','name':'Farmers Rope Drag','eq':'other','track':'tm','pri':['quads'],'sec':[],'aliases':[],'pattern':'','vars':[],'steps':['Trainer steps.']}
QS={'id':'cx:qsand1','name':'Sandbag Shoulder','eq':'other','track':'w','pri':['shoulders'],'sec':[],'aliases':[],'pattern':'','vars':[{'id':'c-heavy','l':'Heavy'}],'steps':['Qian step one.']}
ES={'id':'cx:esand9','name':'Sandbag Shoulder','eq':'bands','track':'tm','pri':['abdominals'],'sec':[],'aliases':[],'pattern':'','vars':[{'id':'c-heavy','l':'Heavy sack'}],'steps':['Eddy step one.']}
ER={'id':'cx:erope7','name':'Farmers Rope Drag','eq':'bands','track':'w','pri':[],'sec':[],'aliases':[],'pattern':'','vars':[],'steps':['Eddy rope.']}
DB={'clients':[{'id':'c1','name':'Qian Li','goal':'','inj':'','nt':'','bw':[],'gd':3,'sessions':[],'prg':{'id':'p1','src':'','name':'Q','start':start,'days':[{'id':'d1','name':'A','ex':[{'id':'x1','n':'Sandbag Shoulder','s':'3','r':'5','w':'40','v':'c-heavy'}]}]}},
 {'id':'c9','name':'Eddy','goal':'','inj':'','nt':'','bw':[],'gd':3,'sessions':[],'prg':{'id':'p9','src':'','name':'E','start':start,'days':[{'id':'d1','name':'A','ex':[{'id':'y1','n':'Sandbag Shoulder','s':'3','r':'45','w':'','v':'c-heavy'}]}]}}],'tpl':[]}
PREF={'s':'name','v':'list','mig1':1,'cx':{'cx:rope01':ROPE}}
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    def newpage(url,init=None,args=None):
        ctx=b.new_context(viewport={'width':390,'height':800});ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler);pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:d.accept());pg.goto(url)
        if init:pg.evaluate(init,args);pg.reload()
        pg.wait_for_timeout(900);return pg
    M.pws['coach@x.com']='coachpass1';sc=sess('coach@x.com');M.coach.add('uid-1')
    M.links['k']={'id':'L1','coach':'uid-1','local':'c1','name':'Qian Li','auth':None,'status':'invited'}
    M.links['e']={'id':'L2','coach':'uid-1','local':'c9','name':'Eddy','auth':None,'status':'invited'}
    init='([d,s,pf])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify(pf));localStorage.setItem("tl_sb",JSON.stringify({at:s.access_token,rt:s.refresh_token,exp:Date.now()+3600000,uid:"uid-1",email:"coach@x.com"}))}'
    A=newpage(B+'index.html',init,[DB,sc,PREF]);ev=A.evaluate;TICK=[0]
    def lg(link,lid,exs,cx,vx,day=3):
        TICK[0]+=1;ts=(datetime.datetime.now(datetime.UTC)+datetime.timedelta(seconds=TICK[0])).isoformat().replace('+00:00','Z')
        M.logs[(link,lid)]={'client_id':link,'id':lid,'status':'finished','log_date':D(day),'source':'client','prescription_key':None,'data':{'v':2,'s':{'id':lid,'date':D(day),'name':'W','fin':True,'ex':exs},'cx':cx,'vx':vx},'imported_at':None,'finished_at':ts,'updated_at':ts}
    def X(n,v=None,w='0',r='5'):
        o={'n':n,'s':'3','r':r,'w':w,'note':'','sl':[{'w':w,'r':r,'d':True} for _ in range(3)]}
        if v:o['v']=v
        return o
    def imp():  # a background check may be running: clgFetch() returns at once then, so wait for it before and after
        A.wait_for_function("!CLG.busy");ev("clgFetch()");A.wait_for_timeout(2400);A.wait_for_function("!CLG.busy")
    lg('L1','q1',[X('Sandbag Shoulder','c-heavy','40','5'),X('Bench Press','c-grip','100','5'),X('Farmers Rope Drag',None,'0','30')],[QS],{'bench press':[{'id':'c-grip','l':'Close grip'}]})
    lg('L2','e1',[X('Sandbag Shoulder','c-heavy','','45'),X('Bench Press','c-grip','100','5'),X('Farmers Rope Drag',None,'50','10')],[ES,ER],{'bench press':[{'id':'c-grip','l':'Wide grip'}]})
    imp()
    G=lambda x:json.loads(ev("JSON.stringify(("+x+")())"))
    c1=G("()=>db.clients[0]");c9=G("()=>db.clients[1]")
    chk('I1 both clients\' definitions with the same name were accepted, each stored only on its own client (no clash reported between clients)',sorted(k for k,d in (c1.get('cxd') or {}).items() if d.get('src')=='client')==['cx:qsand1'] and sorted(k for k,d in (c9.get('cxd') or {}).items() if d.get('src')=='client')==['cx:erope7','cx:esand9'] and not c1.get('cxc') and not c9.get('cxc'),(c1.get('cxd') and list(c1['cxd']),c9.get('cxd') and list(c9['cxd']),c1.get('cxc'),c9.get('cxc')))
    chk('I2 the trainer\'s own library is untouched: only its own custom exercise is in prefs',list(G("()=>pref.cx"))==['cx:rope01'])
    R=lambda cid:G("()=>{cxScope(%s);const i=lxFind('Sandbag Shoulder'),j=lxFind('Farmers Rope Drag'),r={sb:i==null?null:{eq:LX[i][3],steps:LX[i][8],pri:LX[i][1].join(),track:xtOf('Sandbag Shoulder'),n:LX.filter(x=>x[0]=='Sandbag Shoulder').length,vars:vOpts('Sandbag Shoulder').map(o=>o[1]).join(),fmt:fmtSet('Sandbag Shoulder',{w:40,r:45})},rope:j==null?null:{eq:LX[j][3],steps:LX[j][8],track:xtOf('Farmers Rope Drag')},bench:vOpts('Bench Press').map(o=>o[1]).filter(l=>/grip/i.test(l)).join()};cxScope(null);return r}"%json.dumps(cid))
    r0=R(None);r1=R('c1');r9=R('c9')
    chk('I3 nothing leaks into the trainer\'s general view: "Sandbag Shoulder" is not a library entry when no client is selected',r0['sb'] is None,r0)
    chk('I4 inside Qian\'s views it is Qian\'s definition: equipment other, steps "Qian step one.", tracked by weight, variation "Heavy"',r1['sb'] and r1['sb']['eq']=='other' and 'Qian step' in r1['sb']['steps'] and r1['sb']['track']=='w' and r1['sb']['vars']=='Heavy' and r1['sb']['n']==1,r1['sb'])
    chk('I5 inside Eddy\'s views it is Eddy\'s definition: bands, steps "Eddy step one.", tracked by time, variation "Heavy sack"',r9['sb'] and r9['sb']['eq']=='bands' and 'Eddy step' in r9['sb']['steps'] and r9['sb']['track']=='tm' and r9['sb']['vars']=='Heavy sack' and r9['sb']['n']==1,r9['sb'])
    chk('I6 the same set is shown according to each client\'s own tracking type (not one shared classification)',r1['sb']['fmt']!=r9['sb']['fmt'],(r1['sb']['fmt'],r9['sb']['fmt']))
    chk('I7 variation label with the same id and different text: Qian sees the client’s own "Close grip", Eddy the client’s own "Wide grip", the trainer view neither (Close Grip / Wide Grip with capitals are the built-in Bench Press labels since PR 29)',r1['bench']=='Wide Grip,Close grip' and r9['bench']=='Close Grip,Wide grip' and R(None)['bench']=='Close Grip,Wide Grip',(r1['bench'],r9['bench'],R(None)['bench']))
    chk('I8 a client definition with the same NAME as the trainer\'s own exercise: Eddy resolves his own (bands, weight), Qian and the trainer resolve the trainer\'s (time, "Trainer steps.")',r9['rope'] and r9['rope']['track']=='w' and r9['rope']['eq']=='bands' and r1['rope'] and r1['rope']['track']=='tm' and 'Trainer' in r1['rope']['steps'] and r0['rope']['track']=='tm',(r0['rope'],r1['rope'],r9['rope']))
    # resolution follows the screen being shown
    ev("view={t:'client',id:'c9',tab:'train'};R()");a=ev("xtOf('Sandbag Shoulder')");ev("view={t:'client',id:'c1',tab:'train'};R()");b1=ev("xtOf('Sandbag Shoulder')");ev("view={t:'home'};R()");c0=ev("lxFind('Sandbag Shoulder')")
    chk('I9 opening Eddy\'s page, then Qian\'s, then the home screen switches the meaning each time (time, weight, not a library entry)',(a,b1,c0)==('tm','w',None),(a,b1,c0))
    # calculations that run without a page (home screen summaries, imports) use the right client too
    ev("view={t:'home'};R()");f=G("()=>{const o={};db.clients.forEach(c=>{const X=pfExs(c,'Farmers Rope Drag','');o[c.id]=[X.sess.length,X.sess[0]&&X.sess[0].top&&X.sess[0].top.w]});return{o,after:xtOf('Sandbag Shoulder')||null,sc:CXS}}")
    chk('I10 per-client calculations run in the right scope and restore the previous one (Farmers Rope Drag: Eddy\'s own definition is weight-tracked so his 50 lb session counts; for Qian it is the trainer\'s time-tracked one, so it does not; scope back to none)',f['o']['c9']==[1,50] and f['o']['c1'][0]==0 and f['sc'] is None,f)
    # published programs
    def pubsum(cid):return G("()=>{const c=db.clients.find(x=>x.id=='%s');return pubBuild(c,0).sum}"%cid)
    s1=pubsum('c1');s9=pubsum('c9');j1=json.dumps(s1);j9=json.dumps(s9)
    chk('I11 Qian\'s published program carries Qian\'s definition only; Eddy\'s carries Eddy\'s only; neither contains the other\'s text, equipment, steps or labels',[d['id'] for d in s1.get('cx',[])]==['cx:qsand1'] and [d['id'] for d in s9.get('cx',[])]==['cx:esand9'] and 'Eddy' not in j1 and 'Wide grip' not in j1 and 'bands' not in j1 and 'Qian' not in j9 and 'Close grip' not in j9 and 'Heavy"' not in j9.replace('Heavy sack',''),(j1[:300],j9[:300]))
    # what a client may NOT do
    lg('L2','e2',[X('Squat',None,'200','5'),X('Sandbag Shoulder','c-heavy','','50')],[{'id':'cx:sq0001','name':'Squat','track':'tm','steps':['bad']},{'id':'cx:rope01','name':'Farmers Rope Drag','track':'w','steps':['HIJACK']},{'id':'cx:qsand1','name':'Eddy Copycat','track':'w','steps':['mine']},ES],{},day=2);imp()
    c9=G("()=>db.clients[1]");c1=G("()=>db.clients[0]")
    chk('I12 a client cannot redefine a built-in exercise ("Squat" is refused and listed as a conflict) nor overwrite the trainer\'s definition (still tm, "Trainer steps.")',any(x['n']=='Squat' for x in (c9.get('cxc') or [])) and G("()=>pref.cx['cx:rope01'].track")=='tm' and G("()=>pref.cx['cx:rope01'].steps")==['Trainer steps.'],(c9.get('cxc'),G("()=>pref.cx")))
    chk('I13 Eddy sending a definition under Qian\'s id is refused and reported (ids are never shared between clients); Qian\'s definition is unchanged',('cx:qsand1' not in c9['cxd']) and any(x['n']=='Eddy Copycat' for x in (c9.get('cxc') or [])) and c1['cxd']['cx:qsand1']['name']=='Sandbag Shoulder' and c1['cxd']['cx:qsand1']['steps']==['Qian step one.'],(c9['cxd'].keys(),c9.get('cxc'),c1['cxd']))
    # a client editing their own definition updates the trainer's copy for that client only
    ES2={**ES,'track':'w','steps':['Eddy step two.']};lg('L2','e3',[X('Sandbag Shoulder','c-heavy','30','5')],[ES2],{},day=1);imp()
    r9=R('c9');r1=R('c1')
    chk('I14 Eddy edits his own definition (now by weight, new steps): the trainer\'s copy for Eddy follows; Qian\'s is unaffected',r9['sb']['track']=='w' and 'two' in r9['sb']['steps'] and r1['sb']['track']=='w' and 'Qian' in r1['sb']['steps'] and r1['sb']['eq']=='other',(r9['sb'],r1['sb']))
    # survives a restart
    A.reload();A.wait_for_timeout(2000);ev=A.evaluate
    ev("view={t:'client',id:'c9',tab:'train'};R()");a=ev("xtOf('Farmers Rope Drag')+'/'+(LX[lxFind('Farmers Rope Drag')][3])");ev("view={t:'client',id:'c1',tab:'train'};R()");b1=ev("xtOf('Farmers Rope Drag')+'/'+(LX[lxFind('Farmers Rope Drag')][3])")
    chk('I15 after closing and reopening the app the per-client meaning is rebuilt from saved data (Eddy: weight/bands, Qian: time/other)',a=='w/bands' and b1=='tm/other',(a,b1))
    # a program for a client never offers the other client's custom exercise
    ev("view={t:'client',id:'c1',tab:'train'};R()");pick=ev("LX.filter(x=>x[0]=='Sandbag Shoulder').map(x=>x[3]).join()");ev("view={t:'client',id:'c9',tab:'train'};R()");pick9=ev("LX.filter(x=>x[0]=='Sandbag Shoulder').map(x=>x[3]).join()");ev("view={t:'home'};R()");pick0=ev("LX.filter(x=>x[0]=='Sandbag Shoulder').length")
    chk('I16 the exercise list a trainer searches while on Qian\'s page holds only Qian\'s "Sandbag Shoulder" (other), on Eddy\'s only Eddy\'s (bands), on the home screen none',(pick,pick9,pick0)==('other','bands',0),(pick,pick9,pick0))
    chk('E0 no page errors',not errs,errs)
    b.close()
print('%d checks, %d failed'%(len(H.res),sum(r.startswith('FAIL') for r in H.res)));print('ALL PASS' if H.ok else 'SOME FAILED')
sys.exit(0 if H.ok else 1)
