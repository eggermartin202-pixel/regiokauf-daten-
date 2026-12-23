"""Rover-Welt: UGV Rover + RoArm-M2-S + Behaelter auf Asphalt und Kies, mit simulierten Sensoren.

Fahrzeugkoordinaten: x nach vorn, y nach links, Ursprung = Fahrzeugmitte auf Bodenhoehe.
Fahrgestellmasse stammen aus der Masszeichnung von Waveshare. Geschaetzt sind Massenverteilung,
Motormoment und Reibung. Die Kiesel liegen fest; in echt rollen sie weg.
"""
import math
import os
import re
import sys

import mujoco
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import arm  # noqa: E402
import sim  # noqa: E402

# --- Fahrzeug ---------------------------------------------------------------
DECK = .12255
RAD_R, RAD_B, RAD_X, RAD_Y = .040, .0425, .0862, .0905
ARM_X = .050                                  # Arm sitzt vorn auf dem Deck
SCHULTER = DECK + .12306
BOX_X, BOX_H = -.135, .080                    # Muellbehaelter hinten
KAM_ORT = np.array([.10, .10, .55])           # Kamera am Mast vorn links, der Arm schwenkt rechts herum
KAM_ZIEL = np.array([.42, 0., 0.])
LIDAR_ORT = np.array([.13, 0., .11])
KLIPPE = [np.array([.125, s * .10, .08]) for s in (1, -1)]    # Abstandssensoren vorn, schraeg nach unten
KLIPPE_RICHTUNG = np.array([math.sin(math.radians(50)), 0, -math.cos(math.radians(50))])
BILD_B, BILD_H, BILD_FOV = 960, 720, math.radians(65)
BILD_F = BILD_B / 2 / math.tan(BILD_FOV / 2)
V_MAX, W_MAX = .25, 1.2

# --- Gelaende ----------------------------------------------------------------
X0, X1, Y0, Y1 = -.8, 3.2, -1.0, 1.0
KIES_AB = 1.2                                 # links davon Asphalt, rechts Kies
KANTE_Y, KANTE_TIEFE = -.78, .12              # Bordsteinkante nach unten
RASTER = .004

# name: (Muell?, Form, Masse in m, kg, Hoehe)
sim.DINGE.update({
    "Stöckchen": (False, "liegend", (.004, .024), .002, .008),
    "Blatt": (False, "box", (.024, .015, .0012), .001, .0024),
})
MUELL = ["Zigarettenstummel", "Papierkugel", "Flaschendeckel", "Riegelpapier"]


def kamera_achsen():
    """Spalten: rechts, oben, rueckwaerts (Blender-Konvention), in Fahrzeugkoordinaten."""
    vor = KAM_ZIEL - KAM_ORT
    vor = vor / np.linalg.norm(vor)
    rechts = np.cross(vor, [0, 0, 1.])
    rechts /= np.linalg.norm(rechts)
    return np.stack([rechts, np.cross(rechts, vor), -vor], 1)


KAM_R = kamera_achsen()


def strahl(u, v):
    """Blickrichtung eines Bildpunkts in Fahrzeugkoordinaten."""
    d = np.stack([(np.asarray(u) - BILD_B / 2 + .5) / BILD_F, -(np.asarray(v) - BILD_H / 2 + .5) / BILD_F,
                  -np.ones(np.shape(u))], -1) @ KAM_R.T
    return d / np.linalg.norm(d, axis=-1, keepdims=True)


def auf_ebene(u, v, z=0.):
    d = strahl(u, v)
    t = (z - KAM_ORT[2]) / d[..., 2]
    return KAM_ORT + d * t[..., None]


def arm_im_bild(u, v):
    """Unten rechts steht der geparkte Arm im Bild, dort wird nicht gesucht."""
    return (v > 285) & (u > 830)


def projiziere(p):
    """Fahrzeugpunkt -> Bildpunkt."""
    q = (np.asarray(p) - KAM_ORT) @ KAM_R
    return BILD_B / 2 - .5 - q[..., 0] / q[..., 2] * BILD_F, BILD_H / 2 - .5 + q[..., 1] / q[..., 2] * BILD_F


