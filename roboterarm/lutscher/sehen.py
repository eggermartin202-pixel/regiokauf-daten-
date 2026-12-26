"""Augen: MediaPipe erkennt Personen und Haende. Laeuft lokal, nichts wird gespeichert oder verschickt.

Dieselbe Datei arbeitet in der Simulation und am Laptop. Tisch = z 0, der Arm steht im Ursprung.
"""
import math
import os
import urllib.request

import cv2
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
B, H, FOV = 800, 600, math.radians(95)                        # Weitwinkel: sonst rutscht die Hand beim Absenken aus dem Bild
F = B / 2 / math.tan(FOV / 2)
TISCH = .75                                                   # Tischhoehe ueber dem Boden
KIND_BIS = 1.45                                               # groesser = Erwachsener
KAM_ORT = np.array([-.080, 0, .150])                          # Kamera auf dem Unterarm (Koordinaten des Unterarms)
HANDFLAECHE = .052                                            # Zeigefinger- bis Kleinfingerknoechel, Kind 5-9 Jahre
MODELLE = {"pose_landmarker_full.task": "pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task",
           "hand_landmarker.task": "hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"}


def modell(name):
    pfad = os.path.join(HIER, "modelle", name)
    if not os.path.exists(pfad):
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        urllib.request.urlretrieve("https://storage.googleapis.com/mediapipe-models/" + MODELLE[name], pfad)
    return pfad


def kamerapose(q, schulter_z=.12306):
    """Gelenkwinkel -> (Ort, Drehmatrix) der Kamera. Spalten: rechts, unten, Blickrichtung."""
    b, s, e = q["b"], q["s"], q["s"] + q["e"]
    ry = lambda a: np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    rz = np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]])
    R = rz @ ry(e)
    p = np.array([0, 0, schulter_z]) + rz @ ry(s) @ np.array([.03, 0, .23682]) + R @ KAM_ORT
    return p, np.stack([-R[:, 1], R[:, 0], R[:, 2]], 1)


def strahl(pose, u, v):
    d = pose[1] @ np.array([(u - B / 2) / F, (v - H / 2) / F, 1.])
    return d / np.linalg.norm(d)


def schnittpunkt(strahlen):
    """Punkt, der mehreren Sehstrahlen am naechsten liegt, und wie weit er danebenliegt."""
    A, b = np.zeros((3, 3)), np.zeros(3)
    for o, d in strahlen:
        P = np.eye(3) - np.outer(d, d)
        A, b = A + P, b + P @ o
    x = np.linalg.solve(A, b)
    return x, max(np.linalg.norm((np.eye(3) - np.outer(d, d)) @ (x - o)) for o, d in strahlen)


