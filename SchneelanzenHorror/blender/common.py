"""Gemeinsame Helfer: Rauschen, Formen, Remesh, Backen, Vorschau (headless, bpy)."""
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(HERE, '..', 'web')
PREV = os.environ.get('PREV', '/tmp')
TAU = math.tau

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 16
    s.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    return s

# ---------- Rauschen (numpy, Gradient) ----------
_rng = np.random.RandomState(7)
_P = _rng.permutation(256); _P = np.concatenate([_P, _P, _P])
_G = _rng.normal(size=(256, 3)); _G /= np.linalg.norm(_G, axis=1)[:, None]
def noise(p):
    p = np.asarray(p, dtype=np.float64); i = np.floor(p).astype(int); f = p - i; i &= 255
    u = f * f * f * (f * (f * 6 - 15) + 10); r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                g = _G[_P[_P[_P[i[:, 0] + dx] + i[:, 1] + dy] + i[:, 2] + dz] & 255]
                d = (g * (f - np.array([dx, dy, dz]))).sum(1)
                w = (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])
                r = r + w * d
    return r * 1.6
def fbm(p, o=4, lac=2.03, g=0.5):
    p = np.asarray(p, float); a, s, n = 1.0, 0, 0
    for k in range(o): s = s + a * noise(p + k * 17.3); n += a; a *= g; p = p * lac
    return s / n
def ridge(p, o=4, lac=2.1, g=0.5):
    p = np.asarray(p, float); a, s, n = 1.0, 0, 0
    for k in range(o): s = s + a * (1 - np.abs(noise(p + k * 11.7)) * 2); n += a; a *= g; p = p * lac
    return s / n
def sst(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t):
    a = np.asarray(a, float); b = np.asarray(b, float); t = np.asarray(t)[:, None]; return a * (1 - t) + b * t

# ---------- Mesh-Helfer ----------
def link(o): bpy.context.scene.collection.objects.link(o); return o
def sel(*os_):
    bpy.ops.object.select_all(action='DESELECT')
    for o in os_: o.select_set(True)
    bpy.context.view_layer.objects.active = os_[-1]
def from_bm(bm, name): me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return link(bpy.data.objects.new(name, me))
def mesh(name, v, f): me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, q)) for q in v], [], f); me.update(); return link(bpy.data.objects.new(name, me))
def co(o): a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def setco(o, a): o.data.vertices.foreach_set('co', np.asarray(a, dtype=np.float32).ravel()); o.data.update()
def nrm(o): a = np.empty(len(o.data.vertices) * 3); o.data.vertex_normals.foreach_get('vector', a); return a.reshape(-1, 3)
def disp(o, d): setco(o, co(o) + nrm(o) * np.asarray(d)[:, None])
def smooth(o):
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.update()
def join(objs, name=None):
    sel(*objs); 
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    if name: o.name = name; o.data.name = name
    return o
def apply(o):
    sel(o); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); return o
def mod(o, kind, **kw):
    m = o.modifiers.new('m', kind)
    for k, v in kw.items(): setattr(m, k, v)
    sel(o); bpy.ops.object.modifier_apply(modifier=m.name); return o
def remesh(o, vox, sm=0):
    sel(o); o.data.remesh_voxel_size = vox; o.data.use_remesh_preserve_volume = True; bpy.ops.object.voxel_remesh()
    if sm: mod(o, 'SMOOTH', factor=0.5, iterations=sm)
    smooth(o); return o
def dup(o, name): c = o.copy(); c.data = o.data.copy(); c.name = name; c.data.name = name; return link(c)
def decimate(o, tris):
    n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if n > tris: mod(o, 'DECIMATE', ratio=tris / n)
    mod(o, 'TRIANGULATE'); smooth(o); return o
