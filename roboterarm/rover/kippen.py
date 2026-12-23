"""Kippsicherheit: Bei welcher Schraeglage faellt das Auto um? Schwerpunkt gegen Reifen-Aufstandsflaeche."""
import math

import mujoco
import numpy as np

import welt
from welt import arm


def grenzen(w, basis, r, z, last):
    """Kleinster Kippwinkel (Grad) nach vorn, hinten, links, rechts, inkl. Last in der Klemme."""
    arm.SCHULTER_Z = welt.SCHULTER
    s, e = arm.ik(r, z)
    w.d.qpos[:7] = 0, 0, 0, 1, 0, 0, 0
    w.d.qpos[w.gelenk] = basis, s, e, 0
    mujoco.mj_forward(w.m, w.d)
    i = w.m.body("Auto").id
    m = w.m.body_subtreemass[i]
    spitze = np.array([welt.ARM_X + r * math.cos(basis), r * math.sin(basis), z])
    c = (w.d.subtree_com[i] * m + spitze * last) / (m + last)
    halb_y = welt.RAD_Y + welt.RAD_B / 2 - .004
    ab = dict(vorn=welt.RAD_X - c[0], hinten=welt.RAD_X + c[0], links=halb_y - c[1], rechts=halb_y + c[1])
    return {k: math.degrees(math.atan2(v, c[2])) for k, v in ab.items()}, c, m


if __name__ == "__main__":
    w = welt.RoverWelt(1, [], sehen=False)
    print("Gesamtmasse ohne Zuladung: %.2f kg" % grenzen(w, 0, .3, .1, 0)[2])
    for name, a in {
        "Fahren, Arm ueber dem Behaelter": (-3.05, .19, .34, 0),
        "Greifen vorn, 32 cm": (0, .32, .02, .02),
        "Greifen seitlich 55 Grad, 32 cm": (.96, .32, .02, .02),
        "ganz ausgestreckt vorn, 43 cm": (0, .43, .02, .02),
        "ausgestreckt vorn, 100 g Last": (0, .43, .10, .10),
        "ausgestreckt vorn, 500 g Last": (0, .43, .10, .50),
        "ausgestreckt zur Seite, 500 g Last": (1.57, .43, .10, .50),
    }.items():
        g, c, _ = grenzen(w, *a)
        k = min(g, key=g.get)
        print(f"{name:38s} Schwerpunkt x={c[0] * 1000:4.0f} y={c[1] * 1000:4.0f} z={c[2] * 1000:3.0f} mm   kippt ab {g[k]:3.0f} Grad nach {k}")
