"""Gehirn des Rovers: Strecke abfahren, Muell sehen, richtig anfahren, greifen, nach hinten werfen, weiter."""
import math

import numpy as np

import welt
from welt import ARM_X, DECK, MUELL, SCHULTER, arm, sim
from gehirn import BACKE_HALB, MAX_BREITE, Gehirn

BREITE = {"Zigarettenstummel": .008, "Papierkugel": .037, "Flaschendeckel": .030, "Riegelpapier": .026}
RADIUS = {"Zigarettenstummel": .018, "Papierkugel": .024, "Flaschendeckel": .020, "Riegelpapier": .040}
LAENGLICH = {"Zigarettenstummel", "Riegelpapier"}
PHI_MIN, PHI_MAX = math.radians(-50), math.radians(22)       # links steht der Kameramast im Weg
R_MIN, R_MAX, R_SOLL = .235, .385, .31
PARK = (-3.05, .185, .31)                                    # Winkel, Radius, Hoehe: Greifer ueber dem Behaelter


def wickel(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def achsdiff(a):
    """Unterschied zweier Laengsachsen, -90..90 Grad."""
    return (a + math.pi / 2) % math.pi - math.pi / 2


def bodenhoehe(w, u, v, name):
    """Hoehe des Bodens am Teil: nur ringsherum messen, sonst misst man die Oberseite des Teils."""
    p = w.tiefe(u, v, 75)
    m = p[p.shape[0] // 2, p.shape[1] // 2, :2]
    a = np.linalg.norm(p[..., :2] - m, axis=-1)
    ring = p[(a > RADIUS[name]) & (a < RADIUS[name] + .018)][:, 2]
    return float(np.nanmedian(ring)) if np.isfinite(ring).any() else 0.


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
    def __init__(self, w, auge=None, sag=print, zeig=None, mit_tiefe=True, mit_gps=True):
        self.w, self.auge, self.sag, self.zeig, self.mit_tiefe = w, auge, sag, zeig, mit_tiefe
        self.arm, self.mit_gps = Greifarm(w, None, sag=sag), mit_gps
        self.fehl, self.gesammelt, self.kanten, self.poller, self.fest, self.blick = [], [], [], [], [], (None, None)

    w_lidar_x = float(welt.LIDAR_ORT[0])

    # --- Sehen ---------------------------------------------------------------
    def verorte(self, art, u, v, winkel, sicher=1.):
        """Bildpunkt -> Ort am Boden. Die Tiefenkamera sagt, wie hoch der Boden dort wirklich ist."""
        name = MUELL[art]
        grund = 0.
        if self.mit_tiefe:
            grund = bodenhoehe(self.w, u, v, name)
        h = grund + sim.DINGE[name][4] / 2
        p = welt.auf_ebene(u, v, h)
        c, s = 12 * math.cos(winkel), 12 * math.sin(winkel)
        a, b = welt.auf_ebene(u - c, v - s, h), welt.auf_ebene(u + c, v + s, h)
        return Ziel(name, p[0], p[1], grund, math.atan2(b[1] - a[1], b[0] - a[0]), sicher)

    def schaue(self):
        if self.blick[0] == self.w.d.time:                    # seit dem letzten Bild hat sich nichts bewegt
            return self.blick[1]
        self.merke_hindernisse()
        bild = self.w.bild()
        roh = [f for f in self.auge(bild) if not welt.arm_im_bild(f[1], f[2])]
        ziele = [self.verorte(*f) for f in roh]
        # Liegt der "Fund" weit unter oder ueber dem Boden, ist es kein Muell (z. B. die Strasse unterhalb der Kante).
        gut = [abs(z.grund) < .035 and .16 < z.x < 1.0 for z in ziele]
        erg = bild, [f for f, g in zip(roh, gut) if g], [z for z, g in zip(ziele, gut) if g]
        self.blick = self.w.d.time, erg
        return erg

    def merke_hindernisse(self):
        if self.mit_gps:                                      # Position im Stand mit RTK-GPS geraderuecken
            self.w.odo[:2] = np.mean([self.w.gps() for _ in range(4)], 0)
        a, d = self.w.lidar()
        ok = np.isfinite(d) & (d < 1.5)
        x, y = self.w_lidar_x + d[ok] * np.cos(a[ok]), d[ok] * np.sin(a[ok])
        self.poller = [self.welt_ort(*p) for p in zip(x, y)]
        # Was nur die Hecksensoren kennen, so lange merken, bis das Lidar es selbst sieht
        self.fest = [p for p in self.fest if not any(math.dist(p, q) < .2 for q in self.poller)]
        self.poller += self.fest

    def welt_ort(self, x, y):
        a = self.w.odo
        return a[0] + x * math.cos(a[2]) - y * math.sin(a[2]), a[1] + x * math.sin(a[2]) + y * math.cos(a[2])

    def fehlversuche(self, z):
        x, y = self.welt_ort(z.x, z.y)
        return sum(math.hypot(x - a, y - b) < .06 for a, b in self.fehl)

    # --- Fahren ----------------------------------------------------------------
    def gefahr(self):
        """Vor jedem Meter: Klippensensoren und Lidar fragen."""
        if self.w.neigung() > math.radians(9):
            return "Schräglage"
        k = self.w.klippe()
        if np.isnan(k).any() or (k < -.045).any():
            return "Kante"
        a, d = self.w.lidar()
        x, y = d * np.cos(a), d * np.sin(a)
        if ((np.abs(y) < .155) & (x < .16) & (x > -.10)).sum() >= 2:
            return "Hindernis"
        return None

    def merke_kante(self, vor):
        """Ab hier ist in Fahrtrichtung Sperrgebiet."""
        c, s = vor * math.cos(self.w.odo[2]), vor * math.sin(self.w.odo[2])
        self.kanten.append((self.w.odo[0] - .03 * c, self.w.odo[1] - .03 * s, -c, -s))

    def hinten_zu(self):
        """Rueckwaerts ist das Lidar blind: gemerkte Hindernisse gegen das Heck pruefen."""
        x, y, a = self.w.odo
        c, s = math.cos(a), math.sin(a)
        return any(-.33 < (p - x) * c + (q - y) * s < 0 and abs(-(p - x) * s + (q - y) * c) < .16 for p, q in self.poller)

    def platz_zum_drehen(self):
        """Das Heck schwenkt 22 cm weit aus. Steht etwas so nah, erst gerade davon wegfahren."""
        for _ in range(12):
            a, d = self.w.lidar()
            x, y = self.w_lidar_x + d * np.cos(a), d * np.sin(a)
            nah = np.hypot(x, y) < .25
            if nah.sum() < 2:
                if self.w.hinten()[0] < .10 and self.strecke(.06) is None:
                    continue
                return
            vor = -1 if x[nah].mean() > -.02 else 1
            if self.strecke(.05 * vor, vor > 0):
                return

    def drehe(self, ziel):
        if abs(wickel(ziel - self.w.odo[2])) > .15:
            self.platz_zum_drehen()
        alt = self.w.odo[2]
        for i in range(400):
            e = wickel(ziel - self.w.odo[2])
            if abs(e) < .02:
                break
            if i % 5 == 4:                                    # beim Drehen rutscht das Auto: weiter aufpassen
                hinten, boden = self.w.hinten()
                a, d = self.w.lidar()
                vorn = ((np.abs(d * np.sin(a)) < .17) & (d * np.cos(a) < .07)).sum() >= 2
                fest = i % 30 == 29 and abs(wickel(self.w.odo[2] - alt)) < .04
                alt = self.w.odo[2] if i % 30 == 29 else alt
                if hinten < .055 or (boden < -.045).any() or np.isnan(boden).any() or fest and not vorn:
                    self.strecke(.10)
                elif vorn or self.gefahr() == "Kante":
                    self.strecke(-.10)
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
            if self.w.neigung() > math.radians(9) and s * weit > 0 and pruefe:
                self.w.halt()
                return "Schräglage"
            if weit < 0:
                frei, boden = self.w.hinten()
                loch = np.isnan(boden).any() or (boden < -.045).any()
                if loch or frei < .09 or self.hinten_zu():
                    self.w.halt()
                    if loch:
                        self.merke_kante(-1)
                    elif frei < .09:
                        self.fest.append(self.welt_ort(-.24 - frei, 0))
                        self.poller.append(self.fest[-1])
                    return "Kante" if loch else "Hindernis"
            if weit > 0 and pruefe and (g := self.gefahr()):
                self.w.halt()
                if g == "Kante":
                    self.merke_kante(1)
                return g
            self.w.antrieb(math.copysign(min(welt.V_MAX, max(.04, 1.8 * abs(e))), e), 2.0 * wickel(a0 - a))
        self.w.halt()
        return None

    def weg_frei(self, a, b):
        n = max(2, int(math.dist(a, b) / .05))
        return all(self.frei(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1))

    def fahre_zu(self, x, y, a):
        """Zu einer Lage in Koppelnavigations-Koordinaten. Steht etwas im Weg, mit einem Zwischenpunkt aussen herum."""
        self.merke_hindernisse()
        hier = tuple(self.w.odo[:2])
        if not self.weg_frei(hier, (x, y)) and self.poller:
            best = None
            for px, py in (p for p in self.poller[::max(1, len(self.poller) // 4)]):
                for w in np.arange(0, 2 * math.pi, .3):
                    for r in (.33, .42):
                        z = px + r * math.cos(w), py + r * math.sin(w)
                        if self.weg_frei(hier, z) and self.weg_frei(z, (x, y)):
                            l = math.dist(hier, z) + math.dist(z, (x, y))
                            if best is None or l < best[0]:
                                best = l, z
            if best and (g := self.direkt(*best[1], None)):
                return g
        return self.direkt(x, y, a)

    def direkt(self, x, y, a):
        dx, dy = x - self.w.odo[0], y - self.w.odo[1]
        d = math.hypot(dx, dy)
        if d > .012:
            r = math.atan2(dy, dx)
            zurueck = abs(wickel(r - self.w.odo[2])) > math.pi / 2
            self.drehe(r + math.pi if zurueck else r)
            if g := self.strecke(-d if zurueck else d):
                return g
        if a is not None:
            self.drehe(a)
        return None

    # --- Muell anfahren und greifen -----------------------------------------------
    def passt(self, z, locker=0.):
        grenze = math.radians(24 + 8 * locker)
        return (R_MIN - .01 * locker < z.r < R_MAX + .01 * locker and PHI_MIN < z.phi < PHI_MAX and abs(z.schraeg) < grenze)

    def frei(self, x, y):
        """Genug Platz zu gemerkten Kanten und Hindernissen (alles in Koppelnavigations-Koordinaten)?"""
        return (all(math.hypot(x - a, y - b) > .27 for a, b in self.poller)
                and all((x - a) * n + (y - b) * m > .02 or math.hypot(x - a, y - b) > .45 for a, b, n, m in self.kanten))

    def fahre_ran(self, z):
        """Auto so hinstellen, dass das Teil laengs zum Arm liegt. Das ersetzt das fehlende Handgelenk.
        Von allen passenden Stellungen nimmt er die mit dem kuerzesten freien Weg."""
        lang = z.name in LAENGLICH
        beste, wahl = 1e9, None
        for u0 in ((z.achse, z.achse + math.pi) if lang else np.arange(-math.pi, math.pi, .2)):
            for ab in ((-.17, 0, .17) if lang else (0,)):
                for phi in np.arange(PHI_MIN + .12, PHI_MAX - .08, .15):
                    for r in (.28, .31, .34):
                        u = u0 + ab
                        kurs = wickel(u - phi)
                        px = z.x - r * math.cos(u) - ARM_X * math.cos(kurs)
                        py = z.y - r * math.sin(u) - ARM_X * math.sin(kurs)
                        d = math.hypot(px, py)
                        weg = math.atan2(py, px) if d > .012 else 0.
                        if abs(weg) > math.pi / 2:            # rueckwaerts
                            weg = wickel(weg + math.pi)
                        # Drehen auf der Stelle rutscht, deshalb zaehlt es mit
                        k = d + .35 * (abs(weg) + abs(wickel(kurs - weg))) + .3 * abs(ab) + .5 * abs(r - R_SOLL)
                        if k < beste and self.frei(*self.welt_ort(px, py)):
                            beste, wahl = k, (px, py, kurs)
        if wahl is None:
            return "Kein freier Platz"
        x, y = self.welt_ort(wahl[0], wahl[1])
        return self.fahre_zu(x, y, self.w.odo[2] + wahl[2])

    def naechstes(self, ziele, nahe=None):
        frei = [z for z in ziele if self.fehlversuche(z) < 3]
        if nahe is None:
            return min(frei, key=lambda z: z.r, default=None)
        # Nach dem Rutschen liegt das Ziel scheinbar woanders: naechstes gleiches Teil im Umkreis
        ab = [(math.dist(self.welt_ort(z.x, z.y), nahe[1]), z) for z in frei if z.name == nahe[0]]
        return min((a for a in ab if a[0] < .16), key=lambda a: a[0], default=(0, None))[1]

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
            neu = self.naechstes(ziele, (z.name, ort))
            if self.zeig:
                self.zeig(bild, roh, neu)
            if neu is None:
                self.sag(f"{z.name} sehe ich nicht mehr.")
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
    def reinige(self, spuren, max_griffe=40):
        """spuren: Liste (von_x, bis_x, y). Bahn fuer Bahn abfahren, alle 30 cm schauen."""
        self.arm.parken()
        for von, bis, y0 in spuren:
            self.fehl = []                                    # auf der neuen Bahn zweite Chance von der anderen Seite
            vor = 1 if bis > von else -1
            kurs = 0. if vor > 0 else math.pi
            spur, stand = y0, von
            self.fahre_zu(self.w.odo[0], self.w.odo[1], kurs)
            for _ in range(60):
                bild, roh, ziele = self.schaue()
                z = self.naechstes(ziele)
                if self.zeig:
                    self.zeig(bild, roh, z)
                if z is not None and max_griffe > 0:
                    self.hole(z)
                    max_griffe -= 1
                    continue
                if (bis - stand) * vor < .02:
                    break
                ziel = stand + vor * min(.30, abs(bis - stand))
                while not self.frei(ziel, spur) and (bis - ziel) * vor > 0:
                    if not self.frei(ziel, spur) and any(math.hypot(ziel - a, spur - b) <= .27 for a, b in self.poller):
                        b = float(np.mean([p[1] for p in self.poller if math.hypot(ziel - p[0], spur - p[1]) <= .27]))
                        neu = b + (.34 if y0 > b else -.34)
                        if self.frei(ziel, neu):
                            self.sag("Lidar: Hindernis voraus. Ich fahre außen herum.")
                            spur = neu
                            break
                    ziel += vor * .15
                g = self.fahre_zu(ziel, spur, kurs)
                stand = ziel
                if g:
                    self.sag({"Hindernis": "Lidar: Hindernis voraus. Zurück.", "Kante": "Klippensensor: Hier geht es runter. Zurück."}.get(g, "Neigungssensor: Zu schräg. Zurück."))
                    self.strecke(-.15, False)
                    self.merke_hindernisse()
                    self.drehe(kurs)
                elif self.frei(ziel, y0) and self.frei(ziel + vor * .3, y0):
                    spur = y0
        self.sag(f"Fertig. {len(self.gesammelt)} Teile gesammelt.")
        return self.gesammelt
