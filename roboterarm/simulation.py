"""Ein kompletter Aufraeumlauf mit Aufnahme.

    python simulation.py lauf  [Szene]     -> ausgabe/lauf.npz, Protokoll, .blend zum Oeffnen in Blender
    python simulation.py bilder VON SCHRITT -> rendert Videobilder (mehrfach parallel startbar)
    python simulation.py video             -> setzt Bilder, Sensoransichten und Texte zusammen
"""
import json
import math
import os
import subprocess
import sys

import numpy as np

import sim
from gehirn import Gedaechtnis, Gehirn

AUS = "ausgabe"
FARBE = {True: (90, 230, 120), False: (250, 170, 60)}
B, H = 960, 540                                              # Bildflaeche im Video
RB, RH = 768, 432                                            # so gross wird gerendert
TEMPO = 4                                                    # Video laeuft viermal so schnell


def schrift(g, fett=False):
    from PIL import ImageFont
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if fett else ''}.ttf", g)


def kamerabild_malen(bild, funde):
    from PIL import Image, ImageDraw
    im = Image.fromarray(bild)
    d = ImageDraw.Draw(im)
    for f in funde:
        x0, y0, x1, y1 = f.box
        c = FARBE[f.greifen]
        d.rectangle((x0 - 8, y0 - 8, x1 + 8, y1 + 8), outline=c, width=5)
        tx = min(max(4, x0 - 8), bild.shape[1] - 14 * len(f.name) - 30)
        d.text((tx, y0 - 44), f.name, font=schrift(27, True), fill=c, stroke_width=3, stroke_fill=(0, 0, 0))
    return im


def tiefe_malen(h):
    """Hoehenkarte 0..60 mm, dunkelblau = Boden, hell = hoch."""
    from PIL import Image
    t = np.clip(h / .06, 0, 1)[..., None]
    a, b = np.array([12, 24, 60.]), np.array([255, 240, 190.])
    return Image.fromarray((a + (b - a) * t**.8).astype(np.uint8))


def lidar_malen(p, g=480):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (640, g), (12, 24, 60))
    d = ImageDraw.Draw(im)

    def px(x, y):
        return 320 - y * 640, g - 20 - (x + .12) * 640
    for r in (.2, .4):
        (x, y) = px(0, 0)
        d.ellipse((x - r * 640, y - r * 640, x + r * 640, y + r * 640), outline=(45, 65, 110))
    for x, y in p[np.isfinite(p).all(1)]:
        u, v = px(x, y)
        d.ellipse((u - 4, v - 4, u + 4, v + 4), fill=(255, 220, 120))
    u, v = px(-.10, 0)
    d.ellipse((u - 9, v - 9, u + 9, v + 9), fill=(240, 90, 60))
    return im


def lauf(seed):
    import bpy
    import sensoren
    os.makedirs(AUS, exist_ok=True)
    rng = np.random.default_rng(seed)
    w = sim.SimWelt(sim.zufallslagen(rng, list(sim.DINGE)), seed, aufnahme=True)
    texte, ansichten = [], []

    def sag(s):
        texte.append((len(w.bilder), s))
        print(s, file=sys.stderr)

    def zeig(bild, funde, ziel):
        i = len(ansichten)
        kamerabild_malen(bild, funde).save(f"{AUS}/webcam_{i:02d}.png")
        tiefe_malen(sensoren.tiefenbild(w, rng)[0]).save(f"{AUS}/tiefe_{i:02d}.png")
        lidar_malen(sensoren.lidar(w, rng)).save(f"{AUS}/lidar_{i:02d}.png")
        ansichten.append(len(w.bilder))

    g = Gehirn(w, Gedaechtnis.laden("gelernt.json"), sag=sag, zeig=zeig)
    g.leer = w.leeres_bild()
    w.bilder.clear()
    g.aufraeumen()
    w.laufe(2)
    np.savez_compressed(f"{AUS}/lauf.npz", b=np.array(w.bilder, np.float32), namen=w.koerper, dinge=w.namen)
    json.dump({"texte": texte, "ansichten": ansichten, "tonne": [n for n in w.namen if w.in_tonne(n)]},
              open(f"{AUS}/lauf.json", "w"), ensure_ascii=False, indent=1)
    # Bewegung als Keyframes in eine .blend-Datei schreiben
    s = bpy.context.scene
    s.render.fps, s.frame_end = sim.BILDRATE, len(w.bilder)
    for f in range(0, len(w.bilder), 2):
        for k, n in enumerate(w.koerper):
            o = w.szene.obj[n]
            o.location, o.rotation_quaternion = w.bilder[f][k][:3], w.bilder[f][k][3:]
            o.keyframe_insert("location", frame=f + 1)
            o.keyframe_insert("rotation_quaternion", frame=f + 1)
    s.camera = w.szene.zuschauer
    s.render.resolution_x, s.render.resolution_y = 1280, 720
    s.cycles.samples, s.render.filepath = 32, "//"
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f"{AUS}/roboterarm.blend"), compress=True)
    print(len(w.bilder), "Bilder aufgenommen", file=sys.stderr)


