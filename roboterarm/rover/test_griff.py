"""Nur der Griff vom Auto aus: Teil liegt in Reichweite, Lage ist bis auf 3 mm / 8 Grad bekannt.

Aufruf: python test_griff.py [Anzahl]    Vergleicht Asphalt/Kies und mit/ohne Tiefenkamera.
"""
import math
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import welt
from fahrer import PHI_MAX, PHI_MIN, Greifarm, Ziel, bodenhoehe


def griff(a):
    name, kies, tiefe, i = a
    rng = np.random.default_rng(i * 13 + 7 * kies)
    ax, ay, yaw = (rng.uniform(1.5, 2.2) if kies else rng.uniform(-.4, .4)), rng.uniform(-.2, .3), 0.
    r, phi = rng.uniform(.25, .37), rng.uniform(PHI_MIN + .1, PHI_MAX - .1)
    schr = rng.uniform(-24, 24)
    ort = (ax + welt.ARM_X + r * math.cos(phi), ay + r * math.sin(phi), phi + math.radians(schr))
    w = welt.RoverWelt(i, None, start=(ax, ay, yaw), sehen=False, orte={name: ort})
    w.laufe(.3)
    p, R = w.pose()
    q = w.d.body(name)
    f = R.T @ (q.xpos - p)
    achse = R.T @ q.xmat.reshape(3, 3)[:, 0]
    grund = 0.
    if tiefe:
        u, v = welt.projiziere(f)
        grund = bodenhoehe(w, u, v, name)
    z = Ziel(name, f[0] + rng.normal(0, .003), f[1] + rng.normal(0, .003), grund, math.atan2(achse[1], achse[0]) + rng.normal(0, .14))
    g = Greifarm(w, None, sag=lambda s: None)
    if g.greife(z):
        g.abwerfen()
        w.laufe(.3)
    return a, w.in_box(name)


if __name__ == "__main__":
    NUR = len(sys.argv) > 3                                   # nur mit Tiefenkamera
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    faelle = [(m, k, t) for m in welt.MUELL for k in (0, 1) for t in ((1,) if NUR else (1, 0))]
    with ProcessPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 4) as p:
        erg = list(p.map(griff, [(*f, i) for f in faelle for i in range(n)], chunksize=4))
    print(" " * 20 + "".join(f"{s:>15s}" for s in (("Asphalt+Tiefe", "Kies+Tiefe") if NUR else ("Asphalt+Tiefe", "Asphalt ohne", "Kies+Tiefe", "Kies ohne"))))
    for m in welt.MUELL:
        print(f"{m:20s}" + "".join(f"{sum(ok for a, ok in erg if a[:3] == (m, k, t)):>12d}/{n}" for k in (0, 1) for t in (1, 0) if t or not NUR))
