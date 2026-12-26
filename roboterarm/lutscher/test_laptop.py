"""Prueft laptop.py ohne Hardware: nachgebauter Arm an einer Pseudo-Schnittstelle, Not-Aus, Klemmen, Knopf."""
import json
import math
import os
import pty
import threading
import time

import numpy as np

import laptop
from verhalten import Lolli


def arm_faden(fd, befehle, klemmt):
    q, ziel, puffer = [0, 0, 1.57, 3.14], [0, 0, 1.57, 3.14], b""
    while True:
        try:
            puffer += os.read(fd, 1024)
        except OSError:
            return
        while b"\n" in puffer:
            z, puffer = puffer.split(b"\n", 1)
            if not z.strip():
                continue
            c = json.loads(z)
            if c["T"] == 105:
                if not klemmt[0]:
                    q = [a + max(-.5, min(.5, b - a)) for a, b in zip(q, ziel)]
                k = list(q)
                k[3] = min(k[3], 2.8)                         # als waere eine Kugel im Greifer
                os.write(fd, b"muell\n" + json.dumps(dict(zip("bset", k), T=1051)).encode() + b"\n")
            else:
                befehle.append((time.time(), c))
                if c["T"] == 102:
                    ziel = [c["base"], c["shoulder"], c["elbow"], c["hand"]]


class Seriell:
    def __init__(self, fd):
        self.f, self.fd = os.fdopen(os.dup(fd), "rb", 0), fd

    def write(self, b):
        os.write(self.fd, b)

    def readline(self):
        return self.f.readline()

    def reset_input_buffer(self):
        pass


def neu():
    import tty
    a, b = pty.openpty()
    tty.setraw(a)
    tty.setraw(b)
    befehle, klemmt = [], [False]
    threading.Thread(target=arm_faden, args=(a, befehle, klemmt), daemon=True).start()
    s = laptop.EchterStand(None, Seriell(b), True, ton=False)
    return s, Lolli(s, None), befehle, klemmt


def main():
    s, l, bef, _ = neu()
    assert l.nimm() and len(l.voll) == 11
    assert all(c["T"] == 102 for _, c in bef) and all(abs(c["base"]) <= 3.14 for _, c in bef)
    print("Greifablauf ok,", len(bef), "Befehle")

    s, l, bef, _ = neu()                                      # Not-Aus mitten in der Bewegung
    erg = []

    def f():
        try:
            while True:
                l.nimm()
        except laptop.Angehalten:
            erg.append(time.time())
    t = threading.Thread(target=f)
    t.start()
    time.sleep(1.2)
    t0 = time.time()
    laptop.taste(ord("s"), s, l)
    t.join(3)
    time.sleep(.2)
    null = [z for z, c in bef if c["T"] == 0]
    danach = [c for z, c in bef if null and z > null[0] and c["T"] == 102]
    assert erg and null and not danach
    print(f"Not-Aus ok: Befehl nach {(null[0] - t0) * 1000:.0f} ms am Arm, danach keine Bewegung mehr")

    s, l, bef, klemmt = neu()                                 # Arm klemmt
    klemmt[0] = True
    try:
        l.winke()
        raise SystemExit("FEHLER: Klemmen nicht bemerkt")
    except laptop.Angehalten:
        time.sleep(.2)
        assert bef[-1][1]["T"] == 0
    print("Klemmen erkannt, Arm losgelassen")

    s, l, _, _ = neu()
    assert not s.knopf()
    laptop.taste(ord(" "), s, l)
    assert s.knopf() and not s.knopf() and not s.ausnahme()
    laptop.taste(ord("n"), s, l)
    assert s.knopf() and s.ausnahme()
    print("Knopf und Ausnahme-Taste ok")

    class Cv:
        import cv2
        warpAffine = staticmethod(cv2.warpAffine)
    k = laptop.Kamera.__new__(laptop.Kamera)
    k.cv2, k.fov = Cv, math.radians(120)
    k.neu, k.zeit = np.zeros((960, 1280, 3), np.uint8), time.time() + 1
    fr = 640 / math.tan(math.radians(60))                     # Punkt 20 Grad rechts muss nach dem Umrechnen bei 20 Grad liegen
    x = int(round(640 + fr * math.tan(math.radians(20))))
    k.neu[478:483, x - 2:x + 3] = 255
    v, u = np.argwhere(k.bild()[..., 0] > 100).mean(0)
    w = math.degrees(math.atan((u - laptop.sehen.B / 2) / laptop.sehen.F))
    assert abs(w - 20) < .4, w
    print(f"Kamera-Umrechnung ok ({w:.1f} statt 20 Grad)")


if __name__ == "__main__":
    main()
