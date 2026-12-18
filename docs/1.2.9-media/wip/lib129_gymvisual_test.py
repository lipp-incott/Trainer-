"""Library 1.2.9 (draft) Gym visual stand-in media: licence gate, builder, mapping file, GIF playback and credits.
No Gym visual media is in the repository: the tests use synthetic 180x180 GIF/JPG files served in place of it."""
import sys,json,copy,tempfile,shutil,subprocess,io,hashlib
from pathlib import Path
sys.argv=sys.argv[:1]
from p121_backend import *
import p121_backend as H
from PIL import Image
sys.path.insert(0,str(ROOT/'tools'))
import media_allowlist as MA
def chk(n,c,i=''):
    H.ok&=bool(c);H.res.append(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(i)[:600]));print(H.res[-1],flush=True)
def gif(w=180,h=180,n=6):
    fr=[Image.new('RGB',(w,h),(40*i,120,200-30*i)) for i in range(n)];b=io.BytesIO();fr[0].save(b,'GIF',save_all=True,append_images=fr[1:],duration=150,loop=0);return b.getvalue()
def jpg(w=180,h=180):
    b=io.BytesIO();Image.new('RGB',(w,h),(200,200,200)).save(b,'JPEG');return b.getvalue()
CAT={c['id']:c for c in json.load(open(ROOT/'phase23'/'catalog-snapshot.json',encoding='utf-8'))}
GMAP=json.load(open(ROOT/'media'/'gymvisual-map.json',encoding='utf-8'))
def root_with(gv_assets,files,licence,approvals):
    d=Path(tempfile.mkdtemp());(d/'media'/'gymvisual').mkdir(parents=True);shutil.copytree(ROOT/'phase23',d/'phase23')
    for f in('exercise-ids.json','manifest.json'):shutil.copy(ROOT/'media'/f,d/'media'/f)
    for k,v in files.items():(d/k).write_bytes(v)
    (d/'media'/'gymvisual-candidates.json').write_text(json.dumps({'version':1,'assets':gv_assets}))
    (d/'media'/'approvals.json').write_text(json.dumps({'version':1,'licences':{'gymvisual':licence},'approvals':approvals}))
    return d
def rec(oid,gvid,vb,pb,w=180,h=180):
    c=CAT[oid];stem=oid.replace(':','--')+'-gv'+gvid+'-v1'
    return stem,{'id':oid,'name':c['name'],'equipment':c['equipment'],'status':'mapped','source':'gymvisual','source_id':gvid,'video':'media/gymvisual/'+stem+'.gif','poster':'media/gymvisual/'+stem+'.jpg',
          'width':w,'height':h,'video_bytes':len(vb),'video_sha256':hashlib.sha256(vb).hexdigest(),'poster_bytes':len(pb),'poster_sha256':hashlib.sha256(pb).hexdigest(),'loop':True,'cue':''}
VB=gif();PB=jpg();BIG=gif(360,360)
S1,R1=rec('fedb:barbell-deadlift','0032',VB,PB);S2,R2=rec('fedb:dumbbell-bench-press','0289',VB,PB);S3,R3=rec('fedb:barbell-curl','0031',BIG,PB,360,360)
FILES={R1['video']:VB,R1['poster']:PB,R2['video']:VB,R2['poster']:PB,R3['video']:BIG,R3['poster']:PB}
AP=lambda s,r:{'asset':s,'video_sha256':r['video_sha256'],'coach':'Coach T 2026-12-18','owner':'Owner test'}
def build(lic,aps,assets=(R1,R2)):
    d=root_with(list(assets),FILES,lic,aps);o,e=MA.build(d);shutil.rmtree(d);return o,e