def steine(seed):
    """Kiesel 8/16: (x, y, z, a, b, c, Winkel) je Stein."""
    rng = np.random.default_rng(seed)
    d = .0105
    gx, gy = np.meshgrid(np.arange(KIES_AB, X1, d), np.arange(KANTE_Y + .008, Y1, d))
    n = gx.size
    a = rng.uniform(.0045, .0082, n)
    b, c = a * rng.uniform(.65, .95, n), a * rng.uniform(.45, .7, n)
    return np.stack([gx.ravel() + rng.uniform(-.005, .005, n), gy.ravel() + rng.uniform(-.005, .005, n),
                     -.006 + c * .5 + rng.uniform(0, .003, n), a, b, c, rng.uniform(0, math.pi, n)], 1)


def gelaende(seed, st):
    """Feines Hoehenfeld (fuer Greifer und Dinge) und geglaettetes (fuer Reifen, die Steine ueberbruecken)."""
    from scipy.ndimage import gaussian_filter
    rng = np.random.default_rng(seed + 1)
    nx, ny = round((X1 - X0) / RASTER) + 1, round((Y1 - Y0) / RASTER) + 1
    x, y = np.linspace(X0, X1, nx), np.linspace(Y0, Y1, ny)
    h = np.abs(gaussian_filter(rng.normal(size=(ny, nx)), 1)) * .0012            # rauer Asphalt
    h[:, x >= KIES_AB] = -.006
    i0, j0 = np.round((st[:, 0] - X0) / RASTER).astype(int), np.round((st[:, 1] - Y0) / RASTER).astype(int)
    co, si = np.cos(st[:, 6]), np.sin(st[:, 6])
    for di in range(-2, 3):
        for dj in range(-2, 3):
            i, j = i0 + di, j0 + dj
            ok = (i >= 0) & (i < nx) & (j >= 0) & (j < ny)
            dx, dy = X0 + i * RASTER - st[:, 0], Y0 + j * RASTER - st[:, 1]
            q = 1 - ((dx * co + dy * si) / st[:, 3])**2 - ((-dx * si + dy * co) / st[:, 4])**2
            ok &= q > 0
            np.maximum.at(h, (j[ok], i[ok]), (st[:, 2] + st[:, 5] * np.sqrt(np.maximum(q, 0)))[ok])
    wellen = gaussian_filter(rng.normal(size=h.shape), 40)
    h += wellen / wellen.std() * .004 * (x >= KIES_AB)                           # Kies ist nie ganz eben
    grob = gaussian_filter(h, 2.5)[::5, ::5]
    h[y < KANTE_Y] = -KANTE_TIEFE
    grob[y[::5] < KANTE_Y] = -KANTE_TIEFE
    return h, grob, wellen / wellen.std() * .004


def armxml():
    t = sim.mjcf({})
    t = t[t.index('<body name="L1"'):t.index("</worldbody>")]
    return t.replace(f'pos="0 0 {arm.SCHULTER_Z - .03796}"', f'pos="{ARM_X} 0 {SCHULTER - .03796}"', 1)


