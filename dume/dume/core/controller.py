"""Dum-E – zentrale Ablaufsteuerung (Zustandsautomat).

Zustände:
  BEREIT  – keine Aufgabe, Modus/Werkzeug dürfen gewechselt werden
  AKTIV   – Aufgabe läuft, ein Schritt pro tick()
  PAUSE   – Person zu nah; fährt selbst weiter, sobald frei (nur wo der Modus das erlaubt)
  WARTET  – Skill wartet auf Bestätigung durch den Menschen (Halten, Hilfe)
  STOPP   – Fehler; Aufgabe abgebrochen; Mensch muss quittieren
  NOTHALT – Not-Aus oder Stromausfall; Taster entriegeln + quittieren
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from enum import Enum
from typing import Generator

from ..config import Config
from ..io.gripper import Gripper
from ..io.welder import Welder
from ..robot.base import RobotInterface
from ..sensors.cameras import Camera
from ..sensors.lidar import Lidar
from ..skills.weld import PlanungsFehler
from .fallbacks import Aktion, Fault, reaktion
from .modes import RULES, Mode, ToolKind
from .safety import SafetyDecision, SafetyInputs, SafetySupervisor, Stufe
from .types import (OK, ArcOff, ArcOn, GripCheck, GripClose, GripOpen, Move, Notice, Photo, Pose, Step,
                    StepResult, WaitConfirm)

PARKPOSE = Pose(300, 0, 500)


class Zustand(str, Enum):
    BEREIT = "bereit"
    AKTIV = "aktiv"
    PAUSE = "pause"
    WARTET = "wartet"
    STOPP = "stopp"
    NOTHALT = "nothalt"


@dataclass
class Ereignis:
    zeit: float
    text: str
    fault: Fault | None = None


Task = Generator[Step, StepResult, None]


class DumE:
    def __init__(self, cfg: Config, robot: RobotInterface, welder: Welder, gripper: Gripper,
                 lidar: Lidar, kamera: Camera):
        self.cfg = cfg
        self.robot, self.welder, self.gripper = robot, welder, gripper
        self.lidar, self.kamera = lidar, kamera
        self.supervisor = SafetySupervisor(cfg.geschwindigkeit, cfg.lidar)

        self.modus = Mode.PARK
        self.werkzeug = ToolKind.KEIN
        self.zustand = Zustand.BEREIT
        self.task: Task | None = None
        self.task_name = ""
        self._schritt: Step | None = None
        self.lichtbogen = False
        self.eingeschraenkt = False          # Kamera weg: keine neuen Aufgaben
        self.warte_text = ""
        self.ereignisse: list[Ereignis] = []
        self.letzte: SafetyDecision | None = None

        # Hardware-Signale (auf dem Pi: Eingänge; in der Sim: von außen gesetzt)
        self.not_aus = False
        self.strom_ok = True
        self.zustimmtaster = False

    # ------------------------------------------------------------------ Hilfen
    def log(self, text: str, fault: Fault | None = None) -> None:
        self.ereignisse.append(Ereignis(time.time(), text, fault))
        del self.ereignisse[:-200]

    def eingaenge(self) -> SafetyInputs:
        lidar_ok = self.lidar.ok()
        return SafetyInputs(
            not_aus=self.not_aus,
            strom_ok=self.strom_ok,
            herzschlag_ok=not self.robot.watchdog_ausgeloest(),
            werkzeug=self.werkzeug,
            lidar_ok=lidar_ok,
            person_abstand_m=self.lidar.naechste_person_m() if lidar_ok else None,
            zustimmtaster=self.zustimmtaster,
        )

    def _abbrechen(self) -> None:
        if self.lichtbogen:
            self.welder.taster(False)
            self.lichtbogen = False
        self.robot.stop()
        if self.task is not None:
            self.task.close()
        self.task, self._schritt, self.task_name = None, None, ""

    # --------------------------------------------------------- Bedienung (UI)
    def modus_setzen(self, modus: Mode) -> bool:
        if self.zustand is not Zustand.BEREIT:
            self.log(f"Moduswechsel nur im Zustand BEREIT (jetzt {self.zustand.value})")
            return False
        self.modus = modus
        self.log(f"Modus: {modus.value}")
        return True

    def werkzeug_wechseln(self, name: str) -> bool:
        if self.zustand is not Zustand.BEREIT:
            self.log("Werkzeugwechsel nur im Zustand BEREIT")
            return False
        if name == "kein":
            self.werkzeug = ToolKind.KEIN
            self.robot.set_tool((0.0, 0.0, 0.0), 0.0)
        else:
            w = self.cfg.werkzeuge[name]
            self.robot.set_tool(w.tcp, w.masse_kg)
            self.werkzeug = w.art
        self.log(f"Werkzeug: {name}")
        return True

    def starten(self, task: Task, name: str) -> bool:
        if self.zustand is not Zustand.BEREIT:
            self.log("Start nur im Zustand BEREIT")
            return False
        if self.eingeschraenkt:
            self.log("Eingeschränkt (Kamera) – keine neuen Aufgaben", Fault.KAMERA)
            return False
        if RULES[self.modus].braucht_kamera and not self.kamera.ok():
            self.log("Modus braucht Kamera – Kamera nicht bereit", Fault.KAMERA)
            return False
        d = self.supervisor.evaluate(self.modus, self.eingaenge())
        if not d.bewegung_erlaubt:
            self.log("Start abgelehnt: " + "; ".join(d.gruende))
            return False
        try:
            self._schritt = next(task)        # Planung läuft hier – Fehler VOR der ersten Bewegung
        except PlanungsFehler as e:
            self.log(f"Bahn abgelehnt: {e}", e.fault)
            return False
        except StopIteration:
            return False
        self.task, self.task_name = task, name
        self.zustand = Zustand.AKTIV
        self.log(f"Start: {name}")
        return True

    def quittieren(self) -> bool:
        if self.zustand is Zustand.WARTET:
            self.zustand = Zustand.AKTIV
            self.log(f"Bestätigt: {self.warte_text}")
            self._weiter(OK)
            return True
        if self.zustand is Zustand.NOTHALT and (self.not_aus or not self.strom_ok):
            self.log("Quittieren nicht möglich: Not-Aus noch gedrückt bzw. kein Strom")
            return False
        if self.zustand in (Zustand.STOPP, Zustand.NOTHALT):
            d = self.supervisor.evaluate(self.modus, self.eingaenge())
            if d.stufe is Stufe.NOTHALT or "Herzschlag" in " ".join(d.gruende):
                self.log("Quittieren nicht möglich: " + "; ".join(d.gruende))
                return False
            self.zustand = Zustand.BEREIT
            self.log("Quittiert – bereit")
            return True
        return False

    # ---------------------------------------------------------- Fehlerbehandlung
    def fehler(self, fault: Fault, zusatz: str = "") -> None:
        r = reaktion(fault)
        self.log(f"{r.text}{' – ' + zusatz if zusatz else ''}", fault)
        if r.foto and self.kamera.ok():
            self.log("Foto gespeichert")
        if r.aktion is Aktion.NOTHALT:
            self._abbrechen()
            self.zustand = Zustand.NOTHALT
        elif r.aktion is Aktion.RUECKZUG_QUITTIEREN:
            self._abbrechen()
            self.robot.retract(20)
            self.zustand = Zustand.STOPP
        elif r.aktion in (Aktion.STOPP_QUITTIEREN, Aktion.NICHT_STARTEN):
            self._abbrechen()
            self.zustand = Zustand.STOPP
        elif r.aktion is Aktion.FERTIG_DANN_PARK:
            self.eingeschraenkt = True

    # ------------------------------------------------------------- Hauptschleife
    def tick(self) -> None:
        e = self.eingaenge()
        d = self.supervisor.evaluate(self.modus, e)
        self.letzte = d
        self.welder.schuetz(d.schuetz_ein)

        if d.stufe is Stufe.NOTHALT:
            if self.zustand is not Zustand.NOTHALT:
                self.fehler(Fault.NOT_AUS if self.not_aus else Fault.STROMAUSFALL)
            return

        if not e.herzschlag_ok:
            if self.zustand not in (Zustand.STOPP,):
                self.fehler(Fault.PI_HERZSCHLAG)
            return

        # Kamera-Überwachung (Fallback, keine Sicherheitsfunktion)
        if RULES[self.modus].braucht_kamera and not self.kamera.ok() and not self.eingeschraenkt:
            self.fehler(Fault.KAMERA)
        if self.kamera.ok() and self.eingeschraenkt and self.zustand is Zustand.BEREIT:
            self.eingeschraenkt = False
            self.log("Kamera wieder da – Einschränkung aufgehoben")

        if not d.bewegung_erlaubt:
            if self.zustand in (Zustand.AKTIV, Zustand.WARTET):
                if self.lichtbogen:
                    self.welder.taster(False)
                    self.lichtbogen = False
                    self.log("Lichtbogen aus (Sicherheit)")
                self.robot.stop()
                grund = "; ".join(d.gruende)
                if "Zustimmtaster" in grund:
                    # Zustimmtaster losgelassen = gewollter Halt, kein Fehler
                    self._abbrechen()
                    self.zustand = Zustand.BEREIT
                    self.log("Zustimmtaster losgelassen – Bewegung beendet")
                elif RULES[self.modus].auto_wiederanlauf and ("Person" in grund):
                    self.zustand = Zustand.PAUSE
                    self.log(f"Pause: {grund}")
                else:
                    self.log(f"Stopp: {grund}")
                    self._abbrechen()
                    self.zustand = Zustand.STOPP
            return

        if self.zustand is Zustand.PAUSE:
            self.zustand = Zustand.AKTIV
            self.log("Bereich frei – weiter")

        if self.zustand is Zustand.AKTIV and self._schritt is not None:
            self._ausfuehren(self._schritt, d)

    # ---------------------------------------------------------- Schrittausführung
    def _weiter(self, ergebnis: StepResult) -> None:
        if self.task is None:
            return
        try:
            # Kamera-Fallback: nach dem laufenden Schritt (nie mitten in der Naht) parken
            if self.eingeschraenkt and not self.lichtbogen and self.task_name != "Parken":
                self.task.close()
                self.task, self.task_name = self._park_task(), "Parken"
                self.log("Eingeschränkt – fahre in Parkposition", Fault.KAMERA)
                self._schritt = next(self.task)
            else:
                self._schritt = self.task.send(ergebnis)
        except StopIteration:
            self.log(f"Fertig: {self.task_name}")
            self.task, self._schritt, self.task_name = None, None, ""
            self.zustand = Zustand.BEREIT

    def _park_task(self) -> Task:
        yield Move(PARKPOSE, "kollaborativ", text="Parkposition")

    def _ausfuehren(self, s: Step, d: SafetyDecision) -> None:
        if isinstance(s, Move):
            speed = min(self.cfg.speed(s.speed_klasse), d.max_speed)
            r = self.robot.move(s.ziel, speed, s.linear)
            if not r.ok:
                if "fault" in r.info:
                    return self.fehler(r.info["fault"])
                self.log(f"Bewegung abgelehnt: {r.info.get('grund', '?')}")
                self._abbrechen()
                self.zustand = Zustand.STOPP
                return
            return self._weiter(OK)

        if isinstance(s, ArcOn):
            if not d.lichtbogen_erlaubt:
                self.log("Lichtbogen verweigert: " + ("; ".join(d.gruende) or "Modus/Werkzeug"))
                self._abbrechen()
                self.zustand = Zustand.STOPP
                return
            self.welder.taster(True)
            if not self.welder.lichtbogen_steht():
                self.welder.taster(False)
                return self.fehler(Fault.LICHTBOGEN)
            self.lichtbogen = True
            self.log("Lichtbogen an")
            return self._weiter(OK)

        if isinstance(s, ArcOff):
            self.welder.taster(False)
            self.lichtbogen = False
            self.log("Lichtbogen aus")
            return self._weiter(OK)

        if isinstance(s, GripOpen):
            self.gripper.oeffnen()
            return self._weiter(OK)

        if isinstance(s, GripClose):
            b = self.gripper.schliessen()
            ok = b > 0 and abs(b - s.erwartete_breite_mm) <= s.toleranz_mm
            return self._weiter(StepResult(ok, {"breite": b}))

        if isinstance(s, GripCheck):
            b = self.gripper.breite()
            if b <= 0 or abs(b - s.erwartete_breite_mm) > s.toleranz_mm:
                return self.fehler(Fault.TEIL_GEFALLEN)
            return self._weiter(OK)

        if isinstance(s, Photo):
            self.log(f"Foto: {s.label}" if self.kamera.ok() else f"Foto {s.label} fehlt (Kamera)")
            return self._weiter(OK)

        if isinstance(s, Notice):
            self.log(s.text, s.fault)
            return self._weiter(OK)

        if isinstance(s, WaitConfirm):
            self.warte_text = s.text
            self.zustand = Zustand.WARTET
            self.log(f"Warte: {s.text}")
            return

        raise TypeError(f"Unbekannter Schritt: {s!r}")

    # ------------------------------------------------------------------ Status
    def status(self) -> dict:
        d = self.letzte
        p = self.robot.pose()
        return {
            "zustand": self.zustand.value,
            "modus": self.modus.value,
            "werkzeug": self.werkzeug.value,
            "aufgabe": self.task_name,
            "warte_text": self.warte_text if self.zustand is Zustand.WARTET else "",
            "lichtbogen": self.lichtbogen,
            "eingeschraenkt": self.eingeschraenkt,
            "sicherheit": None if d is None else {
                "stufe": d.stufe.value, "max_speed": d.max_speed,
                "lichtbogen_erlaubt": d.lichtbogen_erlaubt, "schuetz": d.schuetz_ein,
                "gruende": list(d.gruende),
            },
            "pose": [p.x, p.y, p.z, p.rx, p.ry, p.rz],
            "ereignisse": [
                {"zeit": e.zeit, "text": e.text, "fault": e.fault.value if e.fault else None}
                for e in self.ereignisse[-50:]
            ],
        }
