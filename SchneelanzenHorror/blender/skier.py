"""Skifahrer: Kleidung mit Falten, Skelett, Aufbläh-Morph, abgetrennte Gliedmaßen, Ski."""
from common import *
import random
random.seed(9)
# Ruhepose: Arme 40° abgespreizt. Blender: z hoch, vorn = -y, links (+x)
SH, EL, HA = (.185, .01, 1.46), (.385, .02, 1.24), (.555, -.02, 1.035)
HI, KN, AN = (.095, 0, .92), (.115, -.015, .50), (.125, .015, .10)
def mir(p): return (-p[0], p[1], p[2])
def folds(P, joints, amp=.012):
    """Knautschfalten um Gelenke, quer zur Gliedmaße"""
    d = np.zeros(len(P))
    for (c, ax, r) in joints:
        q = P - np.array(c); ax = np.array(ax, float); ax /= np.linalg.norm(ax); t = q @ ax; dist = np.linalg.norm(q, axis=1)
        w = np.exp(-(dist / r) ** 2); d += w * np.sin(t * 95 + 3.2 * fbm(P * 9, 2)) * (.6 + .6 * fbm(P * 13 + 4, 2))
    return amp * d
def limb(p, q): return np.array(q) - np.array(p)

def build():
    mats = {}; pieces = []
    def piece(name, parts, vox, sm, tris, fd, col, rough, mat):
        o = join(parts); remesh(o, vox, sm); P = co(o); disp(o, fd(P)); P = co(o); c, r = col(P), rough
        paint(o, c, r(P) if callable(r) else r); l = dup(o, name); mod(l, 'SMOOTH', factor=.4, iterations=3); decimate(l, tris); tag(l, mat); pieces.append((l, o))
    both = lambda f: [f(1), f(-1)]
    S = lambda p, s: (p[0] * s, p[1], p[2])
    # Jacke
    J = [caps((0, .0, 1.02), (0, .0, 1.38), .165, .175), ball((0, .015, 1.40), .185, (1.05, .72, .62)), ball((0, -.02, 1.27), .175, (1.0, .80, 1.0))]
    move(J[0], sc=(1.08, .80, 1)); J.append(lathe([(.10, 1.44), (.118, 1.50), (.112, 1.575), (.098, 1.59), (.085, 1.57), (.08, 1.46), (.10, 1.44)], 40)); J.append(move(lathe([(.150, .84), (.186, .85), (.190, .90), (.182, 1.03), (.15, 1.05), (.150, .84)], 48), sc=(1.05, .84, 1)))
    J.append(move(ball((0, 0, 0), .10, (1.15, .55, .8)), (0, .095, 1.49)))   # Kapuze
    for s in (1, -1):
        J += [ball(S((.165, .01, 1.455), s), .088), caps(S(SH, s), S(EL, s), .078, .064), caps(S(EL, s), S(HA, s), .062, .052), caps(S((.505, -.01, 1.095), s), S(HA, s), .060, .058)]
    jt = []
    for s in (1, -1): jt += [(S(EL, s), limb(S(SH, s), S(HA, s)), .10), (S((.20, 0, 1.40), s), limb(S(SH, s), S(EL, s)), .10), (S((.50, 0, 1.10), s), limb(S(EL, s), S(HA, s)), .07)]
    jt.append(((0, 0, 1.06), (0, 0, 1), .16))
    def jf(P):
        x, y, z = P.T; tor = sst(.20, .15, np.abs(x)) * sst(.86, .92, z); q = np.abs(((z - .95) % .105) - .0525); quilt = (.009 * sst(0, .03, .0525 - np.abs(q - .0)) - .004) * tor
        arm = np.abs(x) > .2; t = (np.abs(x) - .2) / .37; qa = .006 * np.abs(np.sin(t * math.pi * 6)) * arm * sst(1.02, .9, t)
        zp = -.010 * np.exp(-((np.abs(x) - .014) / .004) ** 2) * (y < -.05) * (z < 1.55); pk = 0
        for sx in (1, -1): pk = pk - .008 * np.exp(-(np.abs((x * sx - .10) * .8 + (z - 1.05) * .5) / .005) ** 2) * (y < -.05) * (np.abs(z - 1.05) < .06)
        return folds(P, jt, .0075) + quilt + qa + zp + pk + .004 * fbm(P * 11, 3) + .0015 * fbm(P * 45, 2)
    def jc(P):
        x, y, z = P.T; n = fbm(P * 8, 4) * .5 + .5; c = mix([.80, .80, .80], [1, 1, 1], n); yo = sst(1.385, 1.395, z - np.abs(x) * .12) * (np.abs(x) < .3); c = mix(c, [.30, .30, .32], yo * .9)
        c = mix(c, [.12, .12, .13], (np.abs(x) < .011) * (y < -.05) * 1.0); c = mix(c, [.95, .97, 1], sst(.65, .85, fbm(P * 14 + 9, 4) * .5 + .5) * sst(1.2, .85, z) * .7); return c
    piece('jacket', J, .0062, 2, 3600, jf, jc, lambda P: .55 + .15 * fbm(P * 20, 3), 'jacket')
    # Hose
    H = [move(caps((-.05, 0, .93), (.05, 0, .93), .145), sc=(1.02, .84, 1), loc=(0, 0, 0))]
    for s in (1, -1): H += [caps(S(HI, s), S(KN, s), .104, .080), caps(S(KN, s), S((.123, .01, .19), s), .079, .082), caps((.125 * s, .012, .20), (.125 * s, .012, .17), .086, .093)]
    jl = []
    for s in (1, -1): jl += [(S(KN, s), (0, 0, 1), .13), (S((.10, 0, .84), s), (0, .3, 1), .10), (S((.12, 0, .20), s), (0, 0, 1), .09)]
    def pc(P): n = fbm(P * 9, 4) * .5 + .5; c = mix([.75, .75, .75], [1.0, 1.0, 1.0], n); kn = np.exp(-(((P[:, 2] - .50) / .10) ** 2 + ((np.abs(P[:, 0]) - .115) / .06) ** 2)) * (P[:, 1] < 0); c = mix(c, [.45, .45, .47], sst(.3, .5, kn)); c = mix(c, [2.2, 2.3, 2.4], sst(.5, .8, fbm(P * 15 + 2, 4) * .5 + .5) * sst(.45, .15, P[:, 2]) * .6); return np.clip(c, 0, 1)
    piece('pants', H, .0068, 2, 2600, lambda P: folds(P, jl, .0085) + .005 * fbm(P * 8, 3) + .0015 * fbm(P * 45, 2) - .005 * np.exp(-((np.abs(P[:, 0]) - .215) / .004) ** 2), pc, .75, 'pants')
    # Skistiefel
    B = []
    for s in (1, -1):
        x = .125 * s; B += [box((x, -.045, .055), (.098, .30, .085), .03), caps((x, .035, .09), (x, .045, .245), .062, .066), box((x, -.10, .085), (.088, .15, .06), .025), box((x, -.045, .015), (.075, .335, .03), .008)]
        for z in (.10, .15, .20): B.append(box((x + .0, -.022 - (.2 - z) * .35, z + .012), (.128, .05, .016), .005))
        for z in (.10, .15, .20): B.append(box((x + .066 * s, -.01, z + .012), (.018, .06, .022), .005))
    def bc(P): z = P[:, 2]; c = mix([.85, .85, .85], [1, 1, 1], fbm(P * 20, 3) * .5 + .5); c = mix(c, [.5, .5, .5], (z < .03) * 1.0); return c
    piece('boots', B, .0055, 1, 1700, lambda P: .001 * fbm(P * 40, 2), bc, .35, 'boot')
    # Handschuhe
    G = []
    for s in (1, -1):
        d = Vector(limb(S(EL, s), S(HA, s))).normalized(); a = Vector(S(HA, s)); k = Vector((0, -1, 0)); w = d.cross(k)
        G += [caps(a - d * .045, a + d * .02, .052, .046), caps(a + d * .03, a + d * .075, .040, .036)]
        for f in range(4): b0 = a + d * .075 + w * (f - 1.5) * .021; b1 = b0 + d * .035 + k * .012; b2 = b1 + d * .005 + k * .040; G += [caps(b0, b1, .0145, .014), caps(b1, b2, .014, .013)]
        t0 = a + d * .035 + k * .025; G += [caps(t0, t0 + k * .035 + d * .025, .016, .015)]
    piece('gloves', G, .0042, 1, 1500, lambda P: .0016 * ridge(P * 45, 3), lambda P: mix([.7, .7, .7], [1, 1, 1], fbm(P * 25, 3) * .5 + .5), .6, 'boot')
    # Kopf
    F = [ball((0, -.005, 1.71), .098, (.86, 1.02, 1.18), 4), caps((0, .012, 1.50), (0, .008, 1.64), .056), ball((0, -.045, 1.655), .056, (.92, .85, .75)), caps((0, -.092, 1.725), (0, -.111, 1.694), .008, .0115), ball((0, -.093, 1.6575), .016, (1.35, .5, .34)), ball((0, -.091, 1.648), .016, (1.2, .55, .40)), ball((0, -.078, 1.618), .021, (1, .8, .75)), ball((0, -.060, 1.735), .05, (1.35, .8, .5))]
    for s in (1, -1): F += [ball((.036 * s, -.050, 1.688), .034, (.95, .8, .85)), caps((.070 * s, .0, 1.665), (.022 * s, -.066, 1.622), .017, .018), ball((.0835 * s, .01, 1.70), .023, (.4, .8, 1.2)), ball((.0095 * s, -.101, 1.690), .0075)]
    def fc(P):
        x, y, z = P.T; c = mix([.92, .90, .88], [1, 1, 1], fbm(P * 18, 4) * .5 + .5); ch = np.exp(-(((np.abs(x) - .045) / .025) ** 2 + ((z - 1.685) / .025) ** 2)) * (y < -.05) + np.exp(-((x / .02) ** 2 + ((z - 1.695) / .02) ** 2)) * (y < -.1); c = mix(c, [1.0, .62, .58], np.clip(ch, 0, 1) * .6)
        lip = np.exp(-((x / .026) ** 2 + ((z - 1.651) / .010) ** 2)) * (y < -.095); c = mix(c, [.80, .42, .42], np.clip(lip * 1.4, 0, 1)); c = mix(c, [.30, .12, .12], np.exp(-((x / .024) ** 2 + ((z - 1.6505) / .0022) ** 2)) * (y < -.09)); st = sst(1.665, 1.63, z) * (z > 1.59) * (y < -.02); c = mix(c, [.62, .55, .52], st * .35); return c
    piece('face', F, .0036, 2, 1500, lambda P: .0012 * fbm(P * 30, 3), fc, .5, 'skin')
    # Helm
    Hm = [ball((0, .008, 1.742), .128, (.92, 1.08, .98), 5)]; h = Hm[0]; bm = bmesh.new(); bm.from_mesh(h.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, -.05, 1.752), plane_no=(0, .80, .60), clear_inner=False, clear_outer=False)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co.y < .0 and v.co.z < 1.752) or v.co.z < 1.655], context='VERTS'); bm.to_mesh(h.data); bm.free(); mod(h, 'SOLIDIFY', thickness=.018, offset=-1)
    for s in (1, -1): Hm.append(ball((.098 * s, .012, 1.688), .040, (.45, .9, 1.15)))
    def hf(P): x, y, z = P.T; v = 0; 
    def hd(P):
        x, y, z = P.T; r = np.zeros(len(P))
        for k in (-.045, 0, .045): r -= .007 * np.exp(-((x - k) / .008) ** 4) * np.exp(-((y - .02) / .055) ** 4) * (z > 1.80)
        r -= .004 * np.exp(-((z - 1.775 - .15 * y) / .003) ** 2); return r
    piece('helmet', Hm, .0042, 2, 1500, hd, lambda P: mix(mix([.88, .88, .88], [1, 1, 1], fbm(P * 12, 3) * .5 + .5), [.15, .15, .16], np.exp(-((P[:, 2] - 1.775 - .15 * P[:, 1]) / .004) ** 2)), .3, 'helmet')
    # Brille: Rahmen + Glas
    def arc(r, dr, z0, z1, a0=1.12, th=.010, n=36):
        v, f = [], []
        for i in range(n):
            a = -a0 + 2 * a0 * i / (n - 1); edge = (1 - (abs(a) / a0) ** 6); zc = (z0 + z1) / 2; hh = (z1 - z0) / 2 * (.55 + .45 * edge); nose = .014 * math.exp(-(a / .13) ** 2)
            for (rr, zz) in ((r, zc - hh + nose), (r + dr, zc - hh * .5 + nose * .5), (r + dr * 1.15, zc), (r + dr, zc + hh * .5), (r, zc + hh)): v.append((math.sin(a) * rr * .93, .010 - math.cos(a) * rr * 1.06, zz))
        for i in range(n - 1):
            for k in range(4): q = i * 5 + k; f.append((q, q + 1, q + 6, q + 5))
        o = mesh('arc', v, f); return o
    fr = arc(.108, .010, 1.690, 1.762); mod(fr, 'SOLIDIFY', thickness=.016, offset=1); piece('gframe', [fr, move(lathe([(.121, 1.712), (.125, 1.712), (.125, 1.742), (.121, 1.742), (.121, 1.712)], 48), (0, .008, 0), sc=(.98, 1.12, 1))], .0036, 1, 1100, lambda P: 0 * P[:, 0], lambda P: np.full((len(P), 3), .9), .5, 'boot')
    lens = arc(.1175, .0112, 1.699, 1.757, .98); mod(lens, 'TRIANGULATE'); smooth(lens); lh = dup(lens, 'lh'); paint(lh, [1, 1, 1], .06); tag(lens, 'goggle'); lens.name = 'lens'; pieces.append((lens, lh))
    # Rucksack
    K = [box((0, .175, 1.24), (.25, .12, .36), .045), box((0, .235, 1.17), (.19, .05, .19), .022), box((0, .19, 1.43), (.20, .09, .05), .02)]
    for s in (1, -1): K.append(tube(spline([(.075 * s, .16, 1.42), (.095 * s, .06, 1.545), (.105 * s, -.085, 1.47), (.115 * s, -.150, 1.32), (.135 * s, -.09, 1.15), (.12 * s, .10, 1.10)], 30), .014, 8))
    K.append(tube(spline([(-.11, -.150, 1.33), (0, -.165, 1.335), (.11, -.150, 1.33)], 12), .009, 8))
    piece('pack', K, .0062, 1, 1500, lambda P: .008 * fbm(P * 7, 3) + .005 * ridge(P * 10, 3) * .5 - .005 * np.exp(-((P[:, 2] - 1.33) / .004) ** 2) * (P[:, 1] > .1), lambda P: mix([.7, .7, .7], [1, 1, 1], fbm(P * 12, 4) * .5 + .5), .75, 'pack')
    return pieces

