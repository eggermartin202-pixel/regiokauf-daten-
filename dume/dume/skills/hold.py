"""Skill Halten: Teil an einer Stelle festhalten, bis der Mensch "loslassen" bestätigt."""
from __future__ import annotations

from typing import Generator

from ..core.types import GripClose, GripOpen, Move, Pose, Step, StepResult, WaitConfirm


def halte_task(pose: Pose, breite_mm: float) -> Generator[Step, StepResult, None]:
    yield GripOpen()
    yield Move(pose.oben(80), "kollaborativ", text="Zur Halteposition")
    yield Move(pose, "kollaborativ", linear=True)

    r = yield GripClose(breite_mm)
    while not r.ok:
        yield GripOpen()
        yield WaitConfirm("Teil nicht gefasst – zwischen die Backen legen und bestätigen")
        r = yield GripClose(breite_mm)

    yield WaitConfirm("Dum-E hält. Bestätigen = loslassen")
    yield GripOpen()
    yield Move(pose.oben(80), "kollaborativ", linear=True, text="Wegfahren")
