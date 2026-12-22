"""Library 1.2.9: builds the 3D heat-map body (body-v2.glb) from the owner's model202.blend.

Neutral standing pose, no skeleton and no animation. Steps:
  1. drop the surface hidden inside the body (limb ends inside the torso), decimate, unwrap (xatlas)
  2. bake the Blender material (front/rear fibre pictures) and fine creases of the full sculpt into one grey texture
  3. bake the muscle mask: one of the app's 13 muscle keys per texel, from the regions in hm3d_masks.json,
     through the model's own picture coordinates, so the borders follow the drawn muscles
  4. write a .glb: quantized + meshopt-compressed geometry, WebP texture, PNG mask (value = 18 * muscle number)
     referenced from materials[0].extras.muscleMask
The .blend is opened with scripts disabled. Needs Python with: bpy numpy pillow xatlas meshoptimizer
Usage: python tools/hm3d_build.py model202.blend media/heatmap/body-v2.glb [triangles] [texture] [mask] [--soft-face]
"""
import io
import json
import struct
import sys
from pathlib import Path

import bpy  # first: bmesh and mathutils come with it
import bmesh
import meshoptimizer
import numpy as np
import xatlas
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw, ImageFilter

SOFT = '--soft-face' in sys.argv
sys.argv = [a for a in sys.argv if a != '--soft-face']
SRC, OUT = sys.argv[1:3]
TRIS, TS, MS = (int(a) for a in (sys.argv[3:] + ['60000', '2048', '1024'][len(sys.argv) - 3:]))
MORD = ['chest', 'delts', 'tri', 'bi', 'fore', 'lats', 'traps', 'lback', 'abs', 'quads', 'hams', 'glutes', 'calves']
STEP = 18
TMP = Path(bpy.app.tempdir)

bpy.ops.wm.open_mainfile(filepath=str(Path(SRC).resolve()), use_scripts=False, load_ui=False)
scene = bpy.context.scene
hi = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.vertices))
hi.modifiers.clear()
hi.parent = None


def read(coll, attr, n, dtype=np.float32):
    a = np.empty(n, dtype)
    coll.foreach_get(attr, a)
    return a


# ---- 0. the torso and leg shells coincide over the hips: sink the torso up to 3 mm there so they do not flicker ----
def sink(me, dist=.003):
    nv = len(me.vertices)
    E = read(me.edges, 'vertices', len(me.edges) * 2, np.int32).reshape(-1, 2)
    lab = np.arange(nv)
    while True:  # connected shells: spread the smallest vertex number
        new = lab.copy()
        np.minimum.at(new, E[:, 0], lab[E[:, 1]])
        np.minimum.at(new, E[:, 1], lab[E[:, 0]])
        new = new[new]
        if (new == lab).all():
            break
        lab = new
    ids, n = np.unique(lab, return_counts=True)
    torso = lab == ids[n.argmax()]
    other = [p.vertices for p in me.polygons if not torso[p.vertices[0]]]
    bvh = BVHTree.FromPolygons([v.co for v in me.vertices], other)
    move = []
    for i in np.flatnonzero(torso):
        v = me.vertices[i]
        d = bvh.find_nearest(v.co, dist)[3]
        if d is not None:
            move.append((v, v.co - v.normal * (dist - d)))
    for v, c in move:
        v.co = c
    me.update()
    print('sunk torso vertices:', len(move))


# Side profile of the seat (owner, 2026-12-21): in the .blend it sticks out as a sharp shelf (0.19 m behind the hip axis).
# height -> how far back the body reaches there; the depth behind y = 0 is scaled to it, so the fibres stay in place.
SEAT = {.64: .085, .68: .099, .72: .110, .76: .120, .80: .134, .84: .147, .87: .152, .90: .151, .94: .145, .96: .141, .98: .135, 1.0: .127, 1.02: .120, 1.06: .114}


def reshape_seat(me):
    c = read(me.vertices, 'co', len(me.vertices) * 3).reshape(-1, 3)
    x, y, z = c.T
    body = np.abs(x) < .215
    zs = np.arange(.62, 1.0801, .005)
    now = np.array([y[body & (np.abs(z - h) < .006)].max() for h in zs])
    g = np.exp(-.5 * (np.arange(-4, 5) / 1.5) ** 2)
    now = np.convolve(np.pad(now, 4, 'edge'), g / g.sum(), 'valid')
    k = np.interp(zs, list(SEAT), list(SEAT.values())) / now
    k = 1 + (np.convolve(np.pad(k, 4, 'edge'), g / g.sum(), 'valid') - 1) * np.clip(np.minimum(zs - .62, 1.08 - zs) / .04, 0, 1)
    t = np.clip(y / .05, 0, 1)
    move = body & (z > .62) & (z < 1.08)
    c[move, 1] += ((np.interp(z, zs, k) - 1) * y * t * t * (3 - 2 * t))[move]
    me.vertices.foreach_set('co', c.ravel())
    me.update()