def armature():
    a = bpy.data.armatures.new('rig'); o = link(bpy.data.objects.new('rig', a)); sel(o); bpy.ops.object.mode_set(mode='EDIT'); E = a.edit_bones
    def b(n, h, t, par=None): e = E.new(n); e.head = h; e.tail = t; e.parent = E[par] if par else None; return e
    b('hips', (0, 0, .93), (0, 0, 1.06)); b('spine', (0, 0, 1.06), (0, 0, 1.45), 'hips'); b('head', (0, 0, 1.55), (0, 0, 1.85), 'spine')
    for s, n in ((1, 'L'), (-1, 'R')):
        S = lambda p: (p[0] * s, p[1], p[2]); d = Vector(limb(EL, HA)).normalized(); tip = Vector(HA) + d * .1
        b('arm' + n, S(SH), S(EL), 'spine'); b('fore' + n, S(EL), S(HA), 'arm' + n); b('hand' + n, S(HA), (tip.x * s, tip.y, tip.z), 'fore' + n)
        b('thigh' + n, S(HI), S(KN), 'hips'); b('shin' + n, S(KN), S(AN), 'thigh' + n); b('foot' + n, S(AN), (.125 * s, -.16, .05), 'shin' + n)
    bpy.ops.object.mode_set(mode='OBJECT'); return o

