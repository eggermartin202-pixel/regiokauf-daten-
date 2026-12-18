"""Kameras: Übersicht (fest, schaut auf die Zelle) und Arm (am Handgelenk, Tiefensensor).

Empfehlung:
  * Übersicht: Tiefenkamera (Stereo, z. B. RealSense D435/D455 oder Orbbec) –
    ein Strich im 2D-Bild hat sonst keine Höhe.
  * Arm: Nahbereichs-Stereo (z. B. RealSense D405) für die Nahtvermessung.
    Ein ToF-Modul (z. B. Arducam ToF für den Pi) reicht zum Greifen, ist aber für
    Schweißnähte zu grob. Während des Lichtbogens ist JEDE Kamera blind –
    deshalb: erst scannen, dann schweißen, Kamera dabei abgedeckt.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class Frame:
    breite: int
    hoehe: int
    rgb: bytes | None = None
    tiefe_mm: list[list[float]] | None = None   # gleiche Auflösung wie rgb, 0 = ungültig


class Camera(ABC):
    @abstractmethod
    def aufnehmen(self) -> Frame: ...

    @abstractmethod
    def ok(self) -> bool: ...


class SimCamera(Camera):
    def __init__(self, breite: int = 640, hoehe: int = 480, tisch_tiefe_mm: float = 1200.0):
        self.breite, self.hoehe = breite, hoehe
        self.tisch_tiefe = tisch_tiefe_mm
        self.ausgefallen = False

    def aufnehmen(self) -> Frame:
        if self.ausgefallen:
            raise IOError("Kamera liefert keine Bilder")
        tiefe = [[self.tisch_tiefe] * self.breite for _ in range(self.hoehe)]
        return Frame(self.breite, self.hoehe, None, tiefe)

    def ok(self) -> bool:
        return not self.ausgefallen
