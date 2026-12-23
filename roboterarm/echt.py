"""Dasselbe Gehirn am echten RoArm-M2-S (USB) mit einer Webcam, die von oben schaut.

NOCH NICHT AN HARDWARE GETESTET. Ohne --los wird nichts bewegt, nur angezeigt.

    pip install numpy scipy pyserial opencv-python
    python echt.py kalibriere                     4 Bodenpunkte im Kamerabild anklicken
    python echt.py leer                           Bild vom leeren Boden merken
    python echt.py lerne Stummel ja 8             einen Gegenstand zeigen (Name, Müll ja/nein, Höhe mm)
    python echt.py denke                          zeigt nur, was er erkennt und tun würde
    python echt.py denke --los --port /dev/ttyUSB0    räumt wirklich auf
"""
import argparse
import json
import math
import os
import time

import numpy as np

from gehirn import Gedaechtnis, Gehirn, Kamera

# Diese Punkte auf dem Boden markieren (Meter, Armmitte = 0/0, x nach vorn, y nach links)
PUNKTE = [(.15, .25), (.45, .25), (.45, -.25), (.15, -.25)]
KALIB, LEER, WISSEN = "kalibrierung.json", "leer.png", "gelernt_echt.json"


class Webcam:
    def __init__(self, nr, kam):
        import cv2
        self.cv2, self.kam = cv2, kam
        self.cap = cv2.VideoCapture(nr)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 960)
        # Automatik aus, sonst aendern sich Farben zwischen "leer" und "voll"
        self.cap.set(cv2.CAP_PROP_AUTO_WB, 0)
        self.cap.set(cv2.CAP_PROP_AUTOFOCUS, 0)

    def roh(self):
        for _ in range(5):
            ok, b = self.cap.read()
        if not ok:
            raise RuntimeError("Kamera liefert kein Bild")
        return b

    def bild(self):
        """Entzerrt das Bild so, als schaue die ideale Kamera aus gehirn.Kamera auf den Boden."""
        with open(KALIB) as f:
            quelle = np.float32(json.load(f))
        k = self.kam
        ziel = np.float32([[(k.y - y) * k.f / k.z + k.breite / 2 - .5,
                            (k.x - x) * k.f / k.z + k.hoehe / 2 - .5] for x, y in PUNKTE])
        m = self.cv2.getPerspectiveTransform(quelle, ziel)
        return self.cv2.warpPerspective(self.roh(), m, (k.breite, k.hoehe))[..., ::-1].copy()


class EchteWelt:
    def __init__(self, port, webcam, los):
        self.webcam, self.los, self.ser = webcam, los, None
        self.letzte = {"b": 0, "s": 0, "e": math.pi / 2, "t": math.pi}
        if los:
            import serial
            self.ser = serial.Serial(port, 115200, timeout=.3, dsrdtr=None)
            self.ser.setRTS(False)
            self.ser.setDTR(False)

    def bild(self):
        time.sleep(.4)
        return self.webcam.bild()

    def _schreibe(self, cmd):
        self.ser.write((json.dumps(cmd) + "\n").encode())

    def sende(self, cmd):
        cmd = {k: round(v, 4) if isinstance(v, float) else v for k, v in cmd.items()}
        if not self.los:
            print("   [trocken]", json.dumps(cmd))
            self.letzte = dict(b=cmd["base"], s=cmd["shoulder"], e=cmd["elbow"], t=cmd["hand"])
            return
        self._schreibe(cmd)
        ende, vorher = time.time() + 8, None
        while time.time() < ende:                            # warten, bis der Arm steht
            time.sleep(.08)
            q = self.status()
            q = np.array([q["b"], q["s"], q["e"], q["t"]])
            am_ziel = np.abs(q[:3] - [cmd["base"], cmd["shoulder"], cmd["elbow"]]).max() < .06
            if vorher is not None and np.abs(q - vorher).max() < .004 and am_ziel:
                return
            vorher = q
        self._schreibe({"T": 0})                             # Not-Halt laut Firmware
        raise RuntimeError(f"Arm hat {cmd} nicht erreicht - blockiert? Angehalten.")

    def status(self):
        if not self.los:
            return self.letzte
        self.ser.reset_input_buffer()
        for _ in range(5):
            self._schreibe({"T": 105})
            for _ in range(6):
                try:
                    d = json.loads(self.ser.readline().decode(errors="ignore"))
                except ValueError:
                    continue
                if isinstance(d, dict) and d.get("T") == 1051:
                    return d
        raise RuntimeError("Arm antwortet nicht")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("was", choices=["kalibriere", "leer", "lerne", "denke"])
    p.add_argument("rest", nargs="*")
    p.add_argument("--port", default="/dev/ttyUSB0")
    p.add_argument("--kamera", type=int, default=0)
    p.add_argument("--los", action="store_true", help="Arm wirklich bewegen")
    a = p.parse_args()
    import cv2
    kam = Kamera()
    cam = Webcam(a.kamera, kam)

    if a.was == "kalibriere":
        klicks, b = [], cam.roh()
        cv2.namedWindow("Boden")
        cv2.setMouseCallback("Boden", lambda e, x, y, *_: klicks.append((x, y)) if e == cv2.EVENT_LBUTTONDOWN else None)
        while len(klicks) < 4:
            v = b.copy()
            cv2.putText(v, f"Klicke Punkt x={PUNKTE[len(klicks)][0]} y={PUNKTE[len(klicks)][1]}", (20, 40), 0, 1, (0, 255, 255), 2)
            cv2.imshow("Boden", v)
            cv2.waitKey(30)
        with open(KALIB, "w") as f:
            json.dump(klicks, f)
    elif a.was == "leer":
        cv2.imwrite(LEER, cam.bild()[..., ::-1])
    else:
        leer = cv2.imread(LEER)[..., ::-1]
        wissen = Gedaechtnis.laden(WISSEN) if os.path.exists(WISSEN) else Gedaechtnis()
        if a.was == "lerne":
            from gehirn import finde
            name, muell, hoehe = a.rest
            funde = finde(cam.bild(), leer, kam)
            if len(funde) != 1:
                raise SystemExit(f"Ich sehe {len(funde)} Dinge, bitte genau eines hinlegen.")
            wissen.zeige(name, muell.lower() == "ja", float(hoehe) / 1000, funde[0].merkmale)
            if sum(b[0] == name for b in wissen.beispiele) >= 2:
                wissen.abschliessen()
            wissen.speichern(WISSEN)
            print(f"Gemerkt. {name}: {sum(b[0] == name for b in wissen.beispiele)} Beispiele (gut sind etwa 10).")
        else:
            welt = EchteWelt(a.port, cam, a.los)
            g = Gehirn(welt, wissen, kam, leer=leer)
            if a.los:
                g.aufraeumen()
            else:
                for f in g.schaue()[1]:
                    g.entscheide([f], [])
                    print(f"{f.name:20s} x={f.x * 1000:4.0f} y={f.y * 1000:4.0f} mm  {f.urteil}")


if __name__ == "__main__":
    main()