def seg_d(P, a, b):
    a, b = np.array(a), np.array(b); ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(P - a - t[:, None] * ab, axis=1)
def skin(o, rig):
    """glatte Gewichte nach Abstand zu den Knochen, pro Kleidungsstück eingeschränkt"""
    P = co(o); mi = np.zeros(len(P), int); 
    for p in o.data.polygons:
        for v in p.vertices: mi[v] = p.material_index
    part = {g.index: g.name[5:] for g in o.vertex_groups}; own = [part[v.groups[0].group] for v in o.data.vertices]; own = np.array(own); o.vertex_groups.clear()
    B = {b.name: (b.head_local[:], b.tail_local[:]) for b in rig.data.bones}; names = list(B)
    allow = {'jacket': ['hips', 'spine', 'armL', 'armR', 'foreL', 'foreR'], 'pants': ['hips', 'thighL', 'thighR', 'shinL', 'shinR'], 'boots': ['footL', 'footR'], 'gloves': ['handL', 'handR'], 'face': ['head'], 'helmet': ['head'], 'gframe': ['head'], 'lens': ['head'], 'pack': ['spine']}
    D = np.stack([seg_d(P, *B[n]) for n in names], 1); W = np.zeros_like(D); side = {n: (1 if n[-1] == 'L' and n not in ('hips',) else -1 if n[-1] == 'R' else 0) for n in names}
    rad = {'hips': .16, 'spine': .165, 'thighL': .09, 'thighR': .09}
    for k, n in enumerate(names):
        d = np.maximum(D[:, k] - (rad.get(n, .06) if n in rad else .06), .004); w = 1 / d ** 3.2
        for pc, al in allow.items():
            m = own == pc
            if n not in al: w[m] = 0
        if side[n]: w[(P[:, 0] * side[n]) < -.012] = 0
        W[:, k] = w
    # Gesicht/Hals weich an die Brust
    W /= W.sum(1, keepdims=True); m = own == 'face'; t = sst(1.50, 1.60, P[:, 2]); W[m] = 0; W[m, names.index('head')] = t[m]; W[m, names.index('spine')] = 1 - t[m]
    # Glätten über Kanten
    e = np.empty(len(o.data.edges) * 2, dtype=int); o.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); jm = np.isin(own, ['jacket', 'pants'])
    for _ in range(5):
        A = W.copy(); c = np.ones(len(P)); np.add.at(A, e[:, 0], W[e[:, 1]]); np.add.at(A, e[:, 1], W[e[:, 0]]); np.add.at(c, e[:, 0], 1); np.add.at(c, e[:, 1], 1); A /= c[:, None]; W[jm] = A[jm]
    top = np.argsort(-W, 1)[:, :4]; Z = np.zeros_like(W); np.put_along_axis(Z, top, np.take_along_axis(W, top, 1), 1); Z /= Z.sum(1, keepdims=True)
    for k, n in enumerate(names):
        g = o.vertex_groups.new(name=n)
        for i in np.nonzero(Z[:, k] > .01)[0]: g.add([int(i)], float(Z[i, k]), 'REPLACE')
    md = o.modifiers.new('rig', 'ARMATURE'); md.object = rig; o.parent = rig
    return own

