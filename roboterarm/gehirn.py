"""Das "Gehirn": sehen -> verstehen -> entscheiden -> greifen -> pruefen -> neu versuchen.

Kennt weder Simulation noch Hardware. Es braucht nur ein Objekt `welt` mit
    bild()      -> RGB-Bild (H,W,3) uint8 der Kamera
    sende(cmd)  -> JSON-Befehl der RoArm-Firmware ausfuehren und Bewegung abwarten
    status()    -> Rueckmeldung wie Firmware-Antwort T:1051 (b, s, e, t in rad)
"""
import json
import math
from dataclasses import dataclass, field

import numpy as np
from scipy import ndimage

import arm

# --- Einstellungen ---------------------------------------------------------
ARBEIT_R = (0.17, 0.43)            # greifbarer Radius ab Armmitte
ARBEIT_PHI = math.radians(62)
MAX_BREITE = 0.045                 # darueber stehen die Backen zu schraeg, das Teil rutscht raus
TONNE = (math.radians(105), 0.30, 0.24)   # Winkel, Radius, Hoehe zum Abwerfen
REISE_Z = 0.21
FINGER_Y = 0.0105                  # Mitte der festen Backe seitlich
BACKE_HALB = 0.0175                # halbe Breite der Backen
FLACH = 0.8                        # Backenspitze muss unter 80 % der Teilehoehe bleiben
MAX_VERSUCHE = 3
MAX_SCHUBSER = 4
TRAGEN = 700                       # Schritte/s mit Last; schneller fliegt Leichtes weg
SCHUB = 1.2                        # so weit ueber die Mitte hinaus schieben (mal halbe Laenge)


@dataclass
class Kamera:
    """Lochkamera, die senkrecht nach unten schaut (Bild oben = x+, Bild rechts = y-)."""
    x: float = 0.28
    y: float = 0.0
    z: float = 0.85
    breite: int = 1280
    hoehe: int = 960
    fov: float = math.radians(58)

    @property
    def f(self):
        return self.breite / 2 / math.tan(self.fov / 2)

    def welt(self, u, v, ebene=0.0):
        d = (self.z - ebene) / self.f
        return self.x - (v - self.hoehe / 2 + .5) * d, self.y - (u - self.breite / 2 + .5) * d


@dataclass
class Fund:
    pixel: tuple                   # (v, u) aller Bildpunkte
    merkmale: np.ndarray
    box: tuple
    name: str = "unbekannt"
    muell: bool = False
    hoehe: float = 0.02
    abstand: float = 9.9
    x: float = 0.0
    y: float = 0.0
    breite: float = 0.0
    achse: float = 0.0             # Winkel der Laengsachse gegen den Arm (rad)
    halb: float = 0.0              # halbe Laenge
    schlank: float = 1.0
    schubsen: bool = False
    urteil: str = ""
    greifen: bool = False


def merkmale(bild, v, u, kam):
    """Farbe und Form eines Flecks als Zahlenvektor."""
    p = bild[v, u].astype(float) / 255
    hell = p.mean(1)
    summe = p.sum(1, keepdims=True) + 1e-3
    c = (p / summe).mean(0)
    xy = np.stack(kam.welt(u, v), 1)
    ev = np.linalg.eigvalsh(np.cov(xy.T) + np.eye(2) * 1e-9)
    flaeche = len(v) * (kam.z / kam.f) ** 2
    return np.array([c[0] * 12, c[1] * 12, c[2] * 12, hell.mean() * 2.5, hell.std() * 3,
                     math.sqrt(flaeche) * 40, math.sqrt(ev[1] / ev[0]) * .5])


