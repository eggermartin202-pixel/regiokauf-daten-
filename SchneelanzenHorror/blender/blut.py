"""Blutspritzer als freigestellte Texturen (nur numpy)."""
from common import *
from PIL import Image
N = 512; g = (np.arange(N) + .5) / N * 2 - 1; X, Y = np.meshgrid(g, g); base = np.c_[X.ravel(), Y.ravel(), np.zeros(N * N)]
for v in range(4):
    r = np.random.RandomState(v + 3); W = base + np.c_[fbm(base * 3.1 + v * 9, 4), fbm(base * 3.1 + v * 9 + 50, 4), np.zeros(N * N)] * .16; x, y = W[:, 0], W[:, 1]; f = np.zeros(N * N)
    if v == 3:    # Schleifspur
        f = np.exp(-(x / (.30 + .12 * np.sin(y * 4))) ** 4) * (.75 + .6 * fbm(np.c_[x * 9, y * 1.2, x * 0 + 3], 4)) * sst(1.0, .7, np.abs(Y.ravel())) * 1.1
    else:
        for k in range(16): a = r.uniform(0, TAU); d = r.uniform(0, .20); s = r.uniform(.07, .19); f += np.exp(-(((x - math.cos(a) * d) ** 2 + (y - math.sin(a) * d) ** 2) / s ** 2)) * 1.0
        for k in range(150):     # Tropfen, nach außen gestreckt
            a = r.uniform(0, TAU); d = .22 + .72 * r.beta(1.2, 2.0); s = r.uniform(.006, .034) * (1.15 - d * .6); dx, dy = x - math.cos(a) * d, y - math.sin(a) * d; u = dx * math.cos(a) + dy * math.sin(a); w = -dx * math.sin(a) + dy * math.cos(a); st = r.uniform(1.0, 3.8) if d > .3 else 1.2; f = np.maximum(f, 1.5 * np.exp(-((u / (s * st)) ** 2 + (w / s) ** 2)))
    al = sst(.42, .60, f); th = sst(.5, 1.6, f) * (.8 + .4 * fbm(base * 9 + v, 3)); soak = sst(.05, .45, f) * .55
    c = mix([.50, .02, .025], [.17, .004, .008], np.clip(th, 0, 1)); c = mix([.80, .28, .28], c, al); A = np.maximum(al * .97, soak * (1 - al)); im = (np.dstack([c.reshape(N, N, 3), A.reshape(N, N)]).clip(0, 1) * 255).astype(np.uint8); Image.fromarray(im, 'RGBA').save(f'{WEB}/tex/blut_{v}.webp', quality=88)
