"""Library 1.2.9: swaps the 3D heat-map character for the owner's model202.blend (media/heatmap/body-v2.glb).

Applies to index.html after lib129_hm3d_patch (D-022) and replaces only its renderer block with the current
tools/lib129_hm3d.js. Viewer, gestures, labels, colours, calculations and the 2D fallback logic are unchanged.
Usage: python tools/lib129_hm3d_v2_patch.py index.html   (safe to run again after editing the .js)
"""
import sys
from pathlib import Path
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
JS = (Path(__file__).resolve().parent / 'lib129_hm3d.js').read_text(encoding='utf-8').strip()
A = "/* 1.2.9: real 3D character for the muscle heat map"
Z = "addEventListener('resize',()=>{if(HM3.gl)hm3Req()});"
assert s.count(A) == 1 and s.count(Z) == 1 and JS.startswith(A) and JS.endswith(Z)
s = s[:s.index(A)] + JS + s[s.index(Z) + len(Z):]
open(p, 'w', encoding='utf-8').write(s)
print('ok')
