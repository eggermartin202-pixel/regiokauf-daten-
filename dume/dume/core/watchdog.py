"""Herzschlag Pi → Robotersteuerung.

Der Herzschlag wird NUR gesendet, solange die Hauptschleife lebt. Hängt die
Schleife (Python blockiert, Pi überhitzt, Absturz), bleibt der Herzschlag aus
und die ROBOTERSTEUERUNG stoppt von selbst. Der Pi kann den Roboter also immer
stoppen lassen – auch dann, wenn er selbst nicht mehr funktioniert.
"""
from __future__ import annotations

import threading
import time

from ..robot.base import RobotInterface


class Watchdog:
    def __init__(self, robot: RobotInterface, intervall_s: float, timeout_s: float):
        self.robot = robot
        self.intervall = intervall_s
        self.timeout = timeout_s
        self._letzte_schleife = time.monotonic()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def schleife_lebt(self) -> None:
        """Von der Hauptschleife in jedem Durchlauf aufrufen."""
        self._letzte_schleife = time.monotonic()

    def _lauf(self) -> None:
        while not self._stop.wait(self.intervall):
            if time.monotonic() - self._letzte_schleife < self.timeout:
                self.robot.heartbeat()
            # sonst: bewusst KEIN Herzschlag → Steuerung stoppt

    def start(self) -> None:
        self._thread = threading.Thread(target=self._lauf, name="watchdog", daemon=True)
        self._thread.start()

    def stopp(self) -> None:
        self._stop.set()
