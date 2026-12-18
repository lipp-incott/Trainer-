"""Library 1.2.9 (draft): let the Phase 23 player show licensed animated GIFs (Gym visual stand-in media) and their credit.

Exact-once edits to the 1.2.8 media block (refuses if any anchor is missing or repeated); idempotent; writes .bak-129gv.
- Player: an approved asset whose `video` ends in .gif plays as an animated image after the tap (one at a time,
  "Stop demonstration" button, stops off screen / on close / on switch / when hidden, same fallbacks). The GIF file is
  used as delivered: no re-encode, no resizing.
- Credit: an asset's `credit` text (e.g. "© Gym visual — https://gymvisual.com/") shows on the player, under the How-To
  poster, as the tooltip of thumbnails, and once in Settings > About while any credited asset is approved.
- Cache mode stores the file with its own content type.
Nothing shows until clips are approved through media/approvals.json; Gym visual approvals also need the licence flag.

  python tools/lib129_gymvisual_patch.py index.html     then  python testkit/tests/build_client_app.py"""
import sys,shutil
from pathlib import Path
MARK='/* 1.2.9 gymvisual */'
E=[
("/\\.mp4$/i.test(a.video)","/\\.(mp4|gif)$/i.test(a.video)"),
("const tok=++MXTOK;","const tok=++MXTOK;"+MARK+"if(/\\.gif$/i.test(a.video))return mxGif(w,a,tok);"),
("try{v.pause();v.removeAttribute('src');v.load()}catch(e){}","try{if(v.pause){v.pause();v.removeAttribute('src');v.load()}else v.removeAttribute('src')}catch(e){}"),
("if(!MXV._up){const p=MXV.play();","if(!MXV._up&&MXV.play){const p=MXV.play();"),
("if(!e.isIntersecting){if(v&&v===MXV&&!v.paused)","if(!e.isIntersecting){if(MXV&&MXV.tagName=='IMG'&&w.contains(MXV)){mxStop();return}if(v&&v===MXV&&!v.paused)"),
("headers:{'content-type':'video/mp4'}","headers:{'content-type':bl.type||'video/mp4'}"),
('data-mx="${esc(a.aid)}"','data-mx="${esc(a.aid)}"${a.credit?` title="${esc(a.credit)}"`:\'\'}'),
("(a.cue?`<p class=\"mxcue\">${esc(a.cue)}</p>`:'')","(a.cue?`<p class=\"mxcue\">${esc(a.cue)}</p>`:'')+(a.credit?`<p class=\"mxcue mxcrp\">${esc(a.credit)}</p>`:'')"),
("Muscle map shapes: react-body-highlighter (MIT license, GV79)</span>","Muscle map shapes: react-body-highlighter (MIT license, GV79)</span>${typeof mxCredits=='function'?mxCredits():''}"),
("function mxHero(n)","""async function mxGif(w,a,tok){const im=document.createElement('img');im.className='mxv mxg';im.alt=(a.name||'Exercise')+' demonstration';im.dataset.mxa=a.aid;im.style.cssText='width:100%;height:100%;object-fit:contain';im.onerror=()=>mxVErr(a.aid);
 const st=document.createElement('button');st.className='mxst';st.type='button';st.setAttribute('aria-label','Stop demonstration: '+(a.name||''));st.textContent='■';st.onclick=()=>mxStop();
 w.innerHTML='';w.appendChild(im);w.appendChild(st);if(a.credit)w.insertAdjacentHTML('beforeend',`<div class="mxcr">${esc(a.credit)}</div>`);MXV=im;let r=null;try{r=await mxSrc(a)}catch(e){r=null}
 if(MXV!==im||tok!==MXTOK)return;if(!r)return mxVErr(a.aid);let src=r.url;if(r.bl){src=URL.createObjectURL(r.bl);im._blob=src}im.src=src}
function mxCredits(){if(!MX)return'';const c=[...new Set(Object.values(MX.assets).filter(a=>a&&mxGate(a)&&a.credit).map(a=>String(a.credit)))];return c.map(x=>`<span class="m mxcra">Exercise animations: ${esc(x)}</span>`).join('')}
const mxPlayer0=mxPlayer;mxPlayer=function(a){const h=mxPlayer0(a);return a&&a.credit&&h.endsWith('</div>')?h.slice(0,-6)+`<div class="mxcr">${esc(a.credit)}</div></div>`:h};
document.head.insertAdjacentHTML('beforeend','<style id="mxcss129">.mxcr{position:absolute;right:6px;bottom:4px;font-size:12px;color:#555;background:rgba(255,255,255,.8);padding:0 4px;border-radius:4px;pointer-events:none}.mxst{position:absolute;left:8px;bottom:8px;width:44px;height:44px;border-radius:50%;border:0;background:rgba(0,0,0,.6);color:#fff;font-size:16px;padding:0;cursor:pointer}.mxst:focus-visible{outline:3px solid #2b6cb0;outline-offset:2px}</style>');
function mxHero(n)"""),
]
def main():
    a=[x for x in sys.argv[1:] if not x.startswith('--')]
    if len(a)!=1:raise SystemExit(__doc__)
    p=Path(a[0]);s=p.read_text(encoding='utf-8')
    if MARK in s:print('already applied, file unchanged');return
    for o,_ in E:
        if s.count(o)!=1:raise SystemExit('anchor not found exactly once; refusing: '+o[:60])
    if '--check' in sys.argv:print('check only');return
    shutil.copyfile(p,str(p)+'.bak-129gv')
    for o,n in E:s=s.replace(o,n,1)
    p.write_text(s,encoding='utf-8',newline='');print('patched',p)
if __name__=='__main__':main()
