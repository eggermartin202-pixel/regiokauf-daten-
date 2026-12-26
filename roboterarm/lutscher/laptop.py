"""Lolli am echten Arm: Laptop mit RTX 4060, RoArm-M2-S per USB, Weitwinkelkamera auf dem Unterarm.

NOCH NICHT AN HARDWARE GETESTET. Ohne --los bewegt sich nichts.

    python laptop.py --port COM5                    trocken: Kamera, Erkennung, Sprache, Knopf
    python laptop.py --port COM5 --los              Arm bewegt sich
    python laptop.py --port COM5 --los --chip       Chip-Schlitz statt Knopf (sicher gegen doppelt)
    python laptop.py --port COM5 --los --probe      nur greifen und in die Schale legen, zum Ausrichten der Kassette

Tasten: Leertaste oder USB-Buzzer = gruener Knopf | N = diesem Kind trotzdem einen geben
        K = Kassette aufgefuellt               | S oder Esc = NOT-AUS
Es wird kein Bild und kein Ton gespeichert oder verschickt.
"""
import argparse
import json
import math
import os
import sys
import threading
import time

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import sehen                                                  # noqa: E402
from verhalten import FAECHER, Lolli                          # noqa: E402


class Angehalten(Exception):
    pass


class Kamera:
    """Liest dauernd mit, damit immer das neueste Bild da ist, und rechnet auf die erwartete Brennweite um."""

    def __init__(self, nr, fov):
        import cv2
        self.cv2, self.neu, self.zeit = cv2, None, 0.
        self.cap = cv2.VideoCapture(nr)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 960)
        self.fov = math.radians(fov)
        threading.Thread(target=self._lies, daemon=True).start()

    def _lies(self):
        while True:
            ok, b = self.cap.read()
            if ok:
                self.neu, self.zeit = b, time.time()
            else:
                time.sleep(.05)

    def bild(self):
        t = time.time()
        while self.zeit < t:                                  # erst ein Bild, das nach dem Anhalten entstand
            if time.time() - t > 2:
                raise RuntimeError("Kamera liefert kein Bild")
            time.sleep(.01)
        h, b = self.neu.shape[:2]
        s = sehen.F / (b / 2 / math.tan(self.fov / 2))
        m = np.float32([[s, 0, sehen.B / 2 - s * b / 2], [0, s, sehen.H / 2 - s * h / 2]])
        return self.cv2.warpAffine(self.neu, m, (sehen.B, sehen.H))[..., ::-1].copy()


class EchterStand:
    def __init__(self, kamera, ser, los, ohr=None, ton=True):
        self.kamera, self.ser, self.los, self.ohr, self.ton = kamera, ser, los, ohr, ton
        self.stumm = not ton
        self.schloss, self.aus, self.druck, self.trotzdem = threading.Lock(), threading.Event(), threading.Event(), threading.Event()
        self.start, self.reden_bis = time.time(), 0.
        self.letzte = {"b": 0, "s": 0, "e": math.pi / 2, "t": math.pi}

    # --- Arm ---------------------------------------------------------------------
    def _schreibe(self, cmd):
        with self.schloss:
            self.ser.write((json.dumps(cmd) + "\n").encode())

    def not_aus(self):
        """Wird aus dem Fensterfaden gerufen und wartet auf nichts."""
        self.aus.set()
        if self.los:
            self.ser.write(b'\n{"T":0}\n')

    def _pruefe(self):
        if self.aus.is_set():
            raise Angehalten()

    def sende(self, cmd):
        self._pruefe()
        cmd = {k: round(float(v), 4) if not isinstance(v, int) else v for k, v in cmd.items()}
        if not self.los:
            self.letzte = dict(b=cmd["base"], s=cmd["shoulder"], e=cmd["elbow"], t=cmd["hand"])
            time.sleep(.3)
            return
        self._schreibe(cmd)
        ende, vorher = time.time() + 8, None
        while time.time() < ende:
            self.warte(.05)
            q = self.status()
            q = np.array([q["b"], q["s"], q["e"], q["t"]])
            if vorher is not None and np.abs(q - vorher).max() < .004 and np.abs(q[:3] - [cmd["base"], cmd["shoulder"], cmd["elbow"]]).max() < .06:
                return
            vorher = q
        self.not_aus()                                        # haengt irgendwo fest: loslassen statt druecken
        raise Angehalten()

    def status(self):
        if not self.los:
            return self.letzte
        self.ser.reset_input_buffer()
        for _ in range(5):
            self._pruefe()
            self._schreibe({"T": 105})
            for _ in range(6):
                try:
                    d = json.loads(self.ser.readline().decode(errors="ignore"))
                except ValueError:
                    continue
                if isinstance(d, dict) and d.get("T") == 1051:
                    return d
        self.not_aus()
        raise Angehalten()

    # --- Sinne -------------------------------------------------------------------
    def zeit(self):
        return time.time() - self.start

    def warte(self, sek):
        if self.aus.wait(sek):
            raise Angehalten()

    def bild(self):
        self._pruefe()
        return self.kamera.bild(), self.status()

    def sage(self, was, text):
        if not self.ton:
            return
        import wave
        import sounddevice as sd
        while time.time() < self.reden_bis:
            self.warte(.05)
        with wave.open(f"{HIER}/stimme/{was}.wav") as f:
            sd.play(np.frombuffer(f.readframes(f.getnframes()), np.int16), f.getframerate())
            self.reden_bis = time.time() + f.getnframes() / f.getframerate() + .1

    def hoere(self, sek):
        if self.ohr is None or time.time() < self.reden_bis:  # sich selbst nicht zuhoeren
            self.warte(sek)
            return None
        return self.ohr.hoere(sek)

    def knopf(self):
        self._pruefe()
        an = self.druck.is_set()
        self.druck.clear()
        return an

    def ausnahme(self):
        an = self.trotzdem.is_set()
        self.trotzdem.clear()
        return an


