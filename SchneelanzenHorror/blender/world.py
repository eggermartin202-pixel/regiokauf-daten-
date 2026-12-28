"""Tannen, Talstation, Lift, Lampen, Pistenbully, Felsen, Notschalter."""
from common import *
import random
random.seed(21)
SNOW = [.90, .93, .98]

def dense(o, vox=None, lv=0):
    h = dup(o, o.name + '_h')
    if vox: remesh(h, vox)
    elif lv: mod(h, 'SUBSURF', levels=lv, subdivision_type='SIMPLE')
    smooth(h); return h
def cut_edges(o, L):
    """Kanten bis Länge L unterteilen (für dichte Vertexfarben auf ebenen Flächen)"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    for _ in range(9):
        e = [e for e in bm.edges if e.calc_length() > L]
        if not e: break
        bmesh.ops.subdivide_edges(bm, edges=e, cuts=1); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(o.data); bm.free(); return o
def text(s, size, loc, rot, ext=.01):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.extrude = ext; c.align_x = 'CENTER'; c.align_y = 'CENTER'; o = link(bpy.data.objects.new('t', c)); sel(o); bpy.ops.object.convert(target='MESH'); o = bpy.context.view_layer.objects.active; move(o, loc, rot); return o

# ---------- Tanne ----------
def branch_texture():
    """Echten Ast mit Nadeln und Schnee modellieren und von oben freigestellt rendern"""
    s = reset(); rs = random.Random(2); V, F, C = [], [], []
    def needle(p, d, L, w, col):
        d = Vector(d).normalized(); n = d.cross(Vector((0, 0, 1))).normalized() * w; i = len(V); V.extend([p - n, p + n, p + d * L]); F.append((i, i + 1, i + 2)); C.extend([col] * 3)
    twigs = [((0, 0), (0, 1), 1.0, 0)]
    for k in range(30):
        t = .06 + .90 * k / 30; sd = 1 if k % 2 else -1; L = (.50 * (1 - t) ** .75 + .07) * rs.uniform(.8, 1.1); a = math.radians(rs.uniform(46, 60)); twigs.append(((0, t), (sd * math.sin(a), math.cos(a)), L, 1))
        if L > .16:
            for j in range(int(L / .055)):
                u = (j + 1) * .055; b = a + math.radians(38) * (1 if j % 2 else -1); q = (sd * math.sin(a) * u, t + math.cos(a) * u); twigs.append((q, (sd * math.sin(b), math.cos(b)), min(.11, (L - u) * .8 + .03) * rs.uniform(.7, 1.1), 2))
    tubes = []; blobs = []
    for (p, d, L, lv) in twigs:
        d = Vector((*d, 0)); z0 = -.02 * lv; n = max(3, int(L / .05)); pts = [Vector((p[0], p[1], z0)) + d * L * i / (n - 1) + Vector((0, 0, -.12 * L * (i / (n - 1)) ** 2)) for i in range(n)]
        tubes.append(tube(pts, [(.011, .0055, .003)[lv] * (1 - .7 * i / (n - 1)) for i in range(n)], 6))
        side = Vector((d.y, -d.x, 0))
        for i in range(int(L / .0030)):
            t = i * .0030 / L; c = pts[0] + d * L * t + Vector((0, 0, -.12 * L * t * t)); sd = rs.choice((-1, 1)); up = rs.uniform(-.5, .7); g = rs.uniform(.6, 1.25); col = (.055 * g, .135 * g, .065 * g) if rs.random() > .12 else (.13 * g, .17 * g, .06 * g)
            needle(c, side * sd + d * rs.uniform(.5, 1.0) + Vector((0, 0, up)), rs.uniform(.024, .038), .0016, col)
        if lv < 2 or rs.random() < .4:
            for i in range(int(L / .028)):
                if rs.random() < .40: t = rs.random(); c = pts[0] + d * L * t; r = rs.uniform(.010, .028) * (1.25 if lv == 0 else 1); blobs.append(ball((c.x + rs.uniform(-.012, .012), c.y + rs.uniform(-.012, .012), c.z + .012), r, (1, 1, .6), 2))
    o = mesh('nd', V, F); a = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.hstack([np.array(C), np.ones((len(C), 1))]).astype(np.float32).ravel())
    m = bpy.data.materials.new('n'); m.use_nodes = True; nt = m.node_tree; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'Col'; nt.links.new(at.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); setmat(o, m)
    setmat(join(tubes), pbr('bark', color=(.10, .06, .04), rough=.9)); b = join(blobs); remesh(b, .006, 2); P = co(b); disp(b, .004 * fbm(P * 40, 3)); setmat(b, pbr('snow', color=(.86, .90, .97), rough=.6))
    c = link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))); c.data.type = 'ORTHO'; c.data.ortho_scale = 1.08; c.location = (0, .52, 5); s.camera = c
    l = bpy.data.lights.new('k', 'SUN'); l.energy = 1.6; l.angle = .6; lo = link(bpy.data.objects.new('k', l)); lo.rotation_euler = (.35, .35, 0); s.world.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); s.world.node_tree.nodes['Background'].inputs[1].default_value = .75
    s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = 1024; s.cycles.samples = 48; s.cycles.use_denoising = True; s.render.image_settings.color_mode = 'RGBA'; s.render.filepath = PREV + '/branch.png'; bpy.ops.render.render(write_still=True)
    from PIL import Image, ImageFilter
    im = Image.open(PREV + '/branch.png').convert('RGBA'); a = np.asarray(im).astype(float); al = a[:, :, 3:] / 255
    # Farbe über den Rand hinaus fortsetzen (keine hellen Säume)
    rgb, w = a[:, :, :3] * al, al
    for r in (2, 6, 18, 60):
        B = np.stack([np.asarray(Image.fromarray((np.clip(q, 0, 255)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))) for q in (rgb[..., 0], rgb[..., 1], rgb[..., 2])], -1).astype(float); bw = np.asarray(Image.fromarray((w[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(float)[..., None] / 255
        m = (w < .5) & (bw > .02); fill = B / np.maximum(bw, .02); rgb = np.where(m, fill, rgb); w = np.where(m, 1, w)
    out = np.dstack([np.where(al > .5, a[:, :, :3], rgb), np.clip(al[..., 0] * 1.25, 0, 1) * 255]).clip(0, 255).astype(np.uint8); Image.fromarray(out, 'RGBA').save(f'{WEB}/tex/ast.webp', quality=84, method=6)

def tree(name, H, R, whorls, seed, sparse=0):
    rs = random.Random(seed); V, F, U, N = [], [], [], []
    def card(z, a, L, droop, w, roll):
        d = Vector((math.cos(a), math.sin(a), 0)); s_ = Vector((-math.sin(a), math.cos(a), 0)); base = len(V); up = Vector((0, 0, 1))
        for i in range(3):
            t = i / 2; c = d * (L * t + .03) + up * (z + L * (.10 * t - droop * t ** 1.6))
            for k in (-1, 0, 1):
                off = (s_ * math.cos(roll) + up * math.sin(roll)) * k * w * L * .5; sag = up * (-.16 * L * abs(k) * (1 - abs(math.sin(roll)))) * (.4 + .6 * t); q = c + off + sag; V.append(q); U.append((.5 + k * .47, .02 + t * .96)); N.append((d * .75 * t + s_ * k * .35 + up * .75).normalized())
        for i in range(2):
            for k in range(2): q = base + i * 3 + k; F.append((q, q + 1, q + 4, q + 3))
    for w in range(whorls):
        t = w / (whorls - 1); z = H * (.09 + .86 * t ** .92); L = R * ((1 - t) ** .80 * .93 + .11); n = max(4, int(7 - 3 * t)); a0 = rs.uniform(0, TAU)
        for k in range(n):
            if rs.random() < sparse: continue
            a = a0 + k / n * TAU + rs.uniform(-.25, .25); l = L * rs.uniform(.78, 1.12); card(z + rs.uniform(-.12, .12), a, l, .30 + .28 * (1 - t) + rs.uniform(-.05, .08), 1.05, 0)
            if k % 2 == 0: card(z - .12, a + .3, l * .85, .42 + .2 * (1 - t), .75, math.pi / 2 * .9)
    for k in range(3): V0 = len(V); a = k / 3 * math.pi; s_ = Vector((math.cos(a), math.sin(a), 0)); L = H * .13; [(V.append(s_ * q * L * .28 + Vector((0, 0, H * .90 + L * r))), U.append((.5 + q * .47, .02 + r * .96)), N.append(Vector((s_.x * q, s_.y * q, .8)).normalized())) for r in (0, 1) for q in (-1, 1)]; F.append((V0, V0 + 1, V0 + 3, V0 + 2))
    o = mesh(name, V, F); uvl = o.data.uv_layers.new(name='UVMap')
    for p in o.data.polygons:
        for li in p.loop_indices: uvl.data[li].uv = U[o.data.loops[li].vertex_index]
    smooth(o); o.data.normals_split_custom_set_from_vertices([tuple(n) for n in N]); tag(o, 'ast')
    n = 9; tr = tube([(.03 * math.sin(i * 1.3), .03 * math.cos(i * 1.7), H * .97 * i / (n - 1) - .3) for i in range(n)], [.17 * R / 2.4 * (1 - i / (n - 1)) ** .8 + .012 for i in range(n)], 6, name + '_st'); uv(tr); tag(tr, 'rinde'); smooth(tr); return [o, tr]

# ---------- Holz/Stein-Muster ----------
def wood_col(P, plank, axis=2, seed=0, base=(.30, .19, .12)):
    """axis: Richtung quer zu den Brettern"""
    u = P[:, axis] / plank; k = np.floor(u); f = u - k; tone = np.sin(k * 12.9 + seed) * .5 + .5; al = P[:, 0] + P[:, 1] if axis == 2 else P[:, 2]
    g = fbm(np.c_[al * 1.1, u * 7, k * 3.1 + seed], 4) * .5 + .5; c = mix(np.array(base) * .62, np.array(base) * 1.35, g * .65 + tone * .35); c = mix(c, [.33, .32, .31], sst(.45, .8, fbm(P * .7 + seed, 3) * .5 + .5) * .5); gap = 1 - sst(0, .07, f) * sst(1, .93, f); return mix(c, [.03, .02, .015], gap), gap
def stone_col(P, sz=.42):
    q = np.c_[P[:, 0] + P[:, 1], P[:, 2] * 1.5] / sz; ce = np.floor(q); best = np.full(len(P), 9.); sec = best.copy(); idd = np.zeros(len(P))
    for i in (-1, 0, 1):
        for j in (-1, 0, 1): g = ce + (i, j); r = np.abs(np.sin(g @ [127.1, 311.7]) * 43758.5) % 1; r2 = np.abs(np.sin(g @ [269.5, 183.3]) * 43758.5) % 1; d = np.hypot(g[:, 0] + .15 + .7 * r - q[:, 0], g[:, 1] + .15 + .7 * r2 - q[:, 1]); n = d < best; sec = np.where(n, best, np.minimum(sec, d)); idd = np.where(n, r, idd); best = np.minimum(best, d)
    j = sst(.02, .14, sec - best); c = mix([.24, .24, .25], [.52, .50, .47], idd * .6 + .4 * (fbm(P * 7, 3) * .5 + .5)); return mix([.14, .135, .13], c, j), j

def hut():
    """Talstation: Front = Blender +y (Spiel -z). 14 x 8, Wand 4.4"""
    walls = []; T = .22
    def wall(x0, x1, y0, y1, z0, z1): return box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), .012, 1)
    W = 7; D = 4
    st = [wall(-W, -.75, D - .35, D + .05, -.8, 1.0), wall(1.05, W, D - .35, D + .05, -.8, 1.0), wall(-W, W, -D - .05, -D + .3, -.8, 1.0), wall(-W - .05, -W + .3, -D, D, -.8, 1.0), wall(W - .3, W + .05, -D, D, -.8, 1.0)]
    for x in (-6.6, 6.6): st.append(box((x, D + .25, .2), (.7, .7, 2.0), .06, 2))
    stone = join(st, 'stone')
    wins = [(-5, 2.1), (-2.7, 2.1), (3.2, 2.1), (5.4, 2.1)]; w = [wall(-W, W, D - .2, D, 3.05, 4.6)]
    xs = [-W, -5.7, -4.3, -3.4, -2.0, -.75]; w += [wall(-W, -5.7, D - .2, D, 1, 3.05), wall(-4.3, -3.4, D - .2, D, 1, 3.05), wall(-2.0, -.75, D - .2, D, 1, 3.05), wall(1.05, 2.5, D - .2, D, 1, 3.05), wall(3.9, 4.7, D - .2, D, 1, 3.05), wall(6.1, W, D - .2, D, 1, 3.05)]
    for x, z in wins: w.append(wall(x - .7, x + .7, D - .2, D, 1.0, 1.45))
    w += [wall(-W, W, -D, -D + .2, 1, 4.6), wall(-W, -W + .2, -D, D, 1, 4.6), wall(W - .2, W, -D, D, 1, 4.6)]
    for sx in (-1, 1):   # Giebel
        g = mesh('g', [(sx * W, -D, 4.6), (sx * W, D, 4.6), (sx * W, 0, 7.1), (sx * (W - .2), -D, 4.6), (sx * (W - .2), D, 4.6), (sx * (W - .2), 0, 7.1)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]); w.append(g)
    wood = join(w, 'wood'); trim = []
    for x, z in wins:
        for (dx, dz, sx, sz) in ((0, .83, 1.7, .14), (0, -.83, 1.8, .16), (-.77, 0, .14, 1.7), (.77, 0, .14, 1.7), (0, 0, .06, 1.6), (0, .1, 1.4, .06)): trim.append(box((x + dx, D + .03, z + .15 + dz), (sx, .12, sz), .012, 1))
        for s in (-1, 1): sh = box((0, 0, 0), (.62, .06, 1.62), .012, 1); ang = .0 if (x, s) != (3.2, 1) else .5; move(sh, (x + s * 1.18, D + .06 + abs(ang) * .3, z + .15), (0, ang * .35, -ang)); trim.append(sh)
    for (dx, dz, sx, sz) in ((.15, 2.95, 2.2, .2), (-.85, 1.4, .2, 3.0), (1.15, 1.4, .2, 3.0)): trim.append(box((dx, D + .05, dz), (sx, .2, sz), .02, 1))
    dr = box((0, 0, 0), (1.7, .09, 2.75), .015, 1); move(dr, (1.05 + .55, D + .75, 1.35), (0, 0, 1.12)); trim.append(dr)
    for x in (-6.9, -2.3, 2.3, 6.9): trim.append(box((x, D + .55, 4.35), (.20, 1.5, .22), .02, 1))
    for x in (-6.9, 6.9): trim.append(box((x, D + .15, 2.8), (.2, .2, 3.4), .02, 1))
    trim.append(box((0, D + 1.2, 4.42), (15.6, .2, .24), .02, 1)); trim.append(box((.15, D + .16, 3.5), (3.5, .08, .62), .02, 1))
    trim += [box((-4.4, D + .55, .48), (1.9, .42, .07), .015, 1), box((-5.1, D + .55, .2), (.08, .38, .5), .01, 1), box((-3.7, D + .55, .2), (.08, .38, .5), .01, 1)]
    trim = join(trim, 'trim')
    sl = math.atan2(2.5, 4); rf = []
    for s in (-1, 1): r = box((0, 0, 0), (16, 6.35, .16), .02, 1); move(r, (0, s * 2.62, 5.62 + .02), (-s * sl, 0, 0)); rf.append(r)
    roof = join(rf, 'roof'); sn = []
    for s in (-1, 1): r = box((0, 0, 0), (16.1, 6.4, .55), .16, 3); move(r, (0, s * 2.54, 6.10), (-s * sl, 0, 0)); sn.append(r)
    snow = join(sn, 'rsnow'); ice = []; rs = random.Random(3)
    for k in range(52): x = rs.uniform(-7.8, 7.8); ice.append(cone((x, 5.42 + rs.uniform(-.05, .05), 3.78), (0, 0, -1), rs.uniform(.2, .95), rs.uniform(.025, .055), 0, 6))
    ice = join(ice, 'ice'); mod(ice, 'TRIANGULATE'); smooth(ice); tag(ice, 'eis')
    sign = text('TALSTATION', .46, (.15, D + .21, 3.48), (math.pi / 2, 0, math.pi), .015); sign.name = 'sign'
    L, H = [], []
    for o in (stone, wood, trim, roof):
        mod(o, 'TRIANGULATE'); h = dup(o, o.name + 'h'); cut_edges(h, .075); P = co(h); N = nrm(h)
        if o is stone: c, j = stone_col(P); disp(h, .05 * j - .02 + .012 * fbm(P * 8, 3)); c = mix(c, SNOW, sst(.55, .85, fbm(P * 3, 3) * .5 + .5) * sst(.7, -.2, P[:, 2]) * .9); r = .85
        elif o is wood: c, g = wood_col(P, .19); c = mix(c, [.05, .035, .03], sst(1.3, 1.0, P[:, 2]) * .5); r = .75
        elif o is trim:
            c, g = wood_col(P, .21, 0, 5, (.20, .12, .075)); sh = (np.abs(P[:, 2] - 2.25) < .85) & (P[:, 1] > D + .03) & (np.abs(P[:, 1] - D - .06) < .5) & (np.min([np.abs(np.abs(P[:, 0] - x) - 1.18) for x, _ in wins], axis=0) < .34); red = mix([.36, .05, .045], [.50, .09, .07], fbm(P * 5, 3) * .5 + .5); c[sh] = red[sh]
            sb = (np.abs(P[:, 2] - 3.5) < .33) & (P[:, 1] > D + .11) & (np.abs(P[:, 0] - .15) < 1.8); c[sb] = [.75, .71, .60]
            dd = (P[:, 0] > .9) & (P[:, 0] < 2.3) & (P[:, 1] > D + .1) & (P[:, 2] < 2.8); bl = sst(.45, .6, fbm(np.c_[P[:, 0] * 3, P[:, 1] * 3, P[:, 2] * 1.2] + 6, 4) * .5 + .5) * dd; c = mix(c, [.20, .01, .012], bl * .9); r = .7
        else: c, g = wood_col(P, .3, 0, 9, (.16, .13, .12)); r = .8
        paint(h, c, r); L.append(o); H.append(h)
    h = dup(sign, 'sh'); paint(h, [.12, .05, .04], .6); mod(sign, 'DECIMATE', ratio=.6); L.append(sign); H.append(h)
    remesh(snow, .10, 3); P = co(snow); disp(snow, .10 * fbm(P * .9, 4)); P = co(snow); decimate(snow, 2600); uv(snow); tag(snow, 'schnee')
    win = join([mesh('w', [(x - .7, D - .1, z - .65), (x + .7, D - .1, z - .65), (x + .7, D - .1, z + .95), (x - .7, D - .1, z + .95)], [(3, 2, 1, 0)]) for x, z in wins], 'hut_win'); tag(win, 'fenster')
    dark = join([box((0, 0, 1.9), (13.4, 7.4, 5.2), 0)], 'hut_dark'); bm = bmesh.new(); bm.from_mesh(dark.data); bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(dark.data); bm.free(); tag(dark, 'dunkel')
    return L, H, [snow, ice, win, dark]

def pylon():
    p = [lathe([(.42, -.6), (.42, .25), (.30, .28), (.30, .30)], 20)]
    p.append(lathe([(.27, .28), (.23, 4.5), (.235, 4.5), (.235, 4.62), (.21, 4.62), (.18, 8.9), (.0001, 8.95)], 20)); p.append(box((0, 0, 8.85), (3.1, .22, .26), .03, 1))
    for sx in (-1, 1):
        p.append(tube([(sx * .1, 0, 7.9), (sx * 1.0, 0, 8.72)], .05, 8)); p.append(box((sx * 1.2, 0, 8.72), (.10, 1.9, .16), .02, 1)); 
        for k in range(4): w = lathe([(.0001, -.05), (.15, -.05), (.17, -.04), (.13, 0), (.17, .04), (.15, .05), (.0001, .05)], 16); move(w, (sx * 1.2, -.72 + k * .48, 8.50), (0, math.pi / 2, 0)); p.append(w)
    for k in range(22): p.append(tube([(-.17, -.24 + .003 * k, .8 + k * .36), (-.17, -.36 + .003 * k, .8 + k * .36), (.17, -.36 + .003 * k, .8 + k * .36), (.17, -.24 + .003 * k, .8 + k * .36)], .012, 5))
    a = join(p, 'pylon'); mod(a, 'TRIANGULATE'); h = dup(a, 'pyh'); cut_edges(h, .06); P = co(h); n = fbm(P * 3, 4) * .5 + .5; c = mix([.30, .33, .33], [.45, .47, .46], n); c = mix(c, [.33, .17, .08], sst(.56, .74, fbm(np.c_[P[:, 0] * 4, P[:, 1] * 4, P[:, 2] * .9], 4) * .5 + .5) * .9); c = mix(c, SNOW, sst(.5, .7, fbm(P * 1.5 + 4, 3) * .5 + .5) * (P[:, 1] > .05) * .8); c[P[:, 2] < .27] = [.42, .42, .41]; paint(h, c, .55); smooth(h)
    # Bügel
    q = [box((0, 0, 0), (.10, .14, .12), .02, 1), lathe([(.0001, -.62), (.085, -.60), (.10, -.52), (.10, -.18), (.08, -.10), (.0001, -.08)], 14), tube([(0, 0, -.6), (0, 0, -2.9)], .008, 5), tube([(0, 0, -2.7), (0, 0, -3.42)], .022, 7), tube(spline([(-.36, -.05, -3.36), (-.2, 0, -3.42), (0, 0, -3.43), (.2, 0, -3.42), (.36, -.05, -3.36)], 9), .026, 7)]
    b = join(q, 'buegel'); mod(b, 'TRIANGULATE'); bh = dup(b, 'bh'); cut_edges(bh, .04); P = co(bh); c = mix([.14, .14, .15], [.24, .24, .25], fbm(P * 9, 3) * .5 + .5); c[(P[:, 2] < -3.3)] = [.40, .25, .13]; c[(P[:, 2] < -.05) & (P[:, 2] > -.65)] = [.55, .08, .06]; paint(bh, c, .5); smooth(bh); smooth(b)
    # Lampe, Arm nach +x
    l = [lathe([(.16, -.4), (.16, .06), (.10, .08), (.085, 3), (.065, 7.0), (.0001, 7.05)], 14), tube(spline([(0, 0, 6.6), (.3, 0, 7.02), (1.0, 0, 7.12), (1.75, 0, 7.02)], 12), .035, 8), lathe([(.05, .12), (.10, .10), (.13, .02), (.30, -.10), (.32, -.16), (.29, -.155), (.12, -.02), (.0001, .0)], 20), box((0, -.12, 1.3), (.2, .12, .34), .02, 1)]; move(l[2], (1.9, 0, 6.98)); l.append(tube([(1.7, 0, 7.03), (1.9, 0, 7.08)], .035, 8))
    l = join(l, 'lampe'); mod(l, 'TRIANGULATE'); lh = dup(l, 'lh'); cut_edges(lh, .05); P = co(lh); c = mix([.10, .12, .12], [.18, .20, .20], fbm(P * 5, 4) * .5 + .5); c = mix(c, [.30, .15, .07], sst(.6, .75, fbm(P * 4 + 8, 4) * .5 + .5) * .8); paint(lh, c, .5); smooth(lh); smooth(l)
    bulb = lathe([(.0001, .0), (.10, -.03), (.12, -.10), (.08, -.17), (.0001, -.20)], 12, name='birne'); move(bulb, (1.9, 0, 6.98)); tag(bulb, 'birne'); smooth(bulb)
    # Notschalter, Knopf nach -y (Spiel +z)... Spiel dreht um 180°
    s_ = [lathe([(.16, -.3), (.16, .03), (.055, .05), (.05, 1.3), (.0001, 1.3)], 14), box((0, 0, 1.58), (.56, .26, .62), .035, 2), box((0, -.135, 1.58), (.44, .03, .5), .012, 1), box((0, .0, 1.93), (.66, .40, .05), .015, 1), lathe([(.16, 0), (.17, .02), (.15, .05), (.0001, .05)], 24, '-Y'), tube(spline([(.1, .05, 1.3), (.16, .1, .8), (.12, .08, .3), (.2, .1, -.1)], 16), .02, 7)]; move(s_[4], (0, -.14, 1.55))
    s_ = join(s_, 'schalter'); mod(s_, 'TRIANGULATE'); t = text('NOT-AUS', .095, (0, -.153, 1.78), (math.pi / 2, 0, 0), .003); mod(t, 'DECIMATE', ratio=.5); sh = dup(s_, 'ssh'); cut_edges(sh, .02); P = co(sh); c = mix([.72, .47, .03], [.86, .60, .06], fbm(P * 6, 3) * .5 + .5); c[P[:, 2] < 1.27] = [.32, .33, .34]; st = (np.sin((P[:, 0] + P[:, 2]) * 34) > 0) & (np.abs(P[:, 2] - 1.36) < .06) & (P[:, 1] < -.1); c[st] = [.04, .04, .04]; c = mix(c, [.25, .02, .02], sst(.6, .72, fbm(P * 5 + 3, 4) * .5 + .5) * .85); paint(sh, c, .5); smooth(sh)
    th = dup(t, 'th'); paint(th, [.03, .03, .03], .6); s_ = join([t, s_], 'schalter'); sh = join([th, sh], 'ssh')
    kn = lathe([(.05, .03), (.05, .08), (.115, .085), (.125, .11), (.10, .145), (.0001, .16)], 24, '-Y', 'knopf'); move(kn, (0, -.14, 1.55)); tag(kn, 'knopf'); smooth(kn)
    return [a, b, l, s_], [h, bh, lh, sh], [bulb, kn]

def groomer():
    """vorn = -y (Spiel +z)"""
    P_ = []; add = P_.append
    for s in (-1, 1):
        # Ketten: ovale Bahn mit Stegen
        path = []; n = 64
        for i in range(n):
            t = i / n * TAU; y = math.cos(t); z = math.sin(t); path.append((2.55 * np.sign(y) * abs(y) ** .45, .52 + .46 * np.sign(z) * abs(z) ** .75))
        path = np.array(path); v, f = [], []
        for (y, z) in path:
            ny, nz = y / 2.55, (z - .52) / .46; l = math.hypot(ny, nz) + 1e-6
            for (x, o) in ((-.42, 0), (.42, 0), (.42, -.05), (-.42, -.05)): v.append((s * 1.32 + x, y + ny / l * o, z + nz / l * o))
        for i in range(n):
            for k in range(4): a, b = i * 4 + k, i * 4 + (k + 1) % 4; c = (i + 1) % n * 4; f.append((a, b, c + (k + 1) % 4, c + k))
        add(mesh('tr', v, f))
        L_ = np.cumsum(np.r_[0, np.hypot(*np.diff(np.vstack([path, path[:1]]), axis=0).T)]); m = 42
        for k in range(m):
            d = L_[-1] * k / m; i = min(int(np.searchsorted(L_, d, 'right') - 1), n - 1); a, b = path[i], path[(i + 1) % n]; u = (d - L_[i]) / max(1e-6, L_[i + 1] - L_[i]); q = a + (b - a) * u; an = math.atan2(b[1] - a[1], b[0] - a[0]); c = box((0, 0, 0), (.94, .05, .10), .008, 1); move(c, (s * 1.32, q[0] + math.sin(an) * .03, q[1] - math.cos(an) * .03), (an, 0, 0)); add(c)
        for k in range(5): w = lathe([(.0001, -.22), (.12, -.22), (.32, -.18), (.36, -.18), (.36, .18), (.32, .18), (.12, .22), (.0001, .22)], 20); move(w, (s * 1.32, -1.85 + k * .92, .50), (0, math.pi / 2, 0)); add(w)
    add(box((0, .1, .95), (1.75, 4.6, .6), .08, 2)); add(box((0, 1.35, 1.52), (2.5, 2.1, .75), .14, 3)); add(box((0, 1.5, 1.95), (1.9, 1.5, .22), .08, 2))
    for k in range(7): add(box((0, .85 + k * .2, 2.08), (1.5, .09, .05), .01, 1))
    # Kabine
    v = [(-1.02, .35, 1.25), (1.02, .35, 1.25), (1.02, -1.75, 1.25), (-1.02, -1.75, 1.25), (-1.05, .30, 1.95), (1.05, .30, 1.95), (1.05, -1.95, 1.75), (-1.05, -1.95, 1.75), (-.90, .10, 2.95), (.90, .10, 2.95), (.88, -1.30, 2.98), (-.88, -1.30, 2.98)]
    cab = mesh('cab', v, [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 9, 8), (5, 6, 10, 9), (6, 7, 11, 10), (7, 4, 8, 11), (8, 9, 10, 11)]); mod(cab, 'BEVEL', width=.09, segments=3); add(cab)
    add(box((0, -.6, 3.03), (1.95, 1.75, .10), .04, 2)); add(box((0, -1.35, 3.17), (1.8, .12, .16), .03, 1)); add(tube([(-.9, .35, 3.0), (-.9, .55, 2.0), (-.9, .75, 1.9)], .045, 8)); add(tube([(.9, .35, 3.0), (.9, .55, 2.0), (.9, .75, 1.9)], .045, 8)); add(tube([(-.9, .35, 3.0), (.9, .35, 3.0)], .045, 8)); add(lathe([(.07, 0), (.08, .02), (.08, .75), (.06, .78)], 12)); move(P_[-1], (.75, .9, 2.0))
    for s in (-1, 1): add(tube([(s * 1.0, -1.7, 2.3), (s * 1.35, -1.95, 2.35)], .02, 6)); add(box((s * 1.38, -1.97, 2.35), (.2, .05, .34), .02, 1))
    # Schild: 3-teilig
    for (x, w, a) in ((0, 2.4, 0), (-1.82, 1.35, .38), (1.82, 1.35, -.38)):
        v, f = [], []; m = 9
        for i in range(m): t = i / (m - 1); z = .12 + t * 1.15; y = -.22 * math.sin(t * math.pi) + .0; v += [(-w / 2, y, z), (w / 2, y, z)]
        for i in range(m - 1): f.append((i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2))
        b = mesh('bl', v, f); mod(b, 'SOLIDIFY', thickness=.07); move(b, (x, -3.25 - abs(a) * .66, 0), (0, 0, a)); add(b)
    for s in (-1, 1): add(tube([(s * .6, -2.3, .85), (s * .65, -3.2, .6)], .09, 8)); add(tube([(s * .5, -2.2, 1.2), (s * .55, -3.2, 1.0)], .045, 8))
    # Fräse
    add(box((0, 3.05, .85), (4.0, .75, .12), .04, 1)); add(lathe([(.16, -1.95), (.22, -1.95), (.22, 1.95), (.16, 1.95)], 14)); move(P_[-1], (0, 3.05, .45), (0, math.pi / 2, 0)); add(box((0, 3.65, .28), (4.1, .7, .05), .015, 1))
    for s in (-1, 1): add(tube([(s * .6, 2.3, .95), (s * .7, 3.0, .85)], .08, 8))
    door = box((0, 0, 0), (.07, 1.15, 1.55), .03, 1); move(door, (1.32, -.02, 2.08), (0, -.10, -1.0)); add(door)
    a = join(P_, 'bully'); bmesh_fix(a); mod(a, 'TRIANGULATE'); h = dup(a, 'bh'); cut_edges(h, .055); P = co(h); x, y, z = P.T; n = fbm(P * 2.2, 4) * .5 + .5
    c = mix([.55, .045, .035], [.70, .08, .055], n); trk = (np.abs(x) > .88) & (z < 1.06) & (np.abs(y) < 2.75); c[trk] = mix([.05, .05, .055], [.22, .22, .23], n)[trk]; bl = (y < -2.75); c[bl] = mix([.42, .42, .40], [.62, .62, .60], n)[bl]; fr = (y > 2.45); c[fr] = [.10, .10, .11]; ch = (z < 1.24) & (np.abs(x) < .89) & (np.abs(y) < 2.5); c[ch] = [.09, .09, .10]; gr = (z > 2.05) & (y > .5); c[gr] = [.07, .07, .075]
    g1 = (z > 1.98) & (z < 2.86) & (y < .22) & (y > -2.1) & (np.abs(x) < 1.12); post = (np.abs(y + .62) < .07) & (np.abs(x) > .85) | (np.abs(x) > .80) & (y < -1.25 - (z - 2) * -.0) & (np.abs(x) < .93) & False; gl = g1 & ~post; c[gl] = [.035, .05, .065]; c[(z > 2.98)] = [.75, .75, .74]
    st = (np.abs(z - 1.52) < .05) & (y > .2) & (y < 2.5); c[st] = [.85, .85, .84]; sn = sst(.55, .72, fbm(P * 1.6 + 7, 4) * .5 + .5) * np.clip(nrm(h)[:, 2], 0, 1); c = mix(c, SNOW, sn); c = mix(c, [.62, .64, .67], sst(.6, .8, fbm(P * 5, 3) * .5 + .5) * sst(1.6, .3, z) * .5)
    bld = sst(.50, .66, fbm(np.c_[x * 2.5, y * 2.5, z * 1.4] + 11, 4) * .5 + .5) * (gl | ((x > .8) & (y > -1.6) & (y < .9) & (z > .9))); c = mix(c, [.22, .008, .01], bld * .92); r = np.where(gl, .06, .42) + sn * .4; paint(h, c, r)
    li = []
    for x in (-.72, -.42, .42, .72): li.append(ball((x, -1.42, 3.17), .065, (1, .5, 1), 2))
    for s in (-1, 1): li.append(ball((s * .75, -1.86, 1.5), .10, (1, .5, 1), 2))
    li = join(li, 'bully_licht'); tag(li, 'licht'); smooth(li); return a, h, li
def bmesh_fix(o): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()

def rocks():
    L, H = [], []
    for k in range(4):
        rs = random.Random(k + 40); parts = [ball((rs.uniform(-.5, .5), rs.uniform(-.5, .5), rs.uniform(-.1, .4)), rs.uniform(.5, .95), (rs.uniform(.8, 1.3), rs.uniform(.8, 1.2), rs.uniform(.7, 1.3)), 4) for _ in range(4)]; o = join(parts); remesh(o, .035, 1); P = co(o)
        for _ in range(16):   # Bruchflächen
            d = Vector((rs.gauss(0, 1), rs.gauss(0, 1), rs.gauss(0, .8))).normalized(); q = P @ np.array(d); m = rs.uniform(.62, .85) * q.max(); P = P - np.outer(np.maximum(q - m, 0) * .92, d)
        setco(o, P); disp(o, .06 * ridge(P * 1.8 + k, 5) + .02 * fbm(P * 9, 3)); P = co(o); N = nrm(o); n = fbm(P * 3 + k, 5) * .5 + .5; c = mix([.17, .165, .16], [.40, .385, .36], n); c = mix(c, [.08, .08, .08], sst(.7, .9, ridge(P * 3, 3)) * .6); c = mix(c, [.30, .27, .14], sst(.62, .75, fbm(P * 5 + 3, 3) * .5 + .5) * .5); s = sst(.45, .72, N[:, 2] + .25 * fbm(P * 4, 3)); disp(o, .07 * s); c = mix(c, SNOW, s); paint(o, c, .8 - .2 * s); l = dup(o, f'fels_{k}'); mod(l, 'SMOOTH', iterations=6); decimate(l, 420); L.append(l); H.append(o)
    return L, H

if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'baum':
        branch_texture(); reset(); T = tree('tanne_0', 9, 2.3, 18, 1) + tree('tanne_1', 11, 2.2, 21, 2) + tree('tanne_2', 6.5, 1.9, 14, 3, .10); 
        export(T, f'{WEB}/models/baeume.glb')
        m = bpy.data.materials.new('a'); m.use_nodes = True; nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{WEB}/tex/ast.webp'); nt.links.new(t.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); nt.links.new(t.outputs[1], nt.nodes['Principled BSDF'].inputs['Alpha']); nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; bk = pbr('b', color=(.10, .07, .05))
        for i, o in enumerate(T): o.data.materials[0] = m if i % 2 == 0 else bk; o.location = ((i // 2) * 5.0 - 5, 0, 0)
        shot('tree', (3, -19, 5), (0, 0, 4.6), 42, (900, 700), 24)
    if w == 'hut':
        reset(); L, H, X = hut(); O = atlas(L, H, 'hut', 2048, gap=2, ext=.10, ao_dist=1.5); export(O + X, f'{WEB}/models/station.glb')
        for o in O: o.data.materials[0] = pbr('h', 'hut')
        for o, c in zip(X, ((.85, .9, 1), (.6, .75, .9), (1, .6, .2), (.004, .004, .004))): o.data.materials[0] = pbr(o.name, color=c)
        shot('hut', (7, 21, 5), (0, 0, 2.8), 45, (1000, 650), 24)
    if w == 'lift':
        reset(); L, H, X = pylon(); O = atlas(L, H, 'lift', 2048, gap=.6, ext=.03, ao_dist=.4); 
        for o in O: sel(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
        export(O + X, f'{WEB}/models/lift.glb')
        for i, o in enumerate(O): o.data.materials[0] = pbr('l', 'lift', metal=.3); o.location = ((0, 0, 0), (2.6, 0, 5), (3.6, 0, 0), (7, 0, 0))[i]
        X[0].location = (3.6, 0, 0); X[1].location = (7, 0, 0); X[1].data.materials[0] = pbr('k', color=(.8, .02, .02)); shot('lift', (5, -17, 5), (3.4, 0, 4.3), 45, (900, 800), 16); shot('switch', (7.5, -2.6, 1.9), (7, 0, 1.4), 45, (500, 600), 16)
    if w == 'bully':
        reset(); a, h, li = groomer(); O = atlas([a], [h], 'bully', 2048, ext=.03, ao_dist=.6)
        for o in O: sel(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
        L, H = rocks(); R = atlas(L, H, 'fels', 1024, ext=.12, ao_dist=.6); export(O + [li] + R, f'{WEB}/models/bully.glb')
        O[0].data.materials[0] = pbr('b', 'bully', coat=.4); li.data.materials[0] = pbr('l', color=(1, .9, .6)); 
        for i, o in enumerate(R): o.data.materials[0] = pbr('f', 'fels'); o.location = (-4 + i * 2.6, 6, .3)
        shot('bully', (6.5, -8.5, 4), (0, 0, 1.4), 42, (1000, 700), 24)
