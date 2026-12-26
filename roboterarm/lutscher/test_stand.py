"""Viele Begegnungen mit echter Bilderkennung und Physik; verglichen wird mit der Wahrheit, nicht mit seiner Meinung.

    python test_stand.py [Prozesse] [ab Zufallszahl]
"""
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import multiprocessing

import numpy as np

HEMD = [(.85, .55, .05), (.75, .06, .08), (.10, .45, .15), (.80, .80, .78), (.05, .10, .35), (.65, .25, .50)]
HOSE = [(.06, .14, .35), (.25, .22, .18), (.03, .03, .035), (.35, .05, .08)]
FAELLE = ([("nimmt", "nimmt", i) for i in range(10)] + [("kommt wieder", "nimmt,gleich", i) for i in range(20, 28)]
          + [("anderes Kind", "nimmt,anders", i) for i in range(30, 34)] + [("nur Erwachsener", "", 40), ("nur Erwachsener", "", 41)]
          + [("will nicht", "will_nicht", 50), ("drückt nicht", "drueckt_nicht", 51), ("geht weiter", "laeuft_weg", 52), ("fragt nach", "fragt", 53)]
          + [("Faust", "faust", 60), ("keine Hand", "keine_hand", 61)] + [("zieht Hand weg", "zieht_weg", i) for i in range(70, 72)])


def lauf(fall):
    name, arten, seed = fall
    import stand
    import verhalten
    import sehen
    rng, t0 = np.random.default_rng(seed), time.time()
    gr, he, ho = rng.uniform(1.02, 1.30), int(rng.integers(6)), int(rng.integers(4))
    kinder = []
    for a in arten.split(",") if arten else []:
        if a == "anders":
            gr, he, ho = rng.uniform(1.02, 1.30), (he + int(rng.integers(1, 6))) % 6, int(rng.integers(4))
        kinder.append(stand.Kind(np.random.default_rng(seed + 1000 * len(kinder)), gr, "nimmt" if a in ("gleich", "anders") else a, hemd=HEMD[he], hose=HOSE[ho]))
    alle, log = list(kinder), []
    w = stand.StandWelt(seed, kinder, threads=1, erwachsener=1.6 if not arten else None)
    l = verhalten.Lolli(w, sehen.Augen(), lambda s: log.append(f"{w.zeit():5.1f}  {s}"))
    weg = lambda: bool(alle) and not w.kinder and w.kind.phase == "ab" and w.kind.x > 1.3
    erg = l.arbeite(130 if len(alle) > 1 else 100 if alle else 8, weg)
    return name, seed, erg, [k.hat is not None for k in alle], max(w.kraft, w.druckkraft), log, time.time() - t0, gr


if __name__ == "__main__":
    ab = int(sys.argv[2]) if len(sys.argv) > 2 else 0         # erst ab dieser Zufallszahl
    n = defaultdict(lambda: [0, 0])
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 4, mp_context=multiprocessing.get_context("spawn")) as p:
        for name, seed, erg, hat, kraft, log, sek, gr in p.map(lauf, [f for f in FAELLE if f[2] >= ab]):
            soll = {"nimmt": [True], "zieht Hand weg": [True], "fragt nach": [True], "kommt wieder": [True, False], "anderes Kind": [True, True], "nur Erwachsener": []}.get(name, [False])
            gut = hat == soll and (name != "nur Erwachsener" or not erg) and (name != "kommt wieder" or erg[-1:] == ["hatte schon"])
            n[name][0] += gut
            n[name][1] += 1
            print(f"{name} ({seed}, {gr:.2f} m): {'ok' if gut else 'FALSCH'}  er meint {erg}, Lutscher in der Hand {hat}, Kraft auf die Hand {kraft:.2f} N, {sek:.0f} s", file=sys.stderr, flush=True)
            if not gut or name not in ("nimmt",):
                print("\n".join("      " + z for z in log), file=sys.stderr, flush=True)
    for k, (a, b) in n.items():
        print(f"{k:18s} {a}/{b} wie gewünscht", file=sys.stderr)
