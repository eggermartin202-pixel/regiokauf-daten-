"""Die Vorfuehrung als Video: Kind bekommt einen Lutscher, kommt wieder und bekommt keinen zweiten.

    python simulation.py lauf [Zufallszahl]    spielt alles durch -> ausgabe/
    python simulation.py bilder VON SCHRITT    Videobilder rendern (mehrfach parallel startbar)
    python simulation.py video                 Bild, Kamerablick, Untertitel und Ton zusammensetzen
"""
import json
import math
import os
import pickle
import subprocess
import sys
import wave

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
AUS = os.path.join(HIER, "ausgabe")
BR, HR, B, H, SP, JEDES = 832, 468, 960, 540, 320, 2          # jedes 2. Physikbild -> 12.5 Bilder/s
RATE = 22050
STIMME = False                                                # True: mit Sprachausgabe im Video


def welt(seed, **k):
    import stand
    r = lambda i: np.random.default_rng(seed + i)
    return stand.StandWelt(seed, [stand.Kind(r(1), 1.18), stand.Kind(r(2), 1.18)], **k)


def lauf(seed):
    import bpy
    import cv2
    import sehen
    import verhalten
    os.makedirs(AUS, exist_ok=True)
    for f in os.listdir(AUS):
        if f.endswith(".png"):
            os.remove(f"{AUS}/{f}")
    w = welt(seed, aufnahme=True)
    texte, blicke, augen = [], [], sehen.Augen()

    def sag(s):
        texte.append((w.zeit(), s))
        print(f"{w.zeit():6.1f}  {s}", file=sys.stderr, flush=True)

    def zeig(l, b, was, e):
        b = b[..., ::-1].copy()
        for p in augen.punkte if was == "personen" else augen.handpunkte:
            for q in p:
                if len(q) < 3 or q[2] > .5:
                    cv2.circle(b, (int(q[0]), int(q[1])), 5, (90, 230, 120), -1)
        cv2.imwrite(f"{AUS}/blick_{len(blicke):03d}.png", cv2.resize(b, (SP, 240), interpolation=cv2.INTER_AREA))
        if was == "personen":
            t = "niemand da" if not e else "nah am Stand" if e[0].hoehe is None else f"{'Kind' if e[0].kind else 'Erwachsener'}, {e[0].hoehe * 100:.0f} cm"
        else:
            t = "suche Hand" if e is None else "Hand offen" if e.bereit else "Hand noch nicht offen"
        blicke.append((w.zeit(), t))
    l = verhalten.Lolli(w, augen, sag, zeig)
    erg = l.arbeite(150, lambda: not w.kinder and w.kind.phase == "ab" and w.kind.x > 2.2)
    print(erg, w.kraft, file=sys.stderr)
    w.sagt_kind("", 0)
    pickle.dump(dict(b=np.array(w.bilder, np.float32), k=w.koerper, f=w.figuren), open(f"{AUS}/lauf.pkl", "wb"))
    json.dump(dict(seed=seed, ergebnis=erg, texte=texte, blicke=blicke, reden=w.reden, kind=[(a, b) for a, b, *_ in w.kindworte if b]),
              open(f"{AUS}/lauf.json", "w"), ensure_ascii=False, indent=1)
    s = bpy.context.scene                                     # Blender-Datei mit Animation
    s.render.fps, s.frame_end = 25, len(w.bilder)
    alle = {**{n: w.szene.obj[n] for n in w.koerper}, "linse": w.szene.linse, "linse2": w.szene.linse2, "halter": w.szene.halter, "knopf": w.szene.knopf,
            **{"k" + n: o for n, o in w.szene.kind.obj.items()}, **{"b" + n: o for n, o in w.szene.betreuung.obj.items()}}
    for i in range(0, len(w.bilder), 3):
        w.szene.stelle({n: (p[:3], p[3:]) for n, p in zip(w.koerper, w.bilder[i])}, w.figuren[i])
        for o in alle.values():
            for k in ("location", "rotation_euler" if o.rotation_mode == "XYZ" else "rotation_quaternion"):
                o.keyframe_insert(k, frame=i + 1)
    w.szene.blick(*KAMERAS[0][1:])
    s.camera, s.cycles.samples, s.cycles.use_denoising = w.szene.zuschauer, 24, True
    s.render.resolution_x, s.render.resolution_y = 1280, 720
    bpy.ops.wm.save_as_mainfile(filepath=f"{AUS}/lutscher.blend", compress=True)


# (Phase, Ort, Ziel, Brennweite)
KAMERAS = [("weit", (2.05, -1.75, .85), (.20, .02, .10), 30), ("nah", (1.02, -1.02, .55), (.12, .02, .17), 27), ("kassette", (-.02, -1.02, .55), (-.06, 0, .15), 30)]


def kamera(t, texte):
    """Bildausschnitt passend zur Handlung, weich ueberblendet."""
    def soll(t):
        k = 0
        for z, s in texte:
            if z > t:
                break
            k = 2 if "Ich hole dir" in s else 1 if "Halte deine Hand" in s or "Knopf wurde" in s else 0 if "schmecken" in s or "Kind gesehen" in s else k
            if "schmecken" in s and t < z + 3.5:
                k = 1
        return np.r_[KAMERAS[k][1], KAMERAS[k][2], KAMERAS[k][3]]
    x = np.linspace(-1.1, .5, 17)
    g = np.exp(-((x + .3) / .45)**2)
    return (np.array([soll(t + a) for a in x]) * g[:, None]).sum(0) / g.sum()


