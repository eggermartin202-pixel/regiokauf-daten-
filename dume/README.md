# Dum-E – Werkstatt-Roboterarm

Schweißen (MIG/MAG), Teile halten, Aufräumen. Raspberry Pi 5 + AI HAT+ 2 als „Gehirn“,
ein fertiger Cobot (Ziel: Fairino FR10) regelt die Bewegung selbst.

> **Status:** Grundgerüst. Sicherheitslogik, Modi, Fallbacks, Skills und Simulation
> laufen und sind getestet. Echte Hardware-Treiber (Fairino, GPIO, Lidar, Kameras, Hailo)
> sind Stubs mit Checklisten.

```bash
pip install -r requirements.txt
python -m pytest -q          # 34 Tests, ohne Hardware
python -m dume --sim         # Weboberfläche: http://localhost:8000
```

`sim/index.html` ist eine eigenständige Browser-Simulation (Draufsicht) mit derselben
Modus-, Sicherheits- und Fallback-Logik – einfach im Browser öffnen.

## Sicherheit in Schichten

Jede untere Schicht wirkt auch, wenn alle oberen ausgefallen sind.

| Schicht | Was | Wo |
|---|---|---|
| 0 – Hardware | Not-Aus-Kreis, Schütz vor Schweißgerät, Schweißvorhang | Verdrahtung |
| 1 – Robotersteuerung | Kollisionserkennung, Tempo-Grenzen, virtuelle Wände, Werkzeuglast | Fairino-Steuerung |
| 2 – Watchdog | Herzschlag Pi → Steuerung; fehlt er, stoppt die Steuerung | `core/watchdog.py` + Steuerungsprogramm |
| 3 – Software | Lidar-Zonen, Modus/Werkzeug-Sperren, Plausibilität | `core/safety.py` |

**Der Pi darf den Roboter immer stoppen, aber nie das Einzige sein, das ihn stoppt.**
Das Lidar ist kein zertifiziertes Sicherheitsbauteil.

## Modi (`core/modes.py`)

| Modus | Werkzeug | Mensch in Zelle | Schweißgerät | Person in Schutzzone | Wiederanlauf |
|---|---|---|---|---|---|
| Park | egal | ja | aus | Stopp | automatisch |
| Einrichten | egal | ja (Bediener) | aus | egal – Zustimmtaster nötig | quittieren |
| Schweißen | Brenner | **nein** (< 2,5 m → Stopp) | **ein** | Stopp | quittieren |
| Kollaborativ (Halten) | Greifer | ja | aus | Schleichfahrt 50 mm/s | automatisch |
| Aufräumen | Greifer | ja | aus | Stopp, Warnzone langsam | automatisch |

## Fallbacks (`core/fallbacks.py`)

| Fehler | Reaktion |
|---|---|
| Not-Aus / Stromausfall | Nothalt, Bremsen + selbsthemmender Greifer halten |
| Pi-Herzschlag / Netzwerk weg | Steuerung stoppt selbst, quittieren |
| Kamera weg | laufender Schritt (bzw. Naht) wird fertig, dann Parkposition, keine neuen Aufgaben |
| Lidar weg | Person angenommen: nur langsam, kein Schweißen |
| Griff daneben | 2 Wiederholungen aus anderem Winkel, dann Hilfe anfordern |
| Teil gefallen | Stopp, Foto, quittieren |
| Kollision | Stopp, 20 mm zurück, quittieren |
| Lichtbogen zündet nicht | Taster aus, Stopp |
| KI unsicher (< 80 %) | nicht anfassen, melden |
| Naht dreht Achse 6 > 180° | Bahn wird vor dem Start abgelehnt (Schlauchpaket) |

## Aufbau

```
config/dume.toml     alle Grenzwerte und Werkzeuge
dume/core/           modes, safety, fallbacks, controller (Zustandsautomat), watchdog
dume/robot/          base (Schnittstelle), sim, fairino (Stub + Checkliste)
dume/io/             welder (Schütz/Taster), gripper
dume/sensors/        lidar, cameras
dume/vision/         calibration (Pixel+Tiefe → Roboter), detector (Hailo-Stub)
dume/skills/         weld, tidy, hold – Generatoren, die Schritte liefern
dume/web/            FastAPI + einfache Bedienseite
tests/               Sicherheits-, Ablauf- und Kalibrierungstests
```

Skills sind Python-Generatoren: Sie liefern Schritte (`Move`, `ArcOn`, `GripClose`, …),
die Steuerung führt jeden Schritt erst aus, nachdem die Sicherheitsprüfung des Takts
bestanden ist, und gibt das Ergebnis zurück. Ein Skill kann also nie an der
Sicherheitslogik vorbei fahren.

## Nächste Schritte

1. `robot/fairino.py` gegen das mitgelieferte SDK implementieren (Checkliste im Modul).
2. Watchdog-Überwachung **in der Robotersteuerung** programmieren.
3. `GpioWelder` verdrahten (Optokoppler, Schütz im Not-Aus-Kreis).
4. Lidar-Treiber + Hintergrundabzug, Kameras + Hand-Auge-Kalibrierung.
5. Eigene Werkzeugfotos labeln, YOLO trainieren, für Hailo kompilieren.
