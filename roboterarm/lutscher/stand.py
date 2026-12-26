"""Simulierter Stand: MuJoCo rechnet Arm, Kassette, Lutscher und Hand; ein Drehbuch steuert das Kind."""
import math
import os
import sys
import wave

import mujoco
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HIER))
import arm                                                    # noqa: E402
import sim                                                    # noqa: E402
from verhalten import ENDE, FAECHER, KUGEL, KUGEL_Z, TEXTE    # noqa: E402

TISCH = .75
KNOPF = (.285, .235)                                         # gruener Knopf fuer die Kinder, vorn am Stand
STOPP = (-.27, -.33)                                          # Not-Aus fuer die Betreuung
SCHALE = (.29 * math.cos(1.9), .29 * math.sin(1.9))
HAND_G = .80                                                  # Kinderhand gegenueber der Grundform in figur.py
FARBEN = 6


def dauer(was):
    """Laenge der Sprachdatei, sonst geschaetzt."""
    p = os.path.join(HIER, "stimme", was + ".wav")
    if os.path.exists(p):
        with wave.open(p) as f:
            return f.getnframes() / f.getframerate()
    return .5 + len(TEXTE.get(was, was)) * .062


def quat(R):
    q = np.zeros(4)
    mujoco.mju_mat2Quat(q, np.asarray(R, float).ravel())
    return q


def achsen(x, z):
    x = np.array(x, float) / np.linalg.norm(x)
    y = np.cross(z, x)
    y /= np.linalg.norm(y)
    return np.stack([x, y, np.cross(x, y)], 1)


def mjcf(n):
    xs, ys = sorted({x for x, _ in FAECHER}), sorted({y for _, y in FAECHER})
    x0, x1, y0, y1, lo = xs[0] - .028, xs[-1] + .028, ys[0] - .034, ys[-1] + .034, .0036
    k = f'<geom type="box" pos="{(x0 + x1) / 2} 0 .006" size="{(x1 - x0) / 2} {y1} .006" class="welt"/>'
    kx, ky = [x0] + xs + [x1], [y0] + ys + [y1]
    for z, dz in ((.022, .004), (.062, .004)):                # zwei Lochplatten halten die Stiele senkrecht
        for a, b in zip(kx, kx[1:]):
            a, b = a + lo * (a in xs), b - lo * (b in xs)
            k += f'<geom type="box" pos="{(a + b) / 2} 0 {z}" size="{(b - a) / 2} {y1} {dz}" class="welt"/>'
        for x in xs:
            for a, b in zip(ky, ky[1:]):
                a, b = a + lo * (a in ys), b - lo * (b in ys)
                k += f'<geom type="box" pos="{x} {(a + b) / 2} {z}" size="{lo} {(b - a) / 2} {dz}" class="welt"/>'
    sx, sy = SCHALE
    for dx, dy, a, b in ((.065, 0, .003, .065), (-.065, 0, .003, .065), (0, .065, .065, .003), (0, -.065, .065, .003)):
        k += f'<geom type="box" pos="{sx + dx} {sy + dy} .02" size="{a} {b} .02" class="welt"/>'
    for i in range(n):
        x, y = FAECHER[i]
        k += (f'<body name="Lolli{i}" pos="{x} {y} {KUGEL_Z}"><freejoint/><geom type="sphere" size="{KUGEL / 2}" mass=".009" class="ding"/>'
              f'<geom type="capsule" fromto="0 0 -.010 0 0 {-ENDE + .002}" size=".002" mass=".001" class="ding"/></body>')
    g = HAND_G                                                # Hand: Teller aus Handflaeche, Fingern und Rand
    h = (f'<geom name="flaeche" type="box" pos="{.042 * g} 0 {-.004 * g}" size="{.044 * g} {.034 * g} {.007 * g}" class="hand"/>'
         f'<geom type="box" pos="{.105 * g} 0 {.005 * g}" size="{.030 * g} {.034 * g} {.006 * g}" euler="0 -.33 0" class="hand"/>'
         f'<geom type="capsule" fromto="{.02 * g} {-.030 * g} {.006 * g} {.07 * g} {-.055 * g} {.013 * g}" size="{.009 * g}" class="hand"/>'
         f'<geom type="capsule" fromto="{.01 * g} {.031 * g} {.004 * g} {.07 * g} {.034 * g} {.006 * g}" size="{.007 * g}" class="hand"/>'
         f'<geom type="capsule" fromto="{.0} {-.026 * g} {.004 * g} {.0} {.026 * g} {.004 * g}" size="{.008 * g}" class="hand"/>'
         f'<geom type="capsule" fromto="{-.02 * g} 0 {-.004 * g} {-.14} 0 {-.004 * g}" size=".02" class="hand"/>')
    t = sim.mjcf({})
    t = t.replace("</default>\n</default>", '</default>\n <default class="hand"><geom contype="2" conaffinity="3" condim="6" friction=".9 .004 .001" solref=".01 1"/></default>\n</default>', 1)
    t = t.replace('<geom type="plane" size="2 2 .1" class="welt"/>', '<geom name="tisch" type="box" pos="-.12 0 -.02" size=".36 .46 .02" class="welt"/>', 1)
    i, j = t.index('<geom type="box" pos="', t.index('name="tisch"') + 5), t.index('<body name="L1"')
    t = t[:t.index("/>", t.index('name="tisch"')) + 2] + t[j:]  # Muelltonne entfaellt
    return t.replace("</worldbody>", f'{k}<body name="Hand" pos="0 0 -.6" gravcomp="1"><freejoint/><inertial pos="0 0 0" mass=".3" diaginertia=".0006 .0006 .0006"/>{h}</body></worldbody>', 1)


