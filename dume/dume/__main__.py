"""Start:  python -m dume --sim   →  http://<pi>:8000"""
from __future__ import annotations

import argparse


def main() -> None:
    ap = argparse.ArgumentParser(prog="dume")
    ap.add_argument("--sim", action="store_true", help="ohne Hardware starten")
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=8000)
    a = ap.parse_args()

    if not a.sim:
        raise SystemExit(
            "Echte Hardware ist noch nicht angebunden (robot/fairino.py, io/welder.py GpioWelder, "
            "Lidar-/Kameratreiber). Bis dahin: --sim"
        )

    import uvicorn

    from .system import baue_sim
    from .web.app import erstelle_app

    dume, welt = baue_sim()
    uvicorn.run(erstelle_app(dume, welt), host=a.host, port=a.port)


if __name__ == "__main__":
    main()
