# Ravna One – Konzept

Android-Smartphone mit dem AI-Agenten **Hugin** im System und dem AI-Chip **Munin 1**.

- `ravna-one.blend` – Blender-Datei (4.5 oder neuer), alle Bauteile benannt und gruppiert, Bild 1 bis 90 klappt das Gerät auf
- `ravna-one.glb` – 3D-Modell im Maßstab 1:1
- `renders/` – fertige Bilder, `seite/` – Produktseite
- `build.py` – baut Modell und Szenen neu (`bpy==4.5.18`, Python 3.11)

Neu bauen: `node shoot.js && python feather.py && python build.py save`, danach zum Beispiel `python build.py hero`.
Alle Leistungswerte sind Zielwerte, keine Messungen.