def taste(k, stand, lolli):
    if k == ord(" "):
        stand.druck.set()
    elif k in (ord("n"), ord("N")):
        stand.trotzdem.set()
        stand.druck.set()
    elif k in (ord("k"), ord("K")):
        lolli.voll[:] = FAECHER
    elif k in (ord("s"), ord("S"), 27):
        stand.not_aus()
        print("NOT-AUS. Arm von Hand wegnehmen, Programm neu starten (gibt ihn mit T:999 wieder frei).")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--port", default="/dev/ttyUSB0")
    p.add_argument("--kamera", type=int, default=0)
    p.add_argument("--fov", type=float, default=95, help="waagerechter Bildwinkel der Kamera in Grad (Datenblatt)")
    p.add_argument("--los", action="store_true", help="Arm wirklich bewegen")
    p.add_argument("--probe", action="store_true")
    p.add_argument("--chip", action="store_true", help="Chip-Schlitz statt Knopf: ein Chip = ein Lutscher, Merkliste aus")
    p.add_argument("--stimme", action="store_true", help="sprechen und zuhoeren (sonst nur Gesten, kein Mikrofon)")
    a = p.parse_args()
    import cv2
    ser = None
    if a.los:
        import serial
        ser = serial.Serial(a.port, 115200, timeout=.3, dsrdtr=None)
        ser.setRTS(False)
        ser.setDTR(False)
        ser.write(b'{"T":999}\n')
        time.sleep(.5)
    ohr = None
    if a.stimme and not a.probe:
        from sprache import Ohr
        ohr = Ohr()
    stand = EchterStand(Kamera(a.kamera, a.fov), ser, a.los, ohr, a.stimme)
    fenster = {}
    lolli = Lolli(stand, sehen.Augen(), lambda s: print(f"{stand.zeit():7.1f}  {s}", flush=True),
                  lambda l, b, was, e: fenster.update(bild=b))

    if a.chip:
        lolli.merkliste.kennt = lambda *_: False

    def arbeite():
        try:
            if a.probe:
                while lolli.nimm():
                    lolli.lege_zurueck()
            else:
                lolli.arbeite(1e9)
        except Angehalten:
            print("Angehalten.")
        except Exception as e:                                # lieber stehen bleiben als blind weitermachen
            stand.not_aus()
            print("Fehler, Arm angehalten:", e)
    threading.Thread(target=arbeite, daemon=True).start()
    cv2.namedWindow("Lolli")
    while True:
        if "bild" in fenster:
            cv2.imshow("Lolli", fenster["bild"][..., ::-1])
        k = cv2.waitKey(20) & 0xFF
        if k == ord("q"):
            stand.not_aus()
            break
        if k != 255:
            taste(k, stand, lolli)


if __name__ == "__main__":
    main()