def bilder(von, schritt):
    import szene
    from gehirn import Kamera
    z = np.load(f"{AUS}/lauf.npz")
    s = szene.Szene(list(z["dinge"]), Kamera(), threads=1)
    c = s.s.cycles
    c.max_bounces, c.denoising_prefilter, c.denoising_quality = 2, "FAST", "FAST"
    nr = range(0, len(z["b"]), TEMPO)
    for i in list(range(len(nr)))[von::schritt]:
        ziel = f"{AUS}/v_{i:05d}.png"
        if not os.path.exists(ziel):
            s.setze({n: (p[:3], p[3:]) for n, p in zip(z["namen"], z["b"][nr[i]])})
            s.rendern(s.zuschauer, RB, RH, 4, os.path.abspath(ziel), 7)


def video():
    from PIL import Image, ImageDraw
    j = json.load(open(f"{AUS}/lauf.json"))
    n = len(range(0, len(np.load(f"{AUS}/lauf.npz")["b"]), TEMPO))
    sp = 320                                                  # Breite der Sensorspalte
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B + sp}x{H + 180}",
                          "-r", str(sim.BILDRATE), "-i", "-", "-c:v", "libx264", "-crf", "21", "-pix_fmt", "yuv420p",
                          "-movflags", "+faststart", f"{AUS}/roboterarm.mp4"], stdin=subprocess.PIPE)
    for i in range(n):
        t = i * TEMPO
        im = Image.new("RGB", (B + sp, H + 180), (18, 20, 26))
        im.paste(Image.open(f"{AUS}/v_{i:05d}.png").convert("RGB").resize((B, H), Image.LANCZOS), (0, 0))
        d = ImageDraw.Draw(im)
        a = max([k for k, f in enumerate(j["ansichten"]) if f <= t] or [0])
        for k, (art, titel) in enumerate((("webcam", "Webcam (damit denkt er)"), ("tiefe", "Tiefenkamera"), ("lidar", "2D-Lidar"))):
            im.paste(Image.open(f"{AUS}/{art}_{a:02d}.png").resize((sp, 214)), (B, k * 240 + 26))
            d.text((B + 8, k * 240 + 4), titel, font=schrift(15, True), fill=(225, 228, 235))
        d.text((14, 10), f"{TEMPO}x Tempo", font=schrift(16, True), fill=(40, 40, 45))
        zeilen = [s for f, s in j["texte"] if f <= t][-4:]
        y = H + 14
        for k, s in enumerate(zeilen):
            neu = k == len(zeilen) - 1
            worte, z = s.split(), ""
            for wort in worte + [None]:
                if wort is None or len(z) + len(wort) > 84:
                    d.text((18, y), z, font=schrift(18, neu), fill=(255, 255, 255) if neu else (130, 135, 148))
                    y, z = y + 27, ""
                z += (wort or "") + " "
        p.stdin.write(im.tobytes())
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "lauf":
        lauf(int(a[1]) if len(a) > 1 else 100)
    elif a[0] == "bilder":
        bilder(int(a[1]), int(a[2]))
    else:
        video()
