"""Blender-Szene: Stand mit Markise, Arm, Kassette, Kind und Betreuung."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import figur
import sehen
import stand
import szene
from verhalten import ENDE, FAECHER, KUGEL

T = stand.TISCH
WEG = Matrix.Translation((0, 0, -20))


class StandSzene(szene.Szene):
    """Koordinaten wie in der Physik: z=0 ist die Tischplatte, der Boden liegt bei -0.75."""

    def __init__(self, namen, threads=0):
        class Kam:
            fov = sehen.FOV
        super().__init__(namen, Kam, threads)

    def _ding(self, n):
        i = int(n[5:])
        f = [(.80, .03, .05), (.02, .30, .75), (.95, .55, .02), (.10, .55, .10), (.60, .08, .50), (.95, .25, .35)][i % stand.FARBEN]
        bpy.ops.mesh.primitive_uv_sphere_add(radius=KUGEL / 2, segments=40, ring_count=24)
        o = bpy.context.object
        o.name = n
        m = szene.material(n, f, .18)
        m.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = .7
        self._lege(o, m, True)
        weiss = szene.material("Stiel", (.88, .88, .86), .5)
        s = self._zylinder("Stiel", .002, .002, ENDE - .010, (0, 0, -(ENDE + .010) / 2), weiss)
        w = self._zylinder("Wickel", .0045, .0085, .012, (0, 0, -KUGEL / 2 - .002), m)
        for k in (s, w):
            k.parent = o
        return o

    def _umgebung(self, kam):
        q, M = self._quader, szene.material
        weiss, rot, holz = M("Weiß", (.86, .85, .82), .7), M("Rot", (.72, .05, .06), .7), szene.holz()
        platte = q("Tischplatte", .36, .46, .012, (-.12, 0, -.012), holz, .004)
        platte.rotation_mode = "XYZ"
        n = 12                                                # gestreiftes Tischtuch vorn
        for i in range(n):
            q("Tuch", .004, .46 / n, .30, (.243, -.46 + .92 * (i + .5) / n, -.325), rot if i % 2 else weiss)
        for y in (-.462, .462):
            q("Seite", .36, .004, .36, (-.12, y, -.385), weiss)
        alu = M("Pfosten", (.8, .8, .8), .4, .4)
        for x in (-.46, .23):
            for y in (-.50, .50):
                q("Pfosten", .012, .012, 1.0, (x, y, T * 0 + .25), alu)
        for i in range(14):                                   # Markise
            o = q("Markise", .47, 1.16 / 14 / 2, .006, (-.08, -.58 + 1.16 * (i + .5) / 14, 1.24), rot if i % 2 else weiss)
            o.rotation_mode = "XYZ"
            o.rotation_euler = (0, .16, 0)
            z = q("Volant", .004, 1.16 / 14 / 2, .045, (.385, -.58 + 1.16 * (i + .5) / 14, 1.125), rot if i % 2 else weiss, .003)
        for txt, gr, z, mat in (("LUTSCHER", .105, -.22, M("Schrift", (.05, .12, .35), .5)), ("vom Roboter", .062, -.32, M("Schrift2", (.05, .12, .35), .5))):
            c = bpy.data.curves.new(txt, "FONT")
            c.body, c.size, c.align_x, c.extrude = txt, gr, "CENTER", .001
            o = bpy.data.objects.new(txt, c)
            o.matrix_world = Matrix.Translation((.256, 0, z)) @ Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0))).to_4x4()
            c.materials.append(mat)
            self.s.collection.objects.link(o)
        q("Schild", .002, .33, .10, (.250, 0, -.235), M("Schildgrund", (.93, .92, .88), .6), .002)
        # Kassette
        ka, xs, ys = M("Kassette", (.05, .25, .50), .45), sorted({x for x, _ in FAECHER}), sorted({y for _, y in FAECHER})
        q("Kassette", (xs[-1] - xs[0]) / 2 + .028, ys[-1] + .034, .033, ((xs[0] + xs[-1]) / 2, 0, .033), ka, .005)
        loch = M("Loch", (.01, .01, .01), .9)
        for x, y in FAECHER:
            self._zylinder("Loch", .0045, .0045, .0006, (x, y, .0664), loch)
        sx, sy = stand.SCHALE
        for dx, dy, a, b in ((.065, 0, .003, .065), (-.065, 0, .003, .065), (0, .065, .065, .003), (0, -.065, .065, .003)):
            q("Schale", a, b, .02, (sx + dx, sy + dy, .02), ka, .001)
        # Gruener Knopf fuer die Kinder auf einer Konsole vorn, roter Not-Aus fuer die Betreuung
        kx, ky = stand.KNOPF
        q("Konsole", .040, .042, .012, (kx, ky, .006), M("Gelb", (.85, .60, .03), .5), .005)
        self.knopf = self._zylinder("Knopf", .024, .023, .016, (kx, ky, .026), M("Grün", (.03, .50, .10), .3))
        kx, ky = stand.STOPP
        q("Not-Aus-Gehäuse", .032, .032, .016, (kx, ky, .016), M("Gelb2", (.85, .60, .03), .5), .005)
        self._zylinder("Not-Aus", .021, .024, .018, (kx, ky, .042), rot)
        # Laptop
        gr = M("Laptop", (.10, .10, .11), .4, .5)
        q("Laptop", .10, .13, .007, (-.33, .30, .007), gr, .003)
        b = q("Deckel", .004, .13, .085, (-.232, .30, .09), gr, .002)
        b = q("Anzeige", .001, .12, .075, (-.2365, .30, .09), M("Anzeige", (.10, .35, .60), .3))
        # Kamera auf dem Unterarm
        self.linse = q("Armkamera", .010, .016, .009, (0, 0, 0), M("Kamera", (.02, .02, .02), .3), .002)
        self.halter = q("Kamerahalter", .030, .008, .003, (0, 0, 0), alu, .001)
        self.linse2 = self._zylinder("Linse", .006, .006, .004, (0, 0, 0), M("Glas", (.05, .08, .16), .05))
        # Boden, Hintergrund, Licht
        bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -T))
        g = M("Wiese", (.16, .30, .08), .95)
        nt = g.node_tree
        ra, ko, fa = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeValToRGB")
        ra.inputs["Scale"].default_value, ra.inputs["Detail"].default_value = 14, 5
        fa.color_ramp.elements[0].color, fa.color_ramp.elements[1].color = (.09, .19, .04, 1), (.24, .38, .12, 1)
        nt.links.new(ko.outputs["Object"], ra.inputs["Vector"])
        nt.links.new(ra.outputs[0], fa.inputs[0])
        nt.links.new(fa.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
        self._lege(bpy.context.object, g)
        rng = np.random.default_rng(3)
        laub = [M(f"Laub{i}", f, .9) for i, f in enumerate(((.07, .20, .05), (.10, .25, .06), (.05, .15, .05)))]
        for _ in range(34):                                   # Buesche im Hintergrund
            w, r = rng.uniform(-math.pi, math.pi), rng.uniform(6, 9)
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=rng.uniform(.6, 1.3), location=(r * math.cos(w), r * math.sin(w), -T + .3))
            self._lege(bpy.context.object, laub[rng.integers(3)], True)
        w = bpy.data.worlds.new("Himmel")
        self.s.world = w
        w.use_nodes = True
        w.node_tree.nodes["Background"].inputs[0].default_value = (.62, .78, 1, 1)
        w.node_tree.nodes["Background"].inputs[1].default_value = .85
        li = bpy.data.lights.new("Sonne", "SUN")
        li.energy, li.angle = 2.6, .06
        o = bpy.data.objects.new("Sonne", li)
        o.rotation_euler = (.55, .55, .2)
        self.s.collection.objects.link(o)
        self.kind = figur.Figur("Kind")
        self.betreuung = figur.Figur("Betreuung", 1.72, False, (.60, .35, .24), (.03, .018, .012), (.10, .30, .55), (.05, .05, .06))

    def _kameras(self, kam):
        super()._kameras(type("K", (), dict(fov=sehen.FOV, x=0, y=0, z=0, breite=0, hoehe=0)))
        self.auge.rotation_mode = "QUATERNION"

    def blick(self, ort, ziel, brennweite=35):
        z = self.zuschauer
        z.location, z.data.lens = ort, brennweite
        z.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat("-Z", "Y").to_euler()

    def stelle(self, lagen, p):
        """Alles auf einen Zeitpunkt stellen: Arm und Lutscher aus der Physik, Figuren aus ihren Parametern."""
        self.setze(lagen)
        o, q = lagen["L3"]
        L3 = Matrix.Translation(o) @ self.obj["L3"].rotation_quaternion.to_matrix().to_4x4()
        self.linse.matrix_world = L3 @ Matrix.Translation(sehen.KAM_ORT - [0, 0, .010])
        self.halter.matrix_world = L3 @ Matrix.Translation(sehen.KAM_ORT + [.036, 0, -.016])
        self.linse2.matrix_world = L3 @ Matrix.Translation(sehen.KAM_ORT - [0, 0, .003])
        self.knopf.location.z = .026 - .007 * (p["druck"] > .5)
        k = p["kind"]
        if k is None:
            for t in self.kind.obj.values():
                t.matrix_world = WEG
        else:
            g = k["g"] / 1.18
            for teil, f in (("Shirt", k["hemd"]), ("Hose", k["hose"])):
                bpy.data.materials["Kind " + teil].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*f, 1)
            wink = {}
            if k["winkt"] is not None:
                a = .35 * math.sin(k["winkt"] * 9)
                wink = dict(handL=(.10, .24 + .10 * math.sin(a), 1.10), offenL=True, fingerL=(.05, math.sin(a), math.cos(a)), flaecheL=(1, 0, 0))
            S = Matrix.Diagonal((g, g, g, 1))
            self.kind.haltung((0, 0, 0), 0., k["schritt"], None if k["unten"] else [x / g for x in k["hand"]], offenR=k["offen"], fingerR=k["fi"],
                              flaecheR=k["fl"], blick=(0, k["blick"]), wippen=k["wippen"], **wink)
            W = Matrix.Translation((*k["ort"], -T)) @ Matrix.Rotation(k["gier"], 4, "Z") @ S
            for n, x in self.kind.lage.items():
                self.kind.obj[n].matrix_world = W @ x
        e = p.get("erwachsener")
        if e is not None:                                     # Test: Erwachsener als Besucher
            self.betreuung.haltung((e, .1, -T), math.pi)
            return
        self.betreuung.haltung((-.80, -.42, -T), 0., blick=(.25, .15))

    def kamerabild(self, lagen, p, q, seed, proben=6):
        import tempfile
        from PIL import Image
        self.stelle(lagen, p)
        o, R = sehen.kamerapose(q)
        self.auge.location = o
        self.auge.rotation_quaternion = Matrix(np.stack([R[:, 0], -R[:, 1], -R[:, 2]], 1).tolist()).to_quaternion()
        c = self.s.cycles
        c.use_denoising, c.max_bounces = False, 2
        with tempfile.TemporaryDirectory() as t:
            self.rendern(self.auge, sehen.B, sehen.H, proben, f"{t}/b.png", seed)
            return np.array(Image.open(f"{t}/b.png").convert("RGB"))
