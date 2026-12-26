# Müll-Roboterarm (Waveshare RoArm-M2-S)

Der Arm schaut mit einer Webcam auf den Boden, entscheidet selbst, was Müll ist, greift es und
wirft es in die Tonne. Die Simulation nutzt die Original-Meshes und -Maße des Herstellers;
MuJoCo rechnet die Physik, Blender rendert Kamerabild und Video.

**Stand: läuft in der Simulation. Am echten Arm noch nicht getestet.**

## So denkt er

1. **Sehen** – Bild mit dem leeren Boden vergleichen, Schatten verwerfen.
2. **Erkennen** – Farbe und Form mit gezeigten Beispielen vergleichen. Unbekanntes fasst er nicht an.
3. **Entscheiden** – Müll? Erreichbar? Passt es zwischen die Backen? Was ist am leichtesten?
4. **Drehen** – liegt etwas quer, schiebt er ein Ende weg (der Arm hat kein Handgelenk).
5. **Greifen und prüfen** – Klemmenwinkel und Kamera zeigen, ob es geklappt hat. Sonst neuer Versuch
   mit anderer Tiefe, nach drei Fehlgriffen gibt er auf.

Das sind Regeln plus Lernen aus Beispielen, kein großes KI-Modell.

## Ergebnisse in der Simulation

Ganzes System (Kamerabild bis Tonne), 8 zufällige Szenen mit je 9 Dingen:

| Gegenstand | in der Tonne |
|---|---|
| Papierkugel, Kaffeekapsel, Riegelpapier | je 8/8 |
| Zigarettenstummel | 6/8 |
| Flaschendeckel | 5/8 (wird beim Schwenken verloren) |
| Kronkorken (6 mm flach) | 0/8, lehnt er als zu flach ab |
| Getränkedose (66 mm) | 0/8, lehnt er als zu breit ab |
| Spielzeugauto, USB-Stick (kein Müll) | 0/8, richtig so |

Sensorvergleich, 12 Szenen, Anteil erkannter Dinge:

| | Webcam | Tiefenkamera | 2D-Lidar |
|---|---|---|---|
| Zigarettenstummel | 12/12 | 2/12 | 0/12 |
| Kronkorken | 12/12 | 10/12 | 0/12 |
| Papierkugel | 12/12 | 12/12 | 12/12 |
| USB-Stick | 12/12 | 12/12 | 0/12 |

## Annahmen

- Backen mit Gummi beklebt (Reibung 1,0). Blank (0,6) fallen Stummel und Deckel öfter herunter.
- Massen der Armteile, Servo-Regelung und Reibwerte sind geschätzt, nicht gemessen.
- Webcam perfekt kalibriert, Licht gleichmäßig, ein Holzboden. In echt wird die Erkennung schlechter.
- Tiefenkamera: Stereo mit 75 mm Basis in 85 cm Höhe. Lidar: Messebene 25 mm über dem Boden.
- Stummel mit 2 g statt etwa 0,3 g gerechnet, weil das Kontaktmodell sonst zu weich wird.

## Simulation starten

    pip install bpy mujoco numpy scipy pillow       # Python 3.13
    python lernen.py                                # zeigt ihm die Gegenstände (gelernt.json liegt bei)
    python simulation.py lauf 104                   # schreibt auch ausgabe/roboterarm.blend
    python simulation.py bilder 0 1 && python simulation.py video

Tests: `test_greifen.py` (nur Bewegung), `test_szenen.py` (volle Szenen ohne Kamera),
`test_gesamt.py` (alles), `sensoren.py` (Sensorvergleich), `test_echt.py` (Treiber gegen nachgebauten Arm).

## Am echten Arm

Arm steht auf dem Boden, Kamera hängt etwa 85 cm hoch mittig über der Fläche davor (28 cm vor der Armmitte).

    pip install numpy scipy pyserial opencv-python
    python echt.py kalibriere
    python echt.py leer
    python echt.py lerne Stummel ja 8               # je Gegenstand etwa 10-mal, immer woanders hinlegen
    python echt.py denke                            # zeigt nur, was er tun würde
    python echt.py denke --los --port /dev/ttyUSB0  # bewegt den Arm

Beim ersten Mal Hand am Netzschalter, Gesicht und Hände weg. Bleibt der Arm hängen, schickt das
Programm den Nothalt `{"T":0}`; danach mit `{"T":999}` wieder freigeben.

## Rover: das Ganze auf Rädern, draußen auf Asphalt und Kies

Ordner `rover/`. Der Arm sitzt auf einem Waveshare UGV Rover, hinten hängt ein Müllbehälter.
**Nur simuliert, nichts davon ist an echter Hardware getestet.**

So arbeitet er: Bahn abfahren, alle 30 cm schauen, Teil anfahren (das Auto stellt sich passend zum Teil, weil
der Arm kein Handgelenk hat), noch einmal schauen, Bodenhöhe messen, greifen, nach hinten werfen, nachprüfen.

8 komplette Einsätze in neuen Welten, je 8 Müllteile, Stöckchen, Blätter und ein Poller:

| | Asphalt | Kies |
|---|---|---|
| Zigarettenstummel | 16/18 | 11/22 |
| Papierkugel | 3/4 | 4/4 |
| Flaschendeckel | 6/6 | 1/2 |
| Riegelpapier | 3/3 | 3/5 |
| **zusammen** | **28/31** | **19/33** |

Stöckchen und Blätter mitgenommen: 0/48. Poller berührt: in 1 von 8 Einsätzen.

| Sensor | wofür | Befund in der Simulation |
|---|---|---|
| Farbkamera + Netz | Müll finden | 155/161 Stummel im Kies gefunden, 4 Fehlalarme in 28 Bildern |
| Tiefenkamera | Bodenhöhe am Teil | wichtig ist, *neben* dem Teil zu messen |
| Lidar (vorn) | Hindernisse | hinten blind, deshalb die Hecksensoren |
| 2 Abstandssensoren vorn nach unten | Bordsteinkante | 8/8 rechtzeitig gestoppt |
| je 2 Abstandssensoren hinten waagerecht und nach unten | Rückwärtsfahren | ohne sie 8 von 100 Fahrten am Poller, mit Zusatzprüfung beim Drehen 3 von 100 |
| Raddrehzahl + Kreisel | kurze Strecken | auf Kies nach einem Einsatz bis 2,5 m daneben |
| RTK-GPS | Position | 0–2 cm daneben, braucht freien Himmel |
| Neigungssensor | gegen Aufklettern und Umkippen | |

Annahmen: Kiesel sitzen fest (in echt rollen sie), Massen und Motorkraft geschätzt, trockenes Wetter, das Netz
kennt nur künstliche Bilder und muss für echt mit echten Fotos nachtrainiert werden.

    pip install torch opencv-python-headless        # zusätzlich zu oben
    cd rover
    python mission.py lauf 500 && python mission.py bilder 0 1 && python mission.py video
    python mission.py test 8 400                    # Tabelle oben
    python test_fahren.py                           # Kante und Poller
    python test_griff.py 12                         # nur Greifen
    python daten.py d.npz 10 55 && python netz.py netz.pt d.npz   # Netz neu trainieren

## Lolli: gibt Kindern Lutscher

Eigener Ordner mit Anleitung: [lutscher/README.md](lutscher/README.md)

## Herkunft

`meshes/` stammt verkleinert aus dem ROS-2-Paket von Waveshare (`Roarm_ws_em0.zip`, laut `package.xml` MIT-Lizenz).
Maße und Befehle: Waveshare-Wiki und Firmware `RoArm-M2_example`.
