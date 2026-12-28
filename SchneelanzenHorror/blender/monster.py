"""Lanzer, Spinnenbein, Schneekanone, Pumpe."""
from common import *
import random
random.seed(3)
YEL, DIRT, RED, DARKR = np.array([.87, .56, .05]), np.array([.30, .21, .12]), np.array([.46, .04, .05]), np.array([.13, .01, .015])

def flesh_col(P, s=1.0):
    v = sst(.55, .95, ridge(P * 7 * s, 3)); n = fbm(P * 5 * s, 4) * .5 + .5; w = sst(.45, .8, fbm(P * 2.2 * s + 9, 3) * .5 + .5)
    c = mix(DARKR, RED, n); c = mix(c, [.62, .20, .19], w * .55); c = mix(c, [.20, .02, .09], v * .7)
    return c
def flesh_rough(P): return .22 + .25 * (fbm(P * 9, 3) * .5 + .5)

def build_leg():
    lows, highs = [], []
    # Segmente entlang Z von -.5 bis .5
    specs = {'leg_a': (.105, .075, 5), 'leg_b': (.08, .055, 7), 'leg_c': (.06, .008, 6)}
    for nm, (r0, r1, spk) in specs.items():
        n = 40; pts, rad = [], []
        for i in range(n):
            t = i / (n - 1); r = r0 + (r1 - r0) * t ** (1.0 if nm != 'leg_c' else .8)
            r *= 1 + .30 * math.exp(-((t - .05) / .07) ** 2) + (.28 * math.exp(-((t - .95) / .06) ** 2) if nm != 'leg_c' else 0)
            pts.append((math.sin(t * math.pi) * .035, 0, t - .5)); rad.append(max(r, .006))
        o = tube(pts, rad, 24); parts = [o]
        for k in range(spk):
            t = .14 + .72 * k / spk; r = r0 + (r1 - r0) * t; a = random.uniform(-.5, .5) + (0 if k % 2 else math.pi * .8)
            parts.append(cone((math.sin(t * math.pi) * .035 + math.cos(a) * r * .7, math.sin(a) * r * .7, t - .5), (math.cos(a), math.sin(a), .7), random.uniform(.07, .16), r * .35, .3))
        h = join(parts); remesh(h, .0045, 2); P = co(h)
        ang = np.arctan2(P[:, 1], P[:, 0]); d = .006 * ridge(np.c_[P[:, 0] * 14, P[:, 1] * 14, P[:, 2] * 7], 4) + .003 * fbm(P * 60, 2)
        ring = np.abs(np.sin(P[:, 2] * 26 + np.sin(ang * 2) * .5)); d -= .006 * (1 - sst(0, .25, ring)); disp(h, d); P = co(h)
        n1 = fbm(P * 12, 4) * .5 + .5; edge = sst(.6, .9, ridge(np.c_[P[:, 0] * 14, P[:, 1] * 14, P[:, 2] * 7], 4))
        c = mix([.055, .035, .035], [.20, .10, .07], n1); c = mix(c, [.38, .22, .15], edge * .45); c = mix(c, [.32, .03, .03], (1 - sst(0, .22, ring)) * .8)
        jt = np.exp(-((P[:, 2] + .45) / .06) ** 2); c = mix(c, [.36, .05, .05], jt * .7)
        paint(h, c, .28 + .3 * n1); l = dup(h, nm); decimate(l, 420 if nm == 'leg_a' else 520 if nm == 'leg_b' else 420); lows.append(l); highs.append(h)
    # gemeinsamer Atlas: nebeneinander schieben
    for k, (h, l) in enumerate(zip(highs, lows)): move(h, (k * .8, 0, 0)); move(l, (k * .8, 0, 0))
    m = join([dup(l, 't') for l in lows], 'legs_tmp'); return lows, highs, m

