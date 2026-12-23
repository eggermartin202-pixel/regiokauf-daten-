"""Kleines Erkennungsnetz (CenterNet-Prinzip): Mittelpunkt, Art und Laengsachse von Muell im Kamerabild.

Training: python netz.py AUSGABE.pt BILDER.npz ...      Pruefung: python netz.py --pruefe NETZ.pt BILDER.npz ...
"""
import math
import os
import sys
import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

HIER = os.path.dirname(os.path.abspath(__file__))
ARTEN, S = 4, 4


def block(a, b, schritt=1, d=1):
    return nn.Sequential(nn.Conv2d(a, b, 3, schritt, d, dilation=d, bias=False), nn.BatchNorm2d(b), nn.ReLU(True))


class Netz(nn.Module):
    def __init__(self):
        super().__init__()
        self.a = nn.Sequential(block(3, 16), block(16, 24, 2))
        self.b = nn.Sequential(block(24, 48, 2), block(48, 48))
        self.c = nn.Sequential(block(48, 96, 2), block(96, 96), block(96, 96, 1, 2), block(96, 48))
        self.d = block(96, 64)
        self.kopf = nn.Conv2d(64, ARTEN + 2, 1)
        nn.init.constant_(self.kopf.bias[:ARTEN], -4.)

    def forward(self, x):
        b = self.b(self.a(x))
        c = F.interpolate(self.c(b), size=b.shape[-2:], mode="bilinear", align_corners=False)
        return self.kopf(self.d(torch.cat([b, c], 1)))


def eingabe(b):
    return torch.from_numpy(np.ascontiguousarray(b)).permute(0, 3, 1, 2).float() / 128 - 1


def ziele(e, h, w):
    """Waermekarte je Art plus Richtung als (cos 2a, sin 2a), damit 0 und 180 Grad gleich sind."""
    y = np.zeros((ARTEN + 3, h, w), np.float32)
    vv, uu = np.mgrid[:h, :w]
    for k, u, v, a in e:
        cu, cv = (u + .5) / S - .5, (v + .5) / S - .5
        if not (0 <= round(cu) < w and 0 <= round(cv) < h):
            continue
        q = (uu - cu)**2 + (vv - cv)**2
        g = np.exp(-q / (2 * 1.3**2))
        g[round(cv), round(cu)] = 1
        y[int(k)] = np.maximum(y[int(k)], g)
        nah = q < 5
        y[ARTEN][nah], y[ARTEN + 1][nah], y[ARTEN + 2][nah] = math.cos(2 * a), math.sin(2 * a), 1
    return y


def verlust(p, y):
    s, t = torch.sigmoid(p[:, :ARTEN]).clamp(1e-4, 1 - 1e-4), y[:, :ARTEN]
    pos = t.eq(1)
    n = pos.sum().clamp(min=1)
    fok = -(((1 - s)**2 * torch.log(s))[pos].sum() + ((1 - t)**4 * s**2 * torch.log(1 - s))[~pos].sum()) / n
    m = y[:, ARTEN + 2:]
    ri = (((p[:, ARTEN:] - y[:, ARTEN:ARTEN + 2])**2) * m).sum() / m.sum().clamp(min=1)
    return fok + ri


def lade(pfade):
    b, t, n = [], [], 0
    for p in pfade:
        z = np.load(p)
        x = z["texte"].copy()
        x[:, 0] += n
        n += len(z["bilder"])
        b.append(z["bilder"])
        t.append(x)
    return np.concatenate(b), np.concatenate(t)


