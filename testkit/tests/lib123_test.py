"""Library 1.2.3: same-name exercises on re-import, and the persistent sync-conflict review list (mocked Supabase)."""
import sys,json,datetime
sys.argv=sys.argv[:1]
from p121_backend import *
import p121_backend as H
from lib122_seed import FAILJS,OKJS
today=datetime.date.today();start=(today-datetime.timedelta(days=7)).isoformat()
D=lambda n:(today-datetime.timedelta(days=n)).isoformat()
NOW=datetime.datetime.now(datetime.UTC).isoformat().replace('+00:00','Z')
def chk(n,c,i=''):
    H.ok&=bool(c);H.res.append(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:600]));print(H.res[-1],flush=True)
DB={'clients':[{'id':'c1','name':'Qian Li','goal':'','inj':'','nt':'','bw':[],'gd':3,'sessions':[],
  'prg':{'id':'pg1','src':'','name':'Block','start':start,'days':[{'id':'d1','name':'Push','ex':[
     {'id':'e1','n':'Bench Press','s':'3','r':'5','w':'100'},
     {'id':'e2','n':'Squat','s':'3','r':'5','w':'200','v':'high-bar'}]}]}}],'tpl':[]}
PREF={'s':'name','v':'list','mig1':1}
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    def newpage(url,init=None,args=None):
        ctx=b.new_context(viewport={'width':390,'height':800});ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler);pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:d.accept());pg.goto(url)
        if init:pg.evaluate(init,args);pg.reload()
        pg.wait_for_timeout(900);return pg
    M.pws['coach@x.com']='coachpass1';M.pws['qian@x.com']='qianpass12'
    sc=sess('coach@x.com');M.coach.add('uid-1')
    M.links['k']={'id':'L1','coach':'uid-1','local':'c1','name':'Qian Li','auth':None,'status':'invited'};M.toks['ct']='L1'
    init='([d,s,pf])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify(pf));localStorage.setItem("tl_sb",JSON.stringify({at:s.access_token,rt:s.refresh_token,exp:Date.now()+3600000,uid:"uid-1",email:"coach@x.com"}))}'
    A=newpage(B+'index.html',init,[DB,sc,PREF]);ev=A.evaluate
    def mk(lid,exs,date=None,name='W'):
        M.logs[('L1',lid)]={'client_id':'L1','id':lid,'status':'finished','log_date':date or D(3),'source':'client','prescription_key':None,'data':{'v':2,'s':{'id':lid,'date':date or D(3),'name':name,'fin':True,'ex':exs}},'imported_at':None,'finished_at':NOW,'updated_at':NOW}
    def X(n,w,r,v=None,pv=None,note=''):
        o={'n':n,'s':'3','r':str(r),'w':str(w),'note':note,'sl':[{'w':str(w),'r':str(r),'d':True} for _ in range(3)]}
        if v:o['v']=v
        if pv is not None:o['pv']=pv
        return o
    def refetch():
        for k,v in M.logs.items():
            if k[1] in dirty:
                v['imported_at']=None;TICK[0]+=1;v['updated_at']=(datetime.datetime.now(datetime.UTC)+datetime.timedelta(seconds=TICK[0])).isoformat().replace('+00:00','Z')
        dirty.clear();ev("clgFetch()");A.wait_for_timeout(2300)
    dirty=set();TICK=[0]
    def setlog(lid,exs,**kw):mk(lid,exs,**kw);dirty.add(lid)
    S=lambda lid:ev("db.clients[0].sessions.find(x=>x.id=='cl_%s')||null"%lid)
    IMC=lambda:ev("(db.clients[0].imc||[]).length")

    TOASTS=lambda:ev("[...document.querySelectorAll('.toast')].map(e=>e.textContent).join(' | ')")
    reset=lambda:ev("(()=>{const c=db.clients[0];c.sessions=[];c.imc=[];c.imh=[];pref.exmig=[];pref.vtag=[];sv()})()")
    TAGJS="""([sid,idx])=>{vtOpen('c1','Squat');vtSet('v','low-bar');vtBulk('all');const s=db.clients[0].sessions.find(x=>x.id==sid),t=s.ex[idx];const ch=vtChosen().filter(r=>r.e===t);const r=ch.length?vtApply(ch,'Squat','low-bar','Low bar'):{none:1};shClose();return r}"""
    def SNAP(lid):return json_dump(S(lid))
    json_dump=lambda o:json.dumps(o,sort_keys=True)
    # ======== A. same-name exercises ========
    reset()
    setlog('d1',[X('Squat',150,5),X('Squat',100,8),X('Bench Press',100,5)]);refetch()
    r=ev(TAGJS,['cl_d1',0]);s0=S('d1')
    chk('A0 setup: two Squat records in one workout; only the FIRST is tagged Low bar',s0['ex'][0].get('v')=='low-bar' and s0['ex'][0].get('tg') and not s0['ex'][1].get('v') and not s0['ex'][1].get('tg'),[(e['n'],e['sl'][0]['w'],e.get('v'),e.get('tg')) for e in s0['ex']])
    ref=SNAP('d1')
    setlog('d1',[X('Squat',100,8),X('Squat',150,5),X('Bench Press',100,5)]);refetch()
    chk('A1 THE REPORTED BUG: the client reorders the two Squat records. Nothing is overwritten (the trainer\'s copy is byte-identical, so the tag did not move to the 100 lb record)',SNAP('d1')==ref,S('d1')['ex'][0])
    imc=ev("db.clients[0].imc")
    chk('A2 the reorder is reported as a conflict (one entry, reason names the duplicate names, full incoming workout kept)',len(imc)==1 and imc[0]['code']=='duplicate' and 'Squat' in imc[0]['why'] and imc[0]['s']['ex'][0]['sl'][0]['w']=='100',imc)
    t=TOASTS();chk('A3 it is NOT reported as imported: the message says "Not imported" and does not say "new workout"',('not imported' in t.lower()) and ('new workout' not in t.lower()),t)
    refetch();chk('A4 fetching again does not duplicate the conflict or change the record',len(ev("db.clients[0].imc"))==1 and SNAP('d1')==ref)
    # a correction to one of two same-named records cannot be proven to be the same record
    reset();setlog('d2',[X('Squat',150,5),X('Squat',100,8)]);refetch();ev(TAGJS,['cl_d2',0]);ref=SNAP('d2')
    setlog('d2',[X('Squat',155,5),X('Squat',100,8)]);refetch()
    chk('A5 a corrected weight on one of two same-named records (tag on one of them) is also held for review rather than guessed',SNAP('d2')==ref and len(ev("db.clients[0].imc"))==1 and ev("db.clients[0].imc[0].code")=='duplicate',ev("db.clients[0].imc"))
    # identical looking duplicates with different marks
    reset();setlog('d3',[X('Squat',120,5),X('Squat',120,5),X('Bench Press',100,5)]);refetch();ev(TAGJS,['cl_d3',0]);ref=SNAP('d3')
    setlog('d3',[X('Squat',120,5),X('Squat',120,5),X('Bench Press',105,5)]);refetch()
    chk('A6 two same-named records with IDENTICAL sets but different trainer marks cannot be told apart: a change elsewhere in the workout is held for review, tag untouched',SNAP('d3')==ref and ev("db.clients[0].imc.length")==1 and 'look identical' in ev("db.clients[0].imc[0].why"),ev("db.clients[0].imc"))
    # certain identity still merges
    reset();setlog('d4',[X('Squat',150,5),X('Squat',100,8),X('Bench Press',100,5)]);refetch();ev(TAGJS,['cl_d4',0]);ref=S('d4')
    setlog('d4',[X('Squat',150,5),X('Squat',100,8),X('Bench Press',110,5)]);refetch();a=S('d4')
    chk('A7 same order, same-named records unchanged, another exercise corrected: merged (Bench 110), the tag stays on the SAME record (150 lb) and not on the other',a['ex'][2]['sl'][0]['w']=='110' and a['ex'][0].get('v')=='low-bar' and a['ex'][0]['sl'][0]['w']=='150' and not a['ex'][1].get('v') and ev("db.clients[0].imc.length")==0,[(e['n'],e['sl'][0]['w'],e.get('v')) for e in a['ex']])
    # no trainer marks -> nothing to transfer, legacy behaviour stays
    reset();setlog('d5',[X('Squat',150,5),X('Squat',100,8)]);refetch()
    setlog('d5',[X('Squat',100,8),X('Squat',150,5)]);refetch();a=S('d5')
    chk('A8 two same-named records with NO trainer marks: reordered re-import is simply applied (nothing could be transferred)',a['ex'][0]['sl'][0]['w']=='100' and ev("db.clients[0].imc.length")==0,a['ex'][0])
    # library-update stamps on duplicates
    reset();setlog('d6',[X('Hb Squat',150,5),X('Hb Squat',100,8),X('Pullup',0,8)]);refetch();ev("exMigOpen();shClose()");ev("exMigApply(EXSEL)");m0=S('d6');ref=SNAP('d6')
    chk('A9 setup: both Hb Squat records were renamed to Squat by the library update and stamped (two different stamps)',[e['n'] for e in m0['ex']][:2]==['Squat','Squat'] and m0['ex'][0].get('mg') and m0['ex'][1].get('mg') and m0['ex'][0]['mg']!=m0['ex'][1]['mg'],[(e['n'],e.get('mg')) for e in m0['ex']])
    setlog('d6',[X('Hb Squat',100,8),X('Hb Squat',150,5),X('Pullup',0,8)]);refetch()
    chk('A10 the client reorders the two stamped records: stamps do not move, nothing is overwritten, held for review',SNAP('d6')==ref and ev("db.clients[0].imc.length")==1 and ev("db.clients[0].imc[0].code")=='duplicate',ev("db.clients[0].imc"))
    # replacing a stamped workout with the client's version, then rolling the library update back
    cid=ev("db.clients[0].imc[0].id");r=ev("([c,i])=>imResolve(c,i,'client')",['c1',cid]);u=ev("exMigUndo()")
    a=S('d6');chk('A11 "use the client\'s version" on the stamped workout, then rolling the library update back: runs cleanly, names and stamps are consistent (no leftover stamp, no half-renamed record)',r.get('ok') and u.get('ok')!=False and not any(e.get('mg') for e in a['ex']) and len({e['n'] for e in a['ex']})<=2,(r,u,[(e['n'],e.get('mg')) for e in a['ex']]))
    # ======== B. conflicts are never dropped, never counted as imported ========
    reset();ev("""(()=>{const c=db.clients[0];c.sessions.push({id:'cl_k',date:'%s',name:'K',fin:true,cl:{ih:'x'},ex:[{n:'Squat',s:'3',r:'5',w:'100',sl:[{w:'100',r:'5',d:true}],v:'low-bar',tg:'T'}]});sv()})()"""%D(4))
    for i in range(12):
        ev("(i)=>{const c=db.clients[0];imConflict(c,{id:'cl_x'+i,date:'%s',name:'Upd '+i,ex:[{n:'Squat',sl:[{w:'1',r:'1',d:true}]}],cl:{ih:'h'+i}},'test reason '+i,'other');sv()}"%D(2),i)
    n=ev("db.clients[0].imc.length");chk('B1 twelve unresolved conflicts are all kept (the old 10-entry cap is gone)',n==12,n)
    ev("db.clients[0].imc=[];sv()")
    # a conflict is reached from the Home banner and from the client page, and survives a restart
    reset();setlog('d1',[X('Squat',150,5),X('Squat',100,8),X('Bench Press',100,5)]);refetch();ev(TAGJS,['cl_d1',0]);setlog('d1',[X('Squat',100,8),X('Squat',150,5),X('Bench Press',100,5)]);refetch()
    A.reload();A.wait_for_timeout(1800);ev=A.evaluate
    chk('B2 the conflict is still there after closing and reopening the app',ev("db.clients[0].imc.length")==1)
    ev('loading=false');ev('while(SH.length)shClose()');A.wait_for_timeout(500)
    ev("view={t:'hub'};R()");A.wait_for_timeout(400)
    bn=A.query_selector("button[aria-label*='waiting for your review']")
    chk('B3 Home shows a banner button for it ("1 workout update needs review"), with an accessible label',bn is not None and 'review' in (bn.inner_text() or '').lower() and 'not imported' in (bn.get_attribute('aria-label') or '').lower(),bn and bn.get_attribute('aria-label'))
    A.screenshot(path=str(OUT/'lib123_hub_banner_mobile.png'))
    ev("view={t:'client',id:'c1',tab:'train'};R()");A.wait_for_timeout(300)
    chk('B4 the client page shows it too',A.query_selector("button[aria-label*='waiting for your review']") is not None)
    ev('while(SH.length)shClose()');A.wait_for_timeout(400);ev("view={t:'client',id:'c1',tab:'train'};R()");A.click("button[aria-label*='waiting for your review']");A.wait_for_timeout(500)
    sec=A.query_selector_all("section.imc")
    txt=sec[0].inner_text() if sec else ''
    chk('B5 the review list opens, one card per conflict, a labelled group, showing why, your version and the client\'s update (both lists of exercises)',len(sec)==1 and sec[0].get_attribute('role')=='group' and 'Why it was not imported' in txt and 'Your version' in txt and 'Client' in txt and 'trainer mark' in txt,txt[:300])
    A.screenshot(path=str(OUT/'lib123_review_list_mobile.png'))
    bt=[(b.get_attribute('aria-label') or '') for b in sec[0].query_selector_all('button')] if sec else []
    chk('B6 both choices are real buttons (keyboard focusable) with descriptive labels',len(bt)==2 and all(len(x)>20 for x in bt) and all(b.evaluate("e=>e.tagName")=='BUTTON' for b in sec[0].query_selector_all('button')),bt)
    # keep my version
    ref=SNAP('d1')
    A.click("section.imc button:has-text('Keep my version')");A.wait_for_timeout(500)
    dl=A.query_selector('.dlgb[role=dialog]')
    chk('B7 "Keep my version" asks for confirmation first (an accessible dialog) and nothing changes until confirmed',dl is not None and 'backup' in dl.inner_text().lower() and ev("db.clients[0].imc.length")==1 and SNAP('d1')==ref)
    A.click('.dlgb #mo');A.wait_for_timeout(600)
    chk('B8 after confirming: my version is untouched, the update leaves the list, the decision is recorded in the history, and a backup was saved first',SNAP('d1')==ref and ev("db.clients[0].imc.length")==0 and ev("db.clients[0].imh.length")==1 and ev("db.clients[0].imh[0].res")=='kept' and ev("snaps().some(s=>/resolving a workout update/.test(s.why))"),ev("db.clients[0].imh"))
    chk('B9 the banner is gone once nothing is waiting',A.query_selector("button[aria-label*='waiting for your review']") is None)
    # use client's version
    setlog('d1',[X('Squat',100,8),X('Squat',150,5),X('Bench Press',100,5)]);refetch()
    ev("imS('c1')");A.wait_for_timeout(400);A.click("section.imc button:has-text('Use the client')");A.wait_for_timeout(500);A.click('.dlgb #mo');A.wait_for_timeout(700)
    a=S('d1');chk('B10 "Use the client\'s version" replaces the workout with the client\'s update (order 100, 150) and drops the trainer tag; it is recorded in the history',a['ex'][0]['sl'][0]['w']=='100' and a['ex'][1]['sl'][0]['w']=='150' and not any(e.get('tg') for e in a['ex']) and ev("db.clients[0].imc.length")==0 and ev("db.clients[0].imh.at(-1).res")=='client',[(e['sl'][0]['w'],e.get('v'),e.get('tg')) for e in a['ex']])
    # backup failure aborts the resolution
    reset();setlog('d1',[X('Squat',150,5),X('Squat',100,8),X('Bench Press',100,5)]);refetch();ev(TAGJS,['cl_d1',0]);setlog('d1',[X('Squat',100,8),X('Squat',150,5),X('Bench Press',100,5)]);refetch();ref=SNAP('d1')
    cid=ev("db.clients[0].imc[0].id")
    for mode in ['throw','quota','silent']:
        ev(FAILJS,mode);r1=ev("([c,i])=>imResolve(c,i,'client')",['c1',cid]);ev(OKJS)
        chk('B11 backup failure (%s): resolving is refused, the record and the waiting conflict are unchanged'%mode,r1.get('ok')==False and SNAP('d1')==ref and ev("db.clients[0].imc.length")==1,r1)
    # the conflict list is trainer-only and part of the backup
    pb=ev("typeof pubBuild=='function'?JSON.stringify(pubBuild(db.clients[0])):null")
    chk('B12 conflicts are never sent to the client: the published program is built and does not contain them',pb and len(pb)>20 and '"imc"' not in pb and 'conflicts with' not in pb,pb and pb[:200])
    chk('B13 waiting conflicts are inside every backup (so a restore cannot lose them)',ev("JSON.stringify(bkD()).includes('\"imc\"')"))
    # all other pre-existing re-import behaviours were retested by lib122_sync_test
    chk('E0 no page errors',not errs,errs)
    b.close()
print('%d checks, %d failed'%(len(H.res),sum(r.startswith('FAIL') for r in H.res)));print('ALL PASS' if H.ok else 'SOME FAILED')
sys.exit(0 if H.ok else 1)
