"""Reiner Bewegungstest ohne Bilderkennung: Das Gehirn kennt Lage und Namen, mit 2 mm Messfehler.

Gelenkfehler kommt aus sim.py. Erlaubt sind wie im Betrieb Drehen und bis zu 3 Griffe.
Aufruf: python test_greifen.py [Durchlaeufe pro Gegenstand]
"""
import math
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import sim
from gehirn import TRAGEN, Fund, Gehirn


def umriss(n):
    """Punkte der Grundflaeche in Koerperkoordinaten."""
    _, form, g, _, _ = sim.DINGE[n]
    hx, hy = {"box": g[:2], "liegend": (g[-1], g[0])}.get(form, (g[0], g[0]))
    a, b = (k.ravel() for k in np.meshgrid(np.linspace(-hx, hx, 81), np.linspace(-hy, hy, 81)))
    if form in ("cylinder", "sphere"):
        drin = a * a + b * b <= hx * hx
        a, b = a[drin], b[drin]
    return a, b


class IdealKamera:
    """Liefert statt Pixeln direkt Weltpunkte, damit Gehirn.vermesse unveraendert mitgetestet wird."""
    def welt(self, u, v, ebene=0.0):
        return u, v


def sehe(w, n, rng):
    p, q = w.lagen()[n]
    yaw = math.atan2(2 * (q[0] * q[3] + q[1] * q[2]), 1 - 2 * (q[2]**2 + q[3]**2))
    a, b = umriss(n)
    dx, dy = rng.normal(0, .002, 2)
    x = p[0] + dx + a * math.cos(yaw) - b * math.sin(yaw)
    y = p[1] + dy + a * math.sin(yaw) + b * math.cos(yaw)
    return Fund((y, x), np.zeros(1), (), n, True, sim.DINGE[n][4])


def teste(auftrag):
    n, i = auftrag
    rng = np.random.default_rng(i * 97 + sum(map(ord, n)))
    w = sim.SimWelt(sim.zufallslagen(rng, [n]), i, sehen=False)
    g = Gehirn(w, None, kam=IdealKamera(), sag=lambda s: None)
    fehl, gesch, erster = [], {}, True
    g.parken()
    for _ in range(8):
        w.laufe(.2)
        if w.in_tonne(n):
            return n, "sofort" if not fehl else "nach Fehlgriff", gesch.get(n, 0)
        f = sehe(w, n, rng)
        g.vermesse(f)
        if g.entscheide([f], fehl, gesch) is None:
            return n, f.urteil.split(" - ")[-1] if f.breite <= .045 else "zu breit", gesch.get(n, 0)
        if f.schubsen:
            gesch[n] = gesch.get(n, 0) + 1
            g.schubse(f)
            g.parken()
            continue
        gehalten = g.greife(f, len(fehl))
        g.parken(spd=TRAGEN)
        if gehalten:
            g.parken(2.2)
            w.laufe(.5)
        if not w.in_tonne(n):
            fehl.append((n, f.x, f.y))
        g.parken()
    return n, "zu viele Runden", gesch.get(n, 0)


if __name__ == "__main__":
    anzahl = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    dinge = sys.argv[2:] or [n for n in sim.DINGE if n != "Getränkedose"]
    with ProcessPoolExecutor(4) as p:
        erg = list(p.map(teste, [(n, i) for n in dinge for i in range(anzahl)], chunksize=3))
    for n in dinge:
        c = Counter(e for m, e, _ in erg if m == n)
        ok = c["sofort"] + c["nach Fehlgriff"]
        print(f"{n:18s} {ok}/{anzahl} in der Tonne, gedreht: {sum(s > 0 for m, _, s in erg if m == n):2d}x  {dict(c)}")