def bloat(o, own):
    """Shape Key: aufgebläht, Kleidung spannt, Hals und Gelenke verschwinden"""
    P = co(o); N = nrm(o); o.shape_key_add(name='Basis'); k = o.shape_key_add(name='bloat'); k.value = 0; Q = P.copy()
    m = own == 'jacket'; c = np.array([0, -.03, 1.2]); d = P - c; tor = sst(.30, .16, np.abs(P[:, 0])); ell = np.array([.50, .46, .47]); u = d / np.linalg.norm(d / ell, axis=1)[:, None]
    lump = 1 + .06 * fbm(P * 7, 3)
    T = c + u * lump[:, None]; Q[m] = (P + (T - P) * (tor * .85)[:, None] + N * ((1 - tor) * .115 * lump)[:, None])[m]
    out = np.sign(P[:, 0]) * (1 - tor) * .16; Q[m, 0] += out[m]; g = own == 'gloves'; Q[g] = (P + N * .022)[g]; Q[g, 0] += np.sign(P[g, 0]) * .17
    m = own == 'pants'; t = sst(.08, .30, P[:, 2]); Q[m] = (P + N * (.10 * t * lump)[:, None])[m]; up = sst(.7, .95, P[:, 2]); Q[m] += (N * (.12 * up)[:, None])[m]
    m = own == 'face'; hd = P - np.array([0, -.01, 1.70]); Q[m] = (P + N * .035 + hd * .22)[m]; Q[m, 2] += .10
    for nme in ('helmet', 'gframe', 'lens'): m = own == nme; Q[m] = (P + (P - np.array([0, 0, 1.72])) * .16)[m]; Q[m, 2] += .125
    m = own == 'pack'; Q[m, 1] += .28; Q[m] += ((P - np.array([0, .1, 1.25])) * .25)[m]; st = m & (P[:, 1] < .10); Q[st] = (c + u * 1.03)[st]
    k.data.foreach_set('co', Q.astype(np.float32).ravel())

