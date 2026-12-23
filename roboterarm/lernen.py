"""Zeigt dem Roboter die bekannten Gegenstaende ein paar Mal an zufaelligen Stellen."""
import math
import sys

import numpy as np

import sim
from gehirn import Gedaechtnis, finde


def main(n=12, seed=9000):
    rng = np.random.default_rng(seed)
    namen = [d for d in sim.DINGE if d != "USB-Stick"]       # Stick bleibt absichtlich fremd
    w = sim.SimWelt(sim.zufallslagen(rng, namen), seed)
    leer, g = w.leeres_bild(), Gedaechtnis()
    for _ in range(n):                                       # alle Dinge in einem Bild, Orte bekannt
        orte = sim.zufallslagen(rng, namen)
        lagen = {d: (np.array([x, y, sim.DINGE[d][4] / 2]), np.array([math.cos(a / 2), 0, 0, math.sin(a / 2)]))
                 for d, (x, y, a) in orte.items()}
        for f in finde(w.szene.kamerabild({**w.lagen(), **lagen}, int(rng.integers(1 << 30))), leer, w.kam):
            v, u = f.pixel
            for d, (x, y, _) in orte.items():
                px, py = w.kam.welt(u, v, sim.DINGE[d][4] / 2)
                if math.hypot(px.mean() - x, py.mean() - y) < .02:
                    g.zeige(d, sim.DINGE[d][0], sim.DINGE[d][4], f.merkmale)
                    break
            else:
                print("Fund ohne Gegenstand bei", px.mean(), py.mean(), len(v), file=sys.stderr)
    g.abschliessen()
    g.speichern("gelernt.json")
    print({d: sum(b[0] == d for b in g.beispiele) for d in namen}, f"Grenze {g.grenze:.2f}", file=sys.stderr)


if __name__ == "__main__":
    main()
