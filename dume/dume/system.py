"""Baut Dum-E zusammen – simuliert oder mit echter Hardware."""
from __future__ import annotations

from dataclasses import dataclass

from .config import Config, lade
from .core.controller import DumE
from .core.types import Pose
from .io.gripper import SimGripper
from .io.welder import SimWelder
from .robot.sim import SimRobot
from .sensors.cameras import SimCamera
from .sensors.lidar import SimLidar
from .vision.detector import Detection, SimDetector


@dataclass
class SimWelt:
    """Hält die Sim-Bauteile, damit Tests und UI Fehler einspielen können."""
    robot: SimRobot
    welder: SimWelder
    gripper: SimGripper
    lidar: SimLidar
    kamera: SimCamera
    detector: SimDetector


# Beispiel-Schattenbrett und Beispiel-Gegenstände für die Simulation
ABLAGE = {
    "hammer": Pose(-300, 700, 100),
    "zange": Pose(-150, 700, 100),
    "schraubenschluessel": Pose(0, 700, 100),
}

BEISPIEL_OBJEKTE = [
    Detection("zange", 0.94, Pose(700, -200, 20), 30.0),
    Detection("hammer", 0.91, Pose(800, 100, 25), 30.0),
    Detection("unbekannt", 0.42, Pose(650, 250, 15), 30.0),
]


def baue_sim(cfg: Config | None = None) -> tuple[DumE, SimWelt]:
    cfg = cfg or lade()
    welt = SimWelt(
        robot=SimRobot(watchdog_timeout_s=cfg.watchdog["timeout_s"]),
        welder=SimWelder(),
        gripper=SimGripper(cfg.werkzeuge["greifer"].hub_mm),
        lidar=SimLidar(),
        kamera=SimCamera(),
        detector=SimDetector(BEISPIEL_OBJEKTE),
    )
    welt.gripper.objekt_breite = 30.0
    dume = DumE(cfg, welt.robot, welt.welder, welt.gripper, welt.lidar, welt.kamera)
    return dume, welt
