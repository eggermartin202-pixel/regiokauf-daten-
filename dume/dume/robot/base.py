"""Schnittstelle zum Roboterarm. Der Pi plant, die Robotersteuerung regelt.

Eine echte Implementierung (z. B. Fairino) übersetzt diese Methoden in
SDK-Aufrufe über Ethernet. Bahnregelung und Kollisionserkennung bleiben IN der
Robotersteuerung – der Pi schickt nur Ziele.
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from ..core.types import Pose, StepResult


class RobotInterface(ABC):
    @abstractmethod
    def connect(self) -> None: ...

    @abstractmethod
    def move(self, ziel: Pose, speed_mm_s: float, linear: bool) -> StepResult:
        """Fährt zum Ziel. ok=False mit info['fault'] bei Kollision o. ä."""

    @abstractmethod
    def stop(self) -> None:
        """Sofortiger Stopp der Bewegung (Stopp Kat. 2, Bremsen bleiben offen)."""

    @abstractmethod
    def retract(self, mm: float) -> None:
        """Kurz entgegen der letzten Bewegung zurückfahren (nach Kollision)."""

    @abstractmethod
    def pose(self) -> Pose: ...

    @abstractmethod
    def set_tool(self, tcp: tuple[float, float, float], masse_kg: float) -> None:
        """TCP und Last in der Steuerung setzen – falsche Masse = falsche Kollisionserkennung."""

    @abstractmethod
    def heartbeat(self) -> None:
        """Herzschlag an die Steuerung (digitaler Eingang toggeln / Register schreiben)."""

    @abstractmethod
    def watchdog_ausgeloest(self) -> bool:
        """True, wenn die Steuerung wegen fehlendem Herzschlag selbst gestoppt hat."""