# Face profile (owner, 2026-12-21): in the .blend the chin is set back and runs straight into the throat.
# height -> how far forward the middle of the face reaches; heights follow the features in the front picture.
FACE = {1.535: .0705, 1.542: .078, 1.548: .088, 1.554: .097, 1.560: .1025, 1.567: .1045, 1.574: .103, 1.583: .100, 1.590: .1025,
        1.596: .1045, 1.602: .1035, 1.608: .105, 1.614: .1085, 1.620: .120, 1.626: .1255, 1.632: .1215, 1.638: .118}


def ease(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def reshape_face(me):
    c = read(me.vertices, 'co', len(me.vertices) * 3).reshape(-1, 3)
    x, y, z = c.T
    zs = np.arange(1.530, 1.6431, .002)
    now = np.array([-y[(np.abs(x) < .006) & (np.abs(z - h) < .003)].min() for h in zs])
    d = (np.interp(zs, list(FACE), list(FACE.values())) - now) * np.minimum(ease(zs, 1.530, 1.538), 1 - ease(zs, 1.636, 1.643))
    g = np.exp(-.5 * (np.arange(-4, 5) / 1.2) ** 2)
    d = np.convolve(np.pad(d, 4, 'edge'), g / g.sum(), 'valid')
    nose = ease(z, 1.604, 1.614)  # the nose is narrow, the chin is wide
    w = (1 - nose) * (1 - ease(np.abs(x), .012, .050)) + nose * (1 - ease(np.abs(x), .006, .022))
    move = (y < -.03) & (z > zs[0]) & (z < zs[-1]) & (np.abs(x) < .05)
    c[move, 1] -= (np.interp(z, zs, d) * w)[move]
    if SOFT:  # mannequin face: the relief of eyes, nose and mouth is averaged over about 8 mm
        f = np.flatnonzero((y < -.04) & (z > 1.54) & (z < 1.73) & (np.abs(x) < .06))
        q = c[f]
        m = (1 - ease(np.hypot(q[:, 0] / .048, (q[:, 2] - 1.64) / .072), .7, 1.0)).astype(np.float32)
        o = q[:, 1].copy()
        for i in np.flatnonzero(m):
            e = np.exp(-((q[:, 0] - q[i, 0]) ** 2 + (q[:, 2] - q[i, 2]) ** 2) / (2 * .008 ** 2))
            c[f[i], 1] = o[i] + m[i] * ((e * o).sum() / e.sum() - o[i])
    me.vertices.foreach_set('co', c.ravel())
    me.update()


reshape_seat(hi.data)
reshape_face(hi.data)
sink(hi.data)


# ---- 1. visible surface, decimated ----
def visible(me):
    """True for vertices that can see the outside in at least one direction."""
    bvh = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices for p in me.polygons])
    n = 96
    i = np.arange(n) + .5
    ph, th = np.arccos(1 - 2 * i / n), np.pi * (1 + 5 ** .5) * i
    dirs = [Vector(d) for d in np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]]

    def free(p, nn):
        q = p + nn * .0004
        return bvh.ray_cast(q, nn)[0] is None or any(d.dot(nn) > .05 and bvh.ray_cast(q, d)[0] is None for d in dirs)
    return np.array([free(v.co, v.normal) for v in me.vertices])


low = hi.copy()
low.data = hi.data.copy()
low.name = 'low'
scene.collection.objects.link(low)
bm = bmesh.new()
bm.from_mesh(low.data)
vis = visible(hi.data)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[f for f in bm.faces if not any(vis[v.index] for v in f.verts)], context='FACES')
bmesh.ops.triangulate(bm, faces=bm.faces)
bm.to_mesh(low.data)
nf = len(bm.faces)
bm.free()
mod = low.modifiers.new('d', 'DECIMATE')
mod.ratio = min(1, TRIS / nf)
me = bpy.data.meshes.new_from_object(low.evaluated_get(bpy.context.evaluated_depsgraph_get()))
me.calc_loop_triangles()
P = read(me.vertices, 'co', len(me.vertices) * 3).reshape(-1, 3)
N = read(me.vertices, 'normal', len(me.vertices) * 3).reshape(-1, 3)
T = read(me.loop_triangles, 'vertices', len(me.loop_triangles) * 3, np.int32).reshape(-1, 3)

area = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1).sum() / 2


def unwrap(use):
    atlas = xatlas.Atlas()
    atlas.add_mesh(P, T.astype(np.uint32), N)
    co, po = xatlas.ChartOptions(), xatlas.PackOptions()
    co.max_cost, co.normal_deviation_weight = 6.0, 1.0
    po.padding, po.bilinear, po.texels_per_unit = 6, True, TS * (use / area) ** .5
    atlas.generate(co, po)
    return atlas


for use in np.arange(.53, .3, -.03):  # the finest scale that still fits (.5 is about 1700 px head to toe, above the source pictures)
    atlas = unwrap(use)
    if max(atlas.width, atlas.height) <= TS:
        break
else:
    raise SystemExit('unwrap does not fit')
vmap, F, UV = atlas[0]
P, N, F = P[vmap], N[vmap], F.astype(np.int32)
UV = UV * [atlas.width, atlas.height] / TS
print('low: %d triangles, %d vertices, %d charts, texture use %.2f' % (len(F), len(P), atlas.chart_count, use))

lm = bpy.data.meshes.new('lowuv')
lm.from_pydata(P.tolist(), [], F.tolist())
lm.uv_layers.new(name='UV').data.foreach_set('uv', UV[F.ravel()].astype(np.float32).ravel())
lm.normals_split_custom_set_from_vertices(N.tolist())
bpy.data.objects.remove(low)
low = bpy.data.objects.new('lowuv', lm)
scene.collection.objects.link(low)

# ---- 2 + 3. bakes ----
cfg = json.loads((Path(__file__).resolve().parent / 'hm3d_masks.json').read_text())


def regions(view):
    v = cfg[view]
    im = Image.new('L', v['size'], 0)
    d = ImageDraw.Draw(im)
    for k, pts in v['regions']:
        for q in (pts, [[2 * v['cx'] - x, y] for x, y in pts]):
            d.polygon([tuple(p) for p in q], fill=(MORD.index(k) + 1) * STEP)
    f = TMP / (view + '.png')
    im.save(f)
    b = bpy.data.images.load(str(f))
    b.colorspace_settings.name = 'Non-Color'
    return b


if SOFT:  # and their drawing in the front picture is blurred; the muscle lines around the face stay
    front = bpy.data.images['ref.png']
    f = TMP / 'face.png'
    f.write_bytes(front.packed_file.data)
    pic = Image.open(f).convert('RGB')
    yy, xx = np.mgrid[:pic.height, :pic.width]
    m = Image.fromarray(np.uint8(255 * (1 - ease(np.hypot((xx - 512) / 45, (yy - 142) / 66), .72, 1.0))))
    pic.paste(pic.filter(ImageFilter.GaussianBlur(9)), (0, 0), m)
    pic.save(f)
    for n in hi.data.materials[0].node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image == front:
            n.image = bpy.data.images.load(str(f))

mat = hi.data.materials[0]
nt = mat.node_tree
nd, lk = nt.nodes, nt.links
out = next(n for n in nd if n.type == 'OUTPUT_MATERIAL')
color = next(n for n in nd if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].links[0].from_socket
emit = nd.new('ShaderNodeEmission')
lk.new(emit.outputs[0], out.inputs['Surface'])
# creases: short-range occlusion of the full sculpt, multiplied onto the colour
ao = nd.new('ShaderNodeAmbientOcclusion')
ao.samples = 16
ao.inputs['Distance'].default_value = .02
mul = nd.new('ShaderNodeMix')
mul.data_type, mul.blend_type = 'RGBA', 'MULTIPLY'
mul.inputs[0].default_value = .8
lk.new(color, mul.inputs[6])
lk.new(ao.outputs['AO'], mul.inputs[7])
# mask: the same two picture projections, no interpolation, a hard front/rear switch
img = {}
for v, uvn in (('front', 'Atlas'), ('rear', 'Posterior')):
    t, u = nd.new('ShaderNodeTexImage'), nd.new('ShaderNodeUVMap')
    t.image, t.interpolation, u.uv_map = regions(v), 'Closest', uvn
    lk.new(u.outputs[0], t.inputs[0])
    img[v] = t
