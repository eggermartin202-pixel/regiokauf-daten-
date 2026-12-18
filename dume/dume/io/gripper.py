"""Greifer. Muss SELBSTHEMMEND sein (hält bei Stromausfall) – wird in config.py erzwungen."""
from __future__ import annotations

from abc import ABC, abstractmethod


class Gripper(ABC):
    @abstractmethod
    def schliessen(self) -> float:
        """Schließt mit begrenzter Kraft, gibt die gemessene Öffnungsbreite in mm zurück."""

    @abstractmethod
    def oeffnen(self) -> None: ...

    @abstractmethod
    def breite(self) -> float: ...


class SimGripper(Gripper):
    def __init__(self, hub_mm: float = 80.0):
        self.hub = hub_mm
        self._breite = hub_mm
        self.objekt_breite: float | None = None   # was gerade zwischen den Backen liegt
        self.fehlgriffe = 0                       # Fehler-Injektion: so viele Griffe gehen daneben
        self.verliert_teil = False                # Fehler-Injektion

    def schliessen(self) -> float:
        if self.fehlgriffe > 0:
            self.fehlgriffe -= 1
            self._breite = 0.0                    # zu: nichts gegriffen
        else:
            self._breite = self.objekt_breite if self.objekt_breite is not None else 0.0
        return self._breite

    def oeffnen(self) -> None:
        self._breite = self.hub

    def breite(self) -> float:
        if self.verliert_teil:
            self.verliert_teil = False
            self._breite = 0.0
        return self._breite
