"""Library 1.2.9: the muscle heat map shows the owner's real 3D character.

Applies to index.html after lib129_heatmap_patch and the 2026-12-21 front-image hotfix (HMF / hmFront).
Replaces the simulated turntable (a flat picture squeezed with scaleX) with a WebGL render of
Trainer-Log-Running-Rig.glb in its rest pose (media/heatmap/body-v1.bin + body-v1.webp, built by
tools/hm3d_build.mjs). Muscle colours are painted per vertex on the mesh, so they stay on the
muscle at every angle. Drag rotates 360 degrees and the character stays where it stops (no snap).

Unchanged: the card around the viewer, Front / Rear buttons, pinch zoom, tap to select, colours
(same col(k) as the 2D map), recovery and volume calculations, stored data, sync.
Fallback: no WebGL, a failed download or a character manifest (HM_ART) -> the existing 2D map.
window.HM3OFF=1 forces the 2D map (used by heatmap129_test, which tests the fallback).
Usage: python tools/lib129_hm3d_patch.py index.html
"""
import sys
from pathlib import Path
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
JS = (Path(__file__).resolve().parent / 'lib129_hm3d.js').read_text(encoding='utf-8').strip()


def R(a, b, n=1):
    global s
    assert s.count(a) == n, ('expected %d' % n, s.count(a), a[:80])
    s = s.replace(a, b)


assert 'const HM3=' not in s, 'already patched'
R(".hmvw polygon{transition:fill .25s,opacity .25s}\n",
  ".hmvw polygon{transition:fill .25s,opacity .25s}\n"
  ".hm3s{position:absolute;inset:0;display:none}.hmv.g3 .hm3s{display:block}.hmv.g3 .hmvw{visibility:hidden!important;pointer-events:none!important}"
  ".hm3c{display:block;width:100%;height:100%;touch-action:pan-y}\n")
# 3D placeholder inside the zoom/pan layer; colours handed to the 3D renderer
R("""function hmFig(col,sel,lab){const A=hmArt(),W=hmW();let vw;""",
  """function hmFig(col,sel,lab){const A=hmArt(),W=hmW(),g3=!A&&hm3Can();let vw;if(g3)hm3Set(col,sel);""")
R("""return`<div class="hmv ${HMV.z>1.01?'zm':''}" data-gesture="own\"""",
  """return`<div class="hmv ${HMV.z>1.01?'zm':''}${g3&&hm3On()?' g3':''}" data-gesture="own\"""")
R("""<div class="hmr" style="transform:translate(${HMV.x}px,${HMV.y}px) scale(${HMV.z})">${vw}</div>""",
  """<div class="hmr" style="transform:translate(${HMV.x}px,${HMV.y}px) scale(${HMV.z})">${vw}${g3?'<div class="hm3s"></div>':''}</div>""")
# labels for the in-between angles, redraw on every rotate / zoom step, no snapping in 3D
R("""function hmLbl(){const a=hmN(HMV.a),A=hmArt();""",
  """function hmLbl(){const a=hmN(HMV.a),A=hmArt();if(!A&&hm3On())return a<45||a>=315?'Front':a<135?'Right side':a<225?'Rear':'Left side';""")
R("""const L=v.querySelector('.hma');if(L)L.textContent=l;const z=v.parentNode.querySelector('.hmzr');if(z)z.hidden=HMV.z<=1.01})}""",
  """const L=v.querySelector('.hma');if(L)L.textContent=l;const z=v.parentNode.querySelector('.hmzr');if(z)z.hidden=HMV.z<=1.01});if(hm3On())hm3Req()}""")
R("""hmApply();HMA=requestAnimationFrame(st)}else hmTo(hmSnap(HMV.a),1)};""",
  """hmApply();HMA=requestAnimationFrame(st)}else if(!hm3On())hmTo(hmSnap(HMV.a),1)};""")
a = "/* 1.2.9 hotfix: static front-facing character (rest pose render) with muscle regions fitted to it */"
R(a, JS + "\n" + a)
open(p, 'w', encoding='utf-8').write(s)
print('ok')
