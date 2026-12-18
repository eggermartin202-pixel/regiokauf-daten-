"""Zustandsautomat + Skills + Fallbacks im Zusammenspiel (komplett simuliert)."""
from conftest import laufen

from dume.core.controller import Zustand
from dume.core.fallbacks import Fault
from dume.core.modes import Mode
from dume.core.types import Pose
from dume.skills.hold import halte_task
from dume.skills.tidy import aufraeum_task
from dume.skills.weld import gesamtdrehung_grad, schweiss_task
from dume.system import ABLAGE, BEISPIEL_OBJEKTE
from dume.core.controller import PARKPOSE

NAHT = [(700, -100, 0), (700, 0, 0), (700, 100, 0)]


def schweiss_bereit(dume):
    dume.werkzeug_wechseln("brenner")
    dume.modus_setzen(Mode.SCHWEISSEN)


def bis_lichtbogen(dume):
    for _ in range(50):
        dume.robot.heartbeat(); dume.tick()
        if dume.lichtbogen:
            return
    raise AssertionError("Lichtbogen nie gezündet")


def faults(dume):
    return [e.fault for e in dume.ereignisse if e.fault]


# ---------------------------------------------------------------- Schweißen
def test_naht_komplett(sim, cfg):
    dume, welt = sim
    schweiss_bereit(dume)
    assert dume.starten(schweiss_task(NAHT, cfg), "Naht")
    laufen(dume)
    assert dume.zustand is Zustand.BEREIT and not dume.lichtbogen
    texte = [e.text for e in dume.ereignisse]
    assert "Lichtbogen an" in texte and "Lichtbogen aus" in texte


def test_naht_achse6_wird_abgelehnt(sim, cfg):
    dume, _ = sim
    schweiss_bereit(dume)
    spirale = [(700, 0, 0), (800, 0, 0), (800, 100, 0), (700, 100, 0), (700, 0, 0), (800, 0, 0)]
    assert gesamtdrehung_grad(spirale) > 180
    assert not dume.starten(schweiss_task(spirale, cfg), "Spirale")
    assert Fault.ACHSE6 in faults(dume) and dume.zustand is Zustand.BEREIT


def test_person_kommt_waehrend_schweissen(sim, cfg):
    dume, welt = sim
    schweiss_bereit(dume)
    dume.starten(schweiss_task(NAHT, cfg), "Naht")
    bis_lichtbogen(dume)
    welt.lidar.person_m = 1.8
    dume.robot.heartbeat(); dume.tick()
    assert dume.zustand is Zustand.STOPP and not dume.lichtbogen and not welt.welder.taster_ein
    welt.lidar.person_m = None
    laufen(dume, 5)
    assert dume.zustand is Zustand.STOPP          # kein automatischer Wiederanlauf beim Schweißen


def test_lichtbogen_zuendet_nicht(sim, cfg):
    dume, welt = sim
    schweiss_bereit(dume)
    welt.welder.zuendet_nicht = True
    dume.starten(schweiss_task(NAHT, cfg), "Naht")
    laufen(dume)
    assert dume.zustand is Zustand.STOPP and Fault.LICHTBOGEN in faults(dume)


def test_kamera_faellt_mitten_in_naht_aus_naht_wird_fertig(sim, cfg):
    dume, welt = sim
    schweiss_bereit(dume)
    dume.starten(schweiss_task(NAHT, cfg), "Naht")
    bis_lichtbogen(dume)
    welt.kamera.ausgefallen = True
    laufen(dume)
    texte = [e.text for e in dume.ereignisse]
    assert "Lichtbogen aus" in texte                      # Naht zu Ende geschweißt
    assert dume.robot.pose() == PARKPOSE                  # danach geparkt
    assert not dume.starten(schweiss_task(NAHT, cfg), "Noch eine")


def test_falsches_werkzeug_kein_start(sim, cfg):
    dume, _ = sim
    dume.werkzeug_wechseln("greifer")
    dume.modus_setzen(Mode.SCHWEISSEN)
    assert not dume.starten(schweiss_task(NAHT, cfg), "Naht")


# ---------------------------------------------------------------- Nothalt / Watchdog
def test_not_aus_und_reset(sim, cfg):
    dume, welt = sim
    schweiss_bereit(dume)
    dume.starten(schweiss_task(NAHT, cfg), "Naht")
    bis_lichtbogen(dume)
    dume.not_aus = True
    dume.robot.heartbeat(); dume.tick()
    assert dume.zustand is Zustand.NOTHALT and not welt.welder.schuetz_ein
    assert not dume.quittieren()                 # Taster noch gedrückt
    dume.not_aus = False
    dume.robot.heartbeat(); dume.tick()
    assert dume.quittieren() and dume.zustand is Zustand.BEREIT


