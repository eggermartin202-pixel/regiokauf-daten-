"""Verhalten des Lutscher-Roboters. Laeuft unveraendert in der Simulation und am echten Arm.

Er winkt Kindern. Drueckt ein Kind den gruenen Knopf, holt er einen Lutscher aus der Kassette und legt ihn in
die offene Hand. Wer schon einen hatte, bekommt keinen zweiten. Daneben steht immer eine erwachsene Person mit Not-Aus.
"""
import math
import os
import sys

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HIER))
import arm                                                    # noqa: E402
import sehen                                                  # noqa: E402

KUGEL, STIEL = .028, .071                                     # Lutscher: Durchmesser, Stiel unter der Kugelmitte + .014
ENDE = STIEL + KUGEL / 2                                      # Kugelmitte bis Stielende
KUGEL_Z = .097                                                # Hoehe der Kugelmitte in der Kassette
FAECHER = [(x, y) for y in (.03, -.03, .09, -.09) for x in (-.235, -.283, -.331)]
GRIFF = .018 - arm.UEBERSTAND
AUF = arm.hand_fuer_oeffnung(KUGEL + .020)
SCHAU = (.31, .355)
VERSATZ, LUFT, KIPP = .07, .005, 1.15                         # Ablegen: Stielende 7 cm hinter der Handmitte aufsetzen, 66 Grad kippen
SEITE = .5                                                    # so weit zur Seite gedreht schaut er nach der Hand (rad)
R_MAX = .43                                                   # so weit reicht er hinaus
LANGSAM = 330

TEXTE = {
    "hallo": "Hallo! Ich bin Lolli. Möchtest du einen Lutscher? Dann komm her und drück den grünen Knopf!",
    "druck": "Dann drück einfach auf den grünen Knopf!",
    "schon": "Dich kenne ich doch! Du hattest heute schon einen Lutscher. Aber ich winke dir gern.",
    "hole": "Super! Ich hole dir einen.",
    "hand": "Bitte schön! Halte deine Hand auf.",
    "vorsicht": "Schön ruhig halten.",
    "guten": "Lass ihn dir schmecken! Tschüss!",
    "nein": "Alles klar. Dann winke ich dir einfach. Tschüss!",
    "weg": "Schade, dann bis zum nächsten Mal!",
    "leer": "Meine Kassette ist leer. Bitte nachfüllen.",
    "nochmal": "Hoppla, daneben. Ich probiere es noch einmal.",
    "wer": "Ich bin Lolli, ein Roboterarm.",
    "wie": "Mir geht es gut, danke! Und dir?",
    "mehr": "Für jeden gibt es heute einen.",
    "name": "Das ist ein schöner Name!",
    "bitte": "Gern geschehen!",
}
# Was Kinder oft sagen -> Antwort. Feste Saetze statt freiem Chatbot: Er kann nichts Unpassendes sagen.
VERSTEHT = [("NEIN", ("nein", "nö", "will nicht", "möchte nicht")), ("mehr", ("noch ein", "zwei", "mehr")), ("wer", ("wer bist", "was bist", "wie heißt du", "dein name")), ("wie", ("wie geht",)),
            ("name", ("ich heiße", "mein name", "ich bin ")), ("bitte", ("danke",)),
            ("JA", ("ja", "gerne", "gern", "oh ja", "lutscher", "bitte"))]


def deute(text):
    t = " " + "".join(c if c.isalnum() else " " for c in (text or "").lower()) + " "
    for sinn, woerter in VERSTEHT:
        if any(" " + w.strip() + (" " if sinn in ("JA", "NEIN") else "") in t for w in woerter):
            return sinn
    return None


# Ohne Stimme (Normalfall am Laptop) steht im Protokoll, was er stattdessen tut
GESTEN = dict(hallo="Winkt: Komm her!", schon="Winkt nur. Kein zweiter Lutscher.", hole="Nickt und holt einen Lutscher.",
              hand="Hält den Lutscher hin und wartet auf die offene Hand.", guten="Winkt zum Abschied.", nein="Wartet wieder.",
              weg="Keine Hand. Legt den Lutscher in die Schale.", leer="Kassette ist leer, bitte auffüllen.")