o,e=build({'confirmed':False,'reference':''},[AP(S1,R1)])
chk('G1 licence not confirmed: every Gym visual clip is refused, even with coach + owner approval',e and 'licences.gymvisual' in e[0] and not o['assets'],e)
o,e=build({'confirmed':True,'reference':''},[AP(S1,R1)])
chk('G2 licence marked confirmed without a written reference is still refused',bool(e) and not o['assets'],e)
LIC={'confirmed':True,'reference':'Gym visual licence #TEST-1, 2026-12-18'}
o,e=build(LIC,[AP(S1,R1),AP(S2,R2)])
a=o['assets'].get(S1,{})
chk('G3 licence confirmed + coach + owner: clips allowed, carrying the Gym visual credit and licence reference',not e and len(o['assets'])==2 and a.get('credit')=='© Gym visual — https://gymvisual.com/' and 'TEST-1' in a.get('licence','') and a['review']['coach'],e)
o,e=build(LIC,[AP(S1,R1)|{'coach':''}])
chk('G4 Gym visual clip without the coach review is refused',bool(e) and not o['assets'],e)
o,e=build(LIC,[AP(S3,R3)],(R1,R2,R3))
chk('G5 a Gym visual file that is not 180x180 is refused (licence resolution)',bool(e) and '180x180' in e[0],e)
d=root_with([R1],{**FILES,R1['video']:VB+b'x'},LIC,[AP(S1,R1)]);o,e=MA.build(d);shutil.rmtree(d)
chk('G6 a file changed after approval is refused',bool(e) and 'sha256' in e[0],e)
r=subprocess.run([sys.executable,str(ROOT/'tools'/'gymvisual_import.py'),'/nonexistent'],capture_output=True,text=True)
chk('G7 the import tool copies nothing while the licence is unconfirmed (shipped state)',r.returncode!=0 and 'REFUSED' in (r.stdout+r.stderr) and not (ROOT/'media'/'gymvisual').exists(),r.stdout+r.stderr)
ap=json.load(open(ROOT/'media'/'approvals.json',encoding='utf-8'))
chk('G8 shipped state: licence unconfirmed, no Gym visual media or candidates in the repository',ap['licences']['gymvisual']['confirmed'] is False and not (ROOT/'media'/'gymvisual-candidates.json').exists() and not list(ROOT.glob('**/*.gif')))
M=GMAP['map'];gvs=[v['gv_id'] for v in M.values()]
chk('G9 mapping file: %d proposed matches, every id is ours, no dataset clip used twice, all exact/tokens'%len(M),all(k in CAT for k in M) and len(gvs)==len(set(gvs)) and all(v['match'] in('exact','tokens') for v in M.values()))
# browser: built allowlist with two Gym visual clips + one ChatGPT mp4, files served in place of the media
MAN,err=build(LIC,[AP(S1,R1),AP(S2,R2)]);assert not err,err
NAMES={'D':'Barbell Deadlift','B':'Dumbbell Bench Press'}
DB={'clients':[{'id':'c1','name':'Ana Ruiz','goal':'','inj':'','nt':'','bw':[],'gd':3,'prg':None,'sessions':[]}],'tpl':[]}
ACTIVE="()=>[...document.querySelectorAll('#zq img.mxg')].filter(v=>v.getAttribute('src')).length"
PLAYER="n=>{document.querySelectorAll('#zq').forEach(x=>x.remove());document.body.insertAdjacentHTML('beforeend','<div id=zq style=\"position:fixed;top:0;left:0;z-index:9999;width:360px;height:240px\">'+exHero(n)+'</div>')}"
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    def page(m,url='index.html'):
        ctx=b.new_context(viewport={'width':390,'height':800});ctx.route('https://clcgjcjitukirxtwhpay.supabase.co/**',handler)
        ctx.route('**/media/manifest.json',lambda r,q:r.fulfill(status=200,headers={'content-type':'application/json'},body=json.dumps(m)))
        def mf(r,q):
            k=next((k for k in FILES if q.url.endswith(k)),None)
            return r.fulfill(status=200,headers={'content-type':'image/gif' if k.endswith('.gif') else 'image/jpeg'},body=FILES[k]) if k else r.fulfill(status=404,body='')
        ctx.route('**/media/gymvisual/*',mf)
        pg=ctx.new_page();pg.reqs=[];pg.on('request',lambda r:pg.reqs.append(r.url));pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto(B+url)
        if url.startswith('client'):
            sc=sess('cl@x.com');pg.evaluate("([s])=>{localStorage.clear();localStorage.setItem('tlc_sb',JSON.stringify({at:s.access_token,rt:s.refresh_token,exp:Date.now()+3600000,uid:s.user.id,email:'cl@x.com'}));localStorage.setItem('tlc_link',JSON.stringify({id:'S1',coach:false,name:'Sam'}))}",[sc]);pg.goto(B+url);pg.wait_for_timeout(2500);return pg
        pg.evaluate('([d])=>{localStorage.clear();localStorage.setItem("trainerlog1",JSON.stringify(d));localStorage.setItem("tlp",JSON.stringify({s:"name",v:"list",mig1:1}))}',[DB]);pg.reload();pg.wait_for_timeout(1400);return pg
    E=page({'version':2,'config':{},'assets':{},'map':{}})
    chk('G10 empty allowlist (shipped): no credit line, pictures as in 1.2.8',E.evaluate("mxCredits()")=='' and E.evaluate("exHero('Barbell Deadlift')")==E.evaluate("MXO.exHero('Barbell Deadlift')"))
    T=page(MAN)
    h=T.evaluate("exHero('Barbell Deadlift')")
    chk('G11 approved Gym visual clip: poster, Play button and the © Gym visual credit on the player; no GIF loaded yet',R1['poster'] in h and 'Play demonstration: Barbell Deadlift' in h and '© Gym visual' in h and not [u for u in T.reqs if u.endswith('.gif')],h[:300])
    T.evaluate(PLAYER,NAMES['D']);T.click('#zq .mxgo');T.wait_for_timeout(800)
    st=T.evaluate("(()=>{const i=document.querySelector('#zq img.mxg');return i&&{w:i.naturalWidth,src:i.getAttribute('src'),alt:i.alt,stop:document.querySelector('#zq .mxst').getAttribute('aria-label'),cr:!!document.querySelector('#zq .mxcr')}})()")
    chk('G12 tap Play: the GIF plays as delivered (180 px), named, with a Stop button and the credit kept',st and st['w']==180 and st['src'].endswith(R1['video']) and st['alt']=='Barbell Deadlift demonstration' and st['stop']=='Stop demonstration: Barbell Deadlift' and st['cr'],st)
    T.click('#zq .mxst');T.wait_for_timeout(300)
    chk('G13 Stop button: GIF removed, poster and Play button back',T.evaluate(ACTIVE)==0 and T.evaluate("!!document.querySelector('#zq .mxgo')") and T.evaluate("MXV===null"))
    T.evaluate(PLAYER,NAMES['D']);T.click('#zq .mxgo');T.wait_for_timeout(300)
    for k in range(8):T.evaluate(PLAYER,[NAMES['B'],NAMES['D']][k%2]);T.click('#zq .mxgo');T.wait_for_timeout(40)
    T.wait_for_timeout(600)
    chk('G14 rapid switching between GIF clips: one animation at a time',T.evaluate(ACTIVE)==1 and T.evaluate("document.querySelectorAll('img.mxg').length")==1)
    T.evaluate("()=>{document.getElementById('zq').style.top='3000px'}");T.wait_for_timeout(600)
    chk('G15 scrolled off screen: the GIF stops',T.evaluate("MXV===null") and T.evaluate("document.querySelectorAll('img.mxg').length")==0)
    hp=T.evaluate("exHowP('Barbell Deadlift')")
    chk('G16 How-To panel and thumbnails carry the credit',('© Gym visual' in hp) and 'title="© Gym visual' in T.evaluate("pkTh('Barbell Deadlift')"))
    src=open(ROOT/'index.html',encoding='utf-8').read()
    chk('G17 Settings > About lists the animation credit while a credited clip is approved',"GV79)</span>${typeof mxCredits=='function'?mxCredits():''}" in src and 'Exercise animations: © Gym visual' in T.evaluate("mxCredits()"))
    K=page({**copy.deepcopy(MAN),'config':{'autoplay':False,'offline':'cache','cache_mb':20}})
    K.evaluate("window.__n=0;const c=URL.createObjectURL.bind(URL),r=URL.revokeObjectURL.bind(URL);URL.createObjectURL=b=>{__n++;return c(b)};URL.revokeObjectURL=u=>{__n--;return r(u)}")
    K.evaluate(PLAYER,NAMES['D']);K.click('#zq .mxgo');K.wait_for_timeout(800)
    ok1=K.evaluate("document.querySelector('#zq img.mxg').getAttribute('src').startsWith('blob:')");K.evaluate("mxStop()")
    ty=K.evaluate("caches.open('tl-media-v1').then(c=>c.match(new URL('%s',location.href).href)).then(r=>r&&r.headers.get('content-type'))"%R1['video'])
    chk('G18 offline cache mode: GIF stored with its own type, plays from the verified copy, object URL released on stop',ok1 and ty=='image/gif' and K.evaluate("__n")==0,(ok1,ty,K.evaluate("__n")))
    C=page(MAN,'client/app.html');C.evaluate(PLAYER,NAMES['D']);C.click('#zq .mxgo');C.wait_for_timeout(800)
    chk('G19 client app: GIF resolves from the app root and plays with the credit',C.evaluate("(()=>{const i=document.querySelector('#zq img.mxg');return !!i&&i.naturalWidth==180})()") and any(u==B+R1['video'] for u in C.reqs) and C.evaluate("!!document.querySelector('#zq .mxcr')"))
    chk('G20 no page errors',not errs,errs)
    b.close()
print('%d checks, %d failed'%(len(H.res),sum(r.startswith('FAIL') for r in H.res)));print('ALL PASS' if H.ok else 'SOME FAILED')
sys.exit(0 if H.ok else 1)
