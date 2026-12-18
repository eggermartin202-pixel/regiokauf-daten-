"""Web-Oberfläche (FastAPI). Im Browser von Tablet/PC aus bedienen.

Die Hauptschleife läuft in einem eigenen Thread mit 20 Hz; der Watchdog sendet
den Herzschlag nur, solange diese Schleife lebt.
"""
from __future__ import annotations

import threading
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from ..core.controller import PARKPOSE, DumE
from ..core.modes import Mode
from ..core.types import Pose
from ..core.watchdog import Watchdog
from ..skills.hold import halte_task
from ..skills.tidy import aufraeum_task
from ..skills.weld import schweiss_task
from ..system import ABLAGE, SimWelt

STATIC = Path(__file__).parent / "static"


class Naht(BaseModel):
    punkte_mm: list[tuple[float, float, float]]   # bereits in Roboterkoordinaten (UI rechnet via /kalibrierung)


class Halten(BaseModel):
    x: float
    y: float
    z: float
    breite_mm: float = 30.0


def erstelle_app(dume: DumE, welt: SimWelt | None = None, takt_hz: float = 20.0) -> FastAPI:
    app = FastAPI(title="Dum-E")
    lock = threading.Lock()
    wd = Watchdog(dume.robot, dume.cfg.watchdog["intervall_s"], dume.cfg.watchdog["timeout_s"])

    def schleife():
        while True:
            with lock:
                dume.tick()
            wd.schleife_lebt()
            time.sleep(1 / takt_hz)

    @app.on_event("startup")
    def _start():
        wd.start()
        threading.Thread(target=schleife, name="hauptschleife", daemon=True).start()

    def antwort(ok: bool):
        if not ok:
            raise HTTPException(409, dume.ereignisse[-1].text if dume.ereignisse else "abgelehnt")
        return dume.status()

    @app.get("/")
    def index():
        return FileResponse(STATIC / "index.html")

    @app.get("/api/status")
    def status():
        with lock:
            return dume.status()

    @app.post("/api/modus/{modus}")
    def modus(modus: Mode):
        with lock:
            return antwort(dume.modus_setzen(modus))

    @app.post("/api/werkzeug/{name}")
    def werkzeug(name: str):
        if name != "kein" and name not in dume.cfg.werkzeuge:
            raise HTTPException(404, "unbekanntes Werkzeug")
        with lock:
            return antwort(dume.werkzeug_wechseln(name))

    @app.post("/api/schweissen")
    def schweissen(n: Naht):
        with lock:
            return antwort(dume.starten(schweiss_task(n.punkte_mm, dume.cfg), "Naht"))

    @app.post("/api/aufraeumen")
    def aufraeumen():
        if welt is None:
            raise HTTPException(501, "echter Detektor noch nicht angebunden")
        with lock:
            objekte = welt.detector.erkennen()
            return antwort(dume.starten(aufraeum_task(objekte, ABLAGE, PARKPOSE, dume.cfg), "Aufräumen"))

    @app.post("/api/halten")
    def halten(h: Halten):
        with lock:
            return antwort(dume.starten(halte_task(Pose(h.x, h.y, h.z), h.breite_mm), "Halten"))

    @app.post("/api/quittieren")
    def quittieren():
        with lock:
            return antwort(dume.quittieren())

    @app.post("/api/zustimmtaster/{an}")
    def zustimmtaster(an: bool):
        with lock:
            dume.zustimmtaster = an
            return dume.status()

    # ----- nur Simulation: Fehler einspielen --------------------------------
    @app.post("/api/sim/{was}")
    def sim(was: str, wert: float | None = None):
        if welt is None:
            raise HTTPException(404, "keine Simulation")
        with lock:
            match was:
                case "not_aus": dume.not_aus = not dume.not_aus
                case "strom": dume.strom_ok = not dume.strom_ok
                case "pi_absturz": welt.robot.letzter_herzschlag -= 10
                case "kamera": welt.kamera.ausgefallen = not welt.kamera.ausgefallen
                case "lidar": welt.lidar.ausgefallen = not welt.lidar.ausgefallen
                case "person": welt.lidar.person_m = wert
                case "fehlgriff": welt.gripper.fehlgriffe += 1
                case "teil_faellt": welt.gripper.verliert_teil = True
                case "kollision": welt.robot.kollision_bei_naechster_fahrt = True
                case "lichtbogen": welt.welder.zuendet_nicht = True
                case _: raise HTTPException(404, "unbekannt")
            return dume.status()

    return app