def finde(bild, leer, kam):
    """Alles, was gegenueber dem leeren Boden neu ist. Reine Schatten werden verworfen."""
    a, b = bild.astype(float) + 4, leer.astype(float) + 4
    a, b = (ndimage.uniform_filter(i, (3, 3, 1)) for i in (a, b))
    q = a / b
    mittel = q.mean(2)
    farbig = np.abs(q - mittel[..., None]).max(2) > 0.13
    neu = farbig | (mittel > 1.35) | (mittel < 0.35)
    vv, uu = np.mgrid[:kam.hoehe, :kam.breite]
    x, y = kam.welt(uu, vv)
    r, phi = np.hypot(x, y), np.arctan2(y, x)
    neu &= (r > ARBEIT_R[0] - .05) & (r < ARBEIT_R[1] + .07) & (np.abs(phi) < ARBEIT_PHI + .12)
    neu = ndimage.binary_closing(ndimage.binary_opening(neu, iterations=1), iterations=4)
    neu = ndimage.binary_fill_holes(neu)
    marken, n = ndimage.label(neu)
    funde = []
    for i in range(1, n + 1):
        v, u = np.nonzero(marken == i)
        if len(v) * (kam.z / kam.f) ** 2 < 0.9e-4:      # kleiner als ca. 1 cm x 1 cm
            continue
        funde.append(Fund((v, u), merkmale(bild, v, u, kam),
                          (int(u.min()), int(v.min()), int(u.max()), int(v.max()))))
    return funde


class Gedaechtnis:
    """Lernt Gegenstaende aus gezeigten Beispielen (naechster Nachbar). Zu fremd -> 'unbekannt'."""

    def __init__(self):
        self.beispiele = []        # (name, muell, hoehe, vektor)
        self.grenze = 1.0

    def zeige(self, name, muell, hoehe, vektor):
        self.beispiele.append((name, bool(muell), float(hoehe), np.asarray(vektor, float)))

    def abschliessen(self):
        """Grenze = groesster Abstand, den ein Beispiel zu seiner eigenen Klasse hat, plus Reserve."""
        d = [min((np.linalg.norm(a[3] - b[3]) for b in self.beispiele if b is not a and b[0] == a[0]), default=0)
             for a in self.beispiele]
        self.grenze = max(.25, float(max(d) * 1.3))          # nie strenger als Bildrauschen

    def erkenne(self, f):
        d = [np.linalg.norm(f.merkmale - b[3]) for b in self.beispiele]
        i = int(np.argmin(d))
        f.abstand = float(d[i])
        if f.abstand <= self.grenze:
            f.name, f.muell, f.hoehe = self.beispiele[i][:3]

    def speichern(self, pfad):
        with open(pfad, "w") as fh:
            json.dump({"grenze": self.grenze, "beispiele": [
                [n, m, h, [round(float(k), 4) for k in v]] for n, m, h, v in self.beispiele]}, fh)

    @classmethod
    def laden(cls, pfad):
        with open(pfad) as fh:
            d = json.load(fh)
        g = cls()
        g.grenze = d["grenze"]
        for b in d["beispiele"]:
            g.zeige(*b)
        return g


