"""Lidar zur Bereichsüberwachung (z. B. RPLidar C1/S2).

KEIN zertifiziertes Sicherheitsbauteil. Ersetzt weder Not-Aus noch Schutzzaun
oder Lichtvorhang – es ist eine zusätzliche Schicht.

Prinzip: Hintergrund-Scan der leeren Zelle speichern; alles, was davon abweicht
und groß genug ist (Beine ≈ 2 Cluster à 8–15 cm), gilt als Person.
"""
from __future__ import annotations

import time
from abc import ABC, abstractmethod


class Lidar(ABC):
    @abstractmethod
    def naechste_person_m(self) -> float | None:
        """Abstand der nächsten Person zum Roboterfuß, None = niemand."""

    @abstractmethod
    def ok(self) -> bool:
        """False, wenn keine frischen Scans kommen (Kabel, Motor, Staub)."""


class SimLidar(Lidar):
    MAX_ALTER_S = 0.5

    def __init__(self):
        self.person_m: float | None = None
        self.ausgefallen = False
        self._letzter_scan = time.monotonic()

    def naechste_person_m(self) -> float | None:
        if not self.ausgefallen:
            self._letzter_scan = time.monotonic()
        return self.person_m

    def ok(self) -> bool:
        return not self.ausgefallen and (time.monotonic() - self._letzter_scan) < self.MAX_ALTER_S
