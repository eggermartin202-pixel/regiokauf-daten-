"""Schweißgerät-Anbindung.

Hardware (Schicht 0):
  * Das Schweißgerät hängt hinter einem SCHÜTZ, das im Not-Aus-Kreis liegt.
    Not-Aus → Schütz fällt ab, egal was der Pi macht.
  * Der Pi schaltet nur den Brennertaster – über Optokoppler/Relais, galvanisch
    getrennt (Zündimpulse und Schweißstrom haben auf dem Pi-GPIO nichts zu suchen).
  * "Lichtbogen steht" kommt als Rückmeldung (Stromrelais am Massekabel oder
    Signal vom Gerät) auf einen Eingang.
"""
from __future__ import annotations

from abc import ABC, abstractmethod


class Welder(ABC):
    @abstractmethod
    def schuetz(self, ein: bool) -> None: ...

    @abstractmethod
    def taster(self, ein: bool) -> None: ...

    @abstractmethod
    def lichtbogen_steht(self) -> bool: ...


class GpioWelder(Welder):
    """Raspberry Pi 5 über gpiozero. Pins in der Verdrahtung festlegen."""

    def __init__(self, pin_schuetz: int, pin_taster: int, pin_strom_rueckmeldung: int):
        from gpiozero import DigitalInputDevice, DigitalOutputDevice  # nur auf dem Pi
        self._schuetz = DigitalOutputDevice(pin_schuetz, initial_value=False)
        self._taster = DigitalOutputDevice(pin_taster, initial_value=False)
        self._strom = DigitalInputDevice(pin_strom_rueckmeldung)

    def schuetz(self, ein: bool) -> None:
        self._schuetz.value = ein
        if not ein:
            self._taster.off()

    def taster(self, ein: bool) -> None:
        self._taster.value = ein and bool(self._schuetz.value)

    def lichtbogen_steht(self) -> bool:
        return bool(self._strom.value)


class SimWelder(Welder):
    def __init__(self):
        self.schuetz_ein = False
        self.taster_ein = False
        self.zuendet_nicht = False   # Fehler-Injektion

    def schuetz(self, ein: bool) -> None:
        self.schuetz_ein = ein
        if not ein:
            self.taster_ein = False

    def taster(self, ein: bool) -> None:
        self.taster_ein = ein and self.schuetz_ein

    def lichtbogen_steht(self) -> bool:
        if self.zuendet_nicht:
            self.zuendet_nicht = False
            return False
        return self.taster_ein
