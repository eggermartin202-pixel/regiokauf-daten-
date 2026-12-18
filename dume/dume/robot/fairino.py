"""Adapter für einen Fairino-Cobot (FR5/FR10) – NOCH NICHT IMPLEMENTIERT.

Absichtlich ein Gerüst: Die genauen Funktionsnamen des Fairino-Python-SDK
müssen gegen die Version geprüft werden, die mit dem Roboter geliefert wird
(Doku des Herstellers). Nicht raten – falsche Einheiten (m vs. mm, rad vs. Grad)
sind hier der klassische Fehler.

Checkliste für die Umsetzung:
  1. Verbindung per IP (Standard-IP der Steuerung aus dem Handbuch).
  2. Werkzeugkoordinaten + Last setzen (set_tool) – Masse MUSS stimmen.
  3. Linear- und Gelenkbewegung mit Geschwindigkeit in mm/s bzw. %.
  4. Fehler-/Kollisionsstatus auslesen und in StepResult(fault=...) übersetzen.
  5. Herzschlag: einen digitalen Ausgang des Pi auf einen DI der Steuerung legen
     und IN DER STEUERUNG eine Überwachung programmieren (Lua/Teach-Programm):
     kein Flankenwechsel für timeout_s → Stopp. Nur so stoppt der Roboter auch,
     wenn der Pi komplett hängt.
  6. Virtuelle Wände / Arbeitsraumgrenzen in der Steuerung einrichten.
"""
from __future__ import annotations

from ..core.types import Pose, StepResult
from .base import RobotInterface


class FairinoRobot(RobotInterface):
    def __init__(self, ip: str):
        self.ip = ip

    def _todo(self):
        raise NotImplementedError("Fairino-Adapter: siehe Checkliste im Modulkopf")

    def connect(self) -> None: self._todo()
    def move(self, ziel: Pose, speed_mm_s: float, linear: bool) -> StepResult: self._todo()
    def stop(self) -> None: self._todo()
    def retract(self, mm: float) -> None: self._todo()
    def pose(self) -> Pose: self._todo()
    def set_tool(self, tcp, masse_kg) -> None: self._todo()
    def heartbeat(self) -> None: self._todo()
    def watchdog_ausgeloest(self) -> bool: self._todo()
