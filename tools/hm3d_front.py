"""Library 1.2.9: the still front picture of the 3D heat-map character (2D fallback map and Home recovery card).

Renders media/heatmap/body-v2.glb with the app's own renderer: once in plain grey (front-v2.webp) and once with every
muscle in its own flat grey, whose outlines become the tap/colour regions of HMF in index.html.
Needs playwright, opencv-python-headless, numpy, pillow. TL_CHROMIUM = browser path (optional).
Usage: python tools/hm3d_front.py index.html media/heatmap/front-v2.webp
"""
import base64
import functools
import http.server
import io
import json
import os
import re
import sys
import threading
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

PAGE, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
W, H = 1000, 1600


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(PAGE.parent)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/' % srv.server_port
src = PAGE.read_text(encoding='utf-8')
js = src[src.index('const HM3={'):src.index("addEventListener('resize',()=>{if(HM3.gl)hm3Req()});")]
mord = re.search(r"const MORD=(\[[^\]]*\])", src).group(1)
MORD = json.loads(mord.replace("'", '"'))
LIT = 'gl_FragColor=vec4(min(c*d,1.),1.);'
assert LIT in js


def render(code, weight):
    """One front view on a transparent background; every muscle i is painted with grey (i+1)*18 at the given strength."""
    page = ('<!doctype html><body><div class="hmv"><div class="hm3s"></div></div><script>const MORD=%s,HMV={a:0,z:1};'
            'function hmArt(){return null}function hmTap(){}%s</script>' % (mord, code))
    pg = b.new_page()
    pg.route(URL + 'front.html', lambda r: r.fulfill(body=page, content_type='text/html'))
    pg.goto(URL + 'front.html')
    pg.evaluate('hm3Set(k=>{const v=(MORD.indexOf(k)+1)*18;return `rgb(${v},${v},${v})`},null)')
    pg.wait_for_function('HM3.st==2&&HM3.gl||HM3.st<0', timeout=30000)
    u = pg.evaluate('''([W,H,w])=>{const cv=HM3.cv;cancelAnimationFrame(HM3.raf);Object.defineProperty(cv,'clientWidth',{value:W});Object.defineProperty(cv,'clientHeight',{value:H});
      if(!w)HM3.d.ids.fill(0);HM3.g.tk='';hm3Draw();return cv.toDataURL('image/png')}''', [W, H, weight])
    pg.close()
    return Image.open(io.BytesIO(base64.b64decode(u.split(',')[1])))


with sync_playwright() as p:
    exe = os.environ.get('TL_CHROMIUM')
    b = p.chromium.launch(args=['--enable-unsafe-swiftshader', '--use-gl=angle', '--use-angle=swiftshader', '--ignore-gpu-blocklist'],
                          **({'executable_path': exe} if exe else {}))
    grey = render(js, 0)
    flat = render(js.replace(LIT, 'gl_FragColor=vec4(k.a>.3?k.rgb/k.a:vec3(0.),1.);'), 1)
    b.close()
grey.resize((600, 960), Image.LANCZOS).save(OUT, 'WEBP', quality=82, method=6)
ids = cv2.medianBlur(np.rint(np.asarray(flat.convert('L')) / 18).astype(np.uint8), 7)
reg = {}
for i, k in enumerate(MORD):
    m = cv2.morphologyEx((ids == i + 1).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    cs = [cv2.approxPolyDP(c, 2.2, True)[:, 0] for c in cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0] if cv2.contourArea(c) > 250]
    if cs:
        reg[k] = [' '.join('%d %d' % tuple(q) for q in c) for c in cs]
hmf = 'const HMF={w:%d,h:%d,img:"media/heatmap/%s",regions:%s};' % (W, H, OUT.name, json.dumps(reg, separators=(',', ':')))
new, n = re.subn(r'const HMF=\{.*?\}\};', lambda m: hmf, src, count=1)
assert n == 1
PAGE.write_text(new, encoding='utf-8')
print({k: len(v) for k, v in reg.items()}, OUT.stat().st_size, len(hmf))