def build_pad():
    # Vorderpolster: Spiel z 0.03..0.25  => Blender y -0.03..-0.25, Höhe z 0..1.5
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(.92, .2, 1.5), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.045, segments=4, affect='EDGES'); bmesh.ops.translate(bm, vec=(0, -.14, .75), verts=bm.verts)
    h = from_bm(bm, 'h'); remesh(h, .0065, 1); P = co(h); N = nrm(h)
    x, y, z = P.T; front = np.clip(-N[:, 1], 0, 1)
    seam = np.minimum(np.abs(((z + .02) % .5) - .25), 1); quilt = .018 * sst(0, .16, np.abs(((z - .02) % .5)) ) * sst(0, .16, .5 - ((z - .02) % .5)) * front
    W = np.c_[x * 5 + fbm(P * 3, 2) * 1.5, y * 3, z * 2.2]; wr = ridge(W, 4); sag = fbm(np.c_[x * 2.4, y, z * 1.6], 3)
    d = quilt + .012 * wr * (.35 + front) + .012 * sag; edge = np.maximum(np.abs(x) / .46, np.abs(z - .75) / .75)
    # Gurte
    strap = np.exp(-((z - .42) / .028) ** 8) + np.exp(-((z - 1.12) / .028) ** 8); d = d * (1 - strap * .7) + strap * .010
    d -= .008 * np.exp(-((np.abs(x) - .40) / .006) ** 2) * front
    disp(h, d); P2 = co(h)
    n = fbm(P * 6, 4) * .5 + .5; c = mix(YEL * .92, YEL * 1.08, n); c = mix(c, YEL * .55, sst(.35, .85, 1 - (wr * .5 + .5)) * .55)
    dirt = sst(.75, 0, z + .35 * fbm(P * 4, 4)); c = mix(c, DIRT, dirt * .75); scr = sst(.80, .95, ridge(np.c_[x * 3, y * 3, z * 22] + 5, 3)); c = mix(c, [.95, .8, .5], scr * .3)
    c = mix(c, [.07, .07, .08], np.clip(strap, 0, 1))
    bl = sst(.25, .5, fbm(np.c_[x * 5, y * 4, z * 1.3] + 3, 4)) * sst(.85, 1.35, z + .1 * fbm(P * 8, 2)); c = mix(c, [.26, .02, .02], bl * .85)
    c = mix(c, [.25, .03, .03], sst(.93, 1.0, edge) * (y > -.09) * .9)
    paint(h, c, np.clip(.42 + .3 * n + dirt * .3 - bl * .25, .1, 1))
    l = dup(h, 'pad'); decimate(l, 1100)
    # Futter: Zahnfleisch
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(.86, .1, 1.42), verts=bm.verts); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.03, segments=3, affect='EDGES'); bmesh.ops.translate(bm, vec=(0, -.06, .74), verts=bm.verts)
    g = from_bm(bm, 'g'); extra = [g]
    for sx in (-1, 1): extra.append(caps((sx * .36, -.02, .12), (sx * .37, -.02, 1.35), .045, .05))
    extra.append(caps((-.36, -.02, 1.38), (.36, -.02, 1.38), .05))
    for k in range(9): a = .16 + k * .135; extra.append(tube(spline([(-.33, -.012, a + .03), (-.12, .006, a), (.12, .006, a), (.33, -.012, a + .03)], 14), .02, 8))
    g = join(extra); remesh(g, .007, 3); P = co(g); disp(g, .012 * ridge(P * 9, 4) * .6 + .006 * fbm(P * 30, 3)); P = co(g)
    c = flesh_col(P); gum = sst(.30, .36, np.abs(P[:, 0])) + sst(1.30, 1.36, P[:, 2]); c = mix(c, [.60, .19, .20], np.clip(gum, 0, 1) * .6); paint(g, c, flesh_rough(P))
    gl = dup(g, 'pad_in'); decimate(gl, 900)
    # Zähne (in +y Blender = nach innen)
    T = []
    for sx in (-1, 1):
        for k in range(10):
            z0 = .18 + k * .125 + random.uniform(-.02, .02); T.append(cone((sx * random.uniform(.345, .395), -.05, z0), (-sx * random.uniform(.1, .45), 1, random.uniform(-.2, .3)), random.uniform(.11, .25), random.uniform(.018, .032), random.uniform(-.3, .1), 7))
            if k % 2: T.append(cone((sx * .30, -.045, z0 + .06), (-sx * .3, 1, 0), random.uniform(.06, .12), .015, .1, 6))
    for k in range(11): T.append(cone((-.33 + k * .066 + random.uniform(-.01, .01), -.05, 1.385), (random.uniform(-.2, .2), 1, random.uniform(-.1, .35)), random.uniform(.13, .30), random.uniform(.02, .034), -.35, 7))
    th = join(T); th2 = dup(th, 'pad_teeth'); mod(th, 'SUBSURF', levels=2); smooth(th); P = co(th); disp(th, .0018 * ridge(np.c_[P[:, 0] * 60, P[:, 1] * 12, P[:, 2] * 60], 2)); P = co(th)
    tip = sst(-.02, .16, P[:, 1]); c = mix([.40, .13, .07], [.86, .79, .60], tip); c = mix(c, [.55, .42, .22], sst(.3, .8, fbm(P * 30, 3) * .5 + .5) * .5); c = mix(c, [.35, .02, .02], sst(.5, .8, fbm(P * 9 + 4, 3) * .5 + .5) * .6); paint(th, c, .25)
    decimate(th2, 2200)
    # Kern: Zunge / Wirbelstrang
    K = [tube(spline([(0, 0, 0), (.03, .01, .4), (-.03, -.01, .85), (.01, 0, 1.25), (0, 0, 1.5)], 30), [.17 - .06 * abs(math.sin(i * 1.1)) - .002 * i for i in range(30)], 20)]
    for k in range(7):
        a = k / 7 * TAU; K.append(tube(spline([(math.cos(a) * .15, math.sin(a) * .08, 0), (math.cos(a + .9) * .15, math.sin(a + .9) * .1, .5), (math.cos(a + 1.7) * .13, math.sin(a + 1.7) * .1, 1.0), (math.cos(a + 2.4) * .07, math.sin(a + 2.4) * .06, 1.5)], 26), [.03 + .012 * math.sin(i * .9 + k) for i in range(26)], 10))
    for sx in (-1, 1):
        for k in range(5): z0 = .28 + k * .2; K.append(tube(spline([(0, 0, z0 - .03), (sx * .16, .03, z0 + .03), (sx * .27, 0, z0 - .02), (sx * .33, -.02, z0 - .11)], 14), [.032 - .0016 * i for i in range(14)], 8))
    k = join(K); remesh(k, .007, 2); P = co(k); disp(k, .010 * ridge(P * 11, 4) * .6 + .004 * fbm(P * 40, 2)); P = co(k); c = flesh_col(P)
    rib = sst(.17, .22, np.abs(P[:, 0])); c = mix(c, [.72, .60, .45], rib * .7); paint(k, c, flesh_rough(P)); kl = dup(k, 'core'); decimate(kl, 1500)
    return [l, gl, th2, kl], [h, g, th, k]