pm = nd.new('ShaderNodeAttribute')
pm.attribute_name = 'PosteriorMask'
gt = nd.new('ShaderNodeMath')
gt.operation = 'GREATER_THAN'
gt.inputs[1].default_value = .5
lk.new(pm.outputs['Fac'], gt.inputs[0])
sw = nd.new('ShaderNodeMix')
sw.data_type = 'RGBA'
lk.new(gt.outputs[0], sw.inputs[0])
lk.new(img['front'].outputs[0], sw.inputs[6])
lk.new(img['rear'].outputs[0], sw.inputs[7])

bmat = bpy.data.materials.new('bake')
bmat.use_nodes = True
tn = bmat.node_tree.nodes.new('ShaderNodeTexImage')
bmat.node_tree.nodes.active = tn
lm.materials.append(bmat)
scene.render.engine = 'CYCLES'
bpy.ops.object.select_all(action='DESELECT')
hi.select_set(True)
low.select_set(True)
bpy.context.view_layer.objects.active = low


def bake(size, samples, colorspace, margin):
    b = bpy.data.images.new('b', size, size, alpha=False, float_buffer=True)
    b.colorspace_settings.name = colorspace
    tn.image = b
    scene.cycles.samples = samples
    bpy.ops.object.bake(type='EMIT', use_selected_to_active=True, cage_extrusion=.006, max_ray_distance=.016,
                        margin=margin, margin_type='EXTEND', use_clear=True)
    a = np.empty(size * size * 4, np.float32)
    b.pixels.foreach_get(a)
    return a.reshape(size, size, 4)[::-1, :, :3]


lk.new(mul.outputs[2], emit.inputs[0])
lin = np.clip(bake(TS, 4, 'Linear Rec.709', 8)[..., 0], 0, 1)
srgb = np.where(lin <= .0031308, lin * 12.92, 1.055 * np.power(lin, 1 / 2.4) - .055)
base = Image.fromarray(np.uint8(srgb * 255 + .5))
lk.new(sw.outputs[2], emit.inputs[0])
ids = np.rint(np.clip(bake(MS, 1, 'Non-Color', 8)[..., 0], 0, 1) * 255 / STEP).astype(np.uint8)
# the pictures are smeared on the outer hip, so the glute / quad border there is one curve over the body (depth y, height z)
geo, off = nd.new('ShaderNodeNewGeometry'), nd.new('ShaderNodeVectorMath')
off.inputs[1].default_value = (1, 1, 1)
lk.new(geo.outputs['Position'], off.inputs[0])
lk.new(off.outputs[0], emit.inputs[0])
px, py, pz = np.moveaxis(bake(MS, 1, 'Non-Color', 8) - 1, 2, 0)
HIP = [(-.09, .885), (-.078, .855), (-.06, .825), (-.03, .797), (0, .78), (.04, .769), (.09, .771)]
GL, QU = MORD.index('glutes') + 1, MORD.index('quads') + 1
hip = np.isin(ids, (GL, QU)) & (np.abs(px) > .13) & (py > HIP[0][0]) & (py < HIP[-1][0]) & (pz > .7) & (pz < .92)
ids[hip] = np.where(pz > np.interp(py, *zip(*HIP)), GL, QU)[hip]
assert ids.max() <= len(MORD)
mask = Image.fromarray(ids * STEP)

# ---- 4. GLB ----
Y = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]]  # Blender Z-up to glTF Y-up; the front faces +Z
P, N = Y(P), Y(N)
UV = np.c_[UV[:, 0], 1 - UV[:, 1]]
I = F.astype(np.uint32).ravel()
F = np.empty_like(I)
meshoptimizer.optimize_vertex_cache(F, I, len(I), len(P))
order = np.full(len(P), -1)
u, first = np.unique(F, return_index=True)
order[u[np.argsort(first)]] = np.arange(len(u))
keep = u[np.argsort(first)]
F, P, N, UV = order[F].astype(np.uint32), P[keep], N[keep], UV[keep]
nv = len(P)
assert nv < 65536
mn, mx = P.min(0), P.max(0)
S = float((mx - mn).max())
q = np.rint((P - mn) / S * 65535).astype('<u2')
vb = np.zeros(nv, [('p', '<u2', 4), ('n', 'i1', 4), ('t', '<u2', 2)])
vb['p'][:, :3] = q
vb['n'][:, :3] = np.rint(N / np.linalg.norm(N, axis=1, keepdims=True) * 127)
vb['t'] = np.rint(np.clip(UV, 0, 1) * 65535)
meshoptimizer.encode_vertex_version(0)  # EXT_meshopt_compression uses codec version 0
meshoptimizer.encode_index_version(1)
ev = bytes(meshoptimizer.encode_vertex_buffer(vb, nv, 16))
ei = bytes(meshoptimizer.encode_index_buffer(F, len(F), nv))