def cut_limb(body, own, name, center, axis, keep):
    """Gliedmaße abtrennen, Stumpf mit Fleisch und Knochen; Ursprung am Schnitt, Glied zeigt nach -z"""
    o = dup(body, name); o.modifiers.clear(); o.parent = None; o.shape_key_clear() if o.data.shape_keys else None; o.vertex_groups.clear()
    bm = bmesh.new(); bm.from_mesh(o.data); own_ = own
    bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if own_[v.index] not in keep or v.co.x < 0 or (keep[0] == 'jacket' and v.co.x < .20)], context='VERTS')
    ax = Vector(axis).normalized(); r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=center, plane_no=-ax, clear_outer=True)
    bm.to_mesh(o.data); bm.free(); M = Matrix.Translation(center) @ ax.to_track_quat('-Z', 'Y').to_matrix().to_4x4(); o.data.transform(M.inverted()); return o

def stump(r, name):
    parts = [ball((0, 0, -.02), r * .93, (1, 1, .55), 4)]; rs = random.Random(name)
    for k in range(16): a = k / 16 * TAU; q = r * rs.uniform(.7, 1.0); parts.append(tube(spline([(math.cos(a) * q, math.sin(a) * q, -.04), (math.cos(a) * q * 1.05, math.sin(a) * q * 1.05, .02), (math.cos(a + .3) * q * rs.uniform(.6, 1.1), math.sin(a + .3) * q, rs.uniform(.01, .055))], 9), [.016 - .0015 * i for i in range(9)], 7))
    f = join(parts); remesh(f, .004, 1); P = co(f); disp(f, .006 * ridge(P * 26, 3)); P = co(f); n = fbm(P * 22, 4) * .5 + .5; c = mix([.24, .01, .015], [.60, .10, .09], n); rr = np.hypot(P[:, 0], P[:, 1]); c = mix(c, [.85, .66, .42], sst(.72, .84, rr / r) * sst(.95, .86, rr / r) * .75); paint(f, c, .2)
    b = join([lathe([(.0001, -.05), (r * .27, -.05), (r * .25, .05), (r * .30, .085), (r * .2, .10), (r * .16, .06), (.0001, .05)], 20), cone((r * .2, 0, .07), (.1, .1, 1), .05, r * .1), cone((-r * .1, r * .18, .07), (-.1, .2, 1), .035, r * .1)]); mod(b, 'SUBSURF', levels=2); smooth(b); P = co(b); paint(b, mix([.93, .88, .76], [.55, .08, .07], sst(.45, .75, fbm(P * 40, 3) * .5 + .5)), .35)
    h = join([f, b]); l = dup(h, name); decimate(l, 700); return l, h

