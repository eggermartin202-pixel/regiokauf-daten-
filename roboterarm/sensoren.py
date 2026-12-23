"""Vergleich: Was sieht eine Webcam, eine Tiefenkamera und ein 2D-Lidar vom selben Boden?

Webcam       : Blender-Bild + dieselbe Bilderkennung wie im Betrieb (gehirn.finde)
Tiefenkamera : Strahlen in MuJoCo, Rauschen nach Stereo-Modell (Basis 75 mm, wie OAK-D Lite)
2D-Lidar     : ein waagerechter Rundum-Schnitt, 25 mm ueber dem Boden, 0.8 Grad

Aufruf: python sensoren.py [Szenen]  bzw.  python sensoren.py bild ziel.png
"""
import math
import sys
from collections import defaultdict

import mujoco
import numpy as np
from scipy import ndimage

import sim
from gehirn import ARBEIT_PHI, ARBEIT_R, Kamera, finde

TK = Kamera(breite=640, hoehe=480)       # Tiefenkamera haengt am selben Mast
BASIS, SUBPIXEL, KORN = .075, .12, 5     # Stereo-Basis (m), Disparitaetsfehler (px), Blockgroesse
LIDAR_ORT, LIDAR_Z = (-.10, 0.0), .025   # neben dem Armfuss; tiefer geht es baulich kaum
LIDAR_FEHLER = .010                      # Streuung 1 sigma (m), guenstige DTOF-Klasse
MASKE = np.array([1, 1, 1, 1, 1, 1], np.uint8)


def strahlen(w, ort, richtungen, ohne_arm=False):
    d = np.zeros(len(richtungen))
    g = np.zeros(len(richtungen), np.int32)
    mujoco.mj_multiRay(w.m, w.d, np.asarray(ort, float), richtungen.ravel(), MASKE, 1, -1, g, d, None,
                       len(richtungen), 10.)
    return np.where(g >= 0, d, np.nan)


def tiefenbild(w, rng):
    """Hoehenkarte (m ueber Boden) mit Stereo-Rauschen: sigma = z^2 * Pixelfehler / (f * Basis)."""
    v, u = np.mgrid[:TK.hoehe, :TK.breite]
    x, y = TK.welt(u, v)
    r = np.stack([x - TK.x, y - TK.y, np.full_like(x, -TK.z)], -1).reshape(-1, 3)
    n = np.linalg.norm(r, axis=1, keepdims=True)
    z = (strahlen(w, (TK.x, TK.y, TK.z), r / n) * (TK.z / n[:, 0])).reshape(TK.hoehe, TK.breite)
    z = np.nan_to_num(z, nan=TK.z)
    sigma = z**2 * SUBPIXEL / (TK.f * BASIS)
    # Stereo rechnet mit Bildbloecken: Kanten verschmieren, Rauschen ist fleckig statt koernig.
    z = ndimage.median_filter(z, KORN)
    rausch = ndimage.gaussian_filter(rng.normal(size=z.shape), KORN / 2)
    return TK.z - (z + rausch / rausch.std() * sigma), float(sigma.mean())


def finde_tiefe(h, leer):
    dh = h - leer
    v, u = np.mgrid[:TK.hoehe, :TK.breite]
    x, y = TK.welt(u, v)
    r, phi = np.hypot(x, y), np.abs(np.arctan2(y, x))
    roi = (r > ARBEIT_R[0] - .05) & (r < ARBEIT_R[1] + .07) & (phi < ARBEIT_PHI + .12)
    m = ndimage.binary_opening((ndimage.uniform_filter(dh, 5) > TIEFE_SCHWELLE) & roi, iterations=2)
    marken, n = ndimage.label(m)
    aus = []
    for i in range(1, n + 1):
        vv, uu = np.nonzero(marken == i)
        if len(vv) * (TK.z / TK.f)**2 < .9e-4:
            continue
        hoehe = float(np.percentile(dh[vv, uu], 85))
        px, py = TK.welt(uu, vv, hoehe / 2)
        aus.append((float(px.min() + px.max()) / 2, float(py.min() + py.max()) / 2, hoehe))
    return aus