def enc(im, fmt, **k):
    b = io.BytesIO()
    im.save(b, fmt, **k)
    return b.getvalue()


parts, views, off = [enc(base, 'WEBP', quality=80, method=6), enc(mask, 'PNG', optimize=True), ev, ei], [], 0
blob = b''
for p in parts:
    views.append((len(blob), len(p)))
    blob += p + b'\0' * (-len(p) % 4)
X = 'EXT_meshopt_compression'
g = {
    'asset': {'version': '2.0', 'generator': 'Trainer Log hm3d_build.py', 'extras': {'source': 'model202.blend, neutral pose', 'muscles': MORD}},
    'extensionsUsed': [X, 'KHR_mesh_quantization', 'EXT_texture_webp'],
    'extensionsRequired': [X, 'KHR_mesh_quantization', 'EXT_texture_webp'],
    'scene': 0, 'scenes': [{'nodes': [0]}],
    'nodes': [{'mesh': 0, 'name': 'body', 'scale': [S] * 3, 'translation': [float(x) for x in mn]}],
    'meshes': [{'primitives': [{'attributes': {'POSITION': 0, 'NORMAL': 1, 'TEXCOORD_0': 2}, 'indices': 3, 'material': 0}]}],
    'materials': [{'name': 'body', 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0, 'roughnessFactor': .7},
                   'extras': {'muscleMask': 1, 'maskStep': STEP}}],
    'textures': [{'extensions': {'EXT_texture_webp': {'source': 0}}}, {'source': 1}],
    'images': [{'bufferView': 0, 'mimeType': 'image/webp'}, {'bufferView': 1, 'mimeType': 'image/png'}],
    'accessors': [
        {'bufferView': 2, 'byteOffset': 0, 'componentType': 5123, 'normalized': True, 'count': nv, 'type': 'VEC3',
         'min': [int(x) for x in q.min(0)], 'max': [int(x) for x in q.max(0)]},
        {'bufferView': 2, 'byteOffset': 8, 'componentType': 5120, 'normalized': True, 'count': nv, 'type': 'VEC3'},
        {'bufferView': 2, 'byteOffset': 12, 'componentType': 5123, 'normalized': True, 'count': nv, 'type': 'VEC2'},
        {'bufferView': 3, 'componentType': 5123, 'count': len(F), 'type': 'SCALAR'}],
    'bufferViews': [
        {'buffer': 0, 'byteOffset': views[0][0], 'byteLength': views[0][1]},
        {'buffer': 0, 'byteOffset': views[1][0], 'byteLength': views[1][1]},
        {'buffer': 1, 'byteOffset': 0, 'byteLength': nv * 16, 'byteStride': 16, 'target': 34962, 'extensions': {
            X: {'buffer': 0, 'byteOffset': views[2][0], 'byteLength': views[2][1], 'byteStride': 16, 'count': nv, 'mode': 'ATTRIBUTES'}}},
        {'buffer': 1, 'byteOffset': nv * 16, 'byteLength': len(F) * 2, 'target': 34963, 'extensions': {
            X: {'buffer': 0, 'byteOffset': views[3][0], 'byteLength': views[3][1], 'byteStride': 2, 'count': len(F), 'mode': 'TRIANGLES'}}}],
    'buffers': [{'byteLength': len(blob)}, {'byteLength': nv * 16 + len(F) * 2, 'extensions': {X: {'fallback': True}}}],
}
js = json.dumps(g, separators=(',', ':')).encode()
js += b' ' * (-len(js) % 4)
Path(OUT).write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(blob)) + struct.pack('<I4s', len(js), b'JSON') + js
                      + struct.pack('<I4s', len(blob), b'BIN\0') + blob)
print(json.dumps({'triangles': len(F) // 3, 'vertices': nv, 'glb': Path(OUT).stat().st_size,
                  'webp': len(parts[0]), 'mask': len(parts[1]), 'vertex': len(ev), 'index': len(ei),
                  'mask texels': {k: int((ids == i + 1).sum()) for i, k in enumerate(MORD)}}))
