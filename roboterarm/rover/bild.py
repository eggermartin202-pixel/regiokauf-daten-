"""Blender-Ansicht der Rover-Welt: Asphalt, einzelne Kiesel, Fahrzeug, Sonne."""
import math
import os
import tempfile

import bpy
import numpy as np
from mathutils import Matrix, Vector

import welt
import szene
from szene import material

szene.FARBEN.update({"Stöckchen": (.20, .11, .05), "Blatt": (.28, .22, .05)})


def netz(name, ecken, flaechen, farben=None, glatt=False):
    """Schnelles Mesh aus Dreiecken (n,3) mit optionaler Eckenfarbe."""
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(ecken))
    me.vertices.foreach_set("co", ecken.astype(np.float32).ravel())
    n = len(flaechen)
    me.loops.add(n * 3)
    me.loops.foreach_set("vertex_index", flaechen.astype(np.int32).ravel())
    me.polygons.add(n)
    me.polygons.foreach_set("loop_start", np.arange(0, n * 3, 3, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.full(n, glatt))
    if farben is not None:
        a = me.color_attributes.new("Farbe", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.c_[farben, np.ones(len(farben))].astype(np.float32).ravel())
    me.update(calc_edges=True)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def eckenfarbe(m, faktor=1.):
    k = m.node_tree.nodes.new("ShaderNodeVertexColor")
    k.layer_name = "Farbe"
    m.node_tree.links.new(k.outputs[0], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    return m


class RoverSzene(szene.Szene):
    def __init__(self, w, threads=0):
        self.w = w
        rng = np.random.default_rng(int(w.rng.integers(1 << 30)))
        self.zufall = rng
        super().__init__(w.namen, None, threads)
        self.s.cycles.max_bounces = 2

    def _ding(self, n):
        art = n.split("#")[0]
        if art == "Stöckchen":
            o = self._zylinder(n, .004, .0032, .048, mat=material(n, szene.FARBEN[art], .9))
            o.data.transform(Matrix.Rotation(math.pi / 2, 4, "Y"))
            return o
        o = super()._ding(art)
        o.name = n
        if art in ("Zigarettenstummel", "Flaschendeckel", "Riegelpapier"):       # nicht jeder sieht gleich aus
            wahl = {"Zigarettenstummel": [(.85, .42, .12), (.75, .50, .25), (.82, .78, .68)],
                    "Flaschendeckel": [(.02, .12, .65), (.65, .03, .03), (.05, .4, .1)],
                    "Riegelpapier": [(.9, .33, .02), (.55, .05, .3), (.75, .7, .1)]}[art]
            o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*wahl[int(self.zufall.integers(3))], 1)
        return o

    def _arm(self):
        super()._arm()
        sockel = self.obj.pop("base")
        orange = material("Lack", (.75, .28, .03), .45)
        dunkel = material("Chassis", (.045, .048, .055), .45, .5)
        gummi = material("Reifen", (.018, .018, .018), .9)
        teile = [sockel]
        sockel.location = (welt.ARM_X, 0, welt.SCHULTER - .03796)
        q = self._quader
        D = welt.DECK
        teile += [q("Rumpf", .12, .063, .029, (0, 0, .0545), dunkel, .006),
                  q("Deck", .078, .080, .012, (0, 0, .1105), dunkel, .004),
                  q("Seite", .10, .002, .024, (0, .114, .063), orange, .001), q("Seite", .10, .002, .024, (0, -.114, .063), orange, .001),
                  q("Mast", .006, .006, .23, (welt.KAM_ORT[0] - .045, welt.KAM_ORT[1], .35), dunkel)]
        auge = q("Kamera", .045, .012, .012, tuple(welt.KAM_ORT + welt.KAM_R[:, 2] * .024), dunkel, .003)
        auge.rotation_quaternion = Matrix(welt.KAM_R.tolist()).to_quaternion()
        teile += [auge, self._zylinder("Lidar", .019, .019, .034, (welt.LIDAR_ORT[0], 0, .10), dunkel)]
        gr = material("Behaelter", (.08, .30, .14), .5)
        B, H = welt.BOX_X, welt.BOX_H
        for dx, dy, sx, sy in ((.063, 0, .002, .09), (-.063, 0, .002, .09), (0, .088, .063, .002), (0, -.088, .063, .002)):
            teile.append(q("Behaelter", sx, sy, H / 2, (B + dx, dy, D + H / 2), gr))
        teile.append(q("Behaelter", .063, .09, .002, (B, 0, D + .002), gr))
        eltern = bpy.data.objects.new("Auto", None)
        eltern.rotation_mode = "QUATERNION"
        self.s.collection.objects.link(eltern)
        for t in teile:
            t.parent = eltern
        self.obj["Auto"] = eltern
        for n in self.w.raeder:
            r = self._zylinder(n, welt.RAD_R, welt.RAD_R, welt.RAD_B, mat=gummi)
            r.data.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
            f = self._zylinder("Felge", .020, .020, welt.RAD_B + .002, mat=orange)
            f.data.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
            f.parent = r
            for k in range(14):                               # Stollen, damit man die Drehung sieht
                a = k * math.tau / 14
                s = self._quader("Stollen", .004, welt.RAD_B * .46, .002, mat=gummi)
                s.data.transform(Matrix.Rotation(a, 4, "Y") @ Matrix.Translation((0, 0, welt.RAD_R)))
                s.parent = r
            self.obj[n] = r

    def _umgebung(self, _):
        self._boden()
        rot, weiss = material("Rot", (.6, .03, .02), .5), material("Weiss", (.8, .8, .78), .5)
        for x, y in self.w.poller:
            for k in range(5):
                self._zylinder("Poller", .04, .04, .1, (x, y, .05 + k * .1), rot if k % 2 else weiss)
        we = bpy.data.worlds.new("Himmel")
        self.s.world = we
        we.use_nodes = True
        we.node_tree.nodes["Background"].inputs[0].default_value = (.55, .72, 1, 1)
        we.node_tree.nodes["Background"].inputs[1].default_value = float(self.zufall.uniform(.35, .7))
        li = bpy.data.lights.new("Sonne", "SUN")
        li.energy, li.angle = float(self.zufall.uniform(1.6, 3.2)), .01
        self.sonne = bpy.data.objects.new("Sonne", li)
        self.s.collection.objects.link(self.sonne)
        self.neue_sonne()

    def neue_sonne(self, hoehe=None, richtung=None):
        h = hoehe or float(self.zufall.uniform(25, 70))
        a = richtung if richtung is not None else float(self.zufall.uniform(0, 360))
        self.sonne.rotation_euler = (math.radians(90 - h), 0, math.radians(a))

    def _boden(self):
        X0, X1, Y0, Y1, K = welt.X0, welt.X1, welt.Y0, welt.Y1, welt.KIES_AB
        rng = self.zufall
        grund = material("Unterboden", (.12, .09, .065), .95)
        # Welligkeit des Kieses wie in der Physik
        nx = round((X1 - X0) / welt.RASTER) + 1

        def welle(x, y):
            i = np.clip(np.round((x - X0) / welt.RASTER).astype(int), 0, nx - 1)
            j = np.clip(np.round((y - Y0) / welt.RASTER).astype(int), 0, self.w.wellen.shape[0] - 1)
            return self.w.wellen[j, i] * (x >= K)
        gx, gy = np.meshgrid(np.linspace(K, X1, 101), np.linspace(welt.KANTE_Y, Y1, 91))
        e = np.stack([gx, gy, -.006 + welle(gx, gy)], -1).reshape(-1, 3)
        i = (np.arange(90)[:, None] * 101 + np.arange(100)).ravel()
        self._lege(netz("Erde", e, np.r_[np.c_[i, i + 1, i + 102], np.c_[i, i + 102, i + 101]], glatt=True), grund)
        # Asphalt: helle und dunkle Koerner per Textur
        asp = material("Asphalt", (.07, .07, .072), .9)
        nt = asp.node_tree
        v, f, ko = nt.nodes.new("ShaderNodeTexVoronoi"), nt.nodes.new("ShaderNodeValToRGB"), nt.nodes.new("ShaderNodeTexCoord")
        v.inputs["Scale"].default_value = 170
        t = float(rng.uniform(.7, 1.5))
        el = f.color_ramp.elements
        el[0].color, el[1].color = (*(.035 * t,) * 3, 1), (.23 * t, .22 * t, .205 * t, 1)
        el.new(.55).color = (.085 * t, .083 * t, .08 * t, 1)
        nt.links.new(ko.outputs["Object"], v.inputs["Vector"])
        nt.links.new(v.outputs["Color"], f.inputs[0])
        nt.links.new(f.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
        q = [(X0 - 3, welt.KANTE_Y), (K, welt.KANTE_Y), (K, Y1 + 3), (X0 - 3, Y1 + 3)]
        self._lege(netz("Asphalt", np.array([(*p, .0008) for p in q]), np.array([[0, 1, 2], [0, 2, 3]])), asp)
        # Kiesel: jeder Stein ein eigener kleiner Koerper, gleiche Lage wie in der Physik
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
        ku = bpy.context.object
        ev = np.array([x.co[:] for x in ku.data.vertices])
        fl = np.array([p.vertices[:] for p in ku.data.polygons])
        bpy.data.objects.remove(ku)
        st = self.w.steine
        n, m = len(st), len(ev)
        k = ev[None] * (1 + rng.normal(0, .07, (n, m, 1)))
        k = k * st[:, None, 3:6]
        c, s = np.cos(st[:, 6])[:, None], np.sin(st[:, 6])[:, None]
        z0 = st[:, 2] + welle(st[:, 0], st[:, 1])
        ec = np.stack([k[..., 0] * c - k[..., 1] * s + st[:, 0:1], k[..., 0] * s + k[..., 1] * c + st[:, 1:2],
                       k[..., 2] + z0[:, None]], -1).reshape(-1, 3)
        grund_t = np.array([(.30, .28, .25), (.42, .38, .32), (.20, .19, .18), (.52, .49, .44), (.34, .25, .18), (.62, .60, .56)])
        fa = grund_t[rng.choice(6, n, p=[.3, .25, .2, .12, .09, .04])] * rng.uniform(.75, 1.2, (n, 1)) * rng.uniform(.75, 1.15)
        self._lege(netz("Kies", ec, (fl[None] + np.arange(n)[:, None, None] * m).reshape(-1, 3),
                        np.repeat(fa, m, 0), True), eckenfarbe(material("Kies", (.4, .4, .4), .85)))
        # Bordsteinkante und tiefer liegende Strasse
        self._quader("Bord", (X1 - X0 + 3) / 2, .02, .06, ((X0 + X1 - 3) / 2, welt.KANTE_Y - .02, -.0605), material("Beton", (.45, .44, .42), .85))
        self._quader("Strasse", 6, 1.5, .01, (1, welt.KANTE_Y - 1.5, -welt.KANTE_TIEFE - .01), material("Strasse", (.06, .06, .065), .9))
        self._quader("Wiese", 6, 3, .01, (1, Y1 + 2.98, -.012), material("Wiese", (.07, .16, .03), .95))

    def _kameras(self, _):
        def neu(name):
            c = bpy.data.cameras.new(name)
            c.clip_start = .01
            o = bpy.data.objects.new(name, c)
            self.s.collection.objects.link(o)
            return o
        self.auge = neu("Fahrzeugkamera")
        self.auge.data.angle = welt.BILD_FOV
        self.auge.parent = self.obj["Auto"]
        self.auge.location = welt.KAM_ORT
        self.auge.rotation_euler = Matrix(welt.KAM_R.tolist()).to_euler()
        self.zuschauer = neu("Zuschauer")
        self.zuschauer.data.lens = 35
        self.s.camera = self.zuschauer

    def blick(self, ort, ziel):
        self.zuschauer.location = ort
        self.zuschauer.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat("-Z", "Y").to_euler()

    def kamerabild(self, lagen, seed, proben=4):
        from PIL import Image
        self.setze(lagen)
        c = self.s.cycles
        c.use_denoising, c.use_adaptive_sampling = False, False
        with tempfile.TemporaryDirectory() as t:
            self.rendern(self.auge, welt.BILD_B, welt.BILD_H, proben, f"{t}/b.png", seed)
            return np.array(Image.open(f"{t}/b.png").convert("RGB"))