def gore():
    L, H = [], []
    for nm, r in (('st_arm', .072), ('st_leg', .098)): l, h = stump(r, nm); L.append(l); H.append(h)
    # Brustkorb-Fetzen
    R = [tube(spline([(0, .06, -.02), (0, .085, .12), (0, .075, .26), (0, .055, .36)], 30), [.024 + .007 * (i % 3 == 0) for i in range(30)], 10)]
    for k in range(6):
        for s in (1, -1):
            if (k, s) in ((1, -1), (4, 1)): cutn = 9
            else: cutn = 18
            z = .04 + k * .052; w = .115 + .03 * math.sin(k / 5 * 3); R.append(tube(spline([(0, .075, z), (w * .8 * s, .06, z - .008), (w * s, -.02, z - .03), (w * .65 * s, -.105, z - .05), (.02 * s, -.125, z - .04)], 20)[:cutn], .0105, 8))
    bones = join(R); mod(bones, 'SUBSURF', levels=1); smooth(bones); P = co(bones); paint(bones, mix([.92, .86, .72], [.50, .05, .05], sst(.38, .62, fbm(P * 18, 4) * .5 + .5)), .3)
    M = [ball((.0, .03, .10), .085, (1.1, .8, 1.3)), ball((.05, -.02, .20), .07, (1, .9, 1.4)), ball((-.06, -.01, .22), .06, (1, .9, 1.4))]
    for k in range(9): a = random.uniform(0, TAU); M.append(tube(spline([(math.cos(a) * .05, math.sin(a) * .05, .05), (math.cos(a) * .11, math.sin(a) * .10, .0), (math.cos(a + .4) * .13, math.sin(a + .4) * .13, -.08)], 10), [.022 - .002 * i for i in range(10)], 7))
    m = join(M); remesh(m, .0065, 1); P = co(m); disp(m, .012 * ridge(P * 14, 4) * .7); P = co(m); c = mix([.26, .01, .02], [.62, .12, .11], fbm(P * 11, 4) * .5 + .5); paint(m, c, .18); h = join([bones, m]); l = dup(h, 'gib_ribs'); decimate(l, 2600); L.append(l); H.append(h)
    for k in range(3):
        b = [ball((random.uniform(-.04, .04), random.uniform(-.04, .04), random.uniform(-.03, .03)), random.uniform(.04, .07)) for _ in range(4)]; o = join(b); remesh(o, .005, 1); P = co(o); disp(o, .016 * ridge(P * 16 + k * 5, 4)); P = co(o); c = mix([.22, .01, .015], [.58, .11, .10], fbm(P * 16 + k, 4) * .5 + .5); c = mix(c, [.88, .70, .48], sst(.60, .72, fbm(P * 9 + k * 3, 3) * .5 + .5) * .8); paint(o, c, .2); l = dup(o, f'gib_{k}'); decimate(l, 380); L.append(l); H.append(o)
    # Gedärme
    rs = random.Random(4); pts = []; a = 0
    for i in range(34): a += rs.uniform(.5, 1.0); q = .05 + .30 * (i / 34) ** .8 * rs.uniform(.6, 1.1); pts.append((math.cos(a) * q, math.sin(a) * q * .8, .045 + .075 * max(0, 1 - q / .22) * rs.uniform(.3, 1.2)))
    sp = spline(pts, 420); g = tube(sp, [.031 * (1 + .16 * math.sin(i * .55) + .08 * math.sin(i * .21)) for i in range(420)], 12); g2 = tube(spline([(.25, .1, .035), (.45, .2, .03), (.62, .1, .03), (.85, .22, .03)], 60), [.029 * (1 + .15 * math.sin(i * .6)) for i in range(60)], 12); g = join([g, g2]); smooth(g); P = co(g); disp(g, .003 * fbm(P * 25, 3)); P = co(g); c = mix([.70, .33, .32], [.86, .54, .48], fbm(P * 10, 4) * .5 + .5); c = mix(c, [.42, .04, .06], sst(.58, .9, ridge(P * 13, 3)) * .8); c = mix(c, [.35, .01, .015], sst(.05, .01, P[:, 2]) * .8); paint(g, c, .12)
    l = dup(g, 'gib_guts'); decimate(l, 3800); L.append(l); H.append(g); return L, H

