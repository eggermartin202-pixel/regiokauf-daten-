"""Gemeinsame Datentypen: Posen und Schritte, die Skills an die Steuerung geben."""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Any


@dataclass(frozen=True)
class Pose:
    """Position in mm, Orientierung als Euler-Winkel in Grad (Roboter-Basis)."""
    x: float
    y: float
    z: float
    rx: float = 180.0
    ry: float = 0.0
    rz: float = 0.0

    def oben(self, dz: float) -> "Pose":
        return replace(self, z=self.z + dz)


# --- Schritte (Skills liefern sie, die Steuerung führt sie aus) ------------

@dataclass(frozen=True)
class Move:
    ziel: Pose
    speed_klasse: str = "normal"
    linear: bool = False
    text: str = ""


@dataclass(frozen=True)
class ArcOn:
    pass


@dataclass(frozen=True)
class ArcOff:
    pass


@dataclass(frozen=True)
class GripClose:
    erwartete_breite_mm: float
    toleranz_mm: float = 6.0


@dataclass(frozen=True)
class GripOpen:
    pass


@dataclass(frozen=True)
class GripCheck:
    """Prüft nach dem Anheben, ob das Teil noch im Greifer ist."""
    erwartete_breite_mm: float
    toleranz_mm: float = 6.0


@dataclass(frozen=True)
class Photo:
    label: str


@dataclass(frozen=True)
class WaitConfirm:
    text: str


@dataclass(frozen=True)
class Notice:
    text: str
    fault: Any = None        # optional: Fault für das Protokoll


Step = Move | ArcOn | ArcOff | GripClose | GripOpen | GripCheck | Photo | WaitConfirm | Notice


@dataclass(frozen=True)
class StepResult:
    ok: bool
    info: dict[str, Any] = field(default_factory=dict)


OK = StepResult(True)
