"""Gehirn des Rovers: Strecke abfahren, Muell sehen, richtig anfahren, greifen, nach hinten werfen, weiter."""
import math

import numpy as np

import welt
from welt import ARM_X, DECK, MUELL, SCHULTER, arm, sim
from gehirn import BACKE_HALB, MAX_BREITE, Gehirn

BREITE = {"Zigarettenstummel": .008, "Papierkugel": .037, "Flaschendeckel": .030, "Riegelpapier": .026}
LAENGLICH = {"Zigarettenstummel", "Riegelpapier"}
PHI_MIN, PHI_MAX = math.radians(-50), math.radians(22)       # links steht der Kameramast im Weg
R_MIN, R_MAX, R_SOLL = .235, .385, .31
PARK = (-3.05, .185, .31)                                    # Winkel, Radius, Hoehe: Greifer ueber dem Behaelter


def wickel(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def achsdiff(a):
    """Unterschied zweier Laengsachsen, -90..90 Grad."""
    return (a + math.pi / 2) % math.pi - math.pi / 2


class Ziel:
    def __init__(self, name, x, y, grund, achse, sicher=1.):
        self.name, self.x, self.y, self.grund, self.achse, self.sicher = name, x, y, grund, achse, sicher

    @property
    def r(self):
        return math.hypot(self.x - ARM_X, self.y)

    @property
    def phi(self):
        return math.atan2(self.y, self.x - ARM_X)

    @property
    def schraeg(self):
        return achsdiff(self.achse - self.phi) if self.name in LAENGLICH else 0.


class Greifarm(Gehirn):
    """Bewegungen des RoArm auf dem Deck. Hoehen gelten ueber dem Boden am Ziel, nicht unter dem Auto."""

    def boden(self, z):
        arm.SCHULTER_Z = SCHULTER - z

    def parken(self, hand=arm.HAND_ZU, spd=1400):
        self.boden(0)
        self.fahre(*PARK, hand, spd)

    def taste(self, basis, r, z0, z1, hand):
        """Langsam absenken. Bleibt die Spitze zurueck, steht sie auf: anhalten statt druecken."""
        n = max(1, round((z0 - z1) / .003))
        for i in range(1, n + 1):
            z = z0 + (z1 - z0) * i / n
            self.fahre(basis, r, z, hand, 400)
            q = self.welt.status()
            if arm.fk(q["s"], q["e"])[1] - z > .0045:
                return z + .002
        return z1

    def greife(self, f, versuch=0):
        hoehe = sim.DINGE[f.name][4]
        d = BREITE[f.name]
        if f.name in LAENGLICH:                               # schraeg liegend braucht es mehr Oeffnung
            d = min(MAX_BREITE, d / max(.5, math.cos(f.schraeg)) + 2 * BACKE_HALB * .7 * abs(math.sin(f.schraeg)))
        self.boden(f.grund)
        luft = .009 + .002 * versuch
        quer = arm.BACKE_FEST_Y - d / 2 - luft
        r = math.sqrt(max(1e-6, f.r**2 - quer**2))
        basis = f.phi - math.atan2(quer, r)
        punkt = arm.griffpunkt(r, hoehe, .003 * versuch)
        if punkt is None:
            return False
        r, z, _ = punkt
        z -= .004                                             # etwas zwischen die Steine; taste() stoppt bei Kontakt
        auf = arm.hand_fuer_oeffnung(d + 2 * luft + .012)
        self.fahre(basis, r, .20, auf)
        self.linie(basis, r, .20, z + .024, auf, 4, 900)
        z = self.taste(basis, r, z + .024, z, auf)
        self.fahre(basis, r, z, arm.HAND_ZU, 500)
        self.linie(basis, r, z, .20, arm.HAND_ZU, 5)
        hat = self.spuert(f)
        self.fahre(basis, max(.24, min(r, .34)), .30 + f.grund, arm.HAND_ZU, 700)
        return hat

    def spuert(self, f):
        return f.name == "Zigarettenstummel" or arm.HAND_ZU - self.welt.status()["t"] > .05

    def abwerfen(self):
        self.parken(spd=650)
        self.parken(arm.hand_fuer_oeffnung(.06))
        self.parken()


class Fahrer:
    def __init__(self, w, auge=None, sag=print, zeig=None, mit_tiefe=True):
        self.w, self.auge, self.sag, self.zeig, self.mit_tiefe = w, auge, sag, zeig, mit_tiefe
        self.arm = Greifarm(w, None, sag=sag)
        self.fehl, self.gesammelt, self.alarm = [], [], None

    # --- Sehen ---------------------------------------------------------------
    def verorte(self, art, u, v, winkel, sicher=1.):
        """Bildpunkt -> Ort am Boden. Die Tiefenkamera sagt, wie hoch der Boden dort wirklich ist."""
        name = MUELL[art]
        grund = 0.
        if self.mit_tiefe:
            p = self.w.tiefe(u, v)[..., 2]
            grund = float(np.nanmedian(p)) if np.isfinite(p).any() else 0.
        h = grund + sim.DINGE[name][4] / 2
        p = welt.auf_ebene(u, v, h)
        c, s = 12 * math.cos(winkel), 12 * math.sin(winkel)
        a, b = welt.auf_ebene(u - c, v - s, h), welt.auf_ebene(u + c, v + s, h)
        return Ziel(name, p[0], p[1], grund, math.atan2(b[1] - a[1], b[0] - a[0]), sicher)

    def schaue(self):
        bild = self.w.bild()
        roh = [f for f in self.auge(bild) if not welt.arm_im_bild(f[1], f[2])]
        ziele = [self.verorte(*f) for f in roh]
        return bild, roh, [z for z in ziele if z.x > .16 and z.x < 1.0]

    def welt_ort(self, x, y):
        a = self.w.odo
        return a[0] + x * math.cos(a[2]) - y * math.sin(a[2]), a[1] + x * math.sin(a[2]) + y * math.cos(a[2])

    def fehlversuche(self, z):
        x, y = self.welt_ort(z.x, z.y)
        return sum(math.hypot(x - a, y - b) < .06 for a, b in self.fehl)

    # --- Fahren ----------------------------------------------------------------
    def gefahr(self):
        """Vor jedem Meter: Klippensensoren und Lidar fragen."""
        k = self.w.klippe()
        if np.isnan(k).any() or (k < -.045).any():
            return "Kante"
        a, d = self.w.lidar()
        x, y = d * np.cos(a), d * np.sin(a)
        if ((np.abs(y) < .16) & (x < .16)).sum() >= 2:
            return "Hindernis"
        return None

    def drehe(self, ziel):
        for _ in range(260):
            e = wickel(ziel - self.w.odo[2])
            if abs(e) < .02:
                break
            self.w.antrieb(0, math.copysign(min(1.1, max(.30, 2.2 * abs(e))), e))
        self.w.halt()

    def strecke(self, weit, pruefe=True):
        """Gerade fahren (negativ = rueckwaerts). Rueckgabe: None oder Grund fuer Abbruch."""
        x0, y0, a0 = self.w.odo
        for _ in range(900):
            x, y, a = self.w.odo
            s = (x - x0) * math.cos(a0) + (y - y0) * math.sin(a0)
            e = weit - s
            if abs(e) < .006:
                break
            if weit > 0 and pruefe and (g := self.gefahr()):
                self.w.halt()
                return g
            self.w.antrieb(math.copysign(min(welt.V_MAX, max(.04, 1.8 * abs(e))), e), 2.0 * wickel(a0 - a))
        self.w.halt()
        return None

    def fahre_zu(self, x, y, a):
        """Zu einer Lage in Koppelnavigations-Koordinaten: drehen, fahren, drehen."""
        dx, dy = x - self.w.odo[0], y - self.w.odo[1]
        d = math.hypot(dx, dy)
        if d > .012:
            r = math.atan2(dy, dx)
            zurueck = abs(wickel(r - self.w.odo[2])) > math.pi / 2
            self.drehe(r + math.pi if zurueck else r)
            if g := self.strecke(-d if zurueck else d):
                return g
        self.drehe(a)
        return None

    # --- Muell anfahren und greifen -----------------------------------------------
    def passt(self, z, locker=0.):
        grenze = math.radians(24 + 8 * locker)
        return (R_MIN - .01 * locker < z.r < R_MAX + .01 * locker and PHI_MIN < z.phi < PHI_MAX and abs(z.schraeg) < grenze)

    def fahre_ran(self, z):
        """Auto so hinstellen, dass das Teil laengs zum Arm liegt. Das ersetzt das fehlende Handgelenk."""
        if z.name in LAENGLICH:
            u = achsdiff(z.achse)                             # Greifrichtung = Laengsachse, moeglichst nach vorn
            phi = min(max(u, PHI_MIN + .15), PHI_MAX - .12)
        else:
            u = phi = min(max(z.phi, PHI_MIN + .15), PHI_MAX - .12)
            u = z.phi
        kurs = u - phi
        px, py = z.x - R_SOLL * math.cos(u), z.y - R_SOLL * math.sin(u)
        px, py = px - ARM_X * math.cos(kurs), py - ARM_X * math.sin(kurs)
        x, y = self.welt_ort(px, py)
        return self.fahre_zu(x, y, self.w.odo[2] + kurs)

    def naechstes(self, ziele, nahe=None):
        frei = [z for z in ziele if self.fehlversuche(z) < 3]
        if nahe is not None:
            frei = [z for z in frei if math.dist(self.welt_ort(z.x, z.y), nahe) < .07]
        return min(frei, key=lambda z: z.r, default=None)

    def hole(self, z):
        """Ein Teil anfahren, greifen, pruefen. True = im Behaelter."""
        ort = self.welt_ort(z.x, z.y)
        for i in range(6):
            if self.passt(z, max(0, i - 1)):
                break
            grund = "liegt quer, ich fahre anders heran" if abs(z.schraeg) > .42 and z.r < .6 else "ich fahre hin"
            self.sag(f"{z.name}: {grund}.")
            if g := self.fahre_ran(z):
                self.sag(f"{g} im Weg, {z.name} lasse ich liegen.")
                self.fehl += [ort] * 3
                self.strecke(-.12, False)
                return False
            bild, roh, ziele = self.schaue()
            neu = self.naechstes(ziele, ort)
            if self.zeig:
                self.zeig(bild, roh, neu)
            if neu is None:
                self.fehl.append(ort)
                return False
            z, ort = neu, self.welt_ort(neu.x, neu.y)
        else:
            self.fehl.append(ort)
            return False
        n = self.fehlversuche(z)
        self.sag(f"{z.name}: Boden dort {z.grund * 1000:+.0f} mm. Ich greife" + (f" (Versuch {n + 1})." if n else "."))
        hat = self.arm.greife(z, n)
        self.arm.abwerfen()
        if not hat:
            self.sag("Nichts im Greifer.")
            self.fehl.append(ort)
            return False
        bild, roh, ziele = self.schaue()
        if self.zeig:
            self.zeig(bild, roh, None)
        if any(math.dist(self.welt_ort(k.x, k.y), ort) < .045 and k.name == z.name for k in ziele):
            self.sag(f"{z.name} liegt noch da.")
            self.fehl.append(ort)
            return False
        self.gesammelt.append(z.name)
        self.sag(f"{z.name} ist im Behälter. Das war Nummer {len(self.gesammelt)}.")
        return True

    # --- Gesamtauftrag ---------------------------------------------------------------
    def reinige(self, bis_x, spur_y=.05, max_griffe=40):
        self.arm.parken()
        griffe = 0
        spur = spur_y
        while griffe < max_griffe:
            bild, roh, ziele = self.schaue()
            z = self.naechstes(ziele)
            if self.zeig:
                self.zeig(bild, roh, z)
            if z is not None:
                self.hole(z)
                griffe += 1
                continue
            x, y, _ = self.w.odo
            if x >= bis_x - .02:
                break
            ziel = min(bis_x, x + .32)
            g = self.fahre_zu(ziel, spur, 0.)
            if g == "Hindernis":
                a, d = self.w.lidar()
                seite = np.sign(np.nansum(np.where(np.abs(d) < .6, np.sin(a), 0))) or 1.
                spur = min(.55, max(-.45, self.w.odo[1] - seite * .36))
                self.sag("Lidar: Hindernis voraus. Ich fahre außen herum.")
                self.strecke(-.14, False)
                self.fahre_zu(self.w.odo[0] + .02, spur, 0.)
            elif g == "Kante":
                self.sag("Klippensensor: Hier geht es runter. Zurück.")
                self.strecke(-.18, False)
                spur = self.w.odo[1] + .2
                self.drehe(0.)
            elif abs(spur - spur_y) > .1 and not self.nahe_hindernis():
                spur = spur_y
        self.sag(f"Fertig. {len(self.gesammelt)} Teile gesammelt.")
        self.drehe(0.)
        return self.gesammelt

    def nahe_hindernis(self):
        return bool(np.nanmin(self.w.lidar()[1]) < .75)
