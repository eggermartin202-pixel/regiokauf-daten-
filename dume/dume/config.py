"""Lädt config/dume.toml in typisierte Objekte."""
from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from .core.modes import ToolKind

STANDARD_PFAD = Path(__file__).resolve().parent.parent / "config" / "dume.toml"


@dataclass(frozen=True)
class Werkzeug:
    name: str
    art: ToolKind
    tcp: tuple[float, float, float]
    masse_kg: float
    hub_mm: float = 0.0
    selbsthemmend: bool = False


@dataclass(frozen=True)
class Config:
    geschwindigkeit: dict[str, float]
    lidar: dict[str, float]
    watchdog: dict[str, float]
    ki_min_konfidenz: float
    greif_max_versuche: int
    greif_winkel_versatz: float
    achse6_grenze: float
    schweissen: dict[str, float]
    werkzeuge: dict[str, Werkzeug] = field(default_factory=dict)

    def speed(self, klasse: str) -> float:
        return float(self.geschwindigkeit[klasse])


def lade(pfad: Path | str = STANDARD_PFAD) -> Config:
    with open(pfad, "rb") as f:
        d = tomllib.load(f)

    werkzeuge = {}
    for name, w in d.get("werkzeug", {}).items():
        werkzeuge[name] = Werkzeug(
            name=name,
            art=ToolKind(w["art"]),
            tcp=tuple(w["tcp"]),
            masse_kg=float(w["masse_kg"]),
            hub_mm=float(w.get("hub_mm", 0)),
            selbsthemmend=bool(w.get("selbsthemmend", False)),
        )
        if werkzeuge[name].art is ToolKind.GREIFER and not werkzeuge[name].selbsthemmend:
            raise ValueError(
                f"Greifer '{name}' ist nicht selbsthemmend: bei Stromausfall fällt das Teil. "
                "Anderen Greifer wählen."
            )

    return Config(
        geschwindigkeit=d["geschwindigkeit"],
        lidar=d["lidar"],
        watchdog=d["watchdog"],
        ki_min_konfidenz=float(d["ki"]["min_konfidenz"]),
        greif_max_versuche=int(d["greifen"]["max_versuche"]),
        greif_winkel_versatz=float(d["greifen"]["winkel_versatz_grad"]),
        achse6_grenze=float(d["schlauchpaket"]["achse6_grenze_grad"]),
        schweissen=d["schweissen"],
        werkzeuge=werkzeuge,
    )
