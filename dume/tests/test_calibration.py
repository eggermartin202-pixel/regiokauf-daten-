import pytest

from dume.vision.calibration import Intrinsik, pixel_zu_roboter

K = Intrinsik(fx=600, fy=600, cx=320, cy=240)

# Kamera 1200 mm über dem Tisch, schaut senkrecht nach unten, steht über (500, 0).
# Kamera-z zeigt nach unten (= -z Roboter), Kamera-y = -y Roboter.
T = [
    [1, 0, 0, 500],
    [0, -1, 0, 0],
    [0, 0, -1, 1200],
    [0, 0, 0, 1],
]


def test_bildmitte_mit_tiefe():
    assert pixel_zu_roboter(320, 240, 1200, K, T) == pytest.approx((500, 0, 0))


def test_ohne_tiefe_tischebene():
    mit = pixel_zu_roboter(420, 140, 1200, K, T)
    ohne = pixel_zu_roboter(420, 140, 0, K, T, tisch_z_mm=0)
    assert ohne == pytest.approx(mit)
    assert mit == pytest.approx((700, 200, 0))
