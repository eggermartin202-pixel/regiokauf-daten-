"""Objekterkennung (Werkzeuge zum Aufräumen, Nahtkanten).

Auf dem Pi läuft das Modell auf dem AI HAT+ 2 (Hailo). Vorgehen:
  1. Eigene Fotos deiner 20–30 Werkzeuge auf DEINEM Tisch machen und labeln.
  2. YOLO (Erkennung oder Segmentierung) am PC trainieren.
  3. Mit dem Hailo Dataflow Compiler in ein .hef kompilieren.
  4. HailoDetector unten ausfüllen (HailoRT-Python-API / picamera2-Beispiele des Herstellers).
Alles unter ki.min_konfidenz wird NICHT angefasst (Fallback OBJEKT_UNSICHER).
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from ..core.types import Pose


@dataclass(frozen=True)
class Detection:
    klasse: str
    konfidenz: float
    greifpose: Pose
    breite_mm: float          # erwartete Greiferöffnung beim Fassen


class Detector(ABC):
    @abstractmethod
    def erkennen(self) -> list[Detection]: ...


class SimDetector(Detector):
    def __init__(self, objekte: list[Detection] | None = None):
        self.objekte = list(objekte or [])

    def erkennen(self) -> list[Detection]:
        return list(self.objekte)


class HailoDetector(Detector):
    def __init__(self, hef_pfad: str):
        self.hef_pfad = hef_pfad

    def erkennen(self) -> list[Detection]:
        raise NotImplementedError("HailoRT-Anbindung fehlt noch – siehe Modulkopf")
