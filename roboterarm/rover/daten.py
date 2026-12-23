"""Erzeugt beschriftete Trainingsbilder aus Fahrzeugsicht: Boden, Licht, Farben und Lage zufaellig.

Aufruf: python daten.py ZIEL.npz WELTNUMMER ANZAHL
"""
import math
import sys

import numpy as np

import welt

ANZAHL = {"Zigarettenstummel": 7, "Papierkugel": 3, "Flaschendeckel": 3, "Riegelpapier": 3, "Stöckchen": 6, "Blatt": 5}
FILTER = [(.85, .42, .12), (.75, .50, .25), (.82, .78, .68), (.55, .33, .15)]


def quat(yaw, kipp, richtung):
    a = np.array([math.cos(yaw / 2), 0, 0, math.sin(yaw / 2)])
    b = np.array([math.cos(kipp / 2), math.sin(kipp / 2) * math.cos(richtung), math.sin(kipp / 2) * math.sin(richtung), 0])
    w = b[0] * a[0] - b[1:] @ a[1:]
    return np.r_[w, b[0] * a[1:] + a[0] * b[1:] + np.cross(b[1:], a[1:])]


def qmat(q):
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                     [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                     [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


def qmul(a, b):
    return np.r_[a[0] * b[0] - a[1:] @ b[1:], a[0] * b[1:] + b[0] * a[1:] + np.cross(a[1:], b[1:])]


def main(ziel, seed, anzahl):
    rng = np.random.default_rng(seed * 1000)
    namen = [f"{n}#{i}" for n, k in ANZAHL.items() for i in range(k)]
    w = welt.RoverWelt(seed, [], orte={n: (.5, .8, 0) for n in namen}, threads=1, sehen=True)
    basis = {n: v for n, v in w.lagen().items() if n not in namen}
    p0 = basis["Auto"][0]
    bilder, texte = [], []
    for nr in range(anzahl):
        kies = rng.random() < .62
        ax = rng.uniform(1.05, 2.1) if kies else rng.uniform(-.4, .45)
        ay, yaw = rng.uniform(-.25, .45), rng.uniform(-.5, .5) + (math.pi if not kies and rng.random() < .5 else 0)
        qa = quat(yaw, abs(rng.normal(0, .02)), rng.uniform(0, 6.28))
        Ra, pa = qmat(qa), np.array([ax, ay, 0])
        lagen = {n: (pa + Ra @ (p - p0), qmul(qa, q)) for n, (p, q) in basis.items()}
        eintraege, pixel = [], []
        for n in namen:
            art = n.split("#")[0]
            lagen[n] = (np.array([0, 0, -5.]), np.array([1., 0, 0, 0]))
            for _ in range(20):
                u, v = rng.uniform(20, welt.BILD_B - 20), rng.uniform(20, welt.BILD_H - 20)
                if welt.arm_im_bild(u, v):
                    continue
                o = pa + Ra @ welt.auf_ebene(u, v)
                if not (welt.X0 < o[0] < welt.X1 - .02 and welt.KANTE_Y + .02 < o[1] < welt.Y1 - .02):
                    continue
                if pixel and min(math.hypot(u - a, v - b) for a, b in pixel) < 62:
                    continue
                r = .010 if art in ("Zigarettenstummel", "Stöckchen") else .014
                z = w.hoehe(o[0], o[1], r) + welt.sim.DINGE[art][4] / 2 - (.002 if o[0] > welt.KIES_AB else 0)
                kipp = abs(rng.normal(0, .14)) if o[0] > welt.KIES_AB else 0
                qd = quat(rng.uniform(-math.pi, math.pi), kipp, rng.uniform(0, 6.28))
                lagen[n] = (np.array([o[0], o[1], z]), qd)
                f = Ra.T @ (lagen[n][0] - pa)
                achse = Ra.T @ (qmat(qd) @ np.array([1., 0, 0]))
                u, v = welt.projiziere(f)
                u2, v2 = welt.projiziere(f + achse * .012)
                pixel.append((u, v))
                if art in welt.MUELL:
                    eintraege.append((welt.MUELL.index(art), u, v, math.atan2(v2 - v, u2 - u)))
                break
            m = w.szene.obj[n].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"]
            dreck = rng.uniform(.6, 1.1)
            if art == "Zigarettenstummel":
                fa = FILTER[rng.integers(4)]
            elif art == "Papierkugel":
                fa = rng.uniform(.65, .9) * np.array([1, 1, rng.uniform(.85, 1)])
            elif art in ("Flaschendeckel", "Riegelpapier"):
                import colorsys
                fa = colorsys.hsv_to_rgb(rng.random(), rng.uniform(.5, 1), rng.uniform(.35, .9)) if rng.random() < .8 else (.8, .8, .8)
            elif art == "Blatt":
                fa = [(.28, .22, .05), (.10, .20, .03), (.35, .13, .03), (.18, .12, .05)][rng.integers(4)]
            else:
                fa = [(.20, .11, .05), (.30, .21, .12), (.12, .08, .05)][rng.integers(3)]
            m.default_value = (*(np.array(fa) * dreck), 1)
        w.szene.neue_sonne()
        w.szene.sonne.data.energy = float(rng.uniform(.3, 3.4))
        bilder.append(w.szene.kamerabild(lagen, int(rng.integers(1 << 30))))
        texte += [(nr, *e, ax + .5 * math.cos(yaw) > welt.KIES_AB) for e in eintraege]
    np.savez_compressed(ziel, bilder=np.array(bilder), texte=np.array(texte, float))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
