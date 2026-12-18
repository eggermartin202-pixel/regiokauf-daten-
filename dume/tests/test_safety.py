import pytest

from dume.core.modes import Mode, ToolKind
from dume.core.safety import SafetyInputs, SafetySupervisor, Stufe


@pytest.fixture
def sup(cfg):
    return SafetySupervisor(cfg.geschwindigkeit, cfg.lidar)


BRENNER = SafetyInputs(werkzeug=ToolKind.BRENNER)
GREIFER = SafetyInputs(werkzeug=ToolKind.GREIFER)


def mit(base, **kw):
    return SafetyInputs(**{**base.__dict__, **kw})


def test_schweissen_frei_erlaubt_lichtbogen(sup):
    d = sup.evaluate(Mode.SCHWEISSEN, BRENNER)
    assert d.stufe is Stufe.FREI and d.lichtbogen_erlaubt and d.schuetz_ein


def test_not_aus_schlaegt_alles(sup):
    d = sup.evaluate(Mode.SCHWEISSEN, mit(BRENNER, not_aus=True))
    assert d.stufe is Stufe.NOTHALT and not d.bewegung_erlaubt and not d.schuetz_ein


def test_stromausfall_ist_nothalt(sup):
    assert sup.evaluate(Mode.AUFRAEUMEN, mit(GREIFER, strom_ok=False)).stufe is Stufe.NOTHALT


def test_herzschlag_fehlt_stoppt(sup):
    d = sup.evaluate(Mode.KOLLABORATIV, mit(GREIFER, herzschlag_ok=False))
    assert d.stufe is Stufe.STOPP and not d.bewegung_erlaubt


@pytest.mark.parametrize("abstand", [0.5, 1.5, 2.4])
def test_person_in_sperrzone_beim_schweissen(sup, abstand):
    d = sup.evaluate(Mode.SCHWEISSEN, mit(BRENNER, person_abstand_m=abstand))
    assert d.stufe is Stufe.STOPP and not d.lichtbogen_erlaubt


def test_person_weit_weg_beim_schweissen_ok(sup):
    assert sup.evaluate(Mode.SCHWEISSEN, mit(BRENNER, person_abstand_m=3.0)).lichtbogen_erlaubt


def test_lidar_tot_kein_schweissen(sup):
    d = sup.evaluate(Mode.SCHWEISSEN, mit(BRENNER, lidar_ok=False))
    assert d.stufe is Stufe.STOPP and not d.lichtbogen_erlaubt


def test_lidar_tot_aufraeumen_nur_langsam(sup, cfg):
    d = sup.evaluate(Mode.AUFRAEUMEN, mit(GREIFER, lidar_ok=False))
    assert d.stufe is Stufe.LANGSAM and d.max_speed == cfg.speed("kollaborativ")


def test_falsches_werkzeug_stoppt(sup):
    assert sup.evaluate(Mode.SCHWEISSEN, GREIFER).stufe is Stufe.STOPP
    assert sup.evaluate(Mode.KOLLABORATIV, BRENNER).stufe is Stufe.STOPP


def test_schweissgeraet_nie_im_kollaborativ(sup):
    d = sup.evaluate(Mode.KOLLABORATIV, GREIFER)
    assert not d.schuetz_ein and not d.lichtbogen_erlaubt


def test_kollaborativ_schleicht_statt_stopp(sup, cfg):
    d = sup.evaluate(Mode.KOLLABORATIV, mit(GREIFER, person_abstand_m=0.4))
    assert d.stufe is Stufe.SCHLEICH and d.max_speed == cfg.speed("schleich")


def test_aufraeumen_stoppt_in_schutzzone_und_bremst_in_warnzone(sup, cfg):
    assert sup.evaluate(Mode.AUFRAEUMEN, mit(GREIFER, person_abstand_m=0.8)).stufe is Stufe.STOPP
    d = sup.evaluate(Mode.AUFRAEUMEN, mit(GREIFER, person_abstand_m=1.5))
    assert d.stufe is Stufe.LANGSAM and d.max_speed == cfg.speed("kollaborativ")


def test_einrichten_braucht_zustimmtaster(sup, cfg):
    assert not sup.evaluate(Mode.EINRICHTEN, BRENNER).bewegung_erlaubt
    d = sup.evaluate(Mode.EINRICHTEN, mit(BRENNER, zustimmtaster=True, person_abstand_m=0.3))
    assert d.bewegung_erlaubt and d.max_speed == cfg.speed("einrichten") and not d.schuetz_ein
