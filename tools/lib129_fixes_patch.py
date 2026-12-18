#!/usr/bin/env python3
"""Library 1.2.9 section 7 fixes for the coach app index.html (then rebuild the client with testkit/tests/build_client_app.py).
  F1 zero weight: sy() summarised an exercise whose working sets all weigh 0 as a blank planned weight ('' instead of '0').
     Opening a bodyweight/zero-weight exercise therefore rewrote its planned weight "0" to "" (saved ~20 s later).
     Now an explicit 0 in the sets is kept as "0"; truly empty weights still give ''. Nothing else in sy() changes.
  F2 cross-tab cache: mxSer() serialised video-cache bookkeeping only inside one tab. It now also takes a Web Lock
     ('tl-media-cache') when the browser has navigator.locks, so two tabs/apps cannot interleave cache-meta updates.
     Without Web Locks it behaves exactly as before.
Every replaced text must occur exactly once, or nothing is written.  Usage: python3 tools/lib129_fixes_patch.py [index.html]"""
import sys,hashlib
P=sys.argv[1] if len(sys.argv)>1 else 'index.html'
s=open(P,encoding='utf-8').read();o=s
R=[("e.w=isWT(e.n)?String(Math.max(0,...W.map(x=>+x.w||0))||''):''}",
    "e.w=isWT(e.n)?(Math.max(0,...W.map(x=>+x.w||0))?String(Math.max(0,...W.map(x=>+x.w||0))):W.some(x=>String(x.w==null?'':x.w).trim()!==''&&+x.w===0)?'0':''):''}"),
   ("function mxSer(fn){const p=MXQ.then(fn,fn);MXQ=p.catch(()=>{});return p}",
    "function mxSer(fn){const run=()=>{try{if(navigator.locks&&navigator.locks.request)return navigator.locks.request('tl-media-cache',()=>fn())}catch(e){}return fn()};const p=MXQ.then(run,run);MXQ=p.catch(()=>{});return p}")]
for a,b in R:
    n=s.count(a)
    if n!=1:sys.exit('patch target found %d times: %r'%(n,a[:80]))
    s=s.replace(a,b)
open(P,'w',encoding='utf-8').write(s)
print('patched',P,hashlib.sha256(o.encode()).hexdigest()[:12],'->',hashlib.sha256(s.encode()).hexdigest()[:12])
