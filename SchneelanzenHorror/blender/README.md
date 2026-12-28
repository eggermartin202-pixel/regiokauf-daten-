# Modelle bauen (Blender 5.2, ohne Oberfläche)
```
python3 -m venv bl && bl/bin/pip install bpy==5.2.6 pillow
export PREV=/pfad/fuer/vorschaubilder
bl/bin/python monster.py lz|can|pump     # Lanzer, Schneekanone, Pumpe
bl/bin/python skier.py                   # Skifahrer mit Skelett, Aufbläh-Morph, Gliedmaßen
bl/bin/python world.py baum|hut|lift|bully
bl/bin/python pano.py abend|nacht 3072 14
bl/bin/python blut.py
bl/bin/python texturen.py                # bake/*.jpg -> ../web/tex/*.webp
```
Ergebnis: `../web/models/*.glb` (nur Geometrie, Materialien nach Namen) und `../web/tex/*.webp`.
Vor `texturen.py` muss `bake/schnee_nrm.jpg` und `bake/schnee_rough.jpg` liegen (Poly Haven snow_02, 1k).
bl/bin/python verpacken.py               # models/*.glb -> *.json (das lädt das Spiel)
