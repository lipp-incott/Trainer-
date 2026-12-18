"""Library 1.2.8, Phase 23A: media foundation (manifest + one resolver + fallback). Format-independent.

Appends one block before the start-up line. It loads media/manifest.json (client app: ../media/), and when the
manifest maps an exercise to an asset, the exercise screen, How-To panel, picker and library thumbnails show that
asset's poster. With an empty or missing manifest every picture function returns exactly what 1.2.7 returned.
A trainer's own picture choice on the device (pref.gmap) always wins. A poster that fails to load is skipped for the
session and the old picture comes back. Nothing is stored; workout data is never touched.

  python tools/lib128_media_patch.py path/to/index.html     then  python testkit/tests/build_client_app.py"""
import sys,shutil
from pathlib import Path
ANCHOR='\nsbBoot();applyAlias();'
MARK='/* ===== Library 1.2.8 Phase 23A: media manifest'
BLOCK=r"""
/* ===== Library 1.2.8 Phase 23A: media manifest, one resolver, fallback (format-independent) =====
   media/manifest.json maps permanent exercise ids (exId) and variation ids to assets. Empty or missing manifest:
   every picture function below returns exactly what it returned before. Order: trainer's own picture on this device
   (pref.gmap) > manifest asset (variation, then exercise) > legacy photos > owner icon > lettered tile. */
let MX=null,MXIN=0;const MXP='media/',MXBAD=new Set(),MXO={exHero,exHowP,pkTh,gvTh,lxImg,exMedia};
function mxOk(j){return !!(j&&typeof j=='object'&&+j.version>=1&&j.assets&&typeof j.assets=='object'&&j.map&&typeof j.map=='object')}
function mxLoad(){try{fetch(MXP+'manifest.json',{cache:'no-cache'}).then(r=>r.ok?r.json():null).then(j=>{if(!mxOk(j))return;const had=MX&&Object.keys(MX.map).length;MX=j;if(had||Object.keys(j.map).length){try{R();if(SH.length)shR()}catch(e){}}}).catch(()=>{})}catch(e){}}
function mxAsset(n,v){if(!MX||!n)return null;const own=pref.gmap||{};if(Object.prototype.hasOwnProperty.call(own,n))return null;const id=exId(n);const m=id&&MX.map[id];if(!m||typeof m!='object')return null;const vid=v&&m.variants&&m.variants[v];const aid=(vid&&!MXBAD.has(vid)&&MX.assets[vid])?vid:m.default;const a=aid&&!MXBAD.has(aid)&&MX.assets[aid];if(!a||typeof a.poster!='string'||!a.poster||/^[a-z]+:|^\/|\.\./i.test(a.poster))return null;return{id,aid,...a}}
function mxErr(aid){if(!aid||MXBAD.has(aid))return;MXBAD.add(aid);try{R();if(SH.length)shR()}catch(e){}}
function mxImg(a,cls,st){const w=+a.width||0,h=+a.height||0;return`<img class="${cls||''}" src="${MXP}${esc(a.poster)}" alt="${esc(a.alt||'')}" ${w&&h?`width="${w}" height="${h}"`:''} data-mx="${esc(a.aid)}" style="${st||''}" onerror="mxErr(this.dataset.mx)">`}
exMedia=function(n,v){const a=mxAsset(n,v);if(a)return{kind:'asset',...a};const r=MXO.exMedia(n);return{kind:r.frames?'legacy-photo':r.icon?'icon':'none',...r}};
function mxO(f,x){MXIN++;try{return MXO[f](x)}finally{MXIN--}}
exHero=function(n){const a=mxAsset(n);return a?`<div class="fxhero">${mxImg(a,'mxp','width:100%;height:100%;object-fit:contain')}</div>`:mxO('exHero',n)};
exHowP=function(n){const h=mxO('exHowP',n),a=mxAsset(n);if(!a)return h;const p='<div class="howp">';if(!h.startsWith(p))return h;let k=h.indexOf('<ol class="lxo">');if(k<0)k=h.indexOf('<p class="m">');if(k<0)return h;return p+`<div class="lxi">${mxImg(a,'mxp')}</div>`+h.slice(k)};
pkTh=function(n){const a=mxAsset(n);return a?`<div class="th gvt">${mxImg(a,'mxp')}</div>`:mxO('pkTh',n)};
gvTh=function(n){const a=mxAsset(n);return a?`<div class="th gvt">${mxImg(a,'mxp')}</div>`:mxO('gvTh',n)};
lxImg=function(i){const a=!MXIN&&i!=null&&LX[i]?mxAsset(LX[i][0]):null;return a?`<div class="lxi">${mxImg(a,'mxp')}</div>`:MXO.lxImg(i)};
mxLoad();
"""
def main():
    a=[x for x in sys.argv[1:] if not x.startswith('--')]
    if len(a)!=1:raise SystemExit(__doc__)
    p=Path(a[0]);s=p.read_text(encoding='utf-8')
    if MARK in s:print('already applied, file unchanged');return
    if s.count(ANCHOR)!=1:raise SystemExit('start-up line not found exactly once; refusing')
    for f in ['function exHero(','function exHowP(','function pkTh(','function gvTh(','function lxImg(','function exMedia(','function exId(']:
        if s.count(f)<1:raise SystemExit('missing '+f)
    if '--check' in sys.argv:print('check only: not applied');return
    shutil.copyfile(p,str(p)+'.bak-media');p.write_text(s.replace(ANCHOR,BLOCK+ANCHOR.lstrip('\n') if False else '\n'+BLOCK.strip('\n')+ANCHOR,1),encoding='utf-8',newline='');print('patched',p)
if __name__=='__main__':main()
