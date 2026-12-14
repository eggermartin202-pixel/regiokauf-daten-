# Unter Spannung – Elektriker-Simulator

3D-Browserspiel fürs Handy (Querformat). Öffnen: `index.html` über einen Webserver, z. B. GitHub Pages.

## Level
1. **Altbau-Zimmer** – Verteiler vorhanden, 3 Stromkreise
2. **Neubau-Wohnung** – Verteiler selbst bestücken, Wechselschaltung, Dosen bohren
3. **Einfamilienhaus EG** – 7 Stromkreise, Herdanschluss 400 V, zwei FI nötig
4. **Büroetage** – 9 Stromkreise, LED-Felder, Teeküche, Serverkreis

Jedes Level endet mit dem Prüfprotokoll (Isolationsmessung, Schleifenimpedanz, FI-Test).

## Werkzeuge
Hand · Bohrer (Dosen setzen) · Kabel · Abisolierzange · Schraubendreher · Spannungsprüfer · Messgerät · Stirnlampe

## Technik
- `game.js` – Spiel (three.js r128, prozedurale Gebäude und Texturen)
- `assets/props.glb` – Modelle aus Blender (Reiheneinbaugeräte, Schalterprogramm, Werkzeuge)
- `blender/build_assets.py` – erzeugt das GLB neu: `pip install bpy && python3 blender/build_assets.py`
