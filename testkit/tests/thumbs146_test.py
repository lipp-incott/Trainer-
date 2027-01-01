"""1.4.6 exercise thumbnails: every mapped exercise and variation shows its WebP file, unmatched ones keep the old picture, a file that does not load falls back,
the account's own renames win, nothing is stored or added. Both apps in Chromium at iPhone size, invented data, mocked cloud."""
from p20_common import *
import subprocess
from pathlib import Path
chk=Checks();srv,B=serve();ROOT=Path(__file__).resolve().parents[2]
MAP=json.loads((ROOT/'tools/thumbnails/mapping.json').read_text(encoding='utf-8'))['map']
r=subprocess.run([sys.executable,str(ROOT/'tools/thumbnails/embed.py'),'--check'],capture_output=True,text=True);chk('E1 the table in the app matches mapping.json and the files',r.returncode==0,r.stdout+r.stderr)
SEED="""(own)=>{const D=n=>{const d=new Date();d.setDate(d.getDate()-n);return ymd(d)},X=(n,v)=>({n,s:'1',r:'5',w:'50',rpe:'',note:'keep',...(v?{v}:{}),sl:[{r:'5',w:'50',d:true}]});
 const c=own?OWN():(db.clients.push({id:'c1',name:'Ann Test',sessions:[],bw:[],ap:[]}),db.clients.find(x=>x.id=='c1'));
 c.sessions=[{id:'h1',date:D(9),fin:1,ex:[X('Bench Press'),X('Squat','low-bar'),X('Curtsy Lunge'),X('Underhand Machine'),X('Lat Pulldown','underhand'),X('Low Bar Squat'),X('My Own Thing')]},
  {id:'now',date:td(),ex:[X('Squat','low-bar'),X('Squat'),X('Squat','high-bar'),X('Lat Pulldown','underhand'),X('Lat Pulldown'),X('Curtsy Lunge'),X('Hack Squat'),X('My Own Thing')].map(e=>({...e,sl:[{r:'5',w:'50'}]}))}];prefSave();sv();R();return c.id}"""
