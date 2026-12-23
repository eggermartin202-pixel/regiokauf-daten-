"""Sicherheit und Fahrgenauigkeit ohne Kamera: Poller, Bordsteinkante, Anfahren einer Lage."""
import math

import numpy as np

import welt
from fahrer import PARK, Fahrer, wickel


def main():
    still = lambda s: None
    ok = 0
    for i in range(8):                                        # auf den Poller zu
        kies = i % 2
        x0 = 1.4 if kies else -.4
        w = welt.RoverWelt(i, [], start=(x0, 0, 0), poller=[(x0 + .9, (-1)**i * .018 * i)], sehen=False)
        f = Fahrer(w, sag=still)
        g = f.strecke(1.5)
        frei = x0 + .9 - .04 - (w.pose()[0][0] + .13)
        ok += g == "Hindernis" and frei > .02
        print(f"Poller, {'Kies' if kies else 'Asphalt'}: {g}, Restabstand {frei * 100:.0f} cm")
    for i in range(8):                                        # schraeg auf die Kante zu
        kies = i % 2
        w = welt.RoverWelt(i, [], start=(1.7 if kies else .2, -.1, -math.pi / 2 + (i - 4) * .12), sehen=False)
        f = Fahrer(w, sag=still)
        g = f.strecke(1.5)
        p, r = w.pose()
        vorn = min((p + r @ np.array([.126, s * .11, 0]))[1] for s in (1, -1)) - welt.KANTE_Y
        ok += g == "Kante" and r[2, 2] > .98 and vorn > 0
        print(f"Kante, {'Kies' if kies else 'Asphalt'}, {math.degrees((i - 4) * .12):+.0f} Grad schraeg: {g}, Rad noch {vorn * 100:.0f} cm davor")
    for i in range(8):                                        # rueckwaerts: Poller und Kante hinter dem Auto
        kies, kante = i % 2, i > 3
        x0 = 1.9 if kies else .4
        w = welt.RoverWelt(i, [], start=(x0, 0, (math.pi / 2 if kante else 0) + (i % 4 - 1.5) * .1), poller=[] if kante else [(x0 - .7, 0)], sehen=False)
        f = Fahrer(w, sag=still)
        g = f.strecke(-1.5)
        gut = g == ("Kante" if kante else "Hindernis") and not w.gerammt and w.pose()[1][2, 2] > .98
        ok += gut
        print(f"Rueckwaerts, {'Kante' if kante else 'Poller'}, {'Kies' if kies else 'Asphalt'}: {g}, {'heil' if gut else 'NICHT heil'}")
    weg, dreh = [], []
    for i in range(8):                                        # Lage anfahren
        w = welt.RoverWelt(30 + i, [], start=(1.8 if i % 2 else .2, 0, 0), sehen=False)
        f = Fahrer(w, sag=still)
        z = np.array([w.odo[0] + w.rng.uniform(.1, .4), w.rng.uniform(-.25, .25), w.rng.uniform(-.8, .8)])
        f.fahre_zu(*z)
        p = w.pose()[0]
        weg.append(math.hypot(*(z[:2] - p[:2])) * 1000)
        dreh.append(abs(math.degrees(wickel(z[2] - w.yaw()))))
    print(f"Lage anfahren: im Mittel {np.mean(weg):.0f} mm / {np.mean(dreh):.1f} Grad daneben, schlechtester {max(weg):.0f} mm / {max(dreh):.1f} Grad")
    print(f"Sicherheit bestanden: {ok}/24")


if __name__ == "__main__":
    main()
