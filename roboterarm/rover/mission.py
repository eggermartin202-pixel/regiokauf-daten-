"""Ein kompletter Einsatz auf Asphalt und Kies.

    python mission.py lauf [Welt]          fahren und aufnehmen -> ausgabe/
    python mission.py bilder VON SCHRITT   Videobilder rendern (mehrfach parallel startbar)
    python mission.py video                alles zusammensetzen
    python mission.py test ANZAHL [START]  viele Einsaetze auswerten
"""
import json
import math
import os
import subprocess
import sys

import mujoco
import numpy as np

import welt
from welt import MUELL, sim

AUS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ausgabe")
DINGE = (["Zigarettenstummel#%d" % i for i in range(5)] + ["Papierkugel#0", "Flaschendeckel#0", "Riegelpapier#0"]
         + ["Stöckchen#%d" % i for i in range(3)] + ["Blatt#%d" % i for i in range(3)])
START, POLLER = (-.45, -.05, 0.), [(1.55, .12)]
SPUREN = [(-.45, 2.45, -.05), (2.45, .45, .40)]              # hin und zurueck
B, H, RB, RH, TEMPO, SP = 960, 540, 768, 432, 12, 320


def baue(seed, **k):
    w = welt.RoverWelt(seed, DINGE, start=START, poller=POLLER, **k)
    w.m.opt.enableflags |= int(mujoco.mjtEnableBit.mjENBL_SLEEP)      # ruhende Teile nicht staendig mitrechnen
    return w


def einsatz(seed, sag, zeig=None, **k):
    from fahrer import Fahrer
    from netz import Auge
    import torch
    torch.set_num_threads(k.get("threads") or 4)
    w = baue(seed, **k)
    f = Fahrer(w, Auge(), sag=sag, zeig=(lambda *a: zeig(w, *a)) if zeig else None,
               mit_gps="ohne-gps" not in sys.argv, mit_tiefe="ohne-tiefe" not in sys.argv)
    f.reinige(SPUREN)
    return w, f


def schrift(g, fett=False):
    from PIL import ImageFont
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if fett else ''}.ttf", g)


def malen(w, bild, roh, ziel, nr):
    from PIL import Image, ImageDraw
    im = Image.fromarray(bild)
    d = ImageDraw.Draw(im)
    if ziel is not None:
        zu, zv = welt.projiziere(np.array([ziel.x, ziel.y, ziel.grund]))
    for a, u, v, wi, s in roh:
        c = (90, 230, 120) if ziel is not None and math.hypot(u - zu, v - zv) < 25 else (255, 205, 70)
        d.rectangle((u - 32, v - 32, u + 32, v + 32), outline=c, width=5)
        d.text((max(4, u - 34), v - 66), f"{MUELL[a]} {s * 100:.0f}%", font=schrift(25, True), fill=c, stroke_width=3, stroke_fill=(0, 0, 0))
    im.resize((SP, 240)).save(f"{AUS}/kamera_{nr:03d}.png")
    h = np.clip((np.nan_to_num(w.tiefenbild(), nan=0) + .02) / .09, 0, 1)[..., None]
    Image.fromarray((np.array([12, 24, 60.]) + (np.array([255, 240, 190.]) - [12, 24, 60]) * h).astype(np.uint8)).resize((SP, 240)).save(f"{AUS}/tiefe_{nr:03d}.png")
    im = Image.new("RGB", (SP, 186), (12, 24, 60))
    d = ImageDraw.Draw(im)
    g = 95                                                    # Pixel je Meter
    for r in (.5, 1, 1.5):
        d.ellipse((160 - r * g, 165 - r * g, 160 + r * g, 165 + r * g), outline=(45, 65, 110))
    a, e = w.lidar()
    for x, y in zip(e * np.cos(a), e * np.sin(a)):
        if np.isfinite(x) and math.hypot(x, y) < 1.7:
            d.ellipse((160 - y * g - 2, 165 - x * g - 2, 160 - y * g + 2, 165 - x * g + 2), fill=(255, 220, 120))
    d.rectangle((160 - 11, 165 - 5, 160 + 11, 165 + 19), fill=(230, 95, 40))
    k = w.klippe()
    for i, x in enumerate((92, 214)):
        t = "?" if np.isnan(k[i]) else f"{k[i] * 100:+.0f} cm"
        d.text((x - 85 if i == 0 else x, 164), t, font=schrift(13), fill=(150, 235, 170) if k[i] > -.045 else (255, 90, 80))
    im.save(f"{AUS}/lidar_{nr:03d}.png")