STORE="JSON.stringify([db,pref])"
with sync_playwright() as p:
    exe=os.environ.get('TL_CHROMIUM');b=p.chromium.launch(**({'executable_path':exe} if exe else {}))
    for who in ['coach','client']:
        K=who+' ';ctx,pg,errs=open_app(b,B,who);ev=pg.evaluate;W=pg.wait_for_timeout;bad=[];pg.on('response',lambda r:bad.append(r.url) if '/media/thumbs/' in r.url and r.status!=200 else None)
        cid=ev(SEED,who!='coach');W(400);s0=ev(STORE);n0=ev('Object.keys(libData()).length')
        got=ev("m=>m.map(([n,v])=>xtFile(n,v))",MAP);base={n:a for n,v,a in MAP if not v}
        wrong=[[m,g] for m,g in zip(MAP,got) if g!=(m[2] or (base[m[0]] if m[1] else ''))];chk(K+'M1 all %d rows of the mapping give their own picture; a variation without one shows its exercise'%len(MAP),not wrong,wrong[:5])
        miss=ev("m=>m.filter(x=>x[1]&&!vOpts(x[0]).some(o=>o[0]===x[1])).map(x=>x.join('/'))",MAP);chk(K+'M2 every mapped variation id exists in the app',not miss,miss)
        dec=ev("""async m=>{const f=[...new Set(m.map(x=>x[2]).filter(Boolean))],bad=[];await Promise.all(f.map(x=>new Promise(r=>{const i=new Image();i.onload=()=>{if(i.naturalWidth!==512||i.naturalHeight!==512)bad.push(x);r()};i.onerror=()=>{bad.push(x);r()};i.src=xtUrl(x)})));return[f.length,bad]}""",MAP);chk(K+'M3 all files load at 512 px',dec==[len({m[2] for m in MAP if m[2]}),[]],dec)
        r=ev("m=>{const L=m.filter(x=>!x[1]&&!x[2]).map(x=>x[0]),f=()=>L.map(n=>pkTh(n)+gvTh(n)+xth(n)+exHowP(n)),a=f();XTOFF=1;const b=f();XTOFF=0;return[L.length,L.filter((n,i)=>a[i]!==b[i])]}",MAP);chk(K+'M4 the 7 unmatched exercises keep the old picture in every place',r==[7,[]],r)
        q=ev("['Bench','Barbell Bench Press - Medium Grip','Low Bar Squat','Seated Cable Row','High Cable Row','Underhand Machine','Underhand Lat Pulldown','Lat Pulldown Machine','Dumbbell Row','Dumbbell Incline Row','Low Row Machine','Single Leg Press','My Own Thing','Pause Bench'].map(n=>xtFile(n))")
        chk(K+'N1 other names of an exercise; Underhand Machine, Lat Pulldown Machine and the three rows stay apart',q==['bench','bench','low-bar-squat',base['Cable Row'],'m3d-cable-high-row-tl1','underhand-lat-pulldown-machine','underhand-lat-pulldown','m3d-machine-pulldown','single-arm-dumbbell-row','chest-supported-row','low-row','single-leg-press','','bench'],q)
        a=ev("()=>{const o=pref.alias,k=pref.aliasMerge;pref.alias={...(o||{}),'My Own Thing':'Hack Squat','Goblet Squat':'My Other Thing'};const r=[xtFile('My Own Thing'),xtFile('Goblet Squat')];if(o)pref.alias=o;else delete pref.alias;return r}");chk(K+"N2 the account's own rename wins over the table",a==['hack-squat',''],a)
        # ---- the screens; [1.4.8] sizes asked for by the owner, charcoal edge, smaller muscle badge, nothing wider than the screen
        Z="""q=>{const e=[...document.querySelectorAll(q)].filter(e=>e.offsetWidth)[0],r=e.closest('.xr'),i=e.matches('.th')?e:e.querySelector('img,.tx'),s=getComputedStyle(i),m=e.querySelector('.xmi');return[e.offsetWidth,e.offsetHeight,i.offsetWidth,s.borderTopColor,m?m.offsetWidth:0,r.offsetHeight,document.documentElement.scrollWidth<=innerWidth]}"""
        EDGE='rgb(69, 75, 73)'
        ev("([c])=>{go('client',c);axResume(c)}",[cid]);W(700)
        S="[...document.querySelectorAll('%s')].filter(e=>e.offsetWidth).map(e=>{const i=e.querySelector('img');return i?i.getAttribute('src').split('/').pop().split('?')[0]+(i.naturalWidth?'':' NOT LOADED'):'-'})"
        x=ev(S%'.xr .xth');want=['low-bar-squat.webp',base['Squat']+'.webp','m3d-barbell-high-bar-squat-tl1.webp','underhand-lat-pulldown.webp',base['Lat Pulldown']+'.webp','m3d-dumbbell-curtsy-lunge-tl1.webp','hack-squat.webp']
        chk(K+'S1 workout: each row shows the picture of its exercise and variation',len(x)>=8 and all(w is None and '.webp' not in g or w==g for w,g in zip(want,x)),x);z=ev(Z,'.xr.xc .xth');chk(K+'Z1 workout picture 76 px, charcoal edge, badge 22 px, row 86 px or less',z[:5]==[76,76,76,EDGE,22] and z[5]<=86 and z[6],z);pg.screenshot(path=str(OUT/('t146-%s-workout.png'%who)))
        ev("pickS('now')");W(500);pg.fill('#pq','squat');W(700);x=ev(S%'.pkr .tx');chk(K+'S2 exercise search shows the new pictures',sum('.webp' in i for i in x)>=5 and not any('NOT' in i for i in x[:5]),x[:10]);z=ev(Z,'.pkr .xth');chk(K+'Z2 picker picture 64 px, charcoal edge, badge 18 px, row 74 px or less',z[:5]==[64,64,64,EDGE,18] and z[5]<=74 and z[6],z);pg.screenshot(path=str(OUT/('t146-%s-picker.png'%who)))
        ev("while(SH.length)shClose();setP('lv','list');go('lib')");W(800);x=ev(S%'#ll .th');rows=ev("[...document.querySelectorAll('#ll [data-n]:not(.d3i)')].map(e=>e.dataset.n)");d=dict(zip(rows,x));chk(K+'S3 library list',d.get('Underhand Machine')=='underhand-lat-pulldown-machine.webp' and d.get('Bench Press')=='bench.webp' and d.get('Curtsy Lunge')=='m3d-dumbbell-curtsy-lunge-tl1.webp',d);z=ev(Z,'#ll .lr .th');chk(K+'Z3 library picture 64 px, charcoal edge, row 75 px or less',z[:4]==[64,64,64,EDGE] and z[5]<=75 and z[6],z);pg.screenshot(path=str(OUT/('t146-%s-library.png'%who)));pg.set_viewport_size({'width':320,'height':640});W(200);z=ev(Z,'#ll .lr .th');chk(K+'Z4 320 px wide phone: 56 px, no sideways scrolling',z[0]==56 and z[6],z);pg.set_viewport_size({'width':390,'height':844});W(200)
        ev("setP('lv','grid')");W(700);x=ev(S%'#ll .th');chk(K+'S4 library grid',sum('.webp' in i for i in x)>=4,x);pg.screenshot(path=str(OUT/('t146-%s-grid.png'%who)));ev("setP('lv','list')")
        no=ev("Object.keys(XTD).find(n=>xtFile(n)&&!lxHM(lxFind(n)))");ev("n=>libS(n)",no);W(600);x=ev("(()=>{const h=SH.at(-1).querySelector('.fxhero'),i=h.querySelector('img');return[h.className,!!i&&i.naturalWidth,h.querySelectorAll('button').length]})()");chk(K+'S5 exercise page without a demonstration shows the thumbnail ('+str(no)+')',x==['fxhero xt',512,2],x);pg.screenshot(path=str(OUT/('t146-%s-page.png'%who)));ev("while(SH.length)shClose()")
        h=ev("()=>{const a=exHowP('Hack Squat'),c=a.replace(/<button class=\"d3b\".*?<\\/button>/,'');XTOFF=1;const b=exHowP('Hack Squat');XTOFF=0;return[c===b,a!==c,lxHM(lxFind('Hack Squat'))]}");chk(K+'S6 How-To keeps the demonstration photos; [1.6.0] the 3D button is all that is added',h==[True,True,True],h)
        # ---- a file that does not load
        ctx.route('**/media/thumbs/**',lambda r:r.abort());ev("()=>{document.body.insertAdjacentHTML('beforeend','<div id=zz>'+['Hack Squat','Bench Press'].map(n=>pkTh(n)+pkTh2(n)+xth(n)).join('')+'</div>');document.querySelectorAll('#zz img').forEach(i=>{i.loading='eager';i.src=i.src+'&x='+Math.random()})}");W(1200)
        x=ev("[...document.querySelectorAll('#zz img')].map(i=>i.src.includes('/thumbs/')?'thumb':i.naturalWidth>1?'old':'?')");y=ev("[...document.querySelectorAll('#zz>*')].map(e=>e.className.split(' ')[0]).join()");chk(K+'F1 a missing file falls back to the old picture, same tile',x==['old']*6 and y=='th,xth,xth,th,xth,xth',[x,y]);ctx.unroute('**/media/thumbs/**');ev("document.getElementById('zz').remove()")
        chk(K+'D1 history, preferences and the library list are untouched apart from the view setting',ev("()=>{delete pref.lv;return "+STORE+"}")==s0.replace('"lv":"list",','').replace(',"lv":"list"','') and ev('Object.keys(libData()).length')==n0)
        big=ev("Object.keys(localStorage).filter(k=>/webp|thumbs/.test(localStorage[k]))");chk(K+'D2 no picture and no picture address in localStorage',not big,big)
        chk(K+'D3 no failed picture request, no page error',not bad and not errs,[bad[:3],errs[:3]]);ctx.close()
    b.close()
raise SystemExit(chk.done())