def build_pole():
    prof = []
    def ring(z, r, w, base): prof.extend([(base, z - w), (r, z - w + .006), (r, z + w - .006), (base, z + w)])
    prof += [(0.0001, 0), (.10, 0), (.10, .12), (.088, .14)]
    for z in (1.0, 2.35, 3.7): ring(z, .098 - z * .003, .055, .086 - z * .004)
    prof += [(.066, 5.02), (.082, 5.05), (.082, 5.18), (.10, 5.2)]
    p = lathe(prof, 40); parts = [p]
    # Schlauch + Kabel mit Schellen
    parts.append(tube(spline([(.10, .02, .05), (.098, .03, .8), (.108, -.02, 1.6), (.094, .02, 2.4), (.10, -.01, 3.4), (.084, .02, 4.4), (.08, 0, 5.1)], 60), .017, 10))
    parts.append(tube(spline([(-.03, .10, .05), (-.02, .098, 1.2), (-.05, .09, 2.2), (-.02, .088, 3.4), (-.03, .08, 5.1)], 60), .009, 8))
    for z in (.5, 1.5, 2.0, 2.9, 3.3, 4.2, 4.7): b = lathe([(.074, z - .02), (.112 - z * .004, z - .02), (.112 - z * .004, z + .02), (.074, z + .02)], 28); parts.append(b); parts.append(box((.12 - z * .004, 0, z), (.03, .035, .05), .004))
    # Kopf: leicht nach vorn geneigt, Düsenreihen vorn
    hd = lathe([(.0001, 5.16), (.098, 5.18), (.108, 5.22), (.108, 5.36), (.118, 5.38), (.122, 5.72), (.112, 5.80), (.085, 5.855), (.04, 5.88), (.0001, 5.885)], 40); parts.append(hd)
    eyes = []
    for r in range(5):
        z = 5.42 + r * .075; b = lathe([(.115, z - .012), (.128, z - .008), (.128, z + .008), (.115, z + .012)], 40); parts.append(b)
        for k in range(5):
            a = -math.pi / 2 + (k - 2) * .42; q = Vector((math.cos(a) * .122, math.sin(a) * .122, z + .037 * (r < 4))); parts.append(caps(q * 1 - Vector((math.cos(a), math.sin(a), 0)) * .01, q + Vector((math.cos(a), math.sin(a), 0)) * .012, .017, .015, 12))
            eyes.append(ball(q + Vector((math.cos(a), math.sin(a), 0)) * .020, .0125, sub=1))
    for k in range(3): z = 5.24 + k * .045; a = -math.pi / 2 + (k - 1) * .5; eyes.append(ball((math.cos(a) * .108, math.sin(a) * .108, 5.29), .02, (1, 1, 1), 2))
    e = join(eyes, 'lz_eyes'); smooth(e); low = join(parts, 'lz_pole'); mod(low, 'TRIANGULATE')
    h = dup(low, 'ph'); decimate(low, 4200); mod(h, 'SUBSURF', levels=2, subdivision_type='SIMPLE'); P = co(h); r = np.hypot(P[:, 0], P[:, 1]); x, y, z = P.T
    n = fbm(np.c_[x * 20, y * 20, z * 5], 4) * .5 + .5; scr = sst(.82, .96, ridge(np.c_[x * 30, y * 30, z * 2.5], 3)); c = mix([.62, .64, .67], [.80, .82, .84], n); c = mix(c, [.38, .39, .40], scr * .7)
    rust = sst(.52, .72, fbm(np.c_[x * 12, y * 12, z * 3] + 7, 4) * .5 + .5) * (sst(.6, 0, np.abs(((z + .35) % 1.35) - 1.35 / 2)) * .4 + sst(5.0, 5.4, z) * .8 + sst(.6, 0, z)); c = mix(c, [.33, .16, .07], np.clip(rust, 0, 1) * .85)
    ice = sst(.62, .8, fbm(np.c_[x * 6, y * 6, z * 1.5] + 2, 3) * .5 + .5); c = mix(c, [.90, .94, .98], ice * .6); paint(h, c, np.clip(.28 + .3 * n + rust * .4, .1, 1))
    smooth(low); smooth(h)
    return low, h, e