def mjcf(lagen, poller, hoehen, grob):
    dinge = ""
    for n, (x, y, z, yaw) in lagen.items():
        _, form, g, m, h = sim.DINGE[n.split("#")[0]]
        lage = ""
        if form == "liegend":
            form, lage = "cylinder", 'euler="0 1.5708 0"'
        dinge += (f'<body name="{n}" pos="{x} {y} {z + h / 2 + .003}" euler="0 0 {yaw}"><freejoint/>'
                  f'<geom type="{form}" size="{" ".join(map(str, g))}" mass="{m}" {lage} class="ding"/></body>')
    raeder = ""
    for i, x in enumerate((RAD_X, 0, -RAD_X)):
        for s, y in (("L", RAD_Y), ("R", -RAD_Y)):
            raeder += (f'<body name="Rad{s}{i}" pos="{x} {y} {RAD_R}"><joint name="rad{s}{i}" axis="0 1 0" damping=".002" armature=".001"/>'
                       f'<geom type="ellipsoid" size="{RAD_R} {RAD_R} {RAD_B * .75}" euler="1.5708 0 0" mass=".07" contype="4" conaffinity="0" friction="1 .005 .0005"/></body>')
    w = "".join(f'<geom type="box" pos="{BOX_X + dx} {dy} {DECK + BOX_H / 2}" size="{sx} {sy} {BOX_H / 2}" contype="2" conaffinity="3" mass=".025"/>'
                for dx, dy, sx, sy in ((.063, 0, .002, .09), (-.063, 0, .002, .09), (0, .088, .063, .002), (0, -.088, .063, .002)))
    w += f'<geom type="box" pos="{BOX_X} 0 {DECK - .008}" size=".063 .09 .012" contype="2" conaffinity="3" mass=".05"/>'
    pol = "".join(f'<geom name="Poller{i}" type="cylinder" pos="{x} {y} .25" size=".04 .25" contype="2" conaffinity="7"/>'
                  for i, (x, y) in enumerate(poller))
    kopf = sim.mjcf({})
    mm = [(a.min(), max(np.ptp(a), 1e-4)) for a in (hoehen, grob)]
    feld = "".join(f'<hfield name="{n}" nrow="{a.shape[0]}" ncol="{a.shape[1]}" size="{(X1 - X0) / 2} {(Y1 - Y0) / 2} {b} .05"/>'
                   for n, a, (_, b) in zip(("fein", "grob"), (hoehen, grob), mm))
    ort = f"{(X0 + X1) / 2} {(Y0 + Y1) / 2}"
    motoren = "".join(f'<velocity joint="rad{s}{i}" kv="1.2" forcerange="-.8 .8"/>' for i in (0, 2) for s in "LR")
    return (kopf[:kopf.index("<worldbody>")].replace("<default>", f'<asset>{feld}</asset><size memory="200M"/><default>', 1) + f"""
<worldbody>
 <geom name="boden" type="hfield" hfield="fein" pos="{ort} {mm[0][0]}" contype="2" conaffinity="3" friction=".7 .005 .0005"/>
 <geom name="fahrbahn" type="hfield" hfield="grob" pos="{ort} {mm[1][0]}" contype="0" conaffinity="4" friction=".8 .005 .0005"/>
 {pol}
 <body name="Auto" pos="0 0 .006"><freejoint name="auto"/>
  <geom type="box" pos="0 0 .0545" size=".12 .063 .029" mass="1.45" contype="4" conaffinity="2"/>
  <geom type="box" pos="0 0 .118" size=".078 .080 .004" mass=".25" contype="0" conaffinity="0"/>
  <geom type="box" pos="{KAM_ORT[0]} {KAM_ORT[1]} .33" size=".006 .006 .21" mass=".12" contype="0" conaffinity="0"/>
  <geom type="box" pos="{KAM_ORT[0]} {KAM_ORT[1]} .56" size=".015 .045 .012" mass=".07" contype="0" conaffinity="0"/>
  <geom type="cylinder" pos="{LIDAR_ORT[0]} 0 .10" size=".019 .017" mass=".05" contype="0" conaffinity="0"/>
  <geom name="arm_sockel" type="box" pos="{ARM_X} 0 {DECK + .04}" size=".04 .04 .04" mass=".30" contype="0" conaffinity="0"/>
  {raeder}{w}{armxml()}
 </body>{dinge}
</worldbody>""" + kopf[kopf.index("<actuator>"):].replace("</actuator>", motoren + "</actuator>")), mm


