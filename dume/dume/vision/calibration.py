"""Pixel + Tiefe → Roboterkoordinaten.

Kalibrierung (einmalig, mit ChArUco-Board, z. B. OpenCV calibrateHandEye):
  * K  – Kamera-Intrinsik (fx, fy, cx, cy)
  * T  – 4×4-Transformation Kamera → Roboterbasis
Ohne gültige Tiefe wird der Sehstrahl mit der Tischebene geschnitten (Fallback
für flache Teile).
"""
from __future__ import annotations

from dataclasses import dataclass

Matrix4 = list[list[float]]


@dataclass(frozen=True)
class Intrinsik:
    fx: float
    fy: float
    cx: float
    cy: float


def _anwenden(T: Matrix4, p: tuple[float, float, float]) -> tuple[float, float, float]:
    x, y, z = p
    return tuple(T[i][0] * x + T[i][1] * y + T[i][2] * z + T[i][3] for i in range(3))  # type: ignore[return-value]


def pixel_zu_kamera(u: float, v: float, tiefe_mm: float, K: Intrinsik) -> tuple[float, float, float]:
    """Lochkamera-Modell: Pixel (u, v) mit Tiefe z → Punkt im Kamerasystem (mm)."""
    if tiefe_mm <= 0:
        raise ValueError("ungültige Tiefe")
    return ((u - K.cx) * tiefe_mm / K.fx, (v - K.cy) * tiefe_mm / K.fy, tiefe_mm)


def pixel_zu_roboter(u, v, tiefe_mm, K: Intrinsik, T: Matrix4, tisch_z_mm: float = 0.0):
    """Mit Tiefe, wenn vorhanden – sonst Schnitt Sehstrahl ∩ Tischebene z = tisch_z_mm."""
    if tiefe_mm and tiefe_mm > 0:
        return _anwenden(T, pixel_zu_kamera(u, v, tiefe_mm, K))

    # Fallback: Strahl vom Kamerazentrum durch das Pixel
    o = _anwenden(T, (0.0, 0.0, 0.0))
    p = _anwenden(T, pixel_zu_kamera(u, v, 1000.0, K))
    d = tuple(p[i] - o[i] for i in range(3))
    if abs(d[2]) < 1e-9:
        raise ValueError("Sehstrahl parallel zum Tisch")
    t = (tisch_z_mm - o[2]) / d[2]
    if t <= 0:
        raise ValueError("Tisch liegt hinter der Kamera – Kalibrierung prüfen")
    return tuple(o[i] + t * d[i] for i in range(3))


def linie_zu_roboter(pixel: list[tuple[float, float]], tiefe_lookup, K: Intrinsik, T: Matrix4):
    """Eingezeichnete Polylinie (Pixel) → 3D-Punkte im Roboter-System.

    tiefe_lookup(u, v) liefert die Tiefe in mm (0 = ungültig).
    """
    return [pixel_zu_roboter(u, v, tiefe_lookup(u, v), K, T) for u, v in pixel]
