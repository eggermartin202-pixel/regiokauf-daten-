"""Sicherheits-Überwacher (Schicht 3 – Software auf dem Pi).

WICHTIG: Diese Logik ist ZUSATZSCHUTZ. Not-Aus, Schütz vor dem Schweißgerät,
Kollisionserkennung und Watchdog in der Robotersteuerung müssen auch dann
wirken, wenn dieser Code abgestürzt ist (Schichten 0–2, siehe README).

`evaluate` ist eine reine Funktion: gleiche Eingaben → gleiche Entscheidung.
Dadurch ist sie vollständig testbar.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from .modes import RULES, BeiNaehe, Mode, ToolKind


class Stufe(str, Enum):
    FREI = "frei"
    LANGSAM = "langsam"
    SCHLEICH = "schleich"
    STOPP = "stopp"
    NOTHALT = "nothalt"


@dataclass(frozen=True)
class SafetyInputs:
    not_aus: bool = False                 # Pilztaster gedrückt
    strom_ok: bool = True
    herzschlag_ok: bool = True            # Watchdog Pi → Steuerung
    werkzeug: ToolKind = ToolKind.KEIN    # vom Kodierstift am Wechsler erkannt
    lidar_ok: bool = True
    person_abstand_m: float | None = None # None = niemand gesehen
    zustimmtaster: bool = False


@dataclass(frozen=True)
class SafetyDecision:
    stufe: Stufe
    max_speed: float                      # mm/s, 0 = keine Bewegung
    lichtbogen_erlaubt: bool
    schuetz_ein: bool                     # Schweißgerät bekommt Strom
    gruende: tuple[str, ...] = field(default_factory=tuple)

    @property
    def bewegung_erlaubt(self) -> bool:
        return self.max_speed > 0


class SafetySupervisor:
    def __init__(self, speeds: dict[str, float], lidar: dict[str, float]):
        self.speeds = speeds
        self.lidar = lidar

    def evaluate(self, mode: Mode, s: SafetyInputs) -> SafetyDecision:
        rule = RULES[mode]
        gruende: list[str] = []

        # --- Schicht-0-Signale: hart, ohne Ausnahme --------------------------
        if s.not_aus:
            return SafetyDecision(Stufe.NOTHALT, 0, False, False, ("Not-Aus gedrückt",))
        if not s.strom_ok:
            return SafetyDecision(Stufe.NOTHALT, 0, False, False,
                                  ("Stromausfall – Bremsen und Greifer halten",))
        if not s.herzschlag_ok:
            return SafetyDecision(Stufe.STOPP, 0, False, False,
                                  ("Herzschlag vom Pi fehlt – Steuerung hat gestoppt",))

        # --- Werkzeug passt zum Modus? ---------------------------------------
        if s.werkzeug not in rule.werkzeuge:
            soll = ", ".join(sorted(w.value for w in rule.werkzeuge))
            return SafetyDecision(Stufe.STOPP, 0, False, False,
                                  (f"Falsches Werkzeug ({s.werkzeug.value}), nötig: {soll}",))

        if rule.braucht_zustimmtaster and not s.zustimmtaster:
            return SafetyDecision(Stufe.STOPP, 0, False, False, ("Zustimmtaster nicht gedrückt",))

        stufe = Stufe.FREI
        speed = self.speeds[rule.speed_klasse]

        # --- Mensch in der Nähe? ---------------------------------------------
        abstand = s.person_abstand_m
        if not s.lidar_ok:
            # Fallback: Lidar tot → so tun, als stünde jemand in der Warnzone.
            # (Mitte der Warnzone, nicht ihr Rand – sonst zählt "genau am Rand" als frei.)
            gruende.append("Lidar ausgefallen – Person in der Nähe angenommen")
            angenommen = (self.lidar["schutzzone"] + self.lidar["warnzone"]) / 2
            abstand = min(abstand if abstand is not None else 99.0, angenommen)

        if not rule.person_erlaubt:
            if not s.lidar_ok or (abstand is not None and abstand < self.lidar["schweiss_sperrzone"]):
                gruende.append("Person in der Schweiß-Sperrzone")
                return SafetyDecision(Stufe.STOPP, 0, False, False, tuple(gruende))
        elif abstand is not None and rule.bei_schutzzone is not BeiNaehe.EGAL:
            if abstand < self.lidar["schutzzone"]:
                if rule.bei_schutzzone is BeiNaehe.STOPP:
                    gruende.append(f"Person in Schutzzone ({abstand:.1f} m)")
                    return SafetyDecision(Stufe.STOPP, 0, False, False, tuple(gruende))
                stufe, speed = Stufe.SCHLEICH, min(speed, self.speeds["schleich"])
                gruende.append(f"Person am Arm ({abstand:.1f} m) – Schleichfahrt")
            elif abstand < self.lidar["warnzone"]:
                stufe, speed = Stufe.LANGSAM, min(speed, self.speeds["kollaborativ"])
                gruende.append(f"Person in Warnzone ({abstand:.1f} m)")

        schuetz = rule.schweissgeraet_erlaubt and s.werkzeug is ToolKind.BRENNER
        return SafetyDecision(
            stufe=stufe,
            max_speed=speed,
            lichtbogen_erlaubt=schuetz and stufe is Stufe.FREI,
            schuetz_ein=schuetz,
            gruende=tuple(gruende),
        )