class RoverWelt(sim.SimWelt):
    """Physik, Antrieb und alle Sensoren. Kamerabilder kommen optional aus bild.RoverSzene."""

    def __init__(self, seed, dinge, start=(0, 0, 0), poller=(), aufnahme=False, sehen=True, threads=0, orte=None):
        self.rng = np.random.default_rng(seed)
        self.steine = steine(seed)
        self.hoehen, grob, self.wellen = gelaende(seed, self.steine)
        lagen = orte or self._verteile(dinge, poller, start)
        self.anfang, self.gerammt = lagen, False
        lagen = {n: (x, y, self.hoehe(x, y, .012), a) for n, (x, y, a) in lagen.items()}
        xml, mm = mjcf(lagen, poller, self.hoehen, grob)
        self.m = mujoco.MjModel.from_xml_string(xml)
        self.poller_ids = [self.m.geom(f"Poller{i}").id for i in range(len(poller))]
        self.m.hfield_data[:] = np.concatenate([((a - lo) / d).ravel() for a, (lo, d) in zip((self.hoehen, grob), mm)])
        auto = {self.m.body(n).id for n in ("Auto", "L1", "L2", "L3", "L4", *(f"Rad{s}{i}" for i in range(3) for s in "LR"))}
        for g in range(self.m.ngeom):                        # Gruppe 1 = eigenes Auto, 2 = Rechenhilfe Fahrbahn
            if self.m.geom_bodyid[g] in auto:
                self.m.geom_group[g] = 1
        self.m.geom("fahrbahn").group = 2
        self.d = mujoco.MjData(self.m)
        self.namen, self.poller = list(lagen), poller
        self.raeder = [f"Rad{s}{i}" for i in range(3) for s in "LR"]
        self.koerper = ["Auto", *self.raeder, "L1", "L2", "L3", "L4", *self.namen]
        self.aufnahme, self.bilder, self.zaehler, self.szene = aufnahme, [], 0, None
        self.gelenk = [self.m.joint(n).qposadr[0] for n in ("base", "shoulder", "elbow", "hand")]
        self.radv = [self.m.joint(f"rad{s}{i}").dofadr[0] for i in (0, 2) for s in "LR"]
        self.d.qpos[:2] = start[:2]
        self.d.qpos[3:7] = math.cos(start[2] / 2), 0, 0, math.sin(start[2] / 2)
        self.odo = np.array(start, float)                    # was das Auto selbst glaubt
        self.gyro_fehler = self.rng.normal(0, math.radians(.01))      # Restdrift rad/s, wenn der Nullpunkt bei jedem Halt abgeglichen wird
        self.weg = 0.
        self.d.qpos[self.gelenk] = self.d.ctrl[:4] = -3.05, *arm.ik(.185, .31 - (SCHULTER - arm.SCHULTER_Z)), 0
        self.laufe(.8)
        if sehen:
            import bild
            self.szene = bild.RoverSzene(self, threads)

    def hoehe(self, x, y, r=0.):
        i, j, k = round((x - X0) / RASTER), round((y - Y0) / RASTER), max(0, round(r / RASTER))
        return float(self.hoehen[max(0, j - k):j + k + 1, max(0, i - k):i + k + 1].max())

    def _verteile(self, dinge, poller, start):
        orte = {}
        for n in dinge:
            while True:
                x, y = self.rng.uniform(.30, X1 - .55), self.rng.uniform(-.45, .62)
                if (all(math.hypot(x - a, y - b) > .13 for a, b, _ in orte.values()) and abs(x - KIES_AB) > .05
                        and all(math.hypot(x - a, y - b) > .33 for a, b in poller)):
                    orte[n] = (x, y, self.rng.uniform(-math.pi, math.pi))
                    break
        return orte

    # --- Lage ---------------------------------------------------------------
    def pose(self):
        """Wahre Lage. Nur fuer Auswertung und Sensormodelle, nie fuer die Steuerung."""
        return self.d.body("Auto").xpos.copy(), self.d.body("Auto").xmat.reshape(3, 3).copy()

    def yaw(self):
        r = self.pose()[1]
        return math.atan2(r[1, 0], r[0, 0])

    def status(self):
        b, s, e, t = self.d.qpos[self.gelenk]
        return {"T": 1051, "b": b, "s": s, "e": e, "t": t + math.pi}

    def in_box(self, n):
        p, r = self.pose()
        x, y, z = r.T @ (self.d.body(n).xpos - p)
        return abs(x - BOX_X) < .065 and abs(y) < .092 and DECK - .01 < z < DECK + .16

    # --- Antrieb --------------------------------------------------------------
    def antrieb(self, v, w, sek=.05):
        """Faehrt kurz mit v (m/s) und w (rad/s) und schreibt Raddrehzahl + Kreisel in die Koppelnavigation."""
        l, r = (v - w * RAD_Y) / RAD_R, (v + w * RAD_Y) / RAD_R
        self.d.ctrl[4:8] = l, r, l, r
        n = round(sek / sim.SCHRITT)
        for _ in range(n):
            self._schritt()
        q = self.d.qvel[self.radv]
        dv = float(q.mean()) * RAD_R
        self.odo[0] += dv * math.cos(self.odo[2]) * sek
        self.odo[1] += dv * math.sin(self.odo[2]) * sek
        self.weg += abs(dv) * sek
        k = self.d.contact.geom                               # nur Auswertung: hat etwas den Poller beruehrt?
        self.gerammt |= bool(np.isin(k, self.poller_ids).any())

    def _schritt(self):
        super()._schritt()
        # Der Kreisel laeuft immer mit, auch wenn nur der Arm schwenkt und das Auto dabei verdreht
        if hasattr(self, "odo"):
            self.odo[2] += (float(self.d.qvel[5]) + self.gyro_fehler + self.rng.normal(0, .02)) * sim.SCHRITT

    def gps(self):
        """RTK-GPS: 1.5 cm Streuung, freie Sicht zum Himmel vorausgesetzt (unter Baeumen viel schlechter)."""
        return self.pose()[0][:2] + self.rng.normal(0, .015, 2)

    def halt(self):
        for _ in range(4):
            self.antrieb(0, 0)

    # --- Sensoren ---------------------------------------------------------------
    def _strahlen(self, ort, richtung):
        p, r = self.pose()
        ri = np.atleast_2d(richtung) @ r.T
        o = p + r @ ort
        d, g = np.zeros(len(ri)), np.zeros(len(ri), np.int32)
        geomgroup = np.array([1, 0, 0, 0, 0, 0], np.uint8)
        mujoco.mj_multiRay(self.m, self.d, o, ri.ravel(), geomgroup, 1, -1, g, d, None, len(ri), 12.)
        return np.where(g >= 0, d, np.nan)

    def lidar(self):
        """Waagerechter Schnitt nach vorn, 220 Grad, 0.8 Grad Raster, 10 mm Streuung."""
        a = np.radians(np.arange(-110, 110, .8))
        d = self._strahlen(LIDAR_ORT, np.stack([np.cos(a), np.sin(a), np.zeros_like(a)], 1))
        return a, d + self.rng.normal(0, .010, len(d))

    def neigung(self):
        """Schraeglage aus dem Beschleunigungssensor (rad)."""
        return math.acos(min(1., self.pose()[1][2, 2])) + self.rng.normal(0, .005)

    def klippe(self):
        """Zwei Laser-Abstandssensoren vorn. Rueckgabe: Bodenhoehe (m) links und rechts, nan = kein Echo."""
        d = np.array([self._strahlen(o, KLIPPE_RICHTUNG)[0] for o in KLIPPE])
        d = d * (1 + self.rng.normal(0, .03, 2))
        return KLIPPE[0][2] + d * KLIPPE_RICHTUNG[2]

    def hinten(self):
        """Heck: zwei waagerechte Laser-Abstandssensoren (27 Grad Kegel) und zwei nach unten.
        Rueckgabe: (kleinster Abstand hinter dem Heck, Bodenhoehe links/rechts)."""
        w = np.radians(np.linspace(-13, 13, 7))
        d = [self._strahlen(np.array([-.20, s * .07, .075]), np.stack([-np.cos(w + s * a), np.sin(w + s * a), 0 * w], 1))
             for s in (-1, 1) for a in (-.05,)]
        d = np.where(np.isfinite(d), d, 9.)
        unten = np.array([-KLIPPE_RICHTUNG[0], KLIPPE_RICHTUNG[1], KLIPPE_RICHTUNG[2]])
        b = np.array([self._strahlen(np.array([-.20, s * .09, .09]), unten)[0] for s in (1, -1)])
        return float(d.min() * (1 + self.rng.normal(0, .03))), .09 + b * (1 + self.rng.normal(0, .03, 2)) * KLIPPE_RICHTUNG[2]

    def tiefe(self, u, v, halb=36):
        """Ausschnitt der Tiefenkamera um einen Bildpunkt -> 3D-Punkte im Fahrzeugsystem (Stereo-Rauschen)."""
        from scipy.ndimage import gaussian_filter
        uu, vv = np.meshgrid(np.arange(u - halb, u + halb, 2), np.arange(v - halb, v + halb, 2))
        ri = strahl(uu, vv)
        d = self._strahlen(KAM_ORT, ri.reshape(-1, 3)).reshape(uu.shape)
        z = d * -(ri @ KAM_R)[..., 2]
        rausch = gaussian_filter(self.rng.normal(size=z.shape), 1.3)
        sigma = z**2 * .12 / (BILD_F * .67 * .075)           # OAK-D-Lite-Klasse: 75 mm Basis, 640er Bild
        return KAM_ORT + ri * ((z + rausch / rausch.std() * sigma) / z * d)[..., None]

    def bild(self):
        self.laufe(.2)
        return self.szene.kamerabild(self.lagen(), int(self.rng.integers(1 << 30)))

    def tiefenbild(self):
        """Ganzes Tiefenbild 320x240 als Hoehe ueber dem Fahrzeugboden (nur zur Anzeige)."""
        from scipy.ndimage import gaussian_filter
        vv, uu = np.mgrid[1:BILD_H:3, 1:BILD_B:3]
        ri = strahl(uu, vv)
        d = self._strahlen(KAM_ORT, ri.reshape(-1, 3)).reshape(uu.shape)
        z = d * -(ri @ KAM_R)[..., 2]
        sigma = z**2 * .12 / (BILD_F * .67 * .075)
        z2 = z + gaussian_filter(self.rng.normal(size=z.shape), 1.5) * 5 * sigma
        return KAM_ORT[2] + ri[..., 2] * d * z2 / z