def ski():
    v, f = [], []; n = 60
    for i in range(n):
        t = i / (n - 1); y = .80 - t * 1.72; w = .036 + .017 * (2 * t - 1) ** 2; w *= min(1, ((1 - t) / .06) ** .5) if t > .94 else 1; z = .012 + (.13 * max(0, (t - .86) / .14) ** 1.7) + .02 * max(0, (.03 - t) / .03) + .006 * math.sin(t * math.pi)
        for (sx, dz) in ((-1, 0), (1, 0), (1, .011), (.55, .017), (-.55, .017), (-1, .011)): v.append((sx * w, y, z + dz))
    for i in range(n - 1):
        for k in range(6): a, b = i * 6 + k, i * 6 + (k + 1) % 6; f.append((a, b, b + 6, a + 6))
    f.append(tuple(range(6))); f.append(tuple((n - 1) * 6 + k for k in range(6))[::-1]); s = mesh('ski', v, f)
    bd = [box((0, -.235, .055), (.066, .09, .045), .012), box((0, -.205, .082), (.074, .05, .022), .008), box((0, .165, .055), (.066, .12, .045), .012), box((0, .175, .092), (.06, .07, .05), .014), box((0, .235, .07), (.03, .08, .014), .005)]
    a = join([s] + bd, 'ski'); bmesh_fix(a); mod(a, 'TRIANGULATE'); h = dup(a, 'sh'); mod(h, 'SUBSURF', levels=4, subdivision_type='SIMPLE'); P = co(h); x, y, z = P.T
    c = mix([.80, .06, .07], [.92, .10, .09], fbm(P * 9, 3) * .5 + .5); bnd = (np.sin(y * 9 + x * 30) > .75) & (np.abs(y) > .32); c[bnd] = [.95, .95, .95]; blk = (np.abs(y) > .55) & (np.sin(y * 9 + x * 30) < -.6); c[blk] = [.06, .06, .07]; c[(z > .036) & (np.abs(y) < .33)] = [.13, .13, .14]; scr = sst(.80, .95, ridge(np.c_[x * 40, y * 3, z * 10], 3)); c = mix(c, [.5, .5, .52], scr * .5); paint(h, c, .22 + scr * .3); smooth(h)
    p = [tube([(0, 0, 0), (0, 0, -.6), (0, 0, -1.08)], [.0085, .0075, .0055], 10), lathe([(.0001, .035), (.014, .03), (.017, .0), (.015, -.05), (.018, -.10), (.013, -.125), (.008, -.13)], 16), lathe([(.006, -1.0), (.012, -1.0), (.045, -1.005), (.045, -1.012), (.012, -1.02), (.006, -1.02)], 20), tube(spline([(0, .012, .02), (.03, .03, -.02), (.02, .035, -.09), (0, .012, -.04)], 14), .004, 6)]
    q = join(p, 'stock'); mod(q, 'TRIANGULATE'); smooth(q); ph = dup(q, 'ph'); mod(ph, 'SUBSURF', levels=2, subdivision_type='SIMPLE'); P = co(ph); c = np.full((len(P), 3), .74); c[P[:, 2] > -.13] = [.08, .08, .09]; c[(P[:, 2] < -.95)] = [.10, .10, .11]; bb = (np.abs(((P[:, 2] + .3) % .3) - .15) < .03) & (P[:, 2] < -.2) & (P[:, 2] > -.9); c[bb] = [.8, .07, .07]; paint(ph, c, .3); smooth(ph)
    return [a, q], [h, ph]
