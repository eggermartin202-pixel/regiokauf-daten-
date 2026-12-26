"""Bewegliche Spielzeugfiguren (Kind, Betreuung) fuer Blender. Blick nach +x, z nach oben, Fuesse bei z=0."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector
from skimage.measure import marching_cubes

import szene


def kapsel(p, a, b, ra, rb):
    a, b = np.array(a, float), np.array(b, float)
    t = np.clip(((p - a) @ (b - a)) / max((b - a) @ (b - a), 1e-12), 0, 1)
    return np.linalg.norm(p - a - t[..., None] * (b - a), axis=-1) - (ra + (rb - ra) * t)


def ellipsoid(p, m, r):
    r = np.array(r, float)
    q = (p - np.array(m, float)) / r
    n = np.linalg.norm(q, axis=-1)
    return n * (n - 1) / np.maximum(np.linalg.norm(q / r, axis=-1), 1e-9)


def verschmelze(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def netz(name, f, lo, hi, schritt, mat):
    """Glatte Haut aus einer Abstandsfunktion."""
    ax = [np.arange(l, h + schritt, schritt) for l, h in zip(lo, hi)]
    v, d, _, _ = marching_cubes(f(np.stack(np.meshgrid(*ax, indexing="ij"), -1)), 0, spacing=(schritt,) * 3)
    me = bpy.data.meshes.new(name)
    me.from_pydata((v + np.array(lo)).tolist(), [], d[:, ::-1].tolist())
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return o


def glied(name, l, ra, rb, mat):
    """Kegelige Kapsel entlang +x, Laenge l."""
    r = max(ra, rb) * 1.05
    return netz(name, lambda p: kapsel(p, (0, 0, 0), (l, 0, 0), ra, rb), (-r, -r, -r), (l + r, r, r), r / 11, mat)


def hand(name, g, offen, mat, spiegel=1):
    """Hand: Handgelenk im Ursprung, Finger nach +x, Handflaeche nach +z, Daumen nach -y (rechte Hand)."""
    def f(p):
        p = p / g * np.array([1, spiegel, 1])
        d = ellipsoid(p, (.040, 0, 0), (.042, .034, .013))
        d = verschmelze(d, kapsel(p, (-.02, 0, 0), (.02, 0, 0), .020, .021), .012)
        d = verschmelze(d, ellipsoid(p, (.028, -.022, .005), (.024, .015, .013)), .008)       # Daumenballen
        d = verschmelze(d, ellipsoid(p, (.030, .021, .004), (.026, .011, .011)), .008)
        d = np.maximum(d, -ellipsoid(p, (.043, .001, .021), (.026, .020, .015)))              # Mulde
        for y, l, x0, w in ((-.0255, .056, .070, -.10), (-.0085, .062, .074, -.02), (.0085, .057, .072, .05), (.0245, .044, .064, .16)):
            a = np.array([x0 - .012, y, 0.])
            win = 0.
            for teil, bieg in ((.48, .14 if offen else 1.15), (.29, .16 if offen else 1.35), (.23, .12 if offen else .9)):
                win += bieg
                b = a + (l + .012 * (teil == .48)) * teil * np.array([math.cos(win) * math.cos(w), math.cos(win) * math.sin(w), math.sin(win)])
                d = verschmelze(d, kapsel(p, a, b, .0076, .0070), .003)
                a = b
        if offen:
            punkte = [(.020, -.027, .004), (.040, -.047, .007), (.057, -.059, .011), (.070, -.066, .015)]
        else:
            punkte = [(.020, -.025, .006), (.040, -.034, .018), (.056, -.024, .030), (.064, -.010, .034)]
        for a, b in zip(punkte, punkte[1:]):
            d = verschmelze(d, kapsel(p, a, b, .0092, .0080), .004)
        return d * g
    return netz(name, f, (-.045 * g, -.09 * g, -.03 * g), (.155 * g, .09 * g, .075 * g), .0017 * g, mat)


def mat_haut(name, farbe):
    m = szene.material(name, farbe, .55)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Subsurface Weight"].default_value = .12
    b.inputs["Subsurface Radius"].default_value = (.01, .004, .002)
    return m


class Figur:
    def __init__(self, name, h=1.18, kind=True, haut=(.72, .43, .30), haar=(.10, .045, .02), hemd=(.85, .55, .05), hose=(.06, .14, .35)):
        self.n, self.h, self.obj = name, h, {}
        k = h / 1.18
        m = self.m = dict(kopf=.205 if kind else .228)
        if kind:
            m.update(huefte=.56, schulter=.915, breit=.125, oa=.200, ua=.175, os=.265, us=.235, dick=1., hand=.80)
        else:
            m.update(huefte=.90, schulter=1.42, breit=.185, oa=.290, ua=.255, os=.425, us=.395, dick=1.45, hand=1.05)
            k = 1.
        self.k = k
        t, H = m["dick"], mat_haut(name + " Haut", haut)
        ST, HO = szene.material(name + " Shirt", hemd, .8), szene.material(name + " Hose", hose, .85)
        SCH, HA = szene.material(name + " Schuh", (.75, .75, .78), .5), szene.material(name + " Haar", haar, .75)
        W, S = szene.material(name + " Auge", (.92, .92, .92), .15), szene.material(name + " Pupille", (.035, .02, .012), .1)
        R, LI = szene.material(name + " Braue", tuple(x * .6 for x in haar), .8), szene.material(name + " Lippe", (.62, .22, .19), .5)
        z0, z1, b = m["huefte"], m["schulter"], m["breit"]

        def rumpf(p):
            d = ellipsoid(p, (0, 0, z0 + .06 * t), (.082 * t, .110 * t, .12 * t))
            d = verschmelze(d, ellipsoid(p, (.004, 0, (z0 + z1) / 2 + .03), (.082 * t, .115 * t, (z1 - z0) * .5)), .05)
            for s in (1, -1):                                # abfallende Schultern
                d = verschmelze(d, kapsel(p, (0, 0, z1 + .008), (0, s * b * .92, z1 - .026), .040 * t, .038 * t), .04)
            return np.maximum(d, z0 - .015 - p[..., 2])
        w = b + .1 * t
        self._neu("rumpf", netz(name + " Rumpf", rumpf, (-.16 * t, -w, z0 - .1), (.16 * t, w, z1 + .09), .007 * t, ST))

        def becken(p):
            return np.minimum(ellipsoid(p, (0, 0, z0 + .005), (.080 * t, .105 * t, .075 * t)), 9)
        self._neu("becken", netz(name + " Becken", becken, (-.15 * t, -.18 * t, z0 - .13 * t), (.15 * t, .18 * t, z0 + .12 * t), .007 * t, HO))
        self._neu("hals", netz(name + " Hals", lambda p: kapsel(p, (0, 0, z1 - .02), (.006, 0, z1 + .09), .034 * t, .031 * t),
                               (-.07, -.07, z1 - .08), (.07, .07, z1 + .15), .005, H))
        for s, n in ((1, "L"), (-1, "R")):
            self._neu("oa" + n, glied(name + " Oberarm " + n, m["oa"], .036 * t, .029 * t, ST))
            self._neu("ua" + n, glied(name + " Unterarm " + n, m["ua"], .0265 * t, .019 * t, H))
            self._neu("os" + n, glied(name + " Oberschenkel " + n, m["os"], .058 * t, .043 * t, HO))
            self._neu("us" + n, glied(name + " Unterschenkel " + n, m["us"], .043 * t, .032 * t, HO))
            self._neu("fuss" + n, netz(name + " Fuss " + n, lambda p: np.maximum(verschmelze(ellipsoid(p, (.045 * t, 0, .008), (.085 * t, .035 * t, .035 * t)),
                      kapsel(p, (0, 0, 0), (0, 0, .05), .030 * t, .032 * t), .02), -.022 - p[..., 2]), (-.1 * t, -.07 * t, -.04), (.16 * t, .07 * t, .1), .004 * t, SCH))
            for art in (True, False):
                self._neu(("offen" if art else "zu") + n, hand(f"{name} Hand {n} {art}", m["hand"], art, H, -s))
        self._kopf(H, HA, W, S, R, LI, kind)
        self.ort, self.gier = Vector((0, 0, 0)), 0.
        self.haltung()

    def _neu(self, n, o):
        o.rotation_mode = "QUATERNION"
        self.obj[n] = o
        return o

    def _kopf(self, H, HA, W, S, R, LI, kind):
        g = self.m["kopf"] / .205

        def f(p):
            p = p / g
            d = ellipsoid(p, (-.008, 0, .125), (.086, .074, .082))
            d = verschmelze(d, ellipsoid(p, (.016, 0, .066), (.058, .055, .062)), .03)
            for s in (1, -1):
                d = verschmelze(d, ellipsoid(p, (.046, s * .030, .066), (.022, .021, .019)), .015)       # Wangen
                d = np.maximum(d, -ellipsoid(p, (.082, s * .029, .098), (.017, .017, .011)) * .7)
                d = verschmelze(d, ellipsoid(p, (.0, s * .075, .090), (.011, .008, .019)), .006)         # Ohren
            d = verschmelze(d, kapsel(p, (.069, 0, .102), (.081, 0, .079), .006, .0085), .010)            # Nase
            for s in (1, -1):
                d = verschmelze(d, ellipsoid(p, (.075, s * .007, .077), (.007, .006, .005)), .005)
            d = verschmelze(d, ellipsoid(p, (.058, 0, .025), (.014, .018, .013)), .014)                   # Kinn
            return d * g
        k = [netz(self.n + " Kopf", f, (-.11 * g, -.10 * g, -.01 * g), (.11 * g, .10 * g, .22 * g), .0030 * g, H)]

        def haar(p):
            p = p / g
            d = ellipsoid(p, (-.014, 0, .131), (.091, .082, .086))
            d = d + .0022 * np.sin(p[..., 1] * 260 + 3 * np.sin(p[..., 0] * 40))
            stirn = .143 + .10 * np.abs(p[..., 1]) + .010 * np.sin(p[..., 1] * 90)
            weg = np.minimum(p[..., 0] - .012 + (p[..., 2] - .11) * -.2, stirn - p[..., 2])
            return np.maximum(np.maximum(d, weg), .060 - p[..., 2] - p[..., 0] * .3) * g
        k.append(netz(self.n + " Haare", haar, (-.12 * g, -.10 * g, .03 * g), (.10 * g, .10 * g, .235 * g), .0030 * g, HA))
        for s in (1, -1):
            teile = [("Augapfel", (.0615, s * .029, .097), (.0125, .0135, .0098), W), ("Pupille", (.0715, s * .0285, .097), (.0040, .0062, .0066), S),
                     ("Braue", (.0725, s * .031, .1165), (.0045, .0150, .0024), R)]
            for n, o, r, mat in teile:
                k.append(netz(f"{self.n} {n}", lambda p, o=o, r=r: ellipsoid(p / g, o, r) * g, [(a - 1.2 * b) * g for a, b in zip(o, r)],
                              [(a + 1.2 * b) * g for a, b in zip(o, r)], min(r) * g / 5, mat))

        def mund(p):
            p = p / g
            q = p - np.array([0, 0, 1]) * (4.5 * p[..., 1:2]**2)
            return ellipsoid(q, (.0705, 0, .0480), (.0075, .0200, .0042)) * g
        k.append(netz(self.n + " Mund", mund, (.055 * g, -.026 * g, .040 * g), (.085 * g, .026 * g, .060 * g), .0009 * g, LI))
        for i, o in enumerate(k):
            self._neu(f"kopf{i}", o)

    # --- Haltung ------------------------------------------------------------
    @staticmethod
    def _zwei(a, z, l1, l2, knick):
        """Gelenk zwischen zwei Gliedern: a -> Knick -> z."""
        d = z - a
        l = min(d.length, (l1 + l2) * .999)
        z = a + d.normalized() * l
        x = (l1 * l1 - l2 * l2 + l * l) / (2 * l)
        h = math.sqrt(max(0, l1 * l1 - x * x))
        n = (knick - d.normalized() * knick.dot(d.normalized())).normalized()
        return a + d.normalized() * x + n * h, z

    @staticmethod
    def _achse(p, x, z):
        x = x.normalized()
        y = z.cross(x).normalized()
        return Matrix.Translation(p) @ Matrix((x, y, x.cross(y))).transposed().to_4x4()

    def haltung(self, ort=(0, 0, 0), gier=0., schritt=0., handR=None, handL=None, offenR=True, offenL=False,
                fingerR=(1, 0, 0), flaecheR=(0, 0, 1), fingerL=None, flaecheL=None, blick=(0., 0.), wippen=0.):
        """handR/L: Handgelenk in Figurkoordinaten. Rueckgabe: Lagen aller Teile in der Welt."""
        m = self.m
        V = Vector
        W = Matrix.Translation(V(ort)) @ Matrix.Rotation(gier, 4, "Z")
        hub = Matrix.Translation(V((0, 0, wippen)))
        L = {n: W @ hub for n in ("rumpf", "becken", "hals")}
        kopf = W @ hub @ Matrix.Translation(V((.006, 0, m["schulter"] + .050))) @ Matrix.Rotation(blick[0], 4, "Z") @ Matrix.Rotation(blick[1], 4, "Y")
        L.update({n: kopf for n in self.obj if n.startswith("kopf")})
        for s, n, ha, offen, fi, fl in ((1, "L", handL, offenL, fingerL, flaecheL), (-1, "R", handR, offenR, fingerR, flaecheR)):
            schw = math.sin(schritt) * s
            sch = V((0, s * m["breit"], m["schulter"] - .030 + wippen))
            haengt = ha is None
            if haengt:
                r = m["oa"] + m["ua"]
                ha, fi, fl = V((-schw * .30 * r + .03, s * (m["breit"] + .055), sch.z - r * .97)), (.12, 0, -1), (.1, -s, 0)
                offen = False
            ell, ha = self._zwei(sch, V(ha), m["oa"], m["ua"], V((-.6, s * .35, -.7)))
            L["oa" + n] = W @ self._achse(sch, ell - sch, V((0, 0, 1.)) + V((.1, .1, 0)))
            L["ua" + n] = W @ self._achse(ell, ha - ell, V((.1, .1, 1.)))
            hm = W @ self._achse(ha, V(fi or (1, 0, 0)), V(fl or (0, 0, 1)))
            L["offen" + n] = hm if offen else Matrix.Translation(V((0, 0, -9)))
            L["zu" + n] = Matrix.Translation(V((0, 0, -9))) if offen else hm
            hu = V((0, s * m["breit"] * .52, m["huefte"] + wippen))
            fuss = V((schw * m["os"] * .75, s * m["breit"] * .55, m["huefte"] - m["os"] - m["us"] + .002 + max(0, math.cos(schritt) * s) * .05 * (schritt != 0)))
            kn, fuss = self._zwei(hu, fuss, m["os"], m["us"], V((1, 0, .2)))
            L["os" + n] = W @ self._achse(hu, kn - hu, V((1, 0, .1)))
            L["us" + n] = W @ self._achse(kn, fuss - kn, V((1, 0, .1)))
            L["fuss" + n] = W @ Matrix.Translation(V((fuss.x, fuss.y, fuss.z - .032)))
        for n, x in L.items():
            self.obj[n].matrix_world = x
        self.lage = L
        return L
