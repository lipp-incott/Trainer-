"""Library 1.2.8, Phase 23A-C: exercise media. Manifest + quality gate + one resolver + tap-to-play player + optional cache.

What it adds (one block appended before the start-up line, plus two exact-once one-line edits):
  23A  media/manifest.json (client app: ../media/) maps permanent exercise ids (exId) to assets. One resolver
       (mxAsset) feeds the exercise screen, How-To panel, picker, library cards, workout row and library detail.
       QUALITY GATE: an asset is used only if its record says review.qc == "passed" AND names the coach reviewer
       AND the owner (D-007) approval, AND (manifest v2) its id, name and equipment match the definition the app
       resolves. Anything else is ignored, so an unreviewed clip can never show. A trainer's own picture choice
       on the device (pref.gmap) always wins. Empty, missing, broken or unknown-version manifest: every picture
       function returns exactly what 1.2.7 returned.
  23B  Player (ChatGPT PR 10 INTEGRATION.md): poster first; the video element is created and given its src only
       after the user taps "Play demonstration: <name>". Muted, playsinline, loop, preload=none, native controls,
       6:5 clip shown with object-fit contain inside the existing hero box (no layout shift). One clip at a time;
       stopped and released on close, exercise change, screen change and when the app is hidden; paused when
       scrolled off screen. Any load/decode error -> poster stays, then legacy picture/icon/text. Never touches
       logging. Wrapper carries data-gesture="own" for Phase 22C swipes.
  23C  manifest "config" (all optional, validated): autoplay (default false; never with reduced motion or data
       saver), offline "http" (default: normal browser HTTP cache, no new storage) or "cache" (Cache API, only
       clips the user played, checked against bytes + SHA-256, least-recently-used eviction inside cache_mb,
       default 20 MB; no service worker, app start-up and offline launch unchanged). Manifest version 1 and 2
       are read; a newer manifest is used only if it declares compat <= 2, otherwise ignored.
Nothing is written to workout data, preferences or localStorage.

  python tools/lib128_media_patch.py path/to/index.html     then  python testkit/tests/build_client_app.py"""