def farbe(bild, p, r):
    """Mittlere Farbe (Lab) eines kleinen Flecks, None am Bildrand."""
    x, y, r = int(p[0]), int(p[1]), max(2, int(r))
    if not (r < x < B - r and r < y < H - r):
        return None
    c = np.median(bild[y - r:y + r + 1, x - r:x + r + 1].reshape(-1, 3), 0) / 255
    c = np.where(c > .04045, ((c + .055) / 1.055)**2.4, c / 12.92)
    xyz = np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]]) @ c / [.9505, 1, 1.089]
    f = np.where(xyz > .008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


class Merkliste:
    """Wer hatte schon? Merkt sich NUR Farbe von Oberteil und Hose und die Groesse, kein Gesicht, kein Bild.
    Steht nur im Arbeitsspeicher und ist nach STUNDEN oder beim Beenden weg. Taeuschbar: Jacke aus = neue Person."""
    STUNDEN = 4

    def __init__(self, stunden=STUNDEN):
        self.liste, self.sekunden = [], stunden * 3600

    @staticmethod
    def abstand(a, b):
        d = a - b
        return math.sqrt((.35 * d[0])**2 + d[1]**2 + d[2]**2)   # Helligkeit zaehlt wenig: Schatten

    def kennt(self, p, zeit):
        self.liste = [x for x in self.liste if zeit - x[0] < self.sekunden]
        return any(self.abstand(o, p.oberteil) < 11 and self.abstand(h, p.hose) < 11 and abs(g - p.hoehe) < .09 for _, o, h, g in self.liste)

    def merke(self, p, zeit):
        self.liste.append((zeit, p.oberteil, p.hose, p.hoehe))


class Person:
    def __init__(self, abstand, winkel, hoehe, winkt, oberteil=None, hose=None):
        self.abstand, self.winkel, self.hoehe, self.winkt, self.oberteil, self.hose = abstand, winkel, hoehe, winkt, oberteil, hose

    @property
    def vollstaendig(self):
        return self.hoehe is not None and self.oberteil is not None and self.hose is not None

    @property
    def kind(self):
        return self.hoehe is not None and .8 < self.hoehe < KIND_BIS


class Hand:
    def __init__(self, offen, oben, u, v, abstand, richtung, ort, sicher):
        self.offen, self.oben, self.u, self.v, self.abstand = offen, oben, u, v, abstand
        self.richtung, self.ort, self.sicher = richtung, ort, sicher

    @property
    def bereit(self):
        return self.offen and self.oben


AUSSCHNITTE = ([(0, 0, B, H, 1)] + [(x, 100, 400, 400, 1.5) for x in (0, 200, 400)] + [(x, 200, 300, 300, 2) for x in (0, 167, 333, 500)])


class Augen:
    def __init__(self):
        import mediapipe as mp
        from mediapipe.tasks.python import BaseOptions, vision
        self.mp = mp
        self.pose = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=modell("pose_landmarker_full.task")), num_poses=4, min_pose_detection_confidence=.4))
        self.haende = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=modell("hand_landmarker.task")), num_hands=4, min_hand_detection_confidence=.4))

    def _bild(self, b):
        return self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=np.ascontiguousarray(b))

    def _skelette(self, bild):
        """Der Personenfinder verkleinert jedes Bild auf 224 Punkte; im Weitwinkel ist ein Kind auf 3 m dann winzig.
        Deshalb zusaetzlich vergroesserte Ausschnitte. Von mehreren Funden zaehlt der mit den meisten sichtbaren Punkten."""
        funde = []
        for x, y, b, h, f in AUSSCHNITTE:
            c = bild[y:y + h, x:x + b]
            if f > 1:
                c = cv2.resize(np.ascontiguousarray(c), None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC)
            for l in self.pose.detect(self._bild(c)).pose_landmarks:
                p = np.array([(q.x, q.y, q.visibility) for q in l])
                p[(np.abs(p[:, :2] - .5) > .485).any(1), 2] = 0  # ausserhalb des Ausschnitts nur geraten
                p[:, :2] = p[:, :2] * (b, h) + (x, y)
                if p[[11, 12], 2].min() > .5:
                    funde.append(((p[:, 2] > .5).sum() + p[:, 2].mean(), p))
        gut = []
        for _, p in sorted(funde, key=lambda q: -q[0]):
            m, br = p[[11, 12], :2].mean(0), math.dist(p[11, :2], p[12, :2])
            if all(np.linalg.norm(m - q[[11, 12], :2].mean(0)) > max(br, math.dist(q[11, :2], q[12, :2])) for q in gut):
                gut.append(p)
        return gut

    def personen(self, bild, pose):
        """Groesse aus den Fuessen: Sehstrahl zum Knoechel trifft den Boden, daraus Abstand, daraus die Koerpergroesse."""
        aus = []
        self.punkte = []
        for p in self._skelette(bild):
            self.punkte.append(p)
            kopf = p[[0, 2, 5, 7, 8], :2].mean(0)
            o, d = pose[0], strahl(pose, *kopf)
            winkel, hoehe, abstand = math.atan2(d[1], d[0]), None, None
            fuss = [q for q in (p[29], p[30]) if q[2] > .5 and q[1] < H - 4]
            if fuss:
                f = strahl(pose, *np.mean([q[:2] for q in fuss], 0))
                if f[2] < -.05:
                    t = (-TISCH + .04 - o[2]) / f[2]
                    boden = o + f * t
                    abstand = math.hypot(*boden[:2])
                    k = o[2] + d[2] / math.hypot(d[0], d[1]) * math.hypot(*(boden - o)[:2])
                    hoehe = (k + TISCH) / .915                # Gesichtsmitte liegt bei etwa 91 % der Koerpergroesse
            if abstand is None:                               # Fuesse nicht im Bild: ueber die Schulterbreite schaetzen
                s = math.dist(p[11, :2], p[12, :2])
                abstand = .27 * F / max(s, 1) + math.hypot(*o[:2])
            br = math.dist(p[11, :2], p[12, :2])
            sch, hue, knie = p[[11, 12], :2].mean(0), p[[23, 24], :2].mean(0), p[[25, 26], :2]
            ober = farbe(bild, sch + (hue - sch) * .35, br * .12)
            hose = [farbe(bild, p[i, :2] * .55 + knie[j] * .45, br * .05) for j, i in enumerate((23, 24))]
            hose = None if any(x is None for x in hose) else np.mean(hose, 0)
            aus.append(Person(abstand, winkel, hoehe, min(p[15, 1], p[16, 1]) < p[[11, 12], 1].min(), ober, hose))
        return aus

    def hand(self, bild, pose):
        """Beste Hand im Bild: offen? Handflaeche nach oben? wo?"""
        e = self.haende.detect(self._bild(bild))
        beste = None
        self.handpunkte = []
        for l, w in zip(e.hand_landmarks, e.handedness):
            p = np.array([(q.x * B, q.y * H) for q in l])
            self.handpunkte.append(p)
            a, b = p[5] - p[0], p[17] - p[0]
            innen = (a[0] * b[1] - a[1] * b[0]) * (1 if w[0].category_name == "Right" else -1) < 0
            lang = [np.linalg.norm(p[t] - p[0]) / np.linalg.norm(p[m] - p[0]) for t, m in ((8, 6), (12, 10), (16, 14), (20, 18))]
            # Die Flaeche steht oft schraeg im Bild: laengste Strecke mit bekannter Laenge nehmen
            weit = max(np.linalg.norm(p[5] - p[17]) / HANDFLAECHE, np.linalg.norm(p[0] - p[9]) / (HANDFLAECHE * 1.45))
            m = p[[0, 5, 9, 13, 17]].mean(0)
            r = strahl(pose, *m)
            d = F / weit
            tief = d / float(r @ pose[1][:, 2])
            # Nach oben zeigt die Flaeche nur, wenn der Arm sie von oben sieht
            h = Hand(sum(x > 1.08 for x in lang) >= 3, innen and r[2] < -.25, *m, tief, r, pose[0] + r * tief, w[0].score)
            if beste is None or (h.bereit, -h.abstand) > (beste.bereit, -beste.abstand):
                beste = h
        return beste
