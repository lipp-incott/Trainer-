"""Before (Library 1.1) / after (Library 1.2) screenshots, mobile and desktop. Mocked data, no network."""
import sys,json,shutil
from p20_common import *
srv,B=serve()
OUTD=HERE.parent/'docs'/'screenshots';OUTD.mkdir(parents=True,exist_ok=True)
shutil.copy(HERE/'fixtures'/'coach-before-lib12.html',ROOT/'_before11.html')
SEED=open(HERE/'lib12_test.py',encoding='utf-8').read().split('SEED="""')[1].split('"""')[0]
VAR="""()=>{const c=db.clients[0];c.sessions=[];const D=n=>ymd(new Date(Date.now()-n*864e5));const st=(w,r)=>({w:String(w),r:String(r),d:true});
[[60,'seated',100],[50,'seated',105],[40,'seated',110],[30,'seated',112],[20,'standing',70],[10,'standing',72]].forEach(([d,v,w],i)=>c.sessions.push({id:'z'+i,date:D(d),fin:true,name:'W',ex:[{n:'Dumbbell Shoulder Press',v,pv:'seated',s:'3',r:'8',w:String(w),sl:[st(w,8),st(w,8),st(w,8)]}]}));
c.sessions.push({id:'today',date:td(),name:'Push',ex:[{n:'Dumbbell Shoulder Press',v:'standing',pv:'seated',s:'3',r:'8',w:'',sl:[]}]});
c.prg={id:'pp',name:'Block',start:td(),days:[{id:'dd',name:'Push',ex:[{id:'p1',n:'Dumbbell Shoulder Press',s:'3',r:'8',w:'',v:'seated'}]}]};sv()}"""
def shots(pg,tag,w):
    ev=pg.evaluate;sfx='_'+tag+'_'+w
    def snap(n):pg.wait_for_timeout(350);pg.screenshot(path=str(OUTD/(n+sfx+'.png')))
    ev("libS('Bird Dog')");snap('hidden_media_bird_dog');ev("shClose()")
    ev("exMigOpen()");snap('migration_preview');ev("shClose()")
    if tag=='after':
        ev(VAR);ev("view={t:'client',id:'A',tab:'train',open:'today'};R()");pg.wait_for_timeout(300)
        ev("exS('today',0)");snap('log_exercise_variation_chip');ev("shClose()")
        ev("exH('A','Dumbbell Shoulder Press','')");snap('history_all_variations');ev("HX.v='seated';shR()");snap('history_seated_tab');ev("shClose()")
        ev("view={t:'client',id:'A',tab:'prog'};R()");pg.wait_for_timeout(300)
        ev("()=>{try{PE_={k:'c',i:-1,d:0,x:0,cid:'A'};pgOpen&&0}catch(e){}}")
        ev("cxOpen('Farmers Rope Drag','',0)");snap('custom_exercise_sheet');ev("shClose()")
    else:
        ev(SEED);ev("view={t:'client',id:'A',tab:'train'};R()");ev("exH('A','Squat','')");snap('history_squat');ev("shClose()")
with sync_playwright() as p:
    b=p.chromium.launch()
    for tag,url in [('before','_before11.html'),('after','index.html')]:
        for w,(vw,vh) in [('mobile',(390,844)),('desktop',(1200,800))]:
            ctx=b.new_context(viewport={'width':vw,'height':vh});pg=ctx.new_page();pg.goto(B+url);pg.wait_for_timeout(1500)
            pg.evaluate("()=>{window.OWN=()=>typeof ensureOwn=='function'?ensureOwn():ownC();}");pg.evaluate(SEED);pg.wait_for_timeout(300)
            shots(pg,tag,w);ctx.close()
    b.close()
(ROOT/'_before11.html').unlink()
print(len(list(OUTD.glob('*.png'))),'screenshots')