def bilder(von, schritt):
    j, z = json.load(open(f"{AUS}/lauf.json")), pickle.load(open(f"{AUS}/lauf.pkl", "rb"))
    w = welt(j["seed"], threads=1)
    s, c = w.szene, w.szene.s.cycles
    c.use_denoising, c.denoising_prefilter, c.denoising_quality, c.max_bounces = True, "FAST", "FAST", 3
    for i in list(range(0, len(z["b"]), JEDES))[von::schritt]:
        f = f"{AUS}/v_{i // JEDES:05d}.png"
        if os.path.exists(f):
            continue
        s.stelle({n: (p[:3], p[3:]) for n, p in zip(z["k"], z["b"][i])}, z["f"][i])
        k = kamera(i / 25, j["texte"])
        s.blick(k[:3], k[3:6], k[6])
        s.rendern(s.zuschauer, BR, HR, 5, f, 7)


def lies(pfad):
    with wave.open(pfad) as f:
        a = np.frombuffer(f.readframes(f.getnframes()), np.int16) / 32768
        r = f.getframerate()
    return np.interp(np.arange(0, len(a) / r, 1 / RATE), np.arange(len(a)) / r, a)


def video():
    from PIL import Image, ImageDraw, ImageFont
    font = lambda g, fett=False: ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if fett else ''}.ttf", g)
    j, z = json.load(open(f"{AUS}/lauf.json")), pickle.load(open(f"{AUS}/lauf.pkl", "rb"))
    n = len(range(0, len(z["b"]), JEDES))
    ton = np.zeros(int((n * JEDES / 25 + 1) * RATE))
    for was, a, _ in j["reden"] if STIMME else ():
        s = lies(f"{HIER}/stimme/{was}.wav")
        i = int(a * RATE)
        ton[i:i + len(s)] += s[:max(0, len(ton) - i)] * .8
    for a, was in j["kind"] if STIMME else ():
        if was == "Danke!":
            s = lies(f"{HIER}/stimme/kind_danke.wav")
            i = int(a * RATE)
            ton[i:i + len(s)] += s[:max(0, len(ton) - i)] * .8
    for i in range(1, len(z["f"])):                           # Knopfklick
        if z["f"][i]["druck"] > .5 >= z["f"][i - 1]["druck"]:
            k = int(i / 25 * RATE)
            t = np.arange(1800) / RATE
            ton[k:k + 1800] += .5 * np.sin(2 * np.pi * 880 * t) * np.exp(-t * 55)
    with wave.open(f"{AUS}/ton.wav", "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((np.clip(ton, -1, 1) * 32000).astype(np.int16).tobytes())
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B + SP}x{H + 180}", "-r", str(25 / JEDES),
                          "-i", "-", "-i", f"{AUS}/ton.wav", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
                          "-movflags", "+faststart", f"{AUS}/lutscher.mp4"], stdin=subprocess.PIPE)
    texte = [(t, s) for t, s in j["texte"]] + [(a, "Kind: „Danke!“") for a, s in j["kind"] if s == "Danke!" and STIMME]
    if not STIMME:
        from verhalten import GESTEN, TEXTE
        g = {f"Lolli: „{v}“": GESTEN.get(k, "") for k, v in TEXTE.items()}
        texte = [(t, g.get(s, s)) for t, s in texte]
    texte.sort()
    for i in range(n):
        t = i * JEDES / 25
        im = Image.new("RGB", (B + SP, H + 180), (18, 20, 26))
        im.paste(Image.open(f"{AUS}/v_{i:05d}.png").convert("RGB").resize((B, H), Image.LANCZOS), (0, 0))
        d = ImageDraw.Draw(im)
        k = max([k for k, (a, _) in enumerate(j["blicke"]) if a <= t] or [0])
        d.text((B + 10, 10), "Kamera am Arm", font=font(17, True), fill=(225, 228, 235))
        im.paste(Image.open(f"{AUS}/blick_{k:03d}.png"), (B, 38))
        alt = t - j["blicke"][k][0]
        d.text((B + 10, 288), j["blicke"][k][1] if alt < 1.2 else "schaut gerade nicht", font=font(16), fill=(150, 235, 170) if alt < 1.2 else (130, 135, 148))
        d.text((B + 10, 340), "Merkt sich nur:", font=font(15, True), fill=(225, 228, 235))
        d.text((B + 10, 364), "Farbe von Oberteil und Hose,\nungefähre Größe.\nKein Gesicht, kein Bild.\nNach 4 Stunden vergessen.", font=font(14), fill=(170, 175, 188), spacing=6)
        akt = [s for a, s in texte if a <= t][-5:]
        for q, s in enumerate(akt):
            d.text((18, H + 14 + q * 31), s if len(s) < 118 else s[:116] + "…", font=font(17, q == len(akt) - 1), fill=(255, 255, 255) if q == len(akt) - 1 else (130, 135, 148))
        p.stdin.write(im.tobytes())
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    a = sys.argv[1:]
    {"lauf": lambda: lauf(int(a[1]) if len(a) > 1 else 100), "bilder": lambda: bilder(int(a[1]), int(a[2])), "video": video}[a[0]]()
