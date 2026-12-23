"""Blender-Szene: Original-Meshes des Arms, Gegenstaende, Kamera, Licht."""
import math
import os
import tempfile

import bpy
import addon_utils
import numpy as np
from mathutils import Matrix, Quaternion, Vector, noise

import arm
from gehirn import TONNE

HIER = os.path.dirname(os.path.abspath(__file__))
FARBEN = {
    "Papierkugel": (.85, .85, .82), "Kaffeekapsel": (.03, .32, .12), "Flaschendeckel": (.02, .12, .65),
    "Riegelpapier": (.9, .33, .02), "Getränkedose": (.55, .57, .6), "Spielzeugauto": (.7, .02, .02),
    "Zigarettenstummel": (.85, .42, .12), "Kronkorken": (.75, .55, .08),
    "USB-Stick": (.30, .05, .45),
}


def material(name, farbe, rau=.5, metall=0.):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*farbe, 1)
    b.inputs["Roughness"].default_value = rau
    b.inputs["Metallic"].default_value = metall
    return m


def holz():
    m = material("Holz", (.3, .18, .1), .55)
    nt = m.node_tree
    ko, sk = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
    ra, fa = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeValToRGB")
    sk.inputs["Scale"].default_value = (2, 24, 1)
    ra.inputs["Scale"].default_value = 2.5
    ra.inputs["Detail"].default_value = 2
    fa.color_ramp.elements[0].color = (.17, .095, .05, 1)
    fa.color_ramp.elements[1].color = (.34, .21, .12, 1)
    nt.links.new(ko.outputs["Object"], sk.inputs["Vector"])
    nt.links.new(sk.outputs["Vector"], ra.inputs["Vector"])
    nt.links.new(ra.outputs[0], fa.inputs[0])
    nt.links.new(fa.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


class Szene:
    def __init__(self, namen, kam, threads=0):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        addon_utils.enable("cycles")
        self.s = s = bpy.context.scene
        s.render.engine = "CYCLES"
        s.cycles.device = "CPU"
        s.cycles.use_denoising = True
        s.cycles.max_bounces = 4
        s.render.use_persistent_data = True
        s.view_settings.view_transform = "Standard"
        if threads:
            s.render.threads_mode, s.render.threads = "FIXED", threads
        self.obj = {}
        self._arm()
        for n in namen:
            self.obj[n] = self._ding(n)
        self._umgebung(kam)
        self._kameras(kam)

    def _lege(self, o, mat, glatt=False):
        o.data.materials.clear()
        o.data.materials.append(mat)
        if glatt:
            o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
        o.rotation_mode = "QUATERNION"
        return o

    def _arm(self):
        schwarz = material("Aluminium schwarz", (.035, .036, .04), .38, .6)
        orange = material("Backe", (.75, .22, .02), .4, .2)
        # Mesh-Versatz aus der URDF des Herstellers
        for n, v in (("base", (0, 0, 0)), ("L1", (0, 0, 0)), ("L2", (0, 0, -.03796)),
                     ("L3", (-.03, 0, -.27477)), ("L4", (-.03, 0, -.49076))):
            bpy.ops.wm.stl_import(filepath=f"{HIER}/meshes/{n}.stl")
            o = bpy.context.object
            o.name = n
            o.data.transform(Matrix.Translation(v))
            self._lege(o, orange if n == "L4" else schwarz)
            self.obj[n] = o
        self.obj["base"].location = (0, 0, arm.SCHULTER_Z - .03796)

    def _quader(self, name, hx, hy, hz, ort=(0, 0, 0), mat=None, fase=0.):
        bpy.ops.mesh.primitive_cube_add(size=2, location=ort)
        o = bpy.context.object
        o.name = name
        o.data.transform(Matrix.Diagonal((hx, hy, hz, 1)))
        if fase:
            b = o.modifiers.new("Fase", "BEVEL")
            b.width, b.segments = fase, 3
        return self._lege(o, mat)

    def _zylinder(self, name, r1, r2, h, ort=(0, 0, 0), mat=None):
        bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r1, radius2=r2, depth=h, location=ort)
        o = bpy.context.object
        o.name = name
        b = o.modifiers.new("Fase", "BEVEL")
        b.width, b.segments, b.limit_method = min(r1, h) * .12, 3, "ANGLE"
        return self._lege(o, mat)

    def _ding(self, n):
        from sim import DINGE
        _, form, g, _, h = DINGE[n]
        mat = material(n, FARBEN[n], .45, .5 if n in ("Kaffeekapsel", "Kronkorken", "Getränkedose") else 0.)
        if form == "sphere":
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1)
            o = bpy.context.object
            for v in o.data.vertices:
                c = v.co.normalized()
                v.co = c * g[0] * (1.02 - .30 * abs(noise.noise(c * 2.6)) - .12 * abs(noise.noise(c * 6)))
            o.name = n
            return self._lege(o, mat)
        if form == "liegend":                                # Filter orange, Papierrest hell, Asche dunkel
            o = self._zylinder(n, g[0], g[0], g[1] * 2, mat=mat)
            o.data.transform(Matrix.Rotation(math.pi / 2, 4, "Y"))
            for x, l, f in ((.008, .010, (.85, .85, .8)), (.0132, .002, (.05, .05, .05))):
                t = self._zylinder("Papier", g[0] * 1.03, g[0] * 1.03, l, mat=material("Papier", f, .8))
                t.data.transform(Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
                t.parent = o
            return o
        if form == "cylinder":
            o = self._zylinder(n, g[0], g[0] * (.8 if n == "Kaffeekapsel" else 1), g[1] * 2, mat=mat)
            if n == "Getränkedose":
                t = self._zylinder("Banderole", g[0] * 1.004, g[0] * 1.004, g[1] * 1.6, mat=material("Banderole", (.05, .45, .5), .4))
                t.parent = o
            return o
        o = self._quader(n, *g, mat=mat, fase=min(g) * .3)
        if n == "Spielzeugauto":
            gummi = material("Reifen", (.02, .02, .02), .8)
            k = self._quader("Kabine", .014, .012, .004, (-.004, 0, .0125), material("Scheibe", (.05, .1, .15), .1))
            k.parent = o
            for x in (-.02, .02):
                for y in (-.0135, .0135):
                    r = self._zylinder("Rad", .007, .007, .004, (x, y, -.0062), gummi)
                    r.rotation_quaternion = Quaternion((1, 0, 0), math.pi / 2)
                    r.parent = o
        return o

    def _umgebung(self, kam):
        bpy.ops.mesh.primitive_plane_add(size=6)
        self._lege(bpy.context.object, holz()).name = "Boden"
        tx, ty = TONNE[1] * math.cos(TONNE[0]), TONNE[1] * math.sin(TONNE[0])
        t = material("Tonne", (.10, .28, .16), .6)
        for dx, dy, sx, sy in ((.08, 0, .003, .083), (-.08, 0, .003, .083), (0, .08, .083, .003), (0, -.08, .083, .003)):
            self._quader("Tonne", sx, sy, .06, (tx + dx, ty + dy, .06), t)
        alu = material("Mast", (.5, .5, .52), .35, .8)
        self._quader("Mast", .01, .01, .45, (-.16, 0, .45), alu)
        self._quader("Ausleger", (kam.x + .16) / 2, .008, .008, ((kam.x - .16) / 2, 0, .89), alu)
        self._quader("Webcam", .022, .035, .012, (kam.x, 0, kam.z + .02), material("Webcam", (.03, .03, .03), .4))
        w = bpy.data.worlds.new("Welt")
        self.s.world = w
        w.use_nodes = True
        w.node_tree.nodes["Background"].inputs[0].default_value = (.75, .85, 1, 1)
        w.node_tree.nodes["Background"].inputs[1].default_value = .55
        li = bpy.data.lights.new("Deckenlicht", "AREA")
        li.energy, li.size = 38, 1.4
        o = bpy.data.objects.new("Deckenlicht", li)
        o.location = (.9, -.9, 1.9)
        o.rotation_euler = (Vector((.2, 0, 0)) - o.location).to_track_quat("-Z", "Y").to_euler()
        self.s.collection.objects.link(o)

    def _kameras(self, kam):
        def neu(name):
            c = bpy.data.cameras.new(name)
            c.clip_start = .005
            o = bpy.data.objects.new(name, c)
            self.s.collection.objects.link(o)
            return o
        self.auge = neu("Roboterkamera")
        self.auge.data.angle = kam.fov
        self.auge.location = (kam.x, kam.y, kam.z)
        self.auge.rotation_euler = (0, 0, -math.pi / 2)
        self.zuschauer = neu("Zuschauer")
        self.zuschauer.data.lens = 34
        self.zuschauer.location = (1.0, -.72, .62)
        self.zuschauer.rotation_euler = (Vector((.13, .04, .12)) - self.zuschauer.location).to_track_quat("-Z", "Y").to_euler()
        self.s.camera = self.zuschauer
        self.kam = kam

    def setze(self, lagen):
        for n, (p, q) in lagen.items():
            self.obj[n].location = p
            self.obj[n].rotation_quaternion = q

    def rendern(self, kamera, b, h, proben, pfad, seed=0):
        s = self.s
        s.camera = kamera
        s.render.resolution_x, s.render.resolution_y = b, h
        s.cycles.samples, s.cycles.seed = proben, seed % 100000
        s.render.filepath = pfad
        bpy.ops.render.render(write_still=True)

    def kamerabild(self, lagen, seed, voll=False):
        from PIL import Image
        self.setze(lagen)
        with tempfile.TemporaryDirectory() as t:
            # Wenige Strahlen, kein Entrauschen: schnell, und das Bild rauscht wie eine billige Webcam.
            c = self.s.cycles
            c.use_denoising, c.max_bounces, c.use_adaptive_sampling = False, 1, False
            # Nur den Arbeitsbereich rendern spart die halbe Zeit; ausserhalb sucht das Gehirn ohnehin nicht.
            r = self.s.render
            r.use_border = not voll
            r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0, 1, .20, .82
            self.rendern(self.auge, self.kam.breite, self.kam.hoehe, 4, f"{t}/b.png", seed)
            r.use_border = False
            c.use_denoising, c.max_bounces, c.use_adaptive_sampling = True, 4, True
            return np.array(Image.open(f"{t}/b.png").convert("RGB"))
