"""Simulierter Roboter mit Fehler-Injektion – zum Testen ohne Hardware."""
from __future__ import annotations

import math
import time

from ..core.fallbacks import Fault
from ..core.types import OK, Pose, StepResult
from .base import RobotInterface


class SimRobot(RobotInterface):
    REICHWEITE_MM = 1400.0   # Fairino FR10 laut Datenblatt ca. 1400 mm – prüfen

    def __init__(self, echtzeit: bool = False, watchdog_timeout_s: float = 0.5):
        self.watchdog_timeout = watchdog_timeout_s
        self._pose = Pose(400, 0, 400)
        self.echtzeit = echtzeit
        self.tcp = (0.0, 0.0, 0.0)
        self.masse = 0.0
        self.letzter_herzschlag = time.monotonic()
        self.weg_mm = 0.0
        # Fehler-Injektion
        self.kollision_bei_naechster_fahrt = False

    def connect(self) -> None:
        pass

    def move(self, ziel: Pose, speed_mm_s: float, linear: bool) -> StepResult:
        if math.hypot(ziel.x, ziel.y) > self.REICHWEITE_MM:
            return StepResult(False, {"grund": "außer Reichweite"})
        if self.kollision_bei_naechster_fahrt:
            self.kollision_bei_naechster_fahrt = False
            return StepResult(False, {"fault": Fault.KOLLISION})
        d = math.dist((self._pose.x, self._pose.y, self._pose.z), (ziel.x, ziel.y, ziel.z))
        if self.echtzeit and speed_mm_s > 0:
            time.sleep(d / speed_mm_s)
        self.weg_mm += d
        self._pose = ziel
        return OK

    def stop(self) -> None:
        pass

    def retract(self, mm: float) -> None:
        self._pose = self._pose.oben(mm)

    def pose(self) -> Pose:
        return self._pose

    def set_tool(self, tcp, masse_kg) -> None:
        self.tcp, self.masse = tcp, masse_kg

    def heartbeat(self) -> None:
        self.letzter_herzschlag = time.monotonic()

    def watchdog_ausgeloest(self) -> bool:
        return (time.monotonic() - self.letzter_herzschlag) > self.watchdog_timeout
