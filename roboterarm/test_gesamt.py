"""Gesamttest: Kamerabild -> Erkennung -> Entscheidung -> Greifen, zufaellige Szenen.

Aufruf: python test_gesamt.py [Szenen] [Startnummer]
"""
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import sim
from gehirn import Gedaechtnis, Gehirn


def lauf(seed):
    rng = np.random.default_rng(seed)
    w = sim.SimWelt(sim.zufallslagen(rng, list(sim.DINGE)), seed, threads=1)
    log = []
    g = Gehirn(w, Gedaechtnis.laden("gelernt.json"), sag=log.append)
    g.leer = w.leeres_bild()
    _, rest = g.aufraeumen()
    return seed, [n for n in w.namen if w.in_tonne(n)], [(f.name, f.urteil) for f in rest], log


if __name__ == "__main__":
    n, start = (int(a) for a in (sys.argv[1:] + ["8", "100"][len(sys.argv) - 1:]))
    drin, zeit = Counter(), 0
    with ProcessPoolExecutor(4) as p:
        for seed, t, rest, log in p.map(lauf, range(start, start + n)):
            drin.update(t)
            print(f"Szene {seed}: Tonne={t}\n   Rest={rest}", flush=True)
    print()
    for d, (muell, *_) in sim.DINGE.items():
        print(f"{d:18s} {'Müll' if muell else 'KEIN Müll':10s} {drin[d]}/{n} in der Tonne")