class Lolli:
    def __init__(self, welt, augen, sag=lambda s: None, zeig=None):
        self.w, self.augen, self.log, self.zeig = welt, augen, sag, zeig
        self.voll, self.zustand, self.gegeben = list(FAECHER), "warten", 0
        self.merkliste = sehen.Merkliste()                    # hat schon einen bekommen
        self.begruesst = sehen.Merkliste(1 / 60)              # vor weniger als 1 min begruesst: nicht dauernd wieder rufen
        self.sicher = 0                                       # so viele Blicke stimmen mit dem neuesten ueberein
        self.sicht = []                                       # letzte vollstaendige Blicke auf dasselbe Kind (Zeit, Person)
        self.zuletzt = None, -99.                             # daraus der Mittelwert

    # --- Bewegung ----------------------------------------------------------------
    def gelenke(self, b, s, e, hand=arm.HAND_ZU, spd=1300, acc=12):
        self.w.sende({"T": 102, "base": b, "shoulder": s, "elbow": e, "hand": hand, "spd": spd, "acc": acc})

    def fahre(self, b, r, z, hand=arm.HAND_ZU, spd=1300, acc=12):
        q = arm.ik(r, z)
        if q is None:
            raise ValueError(f"nicht erreichbar: r={r:.3f} z={z:.3f}")
        self.gelenke(b, *q, hand, spd, acc)

    def linie(self, b, r, z0, z1, hand, n=5, spd=700):
        for i in range(1, n + 1):
            self.fahre(b, r, z0 + (z1 - z0) * i / n, hand, spd)

    def schaupose(self, winkel=0., spd=700):
        s, e = arm.ik(*SCHAU)
        self.gelenke(winkel, s, e + .06, spd=spd)

    def winke(self, winkel=0., n=3):
        for i in range(2 * n):
            self.gelenke(winkel + (.34 if i % 2 == 0 else -.34), -.12, .72, arm.hand_fuer_oeffnung(.045) if i % 2 == 0 else arm.HAND_ZU, 1300, 14)
        self.schaupose(winkel)

    def nicke(self, winkel=0.):
        s, e = arm.ik(*SCHAU)
        for d in (.28, 0):
            self.gelenke(winkel, s, e + .06 + d, spd=800, acc=12)

    # --- Sehen ---------------------------------------------------------------------
    def schaue(self, was):
        bild, q = self.w.bild()
        pose = sehen.kamerapose(q)
        self.w.neues_bild = False
        erg = self.augen.personen(bild, pose) if was == "personen" else self.augen.hand(bild, pose)
        if self.zeig:
            self.zeig(self, bild, was, erg)
        return erg, pose

    def kind_da(self, max_abstand=9.):
        p, _ = self.schaue("personen")
        k = min((x for x in p if x.kind and x.abstand < max_abstand), key=lambda x: x.abstand, default=None)
        if k is not None and k.vollstaendig:
            t, d = self.w.zeit(), sehen.Merkliste.abstand
            self.sicht = [(z, x) for z, x in self.sicht if t - z < 15][-6:] + [(t, k)]
            # Ein einzelner Blick kann danebenliegen (Messpunkt auf der Wiese statt der Hose). Es zaehlt die groesste Gruppe.
            gruppen = [[y for _, y in self.sicht if d(x.oberteil, y.oberteil) < 11 and d(x.hose, y.hose) < 11] for _, x in self.sicht]
            gruppe = max(reversed(gruppen), key=len)
            self.sicher = len(gruppe) if any(x is k for x in gruppe) else 0
            m = lambda f: np.median([f(x) for x in gruppe], 0)
            self.zuletzt = sehen.Person(k.abstand, k.winkel, float(m(lambda x: x.hoehe)), k.winkt, m(lambda x: x.oberteil), m(lambda x: x.hose)), t
        return k, p

    # --- Lutscher ----------------------------------------------------------------------
    def nimm(self):
        """Greift den naechsten Lutscher an der Kugel (sie ist eingewickelt) und zieht ihn gerade nach oben."""
        while self.voll:
            x, y = self.voll.pop(0)
            r0, phi = math.hypot(x, y), math.atan2(y, x)
            quer = arm.BACKE_FEST_Y - KUGEL / 2 - .010
            r1 = math.sqrt(r0**2 - quer**2)
            b = phi - math.atan2(quer, r1)
            p = arm.neigung(*arm.ik(r1, KUGEL_Z))
            for _ in range(4):
                r, z = r1 + GRIFF * math.cos(p), KUGEL_Z - GRIFF * math.sin(p)
                p = arm.neigung(*arm.ik(r, z))
            self.fahre(math.copysign(min(abs(b), 3.1), b) * .5, .22, .34)
            self.fahre(b, r, z + .13, AUF)
            self.linie(b, r, z + .13, z, AUF, 4)
            self.fahre(b, r, z, arm.HAND_ZU, 400)
            self.neig_griff = arm.neigung(*(lambda q: (q["s"], q["e"]))(self.w.status()))
            self.linie(b, r, z, z + .15, arm.HAND_ZU, 3, 700)
            if self.haelt():
                self.fahre(b * .5, .22, .34, spd=1100)
                return True
            self.log("Nichts im Greifer, ich nehme den nächsten.")
        return False

    def haelt(self):
        return arm.HAND_ZU - self.w.status()["t"] > .15       # die Kugel haelt die Backen offen

    def zeige_vor(self, winkel=SEITE, spd=1000):
        """Lutscher zeigen: Unterarm 40 Grad geneigt, zurueckgezogen und etwas seitlich, sonst verdeckt der Greifer die Hand."""
        self.gelenke(winkel, -.30, math.radians(130) + .30, spd=spd)

    def ziel(self, p, luft, kipp=None):
        """Armstellung, bei der das Stielende 'luft' ueber Punkt p ist. kipp: Neigung des Stiels (0 = senkrecht);
        ohne Angabe so, wie er seit dem Greifen im Greifer steckt."""
        rp, phi = math.hypot(p[0], p[1]), math.atan2(p[1], p[0])
        b = phi - math.asin((arm.BACKE_FEST_Y - KUGEL / 2) / rp)
        n, a = .9, kipp
        for _ in range(25):
            if kipp is None:
                a = self.neig_griff - n
            r = rp - ENDE * math.sin(a) + GRIFF * math.cos(n)
            z = p[2] + luft + ENDE * math.cos(a) - GRIFF * math.sin(n)
            q = arm.ik(r, z)
            if q is None:
                return None
            n = arm.neigung(*q)
        return (b, r, z), a

    def suche_hand(self, sek):
        """Wartet auf eine offene, ruhige Hand. Zwei Blicke von verschiedenen Orten ergeben den Abstand."""
        ende = self.w.zeit() + sek
        ruhig = None
        while self.w.zeit() < ende:
            h, pose = self.schaue("hand")
            if h is None or not h.bereit or not (.20 < math.hypot(*h.ort[:2]) < R_MAX + .12):
                ruhig = None
                self.w.warte(.3)
                continue
            if ruhig is not None and math.dist((h.u, h.v), (ruhig.u, ruhig.v)) < 14:
                return h, pose
            ruhig = h
            self.w.warte(.3)
        return None, None

    def ueberreiche(self, seite=1):
        """True = Lutscher liegt in der Hand, False = abgebrochen (Lutscher noch im Greifer), None = verloren."""
        self.zeige_vor(seite * SEITE)
        h, pose = self.suche_hand(12)
        if h is None:
            return False
        self.log("Offene Hand gesehen. Ich schaue noch von der anderen Seite, wie weit sie weg ist.")
        blicke = [(pose[0], h.richtung)]                      # wie zwei Augen, die 17 cm auseinander stehen
        w = math.atan2(h.ort[1], h.ort[0])
        for dreh in (.8, -.8, -1):                            # je zwei Blicke pro Seite: mittelt Messfehler
            self.zeige_vor(w + dreh * seite * SEITE)
            h, pose = self.schaue("hand")
            if h is None or not h.bereit:
                self.log("Hand ist weg, ich ziehe zurück.")
                return False
            blicke.append((pose[0], h.richtung))
        ort, fehler = sehen.schnittpunkt(blicke)
        if fehler > .012:
            self.log("Die Hand hat sich bewegt, ich schaue noch einmal.")
            return False
        self.log(f"Hand ist {math.hypot(*ort[:2]) * 100:.0f} cm vor mir, {ort[2] * 100:+.0f} cm zur Tischhöhe.")
        # Ab hier verdeckt der Greifer die Hand. Deshalb langsam, und der letzte Blick ist hoechstens 3 s alt.
        # Ab hier verdeckt der Greifer die Hand. Deshalb langsam, und der letzte Blick ist hoechstens 3 s alt.
        # Einfach fallen lassen klappt nicht (er kippt vom Stiel weg aus der Hand). Also hinlegen: Stielende am
        # Handballen aufsetzen, Kugel im Bogen zu den Fingern absenken, dann erst oeffnen.
        ballen = ort * (1 + np.array([1, 1, 0]) * VERSATZ / math.hypot(*ort[:2]))
        weg = [self.ziel(ballen, .06), self.ziel(ballen, LUFT)]
        if None not in weg:
            a = weg[1][1]
            weg += [self.ziel(ballen, LUFT, a + (KIPP - a) * k / 5) for k in range(1, 6)]
        if None in weg or max(q[1] for q, _ in weg) > R_MAX:
            self.log("Hand zu weit weg.")
            return False
        for k, (q, _) in enumerate(weg):
            self.fahre(*q, spd=600 if k == 0 else LANGSAM, acc=5)
        self.fahre(*q, arm.hand_fuer_oeffnung(KUGEL + .014), spd=600)
        self.w.warte(.4)
        s, e = arm.ik(q[1], q[2])
        self.gelenke(q[0], s - .22, e - .10, arm.hand_fuer_oeffnung(KUGEL + .014), 400, 5)
        return True

    # --- Ablauf ------------------------------------------------------------------------------
    def sage(self, was):
        self.log(GESTEN.get(was, "") if getattr(self.w, "stumm", False) else f"Lolli: „{TEXTE[was]}“")
        self.w.sage(was, TEXTE[was])

    def warte_auf_knopf(self, kind, sek):
        """Wartet auf den Knopf, plaudert nebenbei und schaut sich Kleidung und Groesse an.
        Der Knopf meldet die Ankunft: Ganz nah ist das Kind im Bild angeschnitten und schlecht zu erkennen."""
        ende = self.w.zeit() + sek
        while self.w.zeit() < ende:
            if self.w.knopf():
                return self.zuletzt[0] or kind, "knopf"
            self.kind_da()
            t = self.w.hoere(.25)                             # kurz zuhoeren; None, wenn niemand etwas sagt
            if t:
                self.log(f"Kind: „{t}“")
                d = deute(t)
                if d == "NEIN":
                    return kind, d
                if d:
                    self.sage("druck" if d == "JA" else d)
                    ende = max(ende, self.w.zeit() + 12)
        return kind, None

    def begruesse(self, kind):
        self.log(f"Kind gesehen: etwa {kind.hoehe * 100:.0f} cm groß, {kind.abstand:.1f} m entfernt. Ich winke." if kind.hoehe else "Kind gesehen. Ich winke.")
        self.w.knopf()                                        # alte Druecker verwerfen
        self.sage("hallo")
        self.winke(kind.winkel)
        return self.warte_auf_knopf(kind, 25)

    def bediene(self, kind, gedrueckt=False):
        """Ein Besuch von Anfang bis Ende. Rueckgabe: Ergebnis als Wort."""
        if not gedrueckt:
            kind, d = self.begruesse(kind)
            if d != "knopf":
                self.sage("nein")
                return "wollte nicht" if d == "NEIN" else "kein Knopf"
            self.log("Der Knopf wurde gedrückt.")
        if kind.vollstaendig and self.merkliste.kennt(kind, self.w.zeit()) and not self.w.ausnahme():
            self.log("Gleiche Kleidung, gleiche Größe: Hatte schon einen.")
            self.sage("schon")
            self.winke(n=2)
            return "hatte schon"
        if not self.voll:
            self.sage("leer")
            return "leer"
        self.nicke()
        self.sage("hole")
        if not self.nimm():
            self.sage("leer")
            return "leer"
        self.zeige_vor()
        self.sage("hand")
        for versuch in range(3):
            if self.ueberreiche(-1 if versuch == 1 else 1):
                self.schaupose(spd=500)
                if self.haelt():
                    self.log("Lutscher hängt noch im Greifer.")
                    continue
                self.gegeben += 1
                if kind.vollstaendig:
                    self.merkliste.merke(kind, self.w.zeit())
                self.sage("guten")
                self.winke(n=2)
                return "übergeben"
            if versuch < 2:
                self.sage("hand")
        self.sage("weg")
        self.lege_zurueck()
        return "keine Hand"

    def lege_zurueck(self):
        """Nicht abgeholt: in die Schale neben der Kassette, die Betreuung sortiert ihn wieder ein."""
        b = 1.9
        self.fahre(b, .25, .33, spd=700)
        self.linie(b, .29, .30, .16, arm.HAND_ZU, 3)
        self.fahre(b, .29, .16, arm.hand_fuer_oeffnung(.05), 500)
        self.fahre(b, .25, .33, arm.HAND_ZU, 700)

    def arbeite(self, sek, fertig=lambda: False):
        """Hauptschleife: Neue Kinder werden begruesst. Wer schon einen hatte, wird nicht noch einmal gerufen, kann aber druecken."""
        ende, ergebnisse = self.w.zeit() + sek, []
        self.schaupose()
        while self.w.zeit() < ende and not fertig():
            k, alle = self.kind_da(3.5)
            t = self.w.zeit()
            if self.w.knopf():                                # der Knopf gilt immer, auch wenn er niemanden erkannt hat
                z = self.zuletzt
                self.log("Der Knopf wurde gedrückt.")
                ergebnisse.append(self.bediene(z[0] if t - z[1] < 15 else sehen.Person(.8, 0., None, False), True))
            elif (k is not None and k.vollstaendig and k.abstand > 1.1 and self.sicher >= 3
                  and not self.begruesst.kennt(self.zuletzt[0], t) and not self.merkliste.kennt(self.zuletzt[0], t)):
                ergebnisse.append(self.bediene(self.zuletzt[0]))
            else:
                if alle and all(x.hoehe and not x.kind for x in alle) and self.zustand != "erwachsene":
                    self.log("Nur Erwachsene da. Ich warte.")
                    self.zustand = "erwachsene"
                self.w.warte(.5)
                continue
            self.zustand = "bedient"
            self.log(f"Ergebnis: {ergebnisse[-1]}")
            self.begruesst.merke(self.zuletzt[0], self.w.zeit()) if self.zuletzt[0] else None
            self.schaupose()
        return ergebnisse
