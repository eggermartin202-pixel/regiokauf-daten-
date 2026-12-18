"""Skill Schweißen: eingezeichnete Naht → Bahn mit Brennerstellung."""
from __future__ import annotations

import math
from typing import Generator

from ..config import Config
from ..core.fallbacks import Fault
from ..core.types import ArcOff, ArcOn, Move, Photo, Pose, Step, StepResult

Punkt = tuple[float, float, float]


class PlanungsFehler(Exception):
    def __init__(self, fault: Fault, text: str):
        super().__init__(text)
        self.fault = fault


def gesamtdrehung_grad(punkte: list[Punkt]) -> float:
    """Summe der Richtungsänderungen entlang der Naht = Drehung von Achse 6."""
    richtungen = [
        math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        for a, b in zip(punkte, punkte[1:])
        if math.dist(a[:2], b[:2]) > 1e-6
    ]
    summe = 0.0
    for r1, r2 in zip(richtungen, richtungen[1:]):
        d = (r2 - r1 + 180) % 360 - 180
        summe += d
    return abs(summe)


def plane_naht(punkte: list[Punkt], cfg: Config) -> list[Pose]:
    if len(punkte) < 2:
        raise PlanungsFehler(Fault.ACHSE6, "Naht braucht mindestens zwei Punkte")
    drehung = gesamtdrehung_grad(punkte)
    if drehung > cfg.achse6_grenze:
        raise PlanungsFehler(
            Fault.ACHSE6,
            f"Naht dreht den Brenner um {drehung:.0f}° (> {cfg.achse6_grenze:.0f}°) – "
            "Schlauchpaket würde sich aufwickeln. Naht teilen.",
        )

    s = cfg.schweissen
    # Vereinfachte Brennerstellung: um den Anstellwinkel aus der Senkrechten gekippt,
    # um den Stechwinkel in Fahrtrichtung geneigt, Drehung = Fahrtrichtung.
    # Für echte 3D-Nähte muss die Flächennormale aus dem Tiefenbild kommen.
    rx = 180.0 - (90.0 - s["anstellwinkel_grad"])
    posen = []
    for i, p in enumerate(punkte):
        a, b = (punkte[i], punkte[i + 1]) if i + 1 < len(punkte) else (punkte[i - 1], punkte[i])
        rz = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        posen.append(Pose(p[0], p[1], p[2] + s["stickout_mm"], rx, s["stechwinkel_grad"], rz))
    return posen


def schweiss_task(punkte: list[Punkt], cfg: Config) -> Generator[Step, StepResult, None]:
    bahn = plane_naht(punkte, cfg)          # wirft VOR dem ersten Schritt
    hoch = cfg.schweissen["anfahrhoehe_mm"]

    # 1. Scannen: Armkamera fährt die Naht ab, Bahn wird feinkorrigiert (Kamera sieht
    #    nur jetzt etwas – während des Lichtbogens ist sie geblendet und abgedeckt).
    yield Move(bahn[0].oben(hoch), "normal", text="Anfahren")
    for p in bahn[1:]:
        yield Move(p.oben(hoch), "kollaborativ", linear=True, text="Scannen")
    yield Photo("naht_vorher")
    # TODO: hier Korrektur aus dem Tiefenbild der Armkamera auf `bahn` anwenden
    # 2. Schweißen
    yield Move(bahn[0].oben(hoch), "normal", text="Zum Nahtanfang")
    yield Move(bahn[0], "kollaborativ", linear=True, text="Ansetzen")
    yield ArcOn()
    for p in bahn[1:]:
        yield Move(p, "schweissen", linear=True, text="Schweißen")
    yield ArcOff()
    yield Move(bahn[-1].oben(hoch), "normal", linear=True, text="Abheben")
    yield Photo("naht_nachher")