@dataclass
class Gehirn:
    welt: object
    wissen: Gedaechtnis
    kam: Kamera = field(default_factory=Kamera)
    sag: object = print
    zeig: object = None            # optional: zeig(bild, funde) fuer die Anzeige
    leer: np.ndarray = None

    # --- Bewegung ----------------------------------------------------------
    def fahre(self, basis, r, z, hand, spd=1400):
        w = arm.ik(r, z)
        if w is None:
            raise ValueError(f"nicht erreichbar: r={r:.3f} z={z:.3f}")
        self.welt.sende({"T": 102, "base": basis, "shoulder": w[0], "elbow": w[1],
                         "hand": hand, "spd": spd, "acc": 40})

    def linie(self, basis, r, z0, z1, hand, n=6, spd=700):
        for i in range(1, n + 1):
            self.fahre(basis, r, z0 + (z1 - z0) * i / n, hand, spd)

    def parken(self, hand=arm.HAND_ZU, spd=1400):
        self.fahre(TONNE[0], TONNE[1], TONNE[2], hand, spd)

    # --- Denken ------------------------------------------------------------
    def schaue(self):
        bild = self.welt.bild()
        funde = finde(bild, self.leer, self.kam)
        for f in funde:
            self.wissen.erkenne(f)
            self.vermesse(f)
        return bild, funde

    def vermesse(self, f):
        v, u = f.pixel
        x, y = self.kam.welt(u, v, f.hoehe / 2)
        f.x, f.y = float(x.min() + x.max()) / 2, float(y.min() + y.max()) / 2
        phi = math.atan2(f.y, f.x)
        quer = -x * math.sin(phi) + y * math.cos(phi)       # der Greifer schliesst quer zum Arm
        laengs = x * math.cos(phi) + y * math.sin(phi) - math.hypot(f.x, f.y)
        ew, ev = np.linalg.eigh(np.cov(np.stack([laengs, quer])))
        f.achse = math.atan2(ev[1, 1], ev[0, 1])
        f.achse -= math.pi * round(f.achse / math.pi)
        f.halb, f.schlank = math.sqrt(3 * ew[1]), math.sqrt(ew[1] / max(ew[0], 1e-9))
        quer = quer[np.abs(laengs) < BACKE_HALB]            # nur was zwischen den Backen liegt, zaehlt
        f.breite = float(quer.max() - quer.min()) if len(quer) else 0.0

    def schubse(self, f):
        """Dreht ein quer liegendes, laengliches Teil in Armrichtung.

        Der Arm hat kein Handgelenk. Also klappt die bewegliche Backe weg und die feste drueckt wie ein Finger ein Ende weg:
        das vordere Ende nach aussen oder das hintere nach innen, beides dreht richtig herum.
        """
        R, phi = math.hypot(f.x, f.y), math.atan2(f.y, f.x)
        s = 1 if R < .30 else -1
        seite = 1 if s * math.sin(f.achse) > 0 else -1
        # Nur das Ende treffen, nicht die Mitte: sonst rutscht das Teil weg statt sich zu drehen.
        eq = seite * max(f.halb * .75 * abs(math.sin(f.achse)), .005)
        weg0, weg1 = -s * (f.halb + .030), s * (f.halb * SCHUB)
        z = arm.min_hoehe(arm.neigung(*arm.ik(R, .01))) + .001

        def punkt(w):
            r, q = R + w, eq - FINGER_Y
            return phi + math.atan2(q, r), math.hypot(r, q)
        b, r = punkt(weg0)
        self.fahre(b, r, REISE_Z, arm.HAND_AUF_MAX)
        self.linie(b, r, REISE_Z, z, arm.HAND_AUF_MAX, 4, 900)
        for i in range(1, 7):
            b, r = punkt(weg0 + (weg1 - weg0) * i / 6)
            self.fahre(b, r, z, arm.HAND_AUF_MAX, 500)
        self.fahre(b, r, REISE_Z, arm.HAND_AUF_MAX)

    def drehbar(self, f, geschubst):
        return (f.schlank > 1.6 and abs(f.achse) > math.radians(12) and f.halb < .05
                and geschubst.get(f.name, 0) < MAX_SCHUBSER)

    def entscheide(self, funde, fehl, geschubst=None):
        """Bewertet jeden Fund und waehlt den aussichtsreichsten. None = nichts mehr zu tun."""
        wahl, beste = None, -1e9
        for f in funde:
            r, phi = math.hypot(f.x, f.y), math.atan2(f.y, f.x)
            n = self.versuche_bei(f, fehl)
            f.greifen = f.schubsen = False
            zu_breit, zu_flach = f.breite > MAX_BREITE, self.zu_flach(f)
            if f.name == "unbekannt":
                f.urteil = "kenne ich nicht - Finger weg"
            elif not f.muell:
                f.urteil = "kein Müll - bleibt liegen"
            elif n >= MAX_VERSUCHE:
                f.urteil = f"{n}x misslungen - gebe auf"
            elif not (ARBEIT_R[0] <= r <= ARBEIT_R[1] and abs(phi) <= ARBEIT_PHI):
                f.urteil = "Müll, aber außer Reichweite"
            elif (zu_breit or zu_flach) and not self.drehbar(f, geschubst or {}):
                f.urteil = (f"Müll, aber {f.breite * 1000:.0f} mm breit - passt nicht" if zu_breit
                            else f"Müll, aber zu flach für den Greifer ({f.hoehe * 1000:.0f} mm)")
            else:
                f.greifen = True
                f.schubsen = zu_breit or zu_flach
                f.urteil = "Müll, liegt quer - erst drehen" if f.schubsen else "Müll - greife ich"
                nachbar = min([math.hypot(f.x - g.x, f.y - g.y) for g in funde if g is not f] or [.3])
                wert = min(nachbar, .15) * 10 - n - f.breite * 10 - abs(r - .3) * 2
                if wert > beste:
                    wahl, beste = f, wert
        return wahl

    @staticmethod
    def zu_flach(f):
        """Die Backe schwenkt auf einem Bogen: je breiter das Teil, desto hoeher steht ihre Spitze."""
        g = arm.griffpunkt(min(max(math.hypot(f.x, f.y), ARBEIT_R[0]), ARBEIT_R[1]), f.hoehe)
        return g is None or arm.unterkante_offen(g[1], g[2], f.breite) > FLACH * f.hoehe

    @staticmethod
    def versuche_bei(f, fehl):
        return sum(1 for name, x, y in fehl if name == f.name)

    def greife(self, f, versuch):
        """Ein Griff. Jeder neue Versuch aendert Tiefe und seitlichen Abstand."""
        d = min(max(f.breite, .012), MAX_BREITE)
        luft = .008 + .002 * versuch
        quer = arm.BACKE_FEST_Y - d / 2 - luft              # Sollage des Teils neben der festen Backe
        R, phi = math.hypot(f.x, f.y), math.atan2(f.y, f.x)
        r = math.sqrt(R * R - quer * quer)
        basis = phi - math.atan2(quer, r)
        r, z, _ = arm.griffpunkt(r, f.hoehe, .004 * versuch)
        auf = arm.hand_fuer_oeffnung(d + 2 * luft + .012)
        self.fahre(basis, r, REISE_Z, auf)
        self.linie(basis, r, REISE_Z, z, auf)
        self.fahre(basis, r, z, arm.HAND_ZU, 500)           # zudruecken
        self.linie(basis, r, z, REISE_Z, arm.HAND_ZU)
        return self.haelt(f)

    def haelt(self, f):
        """Ist die Klemme nicht ganz zugegangen, steckt etwas dazwischen.

        Duenne Teile (Stummel) passen fast in den Restspalt, das spuert der Arm nicht.
        Dann gilt der Griff vorerst als gelungen und die Kamera prueft es beim naechsten Blick.
        """
        return f.hoehe <= .01 or arm.HAND_ZU - self.welt.status()["t"] > .03

    def aufraeumen(self, max_runden=25):
        self.parken()
        fehl, erledigt, offen, geschubst = [], [], None, {}
        for _ in range(max_runden):
            bild, funde = self.schaue()
            if offen:                                        # Hat der letzte Griff wirklich etwas gebracht?
                f, vorher = offen
                if sum(g.name == f.name for g in funde) < vorher:
                    erledigt.append(f.name)
                else:
                    fehl.append((f.name, f.x, f.y))
                    self.sag(f"{f.name} liegt noch da. Ich versuche es anders.")
                offen = None
            ziel = self.entscheide(funde, fehl, geschubst)
            if self.zeig:
                self.zeig(bild, funde, ziel)
            if ziel is None:
                break
            if ziel.schubsen:
                self.sag(f"{ziel.name} liegt quer. Ohne Handgelenk drehe ich es erst zurecht.")
                geschubst[ziel.name] = geschubst.get(ziel.name, 0) + 1
                self.schubse(ziel)
                self.parken()
                continue
            n = self.versuche_bei(ziel, fehl)
            self.sag(f"Ich sehe {len(funde)} Dinge. Nächstes Ziel: {ziel.name}"
                     + (f" (Versuch {n + 1})" if n else ""))
            if not self.greife(ziel, n):
                fehl.append((ziel.name, ziel.x, ziel.y))
                self.sag(f"{ziel.name}: Greifer ist leer. Ich schaue neu hin.")
                self.parken()
                continue
            self.sag(f"{ziel.name} gegriffen. Ab in die Tonne.")
            self.parken(spd=TRAGEN)
            self.parken(arm.hand_fuer_oeffnung(.06))
            self.parken()
            offen = ziel, sum(g.name == ziel.name for g in funde)
        self.sag("Fertig. " + ("; ".join(f"{f.name}: {f.urteil}" for f in funde) or "Der Boden ist leer."))
        return erledigt, funde
