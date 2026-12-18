"""Betriebsmodi und ihre festen Regeln.

Jeder Modus legt fest, welches Werkzeug montiert sein MUSS, ob das Schweißgerät
überhaupt Strom bekommen darf und wie auf einen Menschen in der Nähe reagiert wird.
Diese Tabelle ist die einzige Quelle der Wahrheit dafür.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Mode(str, Enum):
    PARK = "park"
    EINRICHTEN = "einrichten"
    SCHWEISSEN = "schweissen"
    KOLLABORATIV = "kollaborativ"   # Halten / Anreichen
    AUFRAEUMEN = "aufraeumen"


class ToolKind(str, Enum):
    KEIN = "kein"
    BRENNER = "brenner"
    GREIFER = "greifer"


class BeiNaehe(str, Enum):
    """Reaktion, wenn eine Person in die Schutzzone kommt."""
    STOPP = "stopp"
    SCHLEICH = "schleich"
    EGAL = "egal"          # nur Einrichten: der Mensch IST der Bediener (Zustimmtaster)


@dataclass(frozen=True)
class ModeRule:
    werkzeuge: frozenset[ToolKind]
    schweissgeraet_erlaubt: bool
    person_erlaubt: bool
    bei_schutzzone: BeiNaehe
    speed_klasse: str
    braucht_zustimmtaster: bool = False
    braucht_kamera: bool = False
    auto_wiederanlauf: bool = True   # nach Personen-Stopp selbst weiterfahren?


RULES: dict[Mode, ModeRule] = {
    Mode.PARK: ModeRule(
        werkzeuge=frozenset(ToolKind),
        schweissgeraet_erlaubt=False,
        person_erlaubt=True,
        bei_schutzzone=BeiNaehe.STOPP,
        speed_klasse="kollaborativ",
    ),
    Mode.EINRICHTEN: ModeRule(
        werkzeuge=frozenset(ToolKind),
        schweissgeraet_erlaubt=False,
        person_erlaubt=True,
        bei_schutzzone=BeiNaehe.EGAL,
        speed_klasse="einrichten",
        braucht_zustimmtaster=True,
        auto_wiederanlauf=False,
    ),
    Mode.SCHWEISSEN: ModeRule(
        werkzeuge=frozenset({ToolKind.BRENNER}),
        schweissgeraet_erlaubt=True,
        person_erlaubt=False,
        bei_schutzzone=BeiNaehe.STOPP,
        speed_klasse="normal",
        braucht_kamera=True,
        auto_wiederanlauf=False,       # abgebrochene Naht: Mensch muss entscheiden
    ),
    Mode.KOLLABORATIV: ModeRule(
        werkzeuge=frozenset({ToolKind.GREIFER}),
        schweissgeraet_erlaubt=False,
        person_erlaubt=True,
        bei_schutzzone=BeiNaehe.SCHLEICH,
        speed_klasse="kollaborativ",
    ),
    Mode.AUFRAEUMEN: ModeRule(
        werkzeuge=frozenset({ToolKind.GREIFER}),
        schweissgeraet_erlaubt=False,
        person_erlaubt=True,
        bei_schutzzone=BeiNaehe.STOPP,
        speed_klasse="normal",
        braucht_kamera=True,
    ),
}