def edge_split(o, deg=38):
    sel(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(deg)); return o

def build_cannon():
    # Säule
    b = [lathe([(.0001, 0), (.62, 0), (.63, .05), (.62, .36), (.58, .40), (.40, .41), (.0001, .41)], 56)]
    b.append(lathe([(.0001, .38), (.38, .38), (.385, .5), (.375, 1.2), (.365, 1.21), (.37, 1.24), (.365, 2.35), (.36, 3.08), (.30, 3.09), (.0001, 3.09)], 56))
    b.append(box((0, -.37, 1.55), (.24, .06, .26), .02)); b.append(box((0, -.40, 1.55), (.13, .03, .15), .01))
    for a in (.8, 2.2, 3.9, 5.4): b.append(tube(spline([(math.cos(a) * .37, math.sin(a) * .37, .45), (math.cos(a) * .385, math.sin(a) * .385, 1.6), (math.cos(a) * .37, math.sin(a) * .37, 3.0)], 20), .009, 6))
    body = join(b); mod(body, 'TRIANGULATE'); h = dup(body, 'bh'); remesh(h, .012, 1); P = co(h); x, y, z = P.T; a = np.arctan2(y, x); wall = sst(.42, .5, z) * sst(3.06, 3.0, z)
    wr = ridge(np.c_[np.cos(a) * 2.2 + fbm(P * 2, 2), np.sin(a) * 2.2, z * 1.1], 4); tw = ridge(np.c_[np.cos(a) * 3, np.sin(a) * 3, z * 5 + a], 3)
    disp(h, (.022 * (wr - .5) + .010 * tw * sst(2.3, 3.0, z)) * wall - .012 * np.exp(-((z - 1.22) / .012) ** 2)); P = co(h)
    n = fbm(P * 3, 4) * .5 + .5; c = mix(YEL * .93, YEL * 1.1, n); c = mix(c, YEL * .5, sst(.2, .8, 1 - (wr * .5 + .5)) * wall * .6); c = mix(c, DIRT, sst(.9, .05, z + .3 * fbm(P * 3 + 4, 4)) * .8); scr = sst(.83, .96, ridge(np.c_[x * 4, y * 4, z * 12] + 3, 3)); c = mix(c, [.25, .23, .2], scr * .4)
    pn = (np.abs(x) < .10) & (y < -.405) & (np.abs(z - 1.55) < .09); c[pn] = [.12, .12, .13]
    paint(h, c, np.clip(.32 + .3 * n + scr * .2, .1, 1)); decimate(body, 2600)
    # Faltenbalg
    pr = []
    for i in range(29): t = i / 28; pr.append((.36 + .05 * math.sin(t * math.pi) + (.035 if i % 2 else -.01), 3.02 + t * .72))
    boot = lathe(pr, 40); bh = dup(boot, 'bo'); mod(bh, 'SUBSURF', levels=2); P = co(bh); smooth(bh); disp(bh, .018 * fbm(P * 6, 4) + .008 * ridge(P * 11, 3)); P = co(bh); c = mix([.05, .05, .055], [.14, .14, .15], fbm(P * 9, 4) * .5 + .5); c = mix(c, [.6, .62, .66], sst(.6, .8, fbm(P * 5 + 3, 4) * .5 + .5) * .35); paint(bh, c, .45); mod(boot, 'TRIANGULATE'); smooth(boot)
    # Kopf (Achse -y = vorn)
    out = [(.50, -.95), (.60, -.96), (.63, -.92), (.63, -.84), (.585, -.80), (.57, -.4), (.60, .1), (.645, .45), (.665, .50), (.70, .56), (.715, .62), (.715, 1.02), (.70, 1.07), (.655, 1.09), (.62, 1.06), (.585, .92), (.57, .78)]
    H = [lathe(out, 64, '-Y')]
    H.append(box((0, .15, .60), (.34, 1.0, .10), .035)); H.append(box((0, -.1, .69), (.06, .22, .10), .02))
    for sx in (-1, 1):
        H.append(box((sx * .60, .1, -.02), (.10, .8, .34), .035)); H.append(box((sx * .665, -.12, .0), (.03, .22, .22), .008))
        H.append(box((sx * .36, -.05, -.52), (.09, .5, .42), .03))
    for k in range(24): a = k / 24 * TAU; H.append(caps((math.cos(a) * .665, -1.06, math.sin(a) * .665), (math.cos(a) * .665, -1.12, math.sin(a) * .665), .026, .018, 10))
    for k in range(12): a = k / 12 * TAU; H.append(box((math.cos(a) * .705, -.6, math.sin(a) * .705), (.03, .08, .05), .006, rot=(0, -a, 0)))
    head = join(H); mod(head, 'TRIANGULATE'); hh = dup(head, 'hh'); mod(hh, 'SUBSURF', levels=2, subdivision_type='SIMPLE'); P = co(hh); x, y, z = P.T; f = -y; r = np.hypot(x, z)
    n = fbm(P * 4, 4) * .5 + .5; c = mix(YEL, YEL * 1.12, n); grey = (f > .5); c[grey] = mix([.50, .52, .54], [.66, .68, .70], n)[grey]; dk = (r < .60) & (f > .72) | (f < -.9); c[dk] = [.05, .05, .055]
    drip = sst(.5, .75, fbm(np.c_[x * 7, y * 7, z * 1.5], 4) * .5 + .5); c = mix(c, DIRT * .8, drip * .5); scr = sst(.82, .95, ridge(np.c_[x * 4, y * 9, z * 5] + 8, 3)); c = mix(c, [.2, .19, .18], scr * .5)
    bl = sst(.15, .45, fbm(np.c_[x * 4, y * 3, z * 2] + 13, 4)) * sst(.55, 1.0, f); c = mix(c, [.22, .015, .02], bl * .8); paint(hh, c, np.clip(.30 + .3 * n + drip * .2 - bl * .15, .1, 1)); smooth(hh)
    # Lüfter
    F = [lathe([(.0001, .02), (.09, .0), (.13, -.06), (.13, -.12), (.0001, -.12)], 28, '-Y')]
    for k in range(9):
        a = k / 9 * TAU; v, fc = [], []; m = 10
        for i in range(m):
            t = i / (m - 1); rr = .10 + t * .455; tw = 1.0 - .55 * t; ch = .10 + .07 * math.sin(t * math.pi * .8); sw = .25 * t * t
            for s_ in (-.5, .5):
                u = s_ * ch * 2; p_ = Vector((rr, u * math.sin(tw), u * math.cos(tw))); p_.rotate(Euler((0, sw + a, 0))); v.append(p_)
        for i in range(m - 1): q = i * 2; fc.append((q, q + 1, q + 3, q + 2))
        bl_ = mesh('bl', v, fc); mod(bl_, 'SOLIDIFY', thickness=.012); F.append(bl_)
    fan = join(F); mod(fan, 'TRIANGULATE'); move(fan, (0, 0, 0)); fh = dup(fan, 'fh'); mod(fh, 'SUBSURF', levels=2, subdivision_type='SIMPLE'); P = co(fh); r = np.hypot(P[:, 0], P[:, 2]); n = fbm(P * 9, 4) * .5 + .5
    c = mix([.30, .31, .33], [.52, .53, .55], n); edge = sst(.42, .56, r); c = mix(c, [.30, .02, .02], sst(.35, .65, fbm(P * 7 + 3, 4) * .5 + .5) * .9 * sst(.15, .4, r)); paint(fh, c, .28 + .25 * n); smooth(fh)
    # Gitter
    G = []
    for r in (.14, .27, .40, .53, .65): G.append(tube([(math.cos(k / 40 * TAU) * r, -1.10 - .05 * (1 - (r / .65) ** 2), math.sin(k / 40 * TAU) * r) for k in range(41)], .008, 6))
    for k in range(10): a = k / 10 * TAU; G.append(tube([(math.cos(a) * r, -1.10 - .05 * (1 - (r / .65) ** 2), math.sin(a) * r) for r in (.02, .2, .4, .66)], .008, 6))
    grill = join(G, 'can_grill'); mod(grill, 'TRIANGULATE'); smooth(grill)
    # Schlund: Zahnring + Fleisch, sichtbar wenn wach
    S = []
    S.append(lathe([(.58, .70), (.60, .80), (.56, .93), (.60, 1.05), (.66, 1.12), (.70, 1.09), (.68, .9), (.62, .7), (.58, .70)], 48, '-Y'))
    for k in range(16): a = k / 16 * TAU + .1; S.append(tube(spline([(math.cos(a) * .60, -.75, math.sin(a) * .60), (math.cos(a + .15) * .55, -.9, math.sin(a + .15) * .55), (math.cos(a + .05) * .66, -1.12, math.sin(a + .05) * .66), (math.cos(a + .2) * .74, -.95, math.sin(a + .2) * .74), (math.cos(a + .1) * .72, -.7, math.sin(a + .1) * .72)], 18), [.035 - .001 * i for i in range(18)], 8))
    thr = join(S); remesh(thr, .012, 2); P = co(thr); disp(thr, .014 * ridge(P * 8, 4) * .6); P = co(thr); paint(thr, flesh_col(P, .8), flesh_rough(P)); tl = dup(thr, 'can_throat'); decimate(tl, 1800)
    T = []
    for k in range(26): a = k / 26 * TAU + random.uniform(-.05, .05); T.append(cone((math.cos(a) * .66, -1.08, math.sin(a) * .66), (-math.cos(a) * 1.0, -random.uniform(.5, 1.1), -math.sin(a) * 1.0), random.uniform(.18, .36), random.uniform(.028, .045), 0, 7))
    tth = join(T, 'can_teeth'); t2 = dup(tth, 'tt'); mod(t2, 'SUBSURF', levels=2); smooth(t2); P = co(t2); rr = np.hypot(P[:, 0], P[:, 2]); c = mix([.86, .79, .60], [.42, .14, .08], sst(.45, .66, rr)); c = mix(c, [.35, .02, .02], sst(.45, .75, fbm(P * 8, 3) * .5 + .5) * .6); paint(t2, c, .25); mod(tth, 'TRIANGULATE'); smooth(tth)
    body.name = 'can_body'; boot.name = 'can_boot'; head.name = 'can_head'; fan.name = 'can_fan'
    return [body, boot, head, fan, tl, tth], [h, bh, hh, fh, thr, t2], grill

