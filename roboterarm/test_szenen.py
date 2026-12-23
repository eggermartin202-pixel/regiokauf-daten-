"""Viele volle Szenen ohne Rendern: Erkennung ist ideal (2 mm Messfehler), Physik und Entscheidungen echt.

Misst auch, ob der Arm Dinge anrempelt, die er nicht anfassen soll.
Aufruf: python test_szenen.py [Szenen] [Startnummer]
"""
import math
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import sim
from gehirn import ARBEIT_PHI, ARBEIT_R, Gehirn
from test_greifen import IdealKamera, sehe


def lauf(seed):
    rng = np.random.default_rng(seed)
    w = sim.SimWelt(sim.zufallslagen(rng, list(sim.DINGE)), seed, sehen=False)
    log, stoss = [], []
    g = Gehirn(w, None, kam=IdealKamera(), sag=log.append)
    tabu = [n for n in w.namen if not sim.DINGE[n][0]]
    w.laufe(.3)
    start = {n: w.d.body(n).xpos[:2].copy() for n in tabu}
    alt = dict(start)

    def schaue():
        w.laufe(.2)
        for n in tabu:
            p = w.d.body(n).xpos[:2]
            if np.linalg.norm(p - alt[n]) > .005:
                stoss.append((n, round(float(np.linalg.norm(p - alt[n])) * 1000), log[-2:]))
            alt[n] = p.copy()
        funde = []
        for n in w.namen:
            f = sehe(w, n, rng)
            f.muell = sim.DINGE[n][0]
            g.vermesse(f)
            r, phi = math.hypot(f.x, f.y), math.atan2(f.y, f.x)
            if ARBEIT_R[0] - .05 < r < ARBEIT_R[1] + .07 and abs(phi) < ARBEIT_PHI + .12:
                funde.append(f)
        return None, funde
    g.schaue = schaue
    _, rest = g.aufraeumen()
    return seed, [n for n in w.namen if w.in_tonne(n)], {f.name: f.urteil for f in rest}, stoss


if __name__ == "__main__":
    n, start = (int(a) for a in (sys.argv[1:] + ["60", "100"][len(sys.argv) - 1:]))
    drin, stoss, warum, gruende = Counter(), Counter(), [], Counter()
    with ProcessPoolExecutor(4) as p:
        for seed, t, rest, st in p.map(lauf, range(start, start + n)):
            drin.update(t)
            stoss.update({s[0] for s in st})
            warum += [(seed, *s) for s in st]
            for d, (m, *_) in sim.DINGE.items():
                if m and d not in t:
                    gruende[d, rest.get(d, "nicht mehr im Arbeitsbereich")[:40]] += 1
    for d, (muell, *_) in sim.DINGE.items():
        print(f"{d:18s} {'Müll' if muell else 'KEIN Müll':10s} Tonne {drin[d]}/{n}" + ("" if muell else f"   angerempelt in {stoss[d]}/{n} Szenen"))
    for k, v in gruende.most_common(12):
        print("  liegen geblieben:", v, *k)
    for z in warum[:12]:
        print("  Stoß:", z)
