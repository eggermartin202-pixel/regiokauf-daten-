"""Prueft echt.py ohne Hardware: nachgebauter Arm an einer Pseudo-Schnittstelle, schief haengende Kamera."""
import json
import math
import os
import pty
import sys
import tempfile
import threading
import time

import cv2
import numpy as np

import echt
from gehirn import Gedaechtnis, Gehirn, Kamera


def falscher_arm(fd, befehle, klemmt):
    q, ziel, puffer = [0, 0, 1.57, 3.14], [0, 0, 1.57, 3.14], b""
    while True:
        try:
            puffer += os.read(fd, 1024)
        except OSError:
            return
        while b"\n" in puffer:
            zeile, puffer = puffer.split(b"\n", 1)
            c = json.loads(zeile)
            if c["T"] == 105:
                if not klemmt[0]:
                    q = [a + max(-.5, min(.5, b - a)) for a, b in zip(q, ziel)]
                os.write(fd, b"boot muell\n" + json.dumps(dict(zip("bset", q), T=1051)).encode() + b"\n")
            else:
                befehle.append(c)
                if c["T"] == 102:
                    ziel = [c["base"], c["shoulder"], c["elbow"], c["hand"]]


def main():
    kam = Kamera()
    os.chdir(tempfile.mkdtemp())
    # Schiefe Kamera: Boden (m) -> verzerrtes Rohbild
    h = cv2.getPerspectiveTransform(np.float32(echt.PUNKTE), np.float32([[210, 700], [330, 190], [1010, 150], [1120, 760]]))

    def px(x, y):
        v = h @ [x, y, 1]
        return v[:2] / v[2]

    def boden(dinge):
        b = np.full((960, 1280, 3), (60, 80, 110), np.uint8)
        for x, y, r, farbe in dinge:
            cv2.fillPoly(b, [np.int32([px(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 6.28, 40)])], farbe)
        return b

    class Cam(echt.Webcam):
        def __init__(self):
            self.cv2, self.kam, self.b = cv2, kam, boden([])

        def roh(self):
            return self.b
    json.dump([[float(k) for k in px(*p)] for p in echt.PUNKTE], open(echt.KALIB, "w"))
    cam = Cam()
    leer = cam.bild()
    ort, wissen = (.31, -.08), Gedaechtnis()
    for p in ((.25, .1), (.35, 0.), (.3, .15)):
        cam.b = boden([(*p, .017, (200, 60, 20))])
        g = Gehirn(None, wissen, kam, leer=leer)
        from gehirn import finde
        wissen.zeige("Kapsel", True, .028, finde(cam.bild(), leer, kam)[0].merkmale)
    wissen.abschliessen()
    cam.b = boden([(*ort, .017, (200, 60, 20)), (.27, .12, .017, (20, 200, 230))])

    a, b = pty.openpty()
    befehle, klemmt = [], [False]
    threading.Thread(target=falscher_arm, args=(a, befehle, klemmt), daemon=True).start()
    import serial                                            # eine Pseudo-Schnittstelle hat keine RTS/DTR-Leitung
    serial.Serial.setRTS = serial.Serial.setDTR = lambda self, v: None
    w = echt.EchteWelt(os.ttyname(b), cam, True)
    g = Gehirn(w, wissen, kam, leer=leer)
    _, funde = g.schaue()
    ziel = g.entscheide(funde, [])
    fehler = math.hypot(ziel.x - ort[0], ziel.y - ort[1])
    print("Funde:", [(f.name, f.urteil) for f in funde], f"Ortsfehler {fehler * 1000:.1f} mm")
    assert len(funde) == 2 and ziel.name == "Kapsel" and fehler < .006
    t = time.time()
    gehalten = g.greife(ziel, 0)
    print(f"Griff: {len(befehle)} Befehle in {time.time() - t:.1f} s, gehalten={gehalten}")
    assert len(befehle) == 14 and all(c["T"] == 102 for c in befehle) and not gehalten
    klemmt[0] = True
    echt.time.time, alt = (lambda z=[0]: z.__setitem__(0, z[0] + .5) or z[0]), time.time
    try:
        g.parken()
        raise SystemExit("Blockade nicht bemerkt")
    except RuntimeError as e:
        print("Blockade bemerkt:", str(e)[-30:], "letzter Befehl:", befehle[-1])
    finally:
        echt.time.time = alt
    time.sleep(.2)
    assert befehle[-1] == {"T": 0}
    print("OK")


main()
sys.stdout.flush()
os._exit(0)
