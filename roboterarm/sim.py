"""Simulierte Welt: MuJoCo rechnet die Physik, Blender rendert das Kamerabild."""
import math
import os

import mujoco
import numpy as np

import arm
from gehirn import ARBEIT_PHI, Kamera, TONNE

# name: (Muell?, Form, Halbmasse/Radius in m, Masse kg, Hoehe m)
DINGE = {
    "Papierkugel":   (True,  "sphere",   (.019,),            .005, .036),
    "Kaffeekapsel":  (True,  "cylinder", (.0185, .014),      .004, .028),
    "Flaschendeckel": (True, "cylinder", (.015, .0075),      .003, .015),
    "Riegelpapier":  (True,  "box",      (.040, .013, .009), .006, .018),
    "Zigarettenstummel": (True, "liegend", (.004, .014),     .002, .008),   # echt ca. 0,3 g; leichter wird der Kontakt zu weich
    "Kronkorken":    (True,  "cylinder", (.0145, .003),      .002, .006),
    "Getränkedose":  (True,  "cylinder", (.033, .0575),      .015, .115),
    "Spielzeugauto": (False, "box",      (.034, .015, .013), .035, .026),
    "USB-Stick":     (False, "box",      (.026, .009, .005), .010, .010),   # wird nie gezeigt!
}
SCHRITT, BILDRATE = .001, 25
STEPS_RAD = 2 * math.pi / 4096


REIBUNG_BACKEN = float(os.environ.get("REIBUNG", 1.0))   # Gummi auf den Backen; blankes Metall ca. 0.6


def mjcf(lagen):
    tx, ty = TONNE[1] * math.cos(TONNE[0]), TONNE[1] * math.sin(TONNE[0])
    pi2 = arm.SCHULTER_Z
    koerper = ""
    for n, (x, y, yaw) in lagen.items():
        _, form, g, m, h = DINGE[n]
        lage = ""
        if form == "liegend":
            form, lage = "cylinder", 'euler="0 1.5708 0"'
        koerper += (f'<body name="{n}" pos="{x} {y} {h / 2 + .002}" euler="0 0 {yaw}"><freejoint/>'
                    f'<geom type="{form}" size="{" ".join(map(str, g))}" mass="{m}" {lage} class="ding"/></body>')
    wand = "".join(
        f'<geom type="box" pos="{tx + dx} {ty + dy} .06" size="{sx} {sy} .06" class="welt"/>'
        for dx, dy, sx, sy in ((.08, 0, .003, .083), (-.08, 0, .003, .083), (0, .08, .083, .003), (0, -.08, .083, .003)))
    return f"""<mujoco><compiler angle="radian"/>
<option timestep="{SCHRITT}" cone="elliptic" impratio="50" noslip_iterations="8" integrator="implicitfast"/>
<default>
 <default class="welt"><geom contype="2" conaffinity="3" friction=".6 .005 .0005"/></default>
 <default class="ding"><geom contype="2" conaffinity="3" condim="6" friction=".6 .003 .0008" solref=".004 1" solimp=".95 .99 .0005"/></default>
 <default class="arm"><geom contype="1" conaffinity="2" condim="4" friction="{REIBUNG_BACKEN} .003 .0005" mass="0"/></default>
</default>
<worldbody>
 <geom type="plane" size="2 2 .1" class="welt"/>{wand}
 <body name="L1" pos="0 0 {pi2 - .03796}"><inertial pos="0 0 .02" mass=".22" diaginertia="2e-4 2e-4 2e-4"/>
  <joint name="base" axis="0 0 1" range="-3.14 3.14" damping=".3" armature=".02"/>
  <body name="L2" pos="0 0 .03796"><inertial pos=".01 0 .13" mass=".14" diaginertia="8e-4 8e-4 1e-4"/>
   <joint name="shoulder" axis="0 1 0" range="-1.57 1.57" damping=".5" armature=".03"/>
   <geom class="arm" type="capsule" fromto="0 0 .03 0 0 .2" size=".02"/>
   <body name="L3" pos=".03 0 .23682"><inertial pos="0 0 .13" mass=".15" diaginertia="8e-4 8e-4 1e-4"/>
    <joint name="elbow" axis="0 1 0" range="0 3.14" damping=".4" armature=".02"/>
    <geom class="arm" type="capsule" fromto="0 0 .03 0 0 .16" size=".012"/>
    <geom class="arm" type="box" pos=".002 0 .195" size=".018 .016 .025"/>
    <geom class="arm" type="box" pos=".0017 .0112 0.24799" size="0.0175 .002 0.02"/>
    <geom class="arm" type="box" pos=".0017 .0112 0.27199" size="0.012 .002 0.004"/>
    <geom class="arm" type="box" pos=".0017 .0112 0.27999" size="0.0055 .002 0.004"/>
    <body name="L4" pos="0 0 .21599"><inertial pos="0 0 .02" mass=".02" diaginertia="1e-5 1e-5 1e-5"/>
     <joint name="hand" axis="-1 0 0" range="-2.06 0" damping=".02" armature=".002"/>
    <geom class="arm" type="box" pos=".0017 .0031 0.032" size="0.0175 .002 0.02"/>
    <geom class="arm" type="box" pos=".0017 .0031 0.056" size="0.012 .002 0.004"/>
    <geom class="arm" type="box" pos=".0017 .0031 0.064" size="0.0055 .002 0.004"/>
    </body></body></body></body>
 {koerper}
</worldbody>
<actuator>
 <position joint="base" kp="60" kv="3" forcerange="-2.9 2.9"/>
 <position joint="shoulder" kp="150" kv="6" forcerange="-5.8 5.8"/>
 <position joint="elbow" kp="80" kv="3" forcerange="-2.9 2.9"/>
 <position joint="hand" kp="4" kv=".08" forcerange="-.45 .45"/>
</actuator></mujoco>"""