class Kind:
    """Drehbuch: kommt, winkt, antwortet, haelt die Hand auf, nimmt den Lutscher, bedankt sich, geht."""

    def __init__(self, rng, groesse=1.18, art="nimmt", ab=2., hemd=(.85, .55, .05), hose=(.06, .14, .35)):
        self.hemd, self.hose, self.wohin = hemd, hose, "hand"
        self.g, self.art, self.ab, self.rng = groesse, art, ab, rng
        self.x, self.y, self.gier, self.schritt = 3.5, rng.uniform(-.5, .5), math.pi, 0.
        self.halt = 1.75 + rng.uniform(0, .25)
        self.seite = rng.uniform(-.05, .05)
        self.handort = np.array([rng.uniform(.30, .355), self.seite + rng.uniform(-.03, .03), rng.uniform(.0, .06)])
        self.nah = self._standort()
        self.phase, self.seit, self.auf = "kommt", 0., 0.     # auf: 0 Arm unten .. 1 Hand vorn
        self.offen, self.hat, self.greift = True, None, 0.
        self.nach = np.zeros(3)                               # so weit gibt die Hand gerade nach
        self.zittern = rng.uniform(0, 6.28, 3)
        self.gesagt, self.t, self.gedrueckt, self.da = set(), 0., False, None

    def _standort(self):
        """So nah, dass der gezeichnete Arm Knopf und Uebergabeort wirklich erreicht (kleine Kinder haben kurze Arme)."""
        k, x = self.g / 1.18, []
        for h in (self.handort + [.042 * HAND_G, 0, 0], np.array([KNOPF[0] + .085, KNOPF[1], .062])):
            dy, dz = h[1] - self.seite - .125 * k, h[2] + TISCH - .885 * k
            x.append(h[0] + math.sqrt(max((.36 * k)**2 - dy**2 - dz**2, .01)))
        return min(x)

    def neu(self, p):
        self.phase, self.seit = p, self.t

    def tick(self, w, dt):
        self.t += dt
        t, d = self.t, self.t - self.seit
        self.da = w.zeit() if self.da is None else self.da
        reden = [x for x in w.reden if x[1] > self.da]        # was zu frueheren Kindern gesagt wurde, zaehlt nicht
        gehoert = lambda was: any(a == was and e < w.zeit() for a, s, e in reden)
        letzte = min((e for a, s, e in reden if a == "hand"), default=None)
        ziel_auf = 0.
        if self.phase == "kommt" and t > self.ab:
            self._geh(self.halt, self.seite, dt)
            if self.x <= self.halt + .01:
                self.neu("schaut")
        elif self.phase == "schaut":
            self.schritt = 0
            if gehoert("hallo") and d > 1:
                self.neu("winkt")
            elif d > 5 and not any(a == "hallo" for a, _, _ in reden):
                self.neu("geht_weiter")                       # nicht begruesst worden: geht trotzdem zum Knopf
        elif self.phase == "winkt" and d > 2.0:
            self.neu("geht_weiter" if self.art != "laeuft_weg" else "ab")
        elif self.phase == "geht_weiter":
            self._geh(self.nah, self.seite, dt)
            if self.x <= self.nah + .01:
                self.neu("steht")
                if self.art == "will_nicht":
                    w.sagt_kind("Nein, danke.", .7)
                elif self.art == "fragt":
                    w.sagt_kind("Wer bist du?", .7)
                if self.art not in ("will_nicht", "drueckt_nicht"):
                    self.wohin = "knopf"
        elif self.phase == "steht":
            self.schritt = 0
            if any(gehoert(x) for x in ("guten", "nein", "weg", "schon", "leer")):
                self.neu("ab")
            elif self.wohin == "knopf":                       # hinlangen, druecken, Hand zurueck
                if d > (5. if self.art == "fragt" else 1.2):
                    ziel_auf = 1. if not self.gedrueckt else 0.
                if self.auf > .99 and not self.gedrueckt:
                    self.gedrueckt = True
                    w.druecke()
                if self.gedrueckt and self.auf < .02:
                    self.wohin = "hand"
            elif letzte is not None and w.zeit() > letzte + .5 and self.art != "keine_hand":
                ziel_auf = 1.
                self.offen = self.art != "faust"
                if self.art == "zieht_weg" and w.naehe(self.handort) < .19 and "weg" not in self.gesagt:
                    self.gesagt.add("weg")
                    self.neu("erschrickt")
        elif self.phase == "erschrickt" and d > 3:
            self.neu("steht")
            w.reden.append(("hand", w.zeit(), w.zeit()))
        elif self.phase == "nimmt":
            ziel_auf = 1. if d < .9 else .55
            self.greift = min(1., self.greift + dt / .35)
            self.offen = self.greift < .5
            if d > 1.4 and "danke" not in self.gesagt:
                self.gesagt.add("danke")
                w.sagt_kind("Danke!", 0)
            if d > 3.6 and gehoert("guten"):
                self.neu("ab")
        elif self.phase == "ab":
            ziel_auf = .55 if self.hat is not None else 0.
            if d > .3:
                self._geh(3.6, 1.6, dt)
        self.auf += np.clip(ziel_auf - self.auf, -dt / .6, dt / .8)

    def _geh(self, x, y, dt):
        dx, dy = x - self.x, y - self.y
        l = math.hypot(dx, dy)
        if l < .01:
            return
        a = math.atan2(dy, dx)
        e = (a - self.gier + math.pi) % (2 * math.pi) - math.pi
        self.gier += np.clip(e, -4 * dt, 4 * dt)
        v = .75 * max(0., 1 - abs(e) / 1.2) * min(1., l / .15 + .25)
        self.x += v * dt * math.cos(self.gier)
        self.y += v * dt * math.sin(self.gier)
        self.schritt += v * dt * 11 / self.g

    def handlage(self):
        """Handgelenk und Ausrichtung der rechten Hand in Tischkoordinaten."""
        g = HAND_G
        s = lambda u: u * u * (3 - 2 * u)
        c, sn = math.cos(self.gier), math.sin(self.gier)
        welt = lambda v: np.array([self.x + c * v[0] - sn * v[1], self.y + sn * v[0] + c * v[1], v[2] - TISCH])
        z = .0025 * np.sin(self.t * np.array([2.1, 2.7, 1.7]) + self.zittern)      # niemand haelt ganz still
        vorn = self.handort + np.array([.042 * g, 0, 0]) + z
        k = self.g / 1.18
        unten, mitte = welt((.05, -.20 * k, .55 * k)), welt((.21, -.07, .84 * k))
        a = self.auf
        if self.wohin == "knopf":
            u = s(min(1, max(0, a)))
            p = unten * (1 - u) + np.array([KNOPF[0] + .085, KNOPF[1], .062]) * u + np.array([.03, 0, .07]) * math.sin(u * math.pi)
            vor = np.array([c, sn, 0])
            return p, achsen(vor * (.2 + .8 * u) + np.array([0, 0, -.9 * (1 - u) - .28 * u]), np.array([0, 0, -1.]) * u + vor * (1 - u) + [0, 0, -.01])
        if self.phase in ("nimmt", "ab") and self.hat is not None:
            u = s(np.clip((a - .55) / .45, 0, 1))
            p = mitte * (1 - u) + vorn * u
            kipp = 1 - u
        else:
            u = s(min(1, max(0, a)))
            p = unten * (1 - u) + vorn * u + np.array([.05, 0, .04]) * math.sin(u * math.pi)
            kipp = 0.
        vor = np.array([c, sn, 0])
        quer = np.array([-sn, c, 0])
        fi = vor * (.25 + .75 * u) + np.array([0, 0, -.9 * (1 - u) * (self.hat is None)])
        fl = np.array([0, 0, 1.]) * (1 - .92 * kipp) + quer * .95 * kipp
        return p, achsen(fi, fl)

    def param(self):
        """Alles, was Blender zum Nachstellen braucht."""
        p, R = self.handlage()
        p = p + self.nach
        c, s = math.cos(-self.gier), math.sin(-self.gier)
        l = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        winken = self.phase == "winkt" or (self.phase == "nimmt" and self.t - self.seit > 2.2)
        return dict(ort=[self.x, self.y], gier=self.gier, schritt=self.schritt, unten=bool(self.auf < .02 and self.hat is None),
                    hand=(l @ (p - [self.x, self.y, -TISCH])).tolist(), fi=(l @ R[:, 0]).tolist(), fl=(l @ R[:, 2]).tolist(),
                    offen=bool(self.offen or self.wohin == "knopf"), hemd=self.hemd, hose=self.hose, g=self.g, winkt=float(self.t) if winken else None,
                    blick=.30 if self.phase in ("steht", "nimmt") else .06, wippen=.004 * abs(math.sin(self.schritt)))


