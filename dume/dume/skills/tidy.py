"""Skill Aufräumen: bekannte Gegenstände an feste Plätze (Schattenbrett)."""
from __future__ import annotations

from dataclasses import replace
from typing import Generator

from ..config import Config
from ..core.fallbacks import Fault
from ..core.types import GripCheck, GripClose, GripOpen, Move, Notice, Pose, Step, StepResult, WaitConfirm
from ..vision.detector import Detection

ANHEBEN_MM = 100.0


def aufraeum_task(
    objekte: list[Detection],
    ablage: dict[str, Pose],
    park: Pose,
    cfg: Config,
) -> Generator[Step, StepResult, None]:
    for d in objekte:
        if d.konfidenz < cfg.ki_min_konfidenz:
            yield Notice(f"{d.klasse}? ({d.konfidenz:.0%}) – zu unsicher, nicht angefasst", Fault.OBJEKT_UNSICHER)
            continue
        ziel = ablage.get(d.klasse)
        if ziel is None:
            yield Notice(f"{d.klasse}: kein Ablageplatz definiert – liegen gelassen")
            continue

        gegriffen = False
        pose = d.greifpose
        for versuch in range(cfg.greif_max_versuche):
            vorzeichen = 1 if versuch % 2 else -1
            pose = replace(d.greifpose, rz=d.greifpose.rz + vorzeichen * versuch * cfg.greif_winkel_versatz)
            yield GripOpen()
            yield Move(pose.oben(ANHEBEN_MM), "normal", text=f"Zu {d.klasse}")
            yield Move(pose, "kollaborativ", linear=True, text="Absenken")
            r = yield GripClose(d.breite_mm)
            if r.ok:
                gegriffen = True
                break
            yield Notice(f"{d.klasse}: Griff {versuch + 1} daneben", Fault.GREIFEN)
            yield Move(pose.oben(ANHEBEN_MM), "kollaborativ", linear=True, text="Zurück")

        if not gegriffen:
            yield WaitConfirm(f"Hilfe: {d.klasse} lässt sich nicht greifen. Wegnehmen und bestätigen.")
            continue

        yield Move(pose.oben(ANHEBEN_MM), "kollaborativ", linear=True, text="Anheben")
        yield GripCheck(d.breite_mm)          # Teil noch da? sonst Stopp (TEIL_GEFALLEN)
        yield Move(ziel.oben(ANHEBEN_MM), "normal", text=f"{d.klasse} wegbringen")
        yield Move(ziel, "kollaborativ", linear=True, text="Ablegen")
        yield GripOpen()
        yield Notice(f"{d.klasse} abgelegt")
        yield Move(ziel.oben(ANHEBEN_MM), "kollaborativ", linear=True)

    yield Move(park, "normal", text="Parkposition")
