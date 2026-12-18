import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dume.config import lade  # noqa: E402
from dume.system import baue_sim  # noqa: E402


@pytest.fixture
def cfg():
    return lade()


@pytest.fixture
def sim(cfg):
    dume, welt = baue_sim(cfg)
    return dume, welt


def laufen(dume, n=200):
    """n Takte; Herzschlag wie vom Watchdog-Thread."""
    for _ in range(n):
        dume.robot.heartbeat()
        dume.tick()
        if dume.zustand.value in ("bereit", "stopp", "nothalt", "wartet"):
            break