def tube(path, rad, seg=12, name='tube', cap=True):
    """Schlauch entlang Punkten; rad = Zahl oder Liste"""
    P = [Vector(p) for p in path]; n = len(P); R = rad if hasattr(rad, '__len__') else [rad] * n
    v, f = [], []; up = None
    for i, p in enumerate(P):
        t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        if up is None: up = t.orthogonal().normalized()
        else: up = (up - t * up.dot(t)).normalized()
        b = t.cross(up)
        for k in range(seg): a = k / seg * TAU; v.append(p + (up * math.cos(a) + b * math.sin(a)) * R[i])
    for i in range(n - 1):
        for k in range(seg): a, b = i * seg + k, i * seg + (k + 1) % seg; f.append((a, b, b + seg, a + seg))
    if cap: f.append(tuple(range(seg))[::-1]); f.append(tuple((n - 1) * seg + k for k in range(seg)))
    return mesh(name, v, f)
def spline(pts, n=24):
    P = np.array(pts, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    m = len(P) - 3
    for i in range(n):
        u = i / (n - 1) * m; k = min(int(u), m - 1); t = u - k; a, b, c, d = P[k:k + 4]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out
def ball(loc, r, sc=(1, 1, 1), sub=3):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    o = from_bm(bm, 'ball'); setco(o, co(o) * np.array(sc) * r + np.array(loc)); return o
def caps(a, b, r1, r2=None, seg=16):
    """Kapsel zwischen zwei Punkten"""
    a, b = Vector(a), Vector(b); r2 = r1 if r2 is None else r2; d = (b - a).normalized(); pts, rad = [], []
    for k in range(6): u = -math.pi / 2 + k / 6 * math.pi / 2; pts.append(a + d * r1 * math.sin(u)); rad.append(max(1e-3, r1 * math.cos(u)))
    for k in range(9): t = k / 8; pts.append(a.lerp(b, t)); rad.append(r1 + (r2 - r1) * t)
    for k in range(1, 7): u = k / 6 * math.pi / 2; pts.append(b + d * r2 * math.sin(u)); rad.append(max(1e-3, r2 * math.cos(u)))
    return tube(pts, rad, seg)
def box(loc, size, bev=0.0, seg=3, rot=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=seg, affect='EDGES', profile=0.5)
    if rot: bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Euler(rot).to_matrix(), verts=bm.verts)
    bmesh.ops.translate(bm, vec=loc, verts=bm.verts); return from_bm(bm, 'box')
def lathe(prof, seg=48, axis='Z', name='lathe'):
    """prof = [(r, z)]"""
    v, f = [], []; n = len(prof)
    for r, z in prof:
        for k in range(seg): a = k / seg * TAU; v.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(n - 1):
        for k in range(seg): a, b = i * seg + k, i * seg + (k + 1) % seg; f.append((a, b, b + seg, a + seg))
    o = mesh(name, v, f)
    if axis == '-Y': o.data.transform(Matrix.Rotation(math.pi / 2, 4, 'X'))   # z -> -y
    return o
def move(o, loc=(0, 0, 0), rot=None, sc=None):
    M = Matrix.Translation(loc)
    if rot: M = M @ Euler(rot).to_matrix().to_4x4()
    if sc: M = M @ Matrix.Diagonal((*sc, 1)) if hasattr(sc, '__len__') else M @ Matrix.Scale(sc, 4)
    o.data.transform(M); o.data.update(); return o
def cone(loc, d, L, r, bend=0.0, seg=8):
    """gebogener Zahn/Dorn"""
    d = Vector(d).normalized(); o = d.orthogonal().normalized() if abs(d.z) > 0.95 else Vector((0, 0, 1)); o = (o - d * o.dot(d)).normalized()
    pts, rad = [], []
    for k in range(8): t = k / 7; pts.append(Vector(loc) + d * L * t + o * bend * L * t * t); rad.append(max(r * 0.03, r * (1 - t) ** 0.75))
    return tube(pts, rad, seg)