def lauf(seed):
    import bpy
    os.makedirs(AUS, exist_ok=True)
    for f in os.listdir(AUS):
        if f.endswith(".png"):
            os.remove(f"{AUS}/{f}")
    texte, blicke, halt = [], [], {}

    def sag(s):
        texte.append((len(halt["w"].bilder) if "w" in halt else 0, s))
        print(s, file=sys.stderr, flush=True)

    def zeig(w, bild, roh, ziel):
        halt["w"] = w
        malen(w, bild, roh, ziel, len(blicke))
        blicke.append(len(w.bilder))
    w, f = einsatz(seed, sag, zeig, aufnahme=True)
    drin = [n for n in w.namen if w.in_box(n)]
    np.savez_compressed(f"{AUS}/lauf.npz", b=np.array(w.bilder, np.float32), k=w.koerper)
    json.dump(dict(seed=seed, texte=texte, blicke=blicke, drin=drin, weg=w.weg), open(f"{AUS}/lauf.json", "w"), ensure_ascii=False, indent=1)
    print(len(w.bilder), "Bilder, im Behaelter:", drin, file=sys.stderr)
    s = bpy.context.scene
    s.render.fps, s.frame_end = sim.BILDRATE, len(w.bilder)
    for i in range(0, len(w.bilder), 5):
        for k, n in enumerate(w.koerper):
            o = w.szene.obj[n]
            o.location, o.rotation_quaternion = w.bilder[i][k][:3], w.bilder[i][k][3:]
            o.keyframe_insert("location", frame=i + 1)
            o.keyframe_insert("rotation_quaternion", frame=i + 1)
    w.szene.blick((1.0, -2.1, 1.3), (.9, 0, 0))
    s.camera, s.cycles.samples, s.render.filepath = w.szene.zuschauer, 24, "//"
    s.cycles.use_denoising = True
    bpy.ops.wm.save_as_mainfile(filepath=f"{AUS}/rover.blend", compress=True)


def bilder(von, schritt):
    j, z = json.load(open(f"{AUS}/lauf.json")), np.load(f"{AUS}/lauf.npz")
    w = baue(j["seed"], threads=1)
    s, b, n = w.szene, z["b"], list(z["k"])
    s.neue_sonne(48, 35)
    s.sonne.data.energy = 2.8
    c = s.s.cycles
    c.use_denoising, c.denoising_prefilter, c.denoising_quality = True, "FAST", "FAST"
    ort = b[:, n.index("Auto"), :3]
    from scipy.ndimage import gaussian_filter1d
    ort = gaussian_filter1d(ort, 40, axis=0, mode="nearest")
    nr = range(0, len(b), TEMPO)
    for i in list(range(len(nr)))[von::schritt]:
        f = f"{AUS}/v_{i:05d}.png"
        if os.path.exists(f):
            continue
        s.setze({k: (p[:3], p[3:]) for k, p in zip(n, b[nr[i]])})
        o = ort[nr[i]]
        s.blick((o[0] + .92, o[1] - 1.02, .80), (o[0] + .10, o[1] + .02, .20))
        s.rendern(s.zuschauer, RB, RH, 4, f, 7)


