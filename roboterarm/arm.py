"""Kinematik des Waveshare RoArm-M2-S (Masse aus Hersteller-Firmware und Masszeichnung).

Koordinaten: x nach vorn, y nach links, z=0 ist der BODEN (die Firmware zaehlt z ab Schulter).
Einheiten: Meter und Radiant.
"""
import math

SCHULTER_Z = 0.12306
L2A, L2B = 0.23682, 0.030
L3A, L3B = 0.28015, 0.00173
L2, T2 = math.hypot(L2A, L2B), math.atan2(L2B, L2A)
L3, T3 = math.hypot(L3A, L3B), math.atan2(L3B, L3A)

HAND_ZU = math.pi          # Firmware: 3.14 = zu, 1.08 = ganz offen
HAND_AUF_MAX = 1.08
BACKE_LAENGE = 0.068       # Drehpunkt -> Spitze
BACKE_FEST_Y = 0.0092      # Innenseite der festen Backe, seitlich zur Armebene
SPALT_ZU = 0.0041          # Restspalt bei geschlossenem Greifer
UEBERSTAND = 0.0038        # so weit ragt die Backe ueber den Rechenpunkt der Firmware hinaus
# Umriss der spitz zulaufenden Backe: (Abstand von der Spitze, halbe Breite)
UMRISS = ((0.0, .0055), (.008, .012), (.016, .0175))


def ik(r, z):
    """(Radius, Hoehe der Greiferspitze) -> (Schulter, Ellbogen) oder None. Wie simpleLinkageIkRad."""
    b = z - SCHULTER_Z
    d = math.hypot(r, b)
    if not abs(L2 - L3) < d < L2 + L3:
        return None
    psi = math.acos((L2**2 + d**2 - L3**2) / (2 * L2 * d)) + T2
    omega = math.acos((L3**2 + d**2 - L2**2) / (2 * d * L3))
    schulter = math.pi / 2 - math.atan2(b, r) - psi
    ellbogen = psi + omega - T3
    if not (-1.57 <= schulter <= 1.57 and 0 <= ellbogen <= 3.14):
        return None
    return schulter, ellbogen


def fk(schulter, ellbogen):
    a, b = schulter + T2, schulter + ellbogen + T3
    return (L2 * math.sin(a) + L3 * math.sin(b),
            SCHULTER_Z + L2 * math.cos(a) + L3 * math.cos(b))


def neigung(schulter, ellbogen):
    """Winkel des Unterarms unter der Waagerechten (90 Grad = senkrecht nach unten)."""
    return schulter + ellbogen + T3 - math.pi / 2


def hand_fuer_oeffnung(breite):
    """Firmware-Winkel der Klemme fuer eine Oeffnungsweite an der Spitze."""
    s = min(1.0, max(0.0, (breite - SPALT_ZU) / BACKE_LAENGE))
    return max(HAND_AUF_MAX, HAND_ZU - math.asin(s))


def oeffnung(hand):
    return SPALT_ZU + BACKE_LAENGE * math.sin(max(0.0, HAND_ZU - hand))


def min_hoehe(p, luft=.0015):
    """Kleinste Hoehe des Rechenpunkts, bei der die Backe den Boden gerade nicht beruehrt."""
    return max(w * math.cos(p) - (s - UEBERSTAND) * math.sin(p) for s, w in UMRISS) + luft


def griffpunkt(r, hoehe, tiefer=0.0):
    """Zielpunkt (r, z) so, dass die Mitte des Teils moeglichst 18 mm hinter der Backenspitze sitzt."""
    k = .018 - UEBERSTAND + tiefer
    p = neigung(*ik(r, .01))
    for _ in range(3):
        z = max(min_hoehe(p), hoehe / 2 - k * math.sin(p))
        r2 = r + k * math.cos(p)
        w = ik(r2, z)
        if w is None:
            return None
        p = neigung(*w)
    return r2, z, p


def unterkante_offen(z, p, breite):
    """Hoehe der Spitze der beweglichen Backe bei gegebener Oeffnung (sie schwenkt auf einem Bogen)."""
    s = min(1.0, max(0.0, (breite - SPALT_ZU) / BACKE_LAENGE))
    return z - UEBERSTAND * math.sin(p) + BACKE_LAENGE * (1 - math.sqrt(1 - s * s)) * math.sin(p)