# ---------- Farbe & Backen ----------
def paint(o, rgb, rough=None):
    """rgb: (n,3) sRGB pro Vertex, rough: (n,)"""
    n = len(o.data.vertices); rgb = np.broadcast_to(np.asarray(rgb, float), (n, 3)) if np.ndim(rgb) == 1 else rgb
    for nm, arr in (('Col', np.clip(rgb, 0, 1)), ('Rgh', np.repeat((np.full(n, .5) if rough is None else np.broadcast_to(rough, n))[:, None], 3, 1))):
        a = o.data.color_attributes.get(nm) or o.data.color_attributes.new(nm, 'FLOAT_COLOR', 'POINT')
        a.data.foreach_set('color', np.hstack([arr, np.ones((n, 1))]).astype(np.float32).ravel())
def attr_mat(attr):
    m = bpy.data.materials.get('attr_' + attr)
    if m: return m
    m = bpy.data.materials.new('attr_' + attr); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = attr; e = nt.nodes.new('ShaderNodeEmission'); u = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(a.outputs['Color'], e.inputs['Color']); nt.links.new(e.outputs[0], u.inputs['Surface']); return m
def setmat(o, m): o.data.materials.clear(); o.data.materials.append(m)
def uv(o, angle=66, margin=0.004):
    sel(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin); bpy.ops.object.mode_set(mode='OBJECT')
def _img(name, size, noncolor=True):
    im = bpy.data.images.new(name, size, size, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; return im
def save(arr, path, q=88):
    from PIL import Image
    a = (np.clip(arr[::-1, :, :3], 0, 1) * 255 + .5).astype(np.uint8); os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(a).save(path, quality=q, subsampling=0 if 'nrm' in path else 2, optimize=True)
def bake(highs, low, size, name, ext=0.02, ao=0.75, ao_dist=0.4, q=86, aosamp=24):
    """backt Farbe*AO, Normalen, Rauheit von highs auf low (UV vorhanden)"""
    s = bpy.context.scene; res = {}
    keep = [m for m in low.data.materials]; idx = np.empty(len(low.data.polygons), dtype=np.int32); low.data.polygons.foreach_get('material_index', idx)
    m = bpy.data.materials.new('bk'); m.use_nodes = True; nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); nt.nodes.active = t
    setmat(low, m); s.world.light_settings.distance = ao_dist
    s.render.bake.margin = 12
    hid = [o for o in s.objects if o.type == 'MESH' and o not in highs and o is not low and not o.hide_render]
    for o in hid: o.hide_render = True
    for kind, attr, smp in (('EMIT', 'Col', 4), ('EMIT', 'Rgh', 2), ('NORMAL', 'Col', 8), ('AO', 'Col', aosamp)):
        im = _img(name + kind + attr, size); t.image = im; s.cycles.samples = smp
        for h in highs: setmat(h, attr_mat(attr))
        bpy.ops.object.select_all(action='DESELECT')
        for h in highs: h.select_set(True); h.hide_render = False
        low.select_set(True); bpy.context.view_layer.objects.active = low
        bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=ext, max_ray_distance=ext * 3, margin=12)
        a = np.empty(size * size * 4, dtype=np.float32); im.pixels.foreach_get(a); res[kind + attr] = a.reshape(size, size, 4); bpy.data.images.remove(im)
    for o in hid: o.hide_render = False
    aom = 1 - ao * (1 - res['AOCol'][:, :, :3])
    save(res['EMITCol'][:, :, :3] * aom, f'{HERE}/bake/{name}_col.jpg', q)
    save(res['NORMALCol'], f'{HERE}/bake/{name}_nrm.jpg', q)
    r = np.zeros((size, size, 3)); r[:, :, 0] = res['AOCol'][:, :, 0]; r[:, :, 1] = res['EMITRgh'][:, :, 0]
    save(r, f'{HERE}/bake/{name}_orm.jpg', 80)
    low.data.materials.clear()
    for k in keep: low.data.materials.append(k)
    low.data.polygons.foreach_set('material_index', idx)
    print('gebacken', name)
def tag(o, matname):
    m = bpy.data.materials.get(matname) or bpy.data.materials.new(matname); setmat(o, m); return o
