"""Schneller Test nur fuer die Uebergabe (ohne Bilder, 1 s pro Versuch): greifen, zeigen, in die Hand legen.
Die Augen sind hier nachgebildet: wahrer Ort der Hand + 4 mm Streuung + 8 mm Versatz, wie bei der Bilderkennung gemessen.

    python test_uebergabe.py [von] [bis]
"""
import sys

import numpy as np

import sehen
import stand
import verhalten


class Augen:
    def __init__(self, kind):
        self.kind, self.rng = kind, np.random.default_rng(1)

    def hand(self, _, pose):
        if self.kind.auf < .98:
            return None
        v = self.kind.handort + self.rng.normal(0, .004, 3) + [-.008, 0, 0] - pose[0]
        d = np.linalg.norm(v)
        return sehen.Hand(True, True, 400, 300, d, v / d, pose[0] + v, 1.)


def main():
    von, bis = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 24)
    ok, kraft = 0, 0.
    for seed in range(von, bis):
        k = stand.Kind(np.random.default_rng(seed), 1.02 + .28 * (seed % 7) / 6)
        k.x, k.y, k.phase = k.nah, k.seite, "steht"
        w = stand.StandWelt(seed, [k], sehen=False)
        w.bild = lambda: (None, (w.laufe(.12), w.status())[1])
        l = verhalten.Lolli(w, Augen(k), lambda s: None)
        del l.voll[:seed % 12]                                # jedes Fach kommt dran
        l.nimm()
        w.sage("hand", "")
        l.ueberreiche()
        w.warte(1.5)
        ok += k.hat is not None
        kraft = max(kraft, w.kraft, w.druckkraft)
        if k.hat is None:
            print(f"daneben: {seed}")
    print(f"{ok}/{bis - von} in der Hand gelandet, groesste Kraft auf die Hand {kraft:.1f} N")


if __name__ == "__main__":
    main()
