"""Fehler → Reaktion. Jede Störung hat genau eine festgelegte Antwort."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Fault(str, Enum):
    NOT_AUS = "not_aus"
    STROMAUSFALL = "stromausfall"
    PI_HERZSCHLAG = "pi_herzschlag"
    NETZWERK = "netzwerk"
    KAMERA = "kamera"
    LIDAR = "lidar"
    GREIFEN = "greifen"
    TEIL_GEFALLEN = "teil_gefallen"
    KOLLISION = "kollision"
    LICHTBOGEN = "lichtbogen"
    OBJEKT_UNSICHER = "objekt_unsicher"
    ACHSE6 = "achse6"


class Aktion(str, Enum):
    NOTHALT = "nothalt"                    # Reset am Taster + Quittieren
    STOPP_QUITTIEREN = "stopp_quittieren"  # stehen bleiben, Mensch bestätigt
    RUECKZUG_QUITTIEREN = "rueckzug_quittieren"
    FERTIG_DANN_PARK = "fertig_dann_park"  # Schritt beenden, keine neuen Aufgaben
    LANGSAM = "langsam"
    WIEDERHOLEN = "wiederholen"
    HILFE = "hilfe"                        # Mensch muss eingreifen
    UEBERSPRINGEN = "ueberspringen"
    NICHT_STARTEN = "nicht_starten"


@dataclass(frozen=True)
class Reaktion:
    aktion: Aktion
    text: str
    lichtbogen_aus: bool = True
    foto: bool = False


REAKTIONEN: dict[Fault, Reaktion] = {
    Fault.NOT_AUS: Reaktion(Aktion.NOTHALT, "Not-Aus: Schütz trennt Schweißgerät, Roboter Stopp Kat. 1"),
    Fault.STROMAUSFALL: Reaktion(Aktion.NOTHALT, "Bremsen halten Achsen, selbsthemmender Greifer hält das Teil"),
    Fault.PI_HERZSCHLAG: Reaktion(Aktion.STOPP_QUITTIEREN, "Pi antwortet nicht – Steuerung stoppt selbst (Watchdog)"),
    Fault.NETZWERK: Reaktion(Aktion.STOPP_QUITTIEREN, "Verbindung Pi ↔ Roboter weg – Watchdog stoppt"),
    Fault.KAMERA: Reaktion(Aktion.FERTIG_DANN_PARK, "Kamera weg – laufender Schritt wird beendet, dann Parkposition",
                           lichtbogen_aus=False),
    Fault.LIDAR: Reaktion(Aktion.LANGSAM, "Lidar weg – Person angenommen: nur langsam, kein Schweißen"),
    Fault.GREIFEN: Reaktion(Aktion.WIEDERHOLEN, "Griff daneben – neuer Versuch aus anderem Winkel"),
    Fault.TEIL_GEFALLEN: Reaktion(Aktion.STOPP_QUITTIEREN, "Teil verloren – Stopp, Foto, Meldung", foto=True),
    Fault.KOLLISION: Reaktion(Aktion.RUECKZUG_QUITTIEREN, "Kollision – Stopp, 20 mm zurück, warten", foto=True),
    Fault.LICHTBOGEN: Reaktion(Aktion.STOPP_QUITTIEREN, "Lichtbogen zündet nicht/reißt ab – Taster aus, Stopp", foto=True),
    Fault.OBJEKT_UNSICHER: Reaktion(Aktion.UEBERSPRINGEN, "KI unsicher – Gegenstand wird nicht angefasst", foto=True),
    Fault.ACHSE6: Reaktion(Aktion.NICHT_STARTEN, "Naht würde Schlauchpaket aufwickeln – Bahn wird abgelehnt"),
}


def reaktion(fault: Fault) -> Reaktion:
    return REAKTIONEN[fault]