def trainiere(aus, pfade, minuten):
    torch.manual_seed(0)
    rng = np.random.default_rng(0)
    b, t = lade(pfade)
    je = [t[t[:, 0] == i][:, 1:5] for i in range(len(b))]
    netz = Netz()
    opt = torch.optim.AdamW(netz.parameters(), 3e-3, weight_decay=1e-4)
    G, start, i = 224, time.time(), 0
    while (anteil := (time.time() - start) / 60 / minuten) < 1:
        for g in opt.param_groups:
            g["lr"] = 3e-3 * min(1, i / 50 + .05) * (.5 + .5 * math.cos(math.pi * anteil)) + 1e-5
        x, y = [], []
        for _ in range(12):
            n = rng.integers(len(b))
            e = je[n]
            if len(e) and rng.random() < .8:                  # meist ein Teil im Ausschnitt, bevorzugt Stummel
                g = e[e[:, 0] == 0] if rng.random() < .5 and (e[:, 0] == 0).any() else e
                _, u, v, _ = g[rng.integers(len(g))]
                u0, v0 = int(u - rng.uniform(20, G - 20)), int(v - rng.uniform(20, G - 20))
            else:
                u0, v0 = rng.integers(960 - G), rng.integers(720 - G)
            u0, v0 = np.clip(u0, 0, 960 - G) // S * S, np.clip(v0, 0, 720 - G) // S * S
            a = b[n, v0:v0 + G, u0:u0 + G].astype(np.float32)
            z = e - [0, u0, v0, 0]
            if rng.random() < .5:
                a, z = a[:, ::-1], z * [1, -1, 1, -1] + [0, G - 1, 0, 0]
            if rng.random() < .5:
                a, z = a[::-1], z * [1, 1, -1, -1] + [0, 0, G - 1, 0]
            a = a * rng.uniform(.6, 1.45) * rng.uniform(.9, 1.1, 3) + rng.uniform(-12, 12) + rng.normal(0, rng.uniform(0, 7), a.shape)
            x.append(np.clip(a, 0, 255).astype(np.uint8))
            y.append(ziele(z, G // S, G // S))
        l = verlust(netz(eingabe(np.stack(x))), torch.from_numpy(np.stack(y)))
        opt.zero_grad()
        l.backward()
        nn.utils.clip_grad_norm_(netz.parameters(), 5)
        opt.step()
        i += 1
        if i % 100 == 0:
            print(i, f"{l.item():.3f}", f"{(time.time() - start) / 60:.1f} min", flush=True)
    torch.save(netz.state_dict(), aus)


class Auge:
    def __init__(self, pfad=os.path.join(HIER, "netz.pt")):
        self.netz = Netz()
        self.netz.load_state_dict(torch.load(pfad, weights_only=True))
        self.netz.eval()

    @torch.no_grad()
    def __call__(self, bild, schwelle=(.5, .5, .5, .35)):       # beim Riegelpapier ist es unsicherer
        """-> Liste (Art, u, v, Achswinkel im Bild, Sicherheit), sicherste zuerst."""
        p = self.netz(eingabe(bild[None]))[0]
        s = torch.sigmoid(p[:ARTEN])
        best, art = s.max(0)
        hoch = F.max_pool2d(best[None, None], 7, 1, 3)[0, 0] == best
        v, u = torch.nonzero(hoch & (best > torch.tensor(schwelle).expand(ARTEN)[art]), as_tuple=True)
        aus = []
        for a, b in zip(v.tolist(), u.tolist()):
            r = 1
            f = best[max(0, a - r):a + r + 1, max(0, b - r):b + r + 1]
            vv, uu = np.mgrid[max(0, a - r):max(0, a - r) + f.shape[0], max(0, b - r):max(0, b - r) + f.shape[1]]
            g = f.numpy()**2
            aus.append((int(art[a, b]), float(((uu * g).sum() / g.sum() + .5) * S - .5), float(((vv * g).sum() / g.sum() + .5) * S - .5),
                        math.atan2(float(p[ARTEN + 1, a, b]), float(p[ARTEN, a, b])) / 2, float(best[a, b])))
        return sorted(aus, key=lambda k: -k[4])


def pruefe(pfad, daten, namen):
    auge = Auge(pfad)
    b, t = lade(daten)
    for schwelle in (.25, .35, .5):
        treffer, da, falsch, winkel, art_ok = {}, {}, [0, 0], [], 0
        for i, bild in enumerate(b):
            e = t[t[:, 0] == i]
            funde = auge(bild, schwelle)
            offen = [f for f in funde if not (f[2] > 285 and f[1] > 830)]
            for _, k, u, v, a, kies in e:
                s = (int(k), int(kies))
                da[s] = da.get(s, 0) + 1
                d = [math.hypot(f[1] - u, f[2] - v) for f in offen]
                if d and min(d) < 14:
                    f = offen.pop(int(np.argmin(d)))
                    treffer[s] = treffer.get(s, 0) + 1
                    art_ok += f[0] == k
                    if k == 0:
                        winkel.append(abs((f[3] - a + math.pi / 2) % math.pi - math.pi / 2))
            falsch[int(e[0, 5]) if len(e) else 0] += len(offen)
        print(f"Schwelle {schwelle}: Fehlalarme Asphalt/Kies {falsch} in {len(b)} Bildern, Art richtig {art_ok}/{sum(treffer.values())}, "
              f"Winkelfehler Stummel im Mittel {math.degrees(np.mean(winkel or [0])):.0f} Grad")
        for k, n in enumerate(namen):
            print(f"   {n:18s} Asphalt {treffer.get((k, 0), 0)}/{da.get((k, 0), 0)}   Kies {treffer.get((k, 1), 0)}/{da.get((k, 1), 0)}")


if __name__ == "__main__":
    if sys.argv[1] == "--pruefe":
        pruefe(sys.argv[2], sys.argv[3:], ["Zigarettenstummel", "Papierkugel", "Flaschendeckel", "Riegelpapier"])
    else:
        trainiere(sys.argv[1], sys.argv[2:], float(os.environ.get("MINUTEN", 12)))