def build_pump():
    P_ = [ball((0, 0, 3.0), 2.7, (1, .95, 1.1), 4), ball((-1.1, -.5, 3.9), 1.7, (1, 1, 1.05), 4), ball((1.2, .2, 4.1), 1.6, (1, 1, 1), 4), ball((.4, -1.0, 2.0), 1.7, (1.1, .9, 1), 4), ball((-.6, .9, 2.2), 1.8, sub=4)]
    P_.append(lathe([(1.2, 4.6), (1.9, 5.2), (2.0, 5.9), (1.75, 6.45), (1.45, 6.62), (1.2, 6.45), (1.0, 5.9), (.8, 5.2), (.0001, 4.9)], 48))
    rs = random.Random(5)
    for k in range(15):   # Arterien
        a = k / 15 * TAU; pts = []; a2 = a
        for i in range(6): t = i / 5; r = 3.25 * math.sin(.35 + t * 2.1); pts.append((math.cos(a2) * r * .98, math.sin(a2) * r * .93, 5.9 - t * 5.4)); a2 += rs.uniform(-.35, .45)
        w = rs.uniform(.13, .32); P_.append(tube(spline(pts, 40), [w * (1.0 - .5 * i / 40) * (1 + .15 * math.sin(i * .8)) for i in range(40)], 12))
    for k in range(8):
        a = k / 8 * TAU + .2; P_.append(tube([(math.cos(a) * 1.8, math.sin(a) * 1.8, 2.3), (math.cos(a) * 3.4, math.sin(a) * 3.4, 1.95), (math.cos(a) * 3.9, math.sin(a) * 3.9, 1.85)], [.9, .62, .52], 16))
    h = join(P_); remesh(h, .055, 4); mod(h, 'SUBSURF', levels=1); smooth(h); P = co(h)
    vein = sst(.62, .98, ridge(P * .75 + 3, 4)); fine = ridge(P * 2.6, 4); musc = fbm(np.c_[P[:, 0] * 1.2, P[:, 1] * 1.2, P[:, 2] * 5], 3)
    disp(h, .16 * vein + .05 * fine + .05 * musc + .02 * fbm(P * 9, 3)); P = co(h)
    c = flesh_col(P, .22); c = mix(c, [.30, .03, .13], vein * .65); fat = sst(.55, .8, fbm(P * .9 + 21, 4) * .5 + .5); c = mix(c, [.78, .56, .34], fat * .55); rim = sst(5.6, 6.5, P[:, 2]); c = mix(c, [.62, .22, .22], rim * .6)
    ins = (np.hypot(P[:, 0], P[:, 1]) < 1.25) & (P[:, 2] > 4.7); c[ins] *= .35; paint(h, c, .18 + .22 * (fine * .5 + .5) + fat * .15)
    l = dup(h, 'pump_heart'); mod(l, 'SMOOTH', factor=.5, iterations=80); decimate(l, 14000); setmat(l, bpy.data.materials.get('pump') or bpy.data.materials.new('pump')); uv(l); bake([h], l, 2048, 'pump', ext=.18, ao_dist=2.2, q=84)
    T = []
    for ring, (n_, r_, L_, z_) in enumerate(((20, 1.62, (.7, 1.35), 6.5), (15, 1.25, (.5, .9), 6.2), (11, 1.05, (.35, .7), 5.8))):
        for k in range(n_): a = k / n_ * TAU + rs.uniform(-.06, .06) + ring; T.append(cone((math.cos(a) * r_, math.sin(a) * r_, z_), (-math.cos(a) * .85, -math.sin(a) * .85, 1.0 - ring * .45), rs.uniform(*L_), rs.uniform(.10, .19), .25, 8))
    t = join(T, 'pump_teeth'); mod(t, 'TRIANGULATE'); smooth(t); bpy.data.objects.remove(h); return l, t