def test_pi_herzschlag_fehlt(sim):
    dume, welt = sim
    welt.robot.letzter_herzschlag -= 10          # Pi hat 10 s nichts gesendet
    dume.tick()
    assert dume.zustand is Zustand.STOPP and Fault.PI_HERZSCHLAG in faults(dume)
    assert not dume.quittieren()
    dume.robot.heartbeat()
    assert dume.quittieren()


def test_kollision_rueckzug(sim, cfg):
    dume, welt = sim
    schweiss_bereit(dume)
    welt.robot.kollision_bei_naechster_fahrt = True
    dume.starten(schweiss_task(NAHT, cfg), "Naht")
    laufen(dume)
    assert dume.zustand is Zustand.STOPP and Fault.KOLLISION in faults(dume)


# ---------------------------------------------------------------- Aufräumen
def aufraeumen(dume, cfg):
    dume.werkzeug_wechseln("greifer")
    dume.modus_setzen(Mode.AUFRAEUMEN)
    return dume.starten(aufraeum_task(BEISPIEL_OBJEKTE, ABLAGE, PARKPOSE, cfg), "Aufräumen")


def test_aufraeumen_ueberspringt_unsicheres(sim, cfg):
    dume, _ = sim
    assert aufraeumen(dume, cfg)
    laufen(dume, 500)
    assert dume.zustand is Zustand.BEREIT
    assert Fault.OBJEKT_UNSICHER in faults(dume)
    assert dume.robot.pose() == PARKPOSE


def test_aufraeumen_wiederholt_griff(sim, cfg):
    dume, welt = sim
    welt.gripper.fehlgriffe = 2
    aufraeumen(dume, cfg)
    laufen(dume, 500)
    assert faults(dume).count(Fault.GREIFEN) == 2 and dume.zustand is Zustand.BEREIT


def test_aufraeumen_ruft_hilfe(sim, cfg):
    dume, welt = sim
    welt.gripper.fehlgriffe = 3
    aufraeumen(dume, cfg)
    laufen(dume, 500)
    assert dume.zustand is Zustand.WARTET and "Hilfe" in dume.warte_text
    dume.quittieren()
    laufen(dume, 500)
    assert dume.zustand is Zustand.BEREIT


def test_teil_faellt_runter(sim, cfg):
    dume, welt = sim
    aufraeumen(dume, cfg)
    for _ in range(4):                     # bis nach dem Greifen
        dume.robot.heartbeat(); dume.tick()
    welt.gripper.verliert_teil = True
    laufen(dume, 500)
    assert dume.zustand is Zustand.STOPP and Fault.TEIL_GEFALLEN in faults(dume)


def test_aufraeumen_pausiert_und_laeuft_weiter(sim, cfg):
    dume, welt = sim
    aufraeumen(dume, cfg)
    dume.robot.heartbeat(); dume.tick()
    welt.lidar.person_m = 0.6
    dume.robot.heartbeat(); dume.tick()
    assert dume.zustand is Zustand.PAUSE
    welt.lidar.person_m = None
    laufen(dume, 500)
    assert dume.zustand is Zustand.BEREIT


# ---------------------------------------------------------------- Halten
def test_halten_bis_bestaetigt_und_stromausfall_haelt(sim):
    dume, welt = sim
    dume.werkzeug_wechseln("greifer")
    dume.modus_setzen(Mode.KOLLABORATIV)
    welt.lidar.person_m = 0.5                       # Mensch steht direkt daneben – erlaubt
    assert dume.starten(halte_task(Pose(600, 0, 200), 30.0), "Halten")
    laufen(dume)
    assert dume.zustand is Zustand.WARTET and welt.gripper.breite() == 30.0
    dume.strom_ok = False
    dume.tick()
    assert dume.zustand is Zustand.NOTHALT
    assert welt.gripper.breite() == 30.0            # selbsthemmend: Teil bleibt gehalten


def test_modus_wechsel_nur_wenn_bereit(sim, cfg):
    dume, _ = sim
    aufraeumen(dume, cfg)
    assert not dume.modus_setzen(Mode.SCHWEISSEN)
    assert not dume.werkzeug_wechseln("brenner")


def test_einrichten_zustimmtaster_loslassen_ohne_quittieren(sim):
    from dume.core.types import Move
    dume, _ = sim
    dume.modus_setzen(Mode.EINRICHTEN)
    dume.zustimmtaster = True

    def jog():
        yield Move(Pose(500, 300, 300), "einrichten")
        yield Move(Pose(500, -300, 300), "einrichten")
    assert dume.starten(jog(), "Tippen")
    dume.zustimmtaster = False
    dume.robot.heartbeat(); dume.tick()
    assert dume.zustand is Zustand.BEREIT