import sys,shutil
from pathlib import Path
ANCHOR='\nsbBoot();applyAlias();'
MARK='/* ===== Library 1.2.8 Phase 23: exercise media'
OLDMARK='/* ===== Library 1.2.8 Phase 23A: media manifest'
# exact-once edits outside the block (checked with Claude 2: Phase 22A/B do not touch these lines)
XTH_OLD='return`<div class="xth">${id?`<img src="gv/${id}.jpg"'
XTH_NEW='const mxa=mxAsset(n);return`<div class="xth">${mxa?mxImg(mxa,\'\',\'\'):id?`<img src="gv/${id}.jpg"'
LIB_OLD='const hero=lxHM(i)?`<div class="fxhero">${lxImg(i)}<button class="fxbk"'
LIB_NEW='const mxh=mxHero(n),hero=mxh?`<div class="fxhero">${mxh}<button class="fxbk" onclick="shClose()">←</button><button class="fxfv ${isF(n)?\'on\':\'\'}" aria-label="Favorite" onclick="togF(LN)">${isF(n)?\'★\':\'☆\'}</button></div>`:lxHM(i)?`<div class="fxhero">${lxImg(i)}<button class="fxbk"'
BLOCK=r"""
/* ===== Library 1.2.8 Phase 23: exercise media (23A manifest + quality gate + resolver, 23B player, 23C cache) =====
   Order: trainer's own picture on this device (pref.gmap) > approved manifest asset (variation, then exercise)
   > legacy photos > owner icon > lettered tile. Unapproved or mismatched assets are ignored. */
let MX=null,MXIN=0,MXV=null,MXACT=null,MXIO=null,MXTOK=0,MXQ=Promise.resolve();const MXOBS=new Set();
const MXP='media/',MXR=MXP.slice(0,-6),MXVER=2,MXC='tl-media-v1',MXBAD=new Set(),MXVBAD=new Set(),MXO={exHero,exHowP,pkTh,gvTh,lxImg,exMedia,shClose},MXCFG={autoplay:false,offline:'http',cache_mb:20};
function mxOk(j){if(!j||typeof j!='object'||!j.assets||typeof j.assets!='object'||!j.map||typeof j.map!='object')return false;const v=+j.version;return v>=1&&(v<=MXVER||(+j.compat>=1&&+j.compat<=MXVER))}
function mxSafe(p){return typeof p=='string'&&/^[a-z0-9][a-z0-9._\/-]*$/i.test(p)&&!p.includes('..')}
function mxPath(p){return(MX&&+MX.version>=2?MXR:MXP)+p}
function mxAbs(p){return new URL(p,location.href).href}
function mxSer(fn){const p=MXQ.then(fn,fn);MXQ=p.catch(()=>{});return p}
function mxGate(a){const r=a&&a.review;return!!(r&&typeof r=='object'&&r.qc==='passed'&&String(r.coach||'').trim()&&String(r.owner||'').trim())}
function mxCfg(c){const o={autoplay:false,offline:'http',cache_mb:20};if(c&&typeof c=='object'){if(c.autoplay===true)o.autoplay=true;if(c.offline==='cache')o.offline='cache';const m=+c.cache_mb;if(m>=0&&m<=200)o.cache_mb=m}return o}
function mxRe(){try{R();if(SH.length)shR()}catch(e){}}
function mxLoad(){try{fetch(MXP+'manifest.json',{cache:'no-cache'}).then(r=>r.ok?r.json():null).then(j=>{if(!mxOk(j))return;const had=MX&&Object.keys(MX.map).length;MX=j;Object.assign(MXCFG,mxCfg(j.config));if(MXCFG.offline=='cache')mxPrune();if(had||Object.keys(j.map).length)mxRe()}).catch(()=>{})}catch(e){}}
function mxAsset(n,v){if(!MX||!n)return null;const own=pref.gmap||{};if(Object.prototype.hasOwnProperty.call(own,n))return null;const i=lxFind(n);if(i==null||!LX[i])return null;const id=exId(n);const m=id&&MX.map[id];if(!m||typeof m!='object')return null;
 const pick=k=>{const a=k&&!MXBAD.has(k)&&MX.assets[k];if(!a||typeof a!='object'||!mxGate(a)||!mxSafe(a.poster))return null;if(+MX.version>=2&&(a.id!==id||a.name!==LX[i][0]||(a.equipment&&LX[i][3]&&a.equipment!==LX[i][3])))return null;return{...a,id,aid:k}};
 return pick(v&&m.variants&&m.variants[v])||pick(m.default)}
function mxHasV(a){return!!(a&&mxSafe(a.video)&&/\.mp4$/i.test(a.video)&&!MXVBAD.has(a.aid))}
function mxErr(aid){if(!aid||MXBAD.has(aid))return;MXBAD.add(aid);mxRe()}
function mxImg(a,cls,st){const w=+a.width||0,h=+a.height||0;return`<img class="${cls||''}" src="${esc(mxPath(a.poster))}" alt="${esc(a.alt||'')}" ${w&&h?`width="${w}" height="${h}"`:''} data-mx="${esc(a.aid)}" style="${st||''}" onerror="mxErr(this.dataset.mx)">`}
function mxPlayer(a){setTimeout(mxGc,0);const fit='width:100%;height:100%;object-fit:contain';if(!mxHasV(a))return`<div class="mxpl" data-gesture="own">${mxImg(a,'mxp',fit)}${MXVBAD.has(a.aid)?'<div class="mxna">Demonstration unavailable right now</div>':''}</div>`;
 if(MXACT===a.aid&&MXV)return`<div class="mxpl" data-gesture="own" data-mxa="${esc(a.aid)}" data-resume="1"></div>`;
 return`<div class="mxpl" data-gesture="own" data-mxa="${esc(a.aid)}">${mxImg(a,'mxp',fit)}<button class="mxgo" type="button" aria-label="${esc('Play demonstration: '+(a.name||''))}" onclick="mxPlay(this)">▶</button></div>`}
function mxHero(n){const a=mxAsset(n);return a?mxPlayer(a):''}
function mxFind(aid){return[...document.querySelectorAll('.mxpl[data-mxa]')].find(w=>w.dataset.mxa===aid)||null}
async function mxPlay(b){const w=b&&b.closest('.mxpl'),aid=w&&w.dataset.mxa,a0=aid&&MX&&MX.assets[aid];if(!a0||!mxGate(a0))return;const a={...a0,aid};mxStop();MXACT=aid;const tok=++MXTOK;
 const v=document.createElement('video');v.className='mxv';v.muted=true;v.defaultMuted=true;v.playsInline=true;v.setAttribute('playsinline','');v.setAttribute('muted','');v.loop=a.loop!==false;v.preload='none';v.controls=true;v.poster=mxPath(a.poster);v.setAttribute('aria-label',(a.name||'Exercise')+' demonstration');if(+a.width&&+a.height){v.width=+a.width;v.height=+a.height}v.style.cssText='width:100%;height:100%;object-fit:contain';v.dataset.mxa=aid;
 v.onerror=()=>mxVErr(aid);v.onplay=()=>{v._up=0};v.onpause=()=>{if(v.isConnected&&!document.hidden&&!v._io)v._up=1};
 w.innerHTML='';w.appendChild(v);MXV=v;let r=null;try{r=await mxSrc(a)}catch(e){r=null}
 if(MXV!==v||tok!==MXTOK)return; /* a newer tap, close or switch happened while loading: drop this result, create nothing */
 if(!r)return mxVErr(aid);let src=r.url;if(r.bl){src=URL.createObjectURL(r.bl);v._blob=src}v.src=src;const p=v.play();if(p&&p.catch)p.catch(()=>{})}
function mxStop(){const v=MXV,aid=MXACT;MXV=null;MXACT=null;MXTOK++;if(!v)return;v.onerror=null;try{v.pause();v.removeAttribute('src');v.load()}catch(e){}if(v._blob){try{URL.revokeObjectURL(v._blob)}catch(e){}v._blob=null}
 const w=v.isConnected&&v.closest('.mxpl'),a=aid&&MX&&MX.assets[aid];if(w&&a&&mxGate(a))w.outerHTML=mxPlayer({...a,aid})}
function mxVErr(aid){MXVBAD.add(aid);if(MXACT===aid)mxStop();const w=mxFind(aid),a=MX&&MX.assets[aid];if(w&&a)w.outerHTML=mxPlayer({...a,aid})}
function mxGc(){const r=document.querySelector('.mxpl[data-resume]');if(MXV&&!MXV.isConnected){if(r&&r.dataset.mxa===MXACT){r.removeAttribute('data-resume');r.appendChild(MXV);if(!MXV._up){const p=MXV.play();if(p&&p.catch)p.catch(()=>{})}}else mxStop()}else if(r){const a=MX&&MX.assets[r.dataset.mxa];r.removeAttribute('data-resume');if(a)r.outerHTML=mxPlayer({...a,aid:r.dataset.mxa})}mxObs()}
function mxCalm(){try{if(matchMedia('(prefers-reduced-motion: reduce)').matches)return true}catch(e){}const c=navigator.connection;return!!(c&&c.saveData)}
function mxObs(){if(typeof IntersectionObserver!='function')return;if(!MXIO)MXIO=new IntersectionObserver(es=>es.forEach(e=>{const w=e.target,v=w.querySelector('video.mxv');
  if(!w.isConnected){MXIO.unobserve(w);MXOBS.delete(w);return}
  if(!e.isIntersecting){if(v&&v===MXV&&!v.paused){v._io=1;v.pause();v._io=0}return}
  if(v&&v===MXV){if(v.paused&&!v._up){const p=v.play();if(p&&p.catch)p.catch(()=>{})}return}
  if(MXCFG.autoplay&&!MXV&&!mxCalm()&&!document.hidden){const b=w.querySelector('.mxgo');if(b)mxPlay(b)}}),{threshold:.5});
 MXOBS.forEach(w=>{if(!w.isConnected){MXIO.unobserve(w);MXOBS.delete(w)}});
 document.querySelectorAll('.mxpl[data-mxa]').forEach(w=>{if(!MXOBS.has(w)){MXOBS.add(w);MXIO.observe(w)}})}
/* 23C: where the clip comes from. "http": the file URL (browser HTTP cache). "cache": Cache API, only clips the user played. */
async function mxSrc(a){const url=mxAbs(mxPath(a.video));if(MXCFG.offline!=='cache'||typeof caches=='undefined'||!window.isSecureContext)return{url};
 const c=await caches.open(MXC);let r=await c.match(url),bl=null,fresh=false;
 if(r){bl=await r.blob();if(!(await mxVer(bl,a))){await c.delete(url);bl=null}}
 if(!bl){const f=await fetch(url,{cache:'no-cache'});if(!f.ok)return null;bl=await f.blob();if(!(await mxVer(bl,a)))return null;fresh=true}
 await mxLru(c,url,bl,fresh);return{bl}}
async function mxVer(bl,a){if(+a.video_bytes&&bl.size!==+a.video_bytes)return false;if(a.video_sha256&&crypto&&crypto.subtle){const h=[...new Uint8Array(await crypto.subtle.digest('SHA-256',await bl.arrayBuffer()))].map(x=>x.toString(16).padStart(2,'0')).join('');if(h!==String(a.video_sha256).toLowerCase())return false}return true}
const MXMETA=mxAbs(MXP+'cache-meta.json'); /* same absolute key in coach (media/) and client (../media/) apps */
async function mxMeta(c){try{const r=await c.match(MXMETA);const j=r?await r.json():null;return j&&typeof j=='object'?j:{}}catch(e){return{}}}
function mxLru(c,url,bl,fresh){return mxSer(()=>mxLru1(c,url,bl,fresh))}
async function mxLru1(c,url,bl,fresh){const m=await mxMeta(c),cap=MXCFG.cache_mb*1048576;if(fresh&&bl.size<=cap){await c.put(url,new Response(bl,{headers:{'content-type':'video/mp4'}}));m[url]={b:bl.size,t:Date.now()}}else if(m[url])m[url].t=Date.now();
 let tot=Object.values(m).reduce((s,x)=>s+(+x.b||0),0);const old=Object.keys(m).sort((x,y)=>m[x].t-m[y].t);for(const k of old){if(tot<=cap)break;if(k===url&&bl.size<=cap)continue;await c.delete(k);tot-=+m[k].b||0;delete m[k]}
 await c.put(MXMETA,new Response(JSON.stringify(m),{headers:{'content-type':'application/json'}}))}
function mxPrune(){return mxSer(mxPrune1)}
async function mxPrune1(){try{if(typeof caches=='undefined'||!window.isSecureContext)return;const c=await caches.open(MXC),m=await mxMeta(c),keep=new Set(Object.values(MX.assets).filter(a=>a&&mxSafe(a.video)).map(a=>mxAbs(mxPath(a.video))));let ch=false;for(const k of Object.keys(m)){if(!keep.has(mxAbs(k))){await c.delete(k);delete m[k];ch=true}}if(ch)await c.put(MXMETA,new Response(JSON.stringify(m),{headers:{'content-type':'application/json'}}))}catch(e){}}
exMedia=function(n,v){const a=mxAsset(n,v);if(a)return{kind:'asset',media:mxHasV(a)?'video':'poster',...a};const r=MXO.exMedia(n);return{kind:r.frames?'legacy-photo':r.icon?'icon':'none',...r}};
function mxO(f,x){MXIN++;try{return MXO[f](x)}finally{MXIN--}}
exHero=function(n){const a=mxAsset(n);return a?`<div class="fxhero">${mxPlayer(a)}</div>`:mxO('exHero',n)};
exHowP=function(n){const h=mxO('exHowP',n),a=mxAsset(n);if(!a)return h;const p='<div class="howp">';if(!h.startsWith(p))return h;let k=h.indexOf('<ol class="lxo">');if(k<0)k=h.indexOf('<p class="m">');if(k<0)return h;return p+`<div class="lxi">${mxImg(a,'mxp')}</div>`+(a.cue?`<p class="mxcue">${esc(a.cue)}</p>`:'')+h.slice(k)};
pkTh=function(n){const a=mxAsset(n);return a?`<div class="th gvt">${mxImg(a,'mxp')}</div>`:mxO('pkTh',n)};
gvTh=function(n){const a=mxAsset(n);return a?`<div class="th gvt">${mxImg(a,'mxp')}</div>`:mxO('gvTh',n)};
lxImg=function(i){const a=!MXIN&&i!=null&&LX[i]?mxAsset(LX[i][0]):null;return a?`<div class="lxi">${mxImg(a,'mxp')}</div>`:MXO.lxImg(i)};
shClose=function(){mxStop();const r=MXO.shClose.apply(this,arguments);setTimeout(mxGc,320);return r};
document.addEventListener('visibilitychange',()=>{if(document.hidden)mxStop()});
document.head.insertAdjacentHTML('beforeend','<style id="mxcss">.mxpl{position:relative;width:100%;height:100%;display:flex;align-items:center;justify-content:center;background:#fff}.mxpl>img,.mxpl>video{width:100%;height:100%;object-fit:contain;display:block}.mxgo{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:56px;height:56px;border-radius:50%;border:0;background:rgba(0,0,0,.6);color:#fff;font-size:22px;padding:0;cursor:pointer}.mxgo:focus-visible{outline:3px solid #2b6cb0;outline-offset:2px}.mxna{position:absolute;left:0;right:0;bottom:6px;text-align:center;font-size:12px;color:#555}.mxcue{font-size:13px;color:var(--m);margin:6px 0}</style>');
mxLoad();
"""
def main():
    a=[x for x in sys.argv[1:] if not x.startswith('--')]
    if len(a)!=1:raise SystemExit(__doc__)
    p=Path(a[0]);s=p.read_text(encoding='utf-8')
    old=None
    if MARK in s:print('already applied, file unchanged');return
    if OLDMARK in s:  # release/1.2.8 already holds the PR 5 (23A) block: take it out, then apply this one
        i=s.index(OLDMARK);j=s.index('mxLoad();\n',i)+len('mxLoad();\n')
        if s.count(OLDMARK)!=1 or s.find(ANCHOR)<j:raise SystemExit('earlier 23A block not where expected; refusing')
        old=s[i:j]
    if s.count(ANCHOR)!=1:raise SystemExit('start-up line not found exactly once; refusing')
    for f in ['function exHero(','function exHowP(','function pkTh(','function gvTh(','function lxImg(','function exMedia(','function exId(','function shClose(']:
        if s.count(f)!=1:raise SystemExit('missing or duplicated '+f)
    for o in (XTH_OLD,LIB_OLD):
        if s.count(o)!=1:raise SystemExit('anchor not found exactly once; refusing: '+o[:60])
    if '--check' in sys.argv:print('check only: not applied');return
    shutil.copyfile(p,str(p)+'.bak-media')
    s=s.replace(XTH_OLD,XTH_NEW,1).replace(LIB_OLD,LIB_NEW,1)
    if OLDMARK in s:s=s.replace(old,BLOCK.strip('\n')+'\n',1)   # same place as the block it replaces
    else:s=s.replace(ANCHOR,'\n'+BLOCK.strip('\n')+ANCHOR,1)
    p.write_text(s,encoding='utf-8',newline='');print('patched',p)
if __name__=='__main__':main()