class StandWelt(sim.SimWelt):
    """Schnittstelle wie der echte Aufbau: bild, sende, status, sage, hoere, knopf, ausnahme, warte, zeit."""

    def __init__(self, seed=0, kind=None, sehen=True, aufnahme=False, threads=0, voll=12, erwachsener=None):
        self.rng = np.random.default_rng(seed)
        self.m = mujoco.MjModel.from_xml_string(mjcf(voll))
        self.m.opt.enableflags |= int(mujoco.mjtEnableBit.mjENBL_SLEEP)
        self.d = mujoco.MjData(self.m)
        self.namen = [f"Lolli{i}" for i in range(voll)]
        self.koerper = ["L1", "L2", "L3", "L4"] + self.namen
        self.aufnahme, self.bilder, self.figuren, self.zaehler = aufnahme, [], [], 0
        self.kinder = list(kind) if isinstance(kind, (list, tuple)) else [kind] if kind else []
        self.kind, self.erwachsener = self.kinder.pop(0) if self.kinder else None, erwachsener
        self.offene_druecker = 0
        self.reden, self.kindworte, self.druck, self.kraft, self.druckkraft = [], [], None, 0., 0.
        j = self.m.joint(int(self.m.body("Hand").jntadr[0]))
        self.hq, self.hv, self.hb, self.handziel = j.qposadr[0], j.dofadr[0], self.m.body("Hand").id, None
        self.handgeoms = [i for i in range(self.m.ngeom) if self.m.geom_bodyid[i] == self.m.body("Hand").id]
        self.armgeoms = [i for i in range(self.m.ngeom) if self.m.body(self.m.geom_bodyid[i]).name in ("L2", "L3", "L4")]
        s, e = arm.ik(.31, .355)
        self.d.qpos[:4] = self.d.ctrl[:4] = 0, s, e + .06, 0
        self.szene = None
        if sehen:
            import stand_bild
            self.szene = stand_bild.StandSzene(self.namen, threads)
        self.laufe(.4)

    # --- wie am echten Stand -------------------------------------------------
    def zeit(self):
        return self.d.time

    def warte(self, sek):
        self.laufe(sek)

    def bild(self):
        self.laufe(.12)                                       # Belichtung + Erkennung am Laptop
        return self.szene.kamerabild(self.lagen(), self.param(), self.status(), int(self.rng.integers(1 << 30))), self.status()

    def sage(self, was, text):
        a = max([self.d.time] + [e + .15 for _, _, e in self.reden])
        self.reden.append((was, a, a + dauer(was)))

    def sagt_kind(self, text, nach):
        self.kindworte.append((self.d.time + nach, text))

    def hoere(self, sek):
        ende = self.d.time + sek
        while self.d.time < ende:
            for w in self.kindworte:
                if not (len(w) > 2) and w[0] + .8 < self.d.time and all(e < self.d.time for _, _, e in self.reden):
                    self.kindworte[self.kindworte.index(w)] = (*w, True)
                    self.laufe(.5)                            # Spracherkennung braucht auch Zeit
                    return w[1]
            self.laufe(.1)
        return None

    def druecke(self):
        self.druck = self.d.time
        self.offene_druecker += 1

    def knopf(self):
        """True, wenn seit der letzten Frage gedrueckt wurde."""
        n, self.offene_druecker = self.offene_druecker, 0
        return n > 0

    def ausnahme(self):
        return False                                          # am Laptop: Taste N der Betreuung

    # --- Kind und Physik ---------------------------------------------------------
    def naehe(self, p):
        l = self.d.body("L4")
        return float(np.linalg.norm(l.xpos + l.xmat.reshape(3, 3) @ np.array([0, 0, .06]) - p))

    def param(self):
        b = 0.
        if self.druck is not None:
            b = float(0 <= self.d.time - self.druck < .25)
        return dict(kind=self.kind.param() if self.kind else None, druck=b, erwachsener=self.erwachsener)

    def _halte_hand(self):
        """Das Kind haelt die Hand hin, sie gibt aber nach: Feder mit 300 N/m, gedaempft."""
        d, f = self.d, self.d.xfrc_applied[self.hb]
        if self.handziel is None:
            f[:] = 0
            self.d.qvel[self.hv:self.hv + 6] = 0
            return
        p, R = self.handziel
        f[:3] = 300 * (p - d.xpos[self.hb]) - 14 * d.qvel[self.hv:self.hv + 3]
        ist = d.xmat[self.hb].reshape(3, 3)
        e = .5 * sum(np.cross(ist[:, i], R[:, i]) for i in range(3))
        f[3:] = 5 * e - .09 * (ist @ d.qvel[self.hv + 3:self.hv + 6])

    def _schritt(self):
        k = self.kind
        if k is not None and self.zaehler % 10 == 0:
            k.tick(self, .010)
            if k.phase == "ab" and k.x > 3.4 and self.kinder:
                self.kind = k = self.kinder.pop(0)
            p, R = k.handlage()
            aktiv = k.wohin == "hand" and (k.auf > .3 and k.offen or k.hat is not None)
            neu = self.handziel is None
            self.handziel = (p, R) if aktiv or k.auf > .3 and k.wohin == "hand" else None
            if self.handziel is None or neu:
                self.d.qpos[self.hq:self.hq + 7] = np.r_[p if self.handziel else p - [0, 0, 2], quat(R)]
                self.d.qvel[self.hv:self.hv + 6] = 0
            k.nach = self.d.xpos[self.hb] - p if self.handziel and not neu else np.zeros(3)
            p = p + k.nach
            if k.hat is None and k.phase == "steht" and k.wohin == "hand" and k.offen and k.auf > .95:
                for n in self.namen:                          # liegt er ruhig in der Hand und ist der Greifer weg?
                    b = self.d.body(n)
                    v = np.linalg.norm(b.cvel[3:])
                    if np.linalg.norm(b.xpos - (p + R @ [.05 * HAND_G, 0, 0])) < .085 and b.xpos[2] > p[2] and v < .12 and self.naehe(b.xpos) > .05:
                        k.hat = n
                        k.start = (R.T @ (b.xpos - p), R.T @ b.xmat.reshape(3, 3))
                        k.neu("nimmt")
                        break
        if k is not None and k.hat is not None:               # Finger schliessen sich: Lutscher wandert in die Faust
            p, R = k.handlage()
            p = p + k.nach
            u = k.greift**2 * (3 - 2 * k.greift)
            ziel = np.array([.050 * HAND_G, -.066, .020 * HAND_G])
            z0, z1 = k.start[1][:, 2], np.array([0, -1., 0])
            z = z0 * (1 - u) + z1 * u + np.array([0, 0, .3 * u * (1 - u)])
            z /= np.linalg.norm(z)
            x = np.array([1., 0, 0]) - z * z[0]
            x /= np.linalg.norm(x)
            j = self.m.joint(int(self.m.body(k.hat).jntadr[0]))
            a, v = j.qposadr[0], j.dofadr[0]
            self.d.qpos[a:a + 3] = p + R @ (k.start[0] * (1 - u) + ziel * u)
            self.d.qpos[a + 3:a + 7] = quat(R @ np.stack([x, np.cross(z, x), z], 1))
            self.d.qvel[v:v + 6] = 0
            for i in range(self.m.body(k.hat).geomadr[0], self.m.body(k.hat).geomadr[0] + 2):
                self.m.geom_contype[i] = self.m.geom_conaffinity[i] = 0
        self._halte_hand()
        mujoco.mj_step(self.m, self.d)
        if self.zaehler % 10 == 0:                            # Auswertung: wie fest beruehrt der Arm das Kind?
            f, hand = np.zeros(6), set(self.handgeoms)
            for i in range(self.d.ncon):
                c = self.d.contact[i]
                if {c.geom1, c.geom2} & hand:
                    mujoco.mj_contactForce(self.m, self.d, i, f)
                    n = float(np.linalg.norm(f[:3]))
                    if {c.geom1, c.geom2} & set(self.armgeoms):
                        self.kraft = max(self.kraft, n)
                    else:
                        self.druckkraft = max(self.druckkraft, n)
        if self.aufnahme and self.zaehler % 40 == 0:
            self.bilder.append(np.stack([np.r_[p, q] for p, q in self.lagen().values()]))
            self.figuren.append(self.param())
        self.zaehler += 1