def zufallslagen(rng, namen):
    """Verteilt die Dinge zufaellig, ohne dass sie sich beruehren."""
    lagen = {}
    for n in sorted(namen, key=lambda n: -max(DINGE[n][2])):
        for _ in range(5000):
            r, phi = rng.uniform(.19, .41), rng.uniform(-1, 1) * (ARBEIT_PHI - .1)
            x, y = r * math.cos(phi), r * math.sin(phi)
            if all(math.hypot(x - a, y - b) > .095 for a, b, _ in lagen.values()):
                lagen[n] = (x, y, rng.uniform(-math.pi, math.pi))
                break
        else:
            raise RuntimeError("kein Platz")
    return lagen


class SimWelt:
    def __init__(self, lagen, seed=0, kam=None, aufnahme=False, threads=0, sehen=True):
        self.rng = np.random.default_rng(seed)
        self.m = mujoco.MjModel.from_xml_string(mjcf(lagen))
        self.d = mujoco.MjData(self.m)
        self.kam = kam or Kamera()
        self.namen = list(lagen)
        self.koerper = ["L1", "L2", "L3", "L4"] + self.namen
        self.szene = None
        if sehen:                                            # ohne Blender: reiner Physiktest
            import szene
            self.szene = szene.Szene(self.namen, self.kam, threads)
        self.aufnahme, self.bilder, self.zaehler = aufnahme, [], 0
        s, e = arm.ik(TONNE[1], TONNE[2])
        self.d.qpos[:4] = self.d.ctrl[:4] = TONNE[0], s, e, 0
        self.laufe(.6)

    # --- Schnittstelle fuer das Gehirn -------------------------------------
    def bild(self):
        self.laufe(.2)
        return self.szene.kamerabild(self.lagen(), int(self.rng.integers(1 << 30)), self.aufnahme)

    def leeres_bild(self):
        weg = {n: (np.array([0, 0, -5.]), np.array([1., 0, 0, 0])) for n in self.namen}
        return self.szene.kamerabild({**self.lagen(), **weg}, 1, self.aufnahme)

    def sende(self, cmd):
        assert cmd["T"] == 102
        # Datenblatt: Wiederholgenauigkeit ca. +-4 mm. Als zufaelliger Gelenkfehler nachgebildet.
        fehler = np.clip(self.rng.normal(0, .004, 3), -.008, .008)
        ziel = np.array([cmd["base"] + fehler[0], cmd["shoulder"] + fehler[1],
                         cmd["elbow"] + fehler[2], cmd["hand"] - math.pi])
        # Jedes Gelenk faehrt wie der echte Servo sein eigenes Trapezprofil.
        v, acc = cmd["spd"] * STEPS_RAD, cmd["acc"] * 100 * STEPS_RAD
        start = self.d.ctrl[:4].copy()
        weg, richtung = np.abs(ziel - start), np.sign(ziel - start)
        vmax = np.minimum(v, np.sqrt(weg * acc))
        ta = vmax / acc
        dauer = np.where(weg > 0, weg / np.maximum(vmax, 1e-9) + ta, 0)
        t = 0.
        while t < dauer.max():
            t += SCHRITT
            tt = np.minimum(t, dauer)
            s = np.where(tt < ta, acc * tt**2 / 2,
                         np.where(tt < dauer - ta, vmax * (tt - ta / 2), weg - acc * (dauer - tt)**2 / 2))
            self.d.ctrl[:4] = start + richtung * s
            self._schritt()
        self.d.ctrl[:4] = ziel
        self.laufe(.12)

    def status(self):
        q = self.d.qpos
        return {"T": 1051, "b": q[0], "s": q[1], "e": q[2], "t": q[3] + math.pi}

    # --- intern ------------------------------------------------------------
    def _schritt(self):
        mujoco.mj_step(self.m, self.d)
        if self.aufnahme and self.zaehler % round(1 / BILDRATE / SCHRITT) == 0:
            self.bilder.append(np.stack([np.r_[p, q] for p, q in self.lagen().values()]))
        self.zaehler += 1

    def laufe(self, sek):
        for _ in range(round(sek / SCHRITT)):
            self._schritt()

    def lagen(self):
        return {n: (self.d.body(n).xpos.copy(), self.d.body(n).xquat.copy()) for n in self.koerper}

    def in_tonne(self, n):
        tx, ty = TONNE[1] * math.cos(TONNE[0]), TONNE[1] * math.sin(TONNE[0])
        x, y, _ = self.d.body(n).xpos
        return abs(x - tx) < .08 and abs(y - ty) < .08