def bmesh_fix(o): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()

if __name__ == '__main__':
    reset(); pcs = build(); lows = [l for l, _ in pcs]; highs = [h for _, h in pcs]
    for l in lows: g = l.vertex_groups.new(name='part_' + l.name.split('.')[0]); g.add(range(len(l.data.vertices)), 1, 'REPLACE')
    # auseinanderziehen gegen Übersprechen beim Backen
    off = [(0, 3 * k, 0) for k in range(len(lows))]
    for l, h, d in zip(lows, highs, off): move(l, d); move(h, d)
    for l in lows: l['k'] = 1
    ids = [len(l.data.vertices) for l in lows]; body = join(lows[::-1], 'skier'); uv(body, 60, .003); bake(highs, body, 2048, 'skier', ext=.012, ao_dist=.12, ao=.85, q=88)
    for h in highs: bpy.data.objects.remove(h)
    part = {g.index: g.name[5:] for g in body.vertex_groups}; nm = [part[v.groups[0].group] for v in body.data.vertices]; dy = {n: d[1] for n, d in zip([p for p in ('jacket', 'pants', 'boots', 'gloves', 'face', 'helmet', 'gframe', 'lens', 'pack')], off)}
    P = co(body); P[:, 1] -= np.array([dy[n] for n in nm]); setco(body, P)
    rig = armature(); own = skin(body, rig)
    arm = cut_limb(body, own, 'gib_arm', EL, limb(EL, HA), ('jacket', 'gloves')); mv = Vector(SH).lerp(Vector(EL), .45); bpy.data.objects.remove(arm); arm = cut_limb(body, own, 'gib_arm', mv, limb(SH, EL), ('jacket', 'gloves'))
    leg = cut_limb(body, own, 'gib_leg', Vector(HI).lerp(Vector(KN), .45), limb(HI, KN), ('pants', 'boots'))
    bloat(body, own)
    GL, GH = gore(); G = atlas(GL, GH, 'gore', 1024); SL_, SH_ = ski(); K = atlas(SL_, SH_, 'ski', 1024)
    for o in K: sel(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    export([body, arm, leg] + G + K + [rig], f'{WEB}/models/skier.glb', export_skins=True, export_morph=True, export_morph_normal=True, export_animations=False)
    col = {'jacket': ((.05, .16, .50), .1), 'pants': ((.035, .04, .05), 0), 'boot': ((.02, .02, .025), .4), 'skin': ((.80, .52, .38), 0), 'helmet': ((.8, .8, .8), 1), 'goggle': ((1, .3, .03), 1), 'pack': ((.35, .02, .025), 0)}
    for o in (body, arm, leg):
        for i, m in enumerate(o.data.materials): c, k = col[m.name]; o.data.materials[i] = pbr(m.name, 'skier', c, coat=k)
    for o in G: o.data.materials[0] = pbr('gore', 'gore', coat=.9)
    for o in K: o.data.materials[0] = pbr('ski', 'ski', coat=.5)
    arm.location = (1.1, 0, 1.4); leg.location = (1.4, 0, 1.4)
    for k, o in enumerate(G): o.location = (.8 + .35 * k, -.7, .5)
    for k, o in enumerate(K): o.location = (-1.0 + .3 * k, 0, .1 + k)
    G[0].location = arm.location; G[1].location = leg.location
    shot('skier', (.9, -4.2, 1.6), (.1, 0, .95), 60, (700, 800), 16); shot('skier_face', (.35, -1.0, 1.75), (0, 0, 1.65), 60, (600, 600), 16); shot('gore', (1.9, -3.6, 1.6), (1.7, 0, .9), 50, (900, 600), 16)
    body.data.shape_keys.key_blocks['bloat'].value = 1; shot('skier_bloat', (.9, -4.6, 1.6), (0, 0, 1.0), 60, (400, 450), 8)