def video():
    from PIL import Image, ImageDraw
    j = json.load(open(f"{AUS}/lauf.json"))
    n = len(range(0, len(np.load(f"{AUS}/lauf.npz")["b"]), TEMPO))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B + SP}x{H + 180}",
                          "-r", str(sim.BILDRATE), "-i", "-", "-c:v", "libx264", "-crf", "23", "-pix_fmt", "yuv420p",
                          "-movflags", "+faststart", f"{AUS}/rover.mp4"], stdin=subprocess.PIPE)
    for i in range(n):
        t = i * TEMPO
        im = Image.new("RGB", (B + SP, H + 180), (18, 20, 26))
        im.paste(Image.open(f"{AUS}/v_{i:05d}.png").convert("RGB").resize((B, H), Image.LANCZOS), (0, 0))
        d = ImageDraw.Draw(im)
        a = max([k for k, f in enumerate(j["blicke"]) if f <= t] or [0])
        for art, titel, y in (("kamera", "Kamera + KI", 0), ("tiefe", "Tiefenkamera", 262), ("lidar", "Lidar + Klippensensoren", 524)):
            d.text((B + 8, y + 3), titel, font=schrift(14, True), fill=(225, 228, 235))
            im.paste(Image.open(f"{AUS}/{art}_{a:03d}.png"), (B, y + 22))
        d.rectangle((8, 8, 108, 32), fill=(18, 20, 26))
        d.text((14, 11), f"{TEMPO}x Tempo", font=schrift(16, True), fill=(235, 235, 240))
        for k, s in enumerate([s for f, s in j["texte"] if f <= t][-5:]):
            letzte = k == min(5, len([1 for f, _ in j["texte"] if f <= t])) - 1
            d.text((18, H + 14 + k * 31), s, font=schrift(18, letzte), fill=(255, 255, 255) if letzte else (130, 135, 148))
        p.stdin.write(im.tobytes())
    p.stdin.close()
    p.wait()


def ein_test(seed):
    import time
    log, t0 = [], time.time()

    def sag(s):
        log.append(s)
        print(f"[{seed}] {time.time() - t0:4.0f} s  {s}", file=sys.stderr, flush=True)
    w, f = einsatz(seed, sag, threads=1)
    kies = {n: o[0] > welt.KIES_AB for n, o in w.anfang.items()}
    p, yaw = w.pose()[0], w.yaw()
    return seed, {n: w.in_box(n) for n in w.namen}, kies, log, \
        w.weg, math.hypot(*(w.odo[:2] - p[:2])), abs(math.degrees(w.odo[2] - yaw + math.pi) % 360 - 180), w.gerammt, w.d.time


def test(n, start):
    from collections import Counter
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing
    drin, da = Counter(), Counter()
    auf_kies, auf_asphalt = ({k.split("#")[0]: np.zeros(2, int) for k in DINGE} for _ in range(2))
    with ProcessPoolExecutor(4, mp_context=multiprocessing.get_context("spawn")) as p:
        for seed, box, kies, log, weg, fehler, dreh, rums, zeit in p.map(ein_test, range(start, start + n)):
            for k, v in box.items():
                drin[k.split("#")[0]] += v
                da[k.split("#")[0]] += 1
                (auf_kies if kies[k] else auf_asphalt)[k.split("#")[0]] += np.array([v, 1])
            print(f"Welt {seed}: {sum(box.values())} im Behaelter, {zeit / 60:.1f} min, Poller beruehrt: {rums}, {weg:.1f} m gefahren, Navigation {fehler * 100:.0f} cm / {dreh:.1f} Grad daneben", flush=True)
    for k in da:
        print(f"{k:18s} {drin[k]}/{da[k]} im Behaelter, Asphalt {auf_asphalt[k][0]}/{auf_asphalt[k][1]}, Kies {auf_kies[k][0]}/{auf_kies[k][1]}")


if __name__ == "__main__":
    a = sys.argv[1:]
    {"lauf": lambda: lauf(int(a[1]) if len(a) > 1 else 1), "bilder": lambda: bilder(int(a[1]), int(a[2])), "video": video,
     "test": lambda: test(int(a[1]), int(a[2]) if len(a) > 2 else 200)}[a[0]]()