def export(objs, path, **kw):
    for o in objs:
        for a in list(o.data.color_attributes) if o.type == 'MESH' else []: o.data.color_attributes.remove(a)
    sel(*objs); os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_image_format='NONE', export_yup=True, export_apply=False, export_tangents=False, **kw)
    tr = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs if o.type == 'MESH'); print('export', os.path.basename(path), 'tris', tr, 'KB', os.path.getsize(path) // 1024)

def atlas(lows, highs, name, size, gap=None, ext=.02, **kw):
    """mehrere Teile in einen Atlas backen; Teile werden dafür auseinandergeschoben"""
    off = []; x = 0
    for h, l in zip(highs, lows):
        P = co(l); w = P[:, 0].max() - P[:, 0].min(); off.append(x - P[:, 0].min()); x += w + (gap or max(.3, w * .3))
    cnt = []
    for h, l, dx in zip(highs, lows, off):
        move(l, (dx, 0, 0))
        for q in (h if isinstance(h, list) else [h]): move(q, (dx, 0, 0))
        g = l.vertex_groups.new(name='part_' + l.name); g.add(range(len(l.data.vertices)), 1, 'REPLACE'); cnt.append(l.name)
    names = [l.name for l in lows]; big = join(lows, 'atlas_' + name); uv(big)
    hs = [q for h in highs for q in (h if isinstance(h, list) else [h])]
    tag(big, name) if not big.data.materials else None
    bake(hs, big, size, name, ext=ext, **kw)
    for q in hs: bpy.data.objects.remove(q)
    out = []
    for nm, dx in zip(names, off):
        o = dup(big, nm + '_'); gi = o.vertex_groups['part_' + nm].index
        bm = bmesh.new(); bm.from_mesh(o.data); dl = bm.verts.layers.deform.active
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if gi not in v[dl]], context='VERTS'); bm.to_mesh(o.data); bm.free()
        o.vertex_groups.clear(); move(o, (-dx, 0, 0)); out.append((nm, o))
    bpy.data.objects.remove(big)
    for nm, o in out: o.name = nm; o.data.name = nm
    return [o for _, o in out]


# ---------- Vorschau ----------
def pbr(name, tex=None, color=(1, 1, 1), rough=.5, metal=0, coat=0):
    m = bpy.data.materials.new('pv_' + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    if tex:
        c = nt.nodes.new('ShaderNodeTexImage'); c.image = bpy.data.images.load(f'{HERE}/bake/{tex}_col.jpg')
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (*color, 1)
        nt.links.new(c.outputs[0], mx.inputs[6]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f'{HERE}/bake/{tex}_nrm.jpg'); n.image.colorspace_settings.name = 'Non-Color'
        nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(n.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
        o = nt.nodes.new('ShaderNodeTexImage'); o.image = bpy.data.images.load(f'{HERE}/bake/{tex}_orm.jpg'); o.image.colorspace_settings.name = 'Non-Color'
        sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(o.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[1], b.inputs['Roughness'])
    return m
def shot(name, cam, look, lens=50, res=(900, 900), samples=32, bg=(.35, .4, .5), only=None):
    s = bpy.context.scene
    for o in s.objects: o.hide_render = bool(only) and o not in only and o.type == 'MESH'
    c = bpy.data.objects.get('cam') or link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))); c.data.lens = lens
    c.location = cam; c.rotation_euler = (Vector(look) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); s.camera = c
    if not bpy.data.objects.get('key'):
        for nm, e, rot, col in (('key', 3.5, (.8, .3, -.6), (1, .82, .62)), ('rim', 2.0, (-1.1, 0.2, 2.6), (.6, .75, 1))):
            l = bpy.data.lights.new(nm, 'SUN'); l.energy = e; l.color = col; l.angle = .05; lo = link(bpy.data.objects.new(nm, l)); lo.rotation_euler = rot
    s.world.node_tree.nodes['Background'].inputs[0].default_value = (*bg, 1); s.world.node_tree.nodes['Background'].inputs[1].default_value = .7
    s.render.resolution_x, s.render.resolution_y = res; s.cycles.samples = samples; s.cycles.use_denoising = True
    s.render.filepath = f'{PREV}/{name}.png'; bpy.ops.render.render(write_still=True)