if __name__ == '__main__':
    what = sys.argv[1:] or ['lz', 'can', 'pump']
    if 'lz' in what:
        reset(); lows, highs, tmp = build_leg(); bpy.data.objects.remove(tmp)
        for k, (hh, l) in enumerate(zip(highs, lows)): move(hh, (-k * .8, 0, 0)); move(l, (-k * .8, 0, 0))
        legs = atlas(lows, highs, 'leg', 1024, ext=.012, ao_dist=.15)
        pl, ph = build_pad(); pads = atlas(pl, ph, 'pad', 2048, ext=.018, ao_dist=.2)
        low, h, e = build_pole(); poles = atlas([low], [h], 'pole', 1024, ext=.004, ao_dist=.1)
        for o in poles: edge_split(o)
        tag(e, 'eye'); ex = legs + pads + poles + [e]; export(ex, f'{WEB}/models/lanzer.glb')
        for o in legs: tag(o, 'leg'); o.data.materials[0] = pbr('leg', 'leg', coat=.4)
        for o in pads: o.data.materials[0] = pbr('pad', 'pad')
        for o in poles: o.data.materials[0] = pbr('pole', 'pole', metal=.5)
        # Vorschau: aufgeklappt
        f = {o.name: o for o in ex}
        for k, o in enumerate(legs): o.location = (1.0 + k * .4, 0, .6)
        b = dup(f['pad'], 'b1'); b.rotation_euler = (0, 0, math.pi); b2 = dup(f['pad_in'], 'b2'); b2.rotation_euler = (0, 0, math.pi); b3 = dup(f['pad_teeth'], 'b3'); b3.rotation_euler = (0, 0, math.pi)
        for n_ in ('pad', 'pad_in', 'pad_teeth'): f[n_].rotation_euler = (.75, 0, 0)
        for q in (b, b2, b3): q.rotation_euler = (-.75, 0, math.pi); q.rotation_mode = 'XYZ'
        poles[0].location = (0, 0, 1.1); e.location = (0, 0, 1.1); e.data.materials[0] = pbr('e', color=(1, .05, .02))
        shot('lz', (3.2, -3.6, 2.2), (.5, 0, .9), 50, (1100, 900)); shot('lz_head', (.7, -1.5, 6.7), (0, 0, 6.5), 70, (600, 700))
        sc = {}
    if 'can' in what:
        reset(); L, H, grill = build_cannon(); c = atlas(L, H, 'can', 2048, ext=.045, ao_dist=.5)
        for o in c:
            if o.name.startswith(('can_head', 'can_body', 'can_fan')): edge_split(o)
        tag(grill, 'black'); export(c + [grill], f'{WEB}/models/kanone.glb')
        for o in c: o.data.materials[0] = pbr('can', 'can', coat=.3)
        grill.data.materials[0] = pbr('g', color=(.03, .03, .03))
        for o in c + [grill]:
            if o.name.startswith(('can_head', 'can_grill', 'can_throat', 'can_teeth')): o.location = (0, 0, 4.3); o.rotation_euler = (.2, 0, .5)
            if o.name.startswith('can_fan'): o.rotation_euler = (.2, 0, .5); o.location = Vector((0, 0, 4.3)) + Euler((.2, 0, .5)).to_matrix() @ Vector((0, -.84, 0))
        shot('can', (3.6, -6.2, 3.4), (.2, 0, 2.7), 50, (800, 1100))
    if 'pump' in what:
        reset(); l, t = build_pump(); tag(t, 'tooth'); export([l, t], f'{WEB}/models/pumpe.glb'); l.data.materials[0] = pbr('p', 'pump', coat=.8); t.data.materials[0] = pbr('t', color=(.7, .6, .42), rough=.3)
        shot('pump', (8, -11, 8), (0, 0, 3.3), 50, (1000, 900))