TIEFE_SCHWELLE = .006


def lidar(w, rng):
    a = np.radians(np.arange(-90, 90, .8))
    r = np.stack([np.cos(a), np.sin(a), np.zeros_like(a)], 1)
    d = strahlen(w, (*LIDAR_ORT, LIDAR_Z), r)
    d = d + rng.normal(0, LIDAR_FEHLER, len(d))
    return np.stack([LIDAR_ORT[0] + d * np.cos(a), LIDAR_ORT[1] + d * np.sin(a)], 1)


def finde_lidar(p):
    """Benachbarte Strahlen mit aehnlicher Entfernung zu Gruppen zusammenfassen (mind. 2 Treffer)."""
    r, phi = np.hypot(*p.T), np.abs(np.arctan2(p[:, 1], p[:, 0]))
    ok = np.isfinite(r) & (r > ARBEIT_R[0] - .05) & (r < ARBEIT_R[1] + .07) & (phi < ARBEIT_PHI + .12)
    aus, gruppe = [], []
    for i in range(len(p) + 1):
        if i < len(p) and ok[i] and (not gruppe or np.linalg.norm(p[i] - gruppe[-1]) < .05):
            gruppe.append(p[i])
            continue
        if len(gruppe) >= 2:
            m = np.mean(gruppe, 0)
            aus.append((m[0], m[1], None))
        gruppe = [p[i]] if i < len(p) and ok[i] else []
    return aus


def szene_messen(seed):
    rng = np.random.default_rng(seed)
    w = sim.SimWelt(sim.zufallslagen(rng, list(sim.DINGE)), seed, threads=1)
    w.laufe(.2)
    leer_h = np.zeros((TK.hoehe, TK.breite))
    f = {}
    cam = [(*np.array(w.kam.welt(x.pixel[1], x.pixel[0], .01)).mean(1), None)
           for x in finde(w.bild(), w.leeres_bild(), w.kam)]
    f["Webcam"] = cam
    h, sigma = tiefenbild(w, rng)
    f["Tiefenkamera"] = finde_tiefe(h, leer_h)
    f["2D-Lidar"] = finde_lidar(lidar(w, rng))
    zeilen = []
    for s, funde in f.items():
        frei = list(funde)
        for n in w.namen:
            p = w.d.body(n).xpos
            d = [math.hypot(a - p[0], b - p[1]) for a, b, _ in frei]
            if d and min(d) < .03:
                i = int(np.argmin(d))
                zeilen.append((s, n, d[i], frei.pop(i)[2]))
            else:
                zeilen.append((s, n, None, None))
        zeilen.append((s, "Fehlalarm", len(frei), None))
    return zeilen, sigma


def main(anzahl):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as p:
        erg = list(p.map(szene_messen, range(500, 500 + anzahl)))
    t = defaultdict(list)
    for z, _ in erg:
        for s, n, d, h in z:
            t[s, n].append((d, h))
    print(f"{anzahl} Szenen, Tiefenrauschen im Mittel {np.mean([s for _, s in erg]) * 1000:.1f} mm")
    sensoren = ("Webcam", "Tiefenkamera", "2D-Lidar")
    print(f"{'erkannt':18s}" + "".join(f"{s:>24s}" for s in sensoren))
    for n in [*sim.DINGE, "Fehlalarm"]:
        zeile = f"{n:18s}"
        for s in sensoren:
            v = t[s, n]
            if n == "Fehlalarm":
                zeile += f"{sum(d for d, _ in v):>24d}"
                continue
            tr = [d for d, _ in v if d is not None]
            zeile += f"{f'{len(tr)}/{len(v)}' + (f'  ±{np.mean(tr) * 1000:.0f} mm' if tr else '         '):>24s}"
        print(zeile)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 12)
