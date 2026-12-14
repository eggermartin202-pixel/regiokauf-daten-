# Unter Spannung – Elektriker-Simulator

3D-Browserspiel fürs Handy (Querformat). Öffnen: `index.html` über einen Webserver, z. B. GitHub Pages.

## Level
1. **Altbau-Zimmer** – Verteiler vorhanden, 3 Stromkreise
2. **Neubau-Wohnung** – Verteiler selbst bestücken, Wechselschaltung, Dosen bohren
3. **Einfamilienhaus EG** – 7 Stromkreise, Herdanschluss 400 V, zwei FI nötig
4. **Büroetage** – 9 Stromkreise, LED-Felder, Teeküche, Serverkreis
5. **Haus mit Garage & PV** (Abenddämmerung) – Wallbox 11 kW mit FI Typ B, PV-Wechselrichter, Kreuzschaltung mit 3 Schaltern, Bewegungsmelder mit Außenleuchte, Außensteckdose IP44
6. **Kundendienst – Nachtschicht** – Fehlersuche statt Neubau: FI löst aus (N/PE vertauscht), tote Steckdose (lockere Durchgangsklemme), Wechselschaltung falsch geklemmt

Die Neubau-Level enden mit dem Prüfprotokoll (Isolationsmessung, Schleifenimpedanz, FI-Test).

## Regeln
- Arbeiten unter Spannung, falscher Schutzleiter oder eine angebohrte verdeckte Leitung kosten ein Leben (3, mit Erste-Hilfe-Kasten 4).
- Markierte Bohrstellen zuerst mit dem Leitungssucher prüfen. Liegt eine Leitung dahinter, wird die Markierung versetzt.
- Deckenauslässe und hohe Außengeräte erreicht man nur von der Stehleiter.
- Fertig verlegte Stromkreise werden automatisch verputzt.
- Sterne: geschafft · ohne Stromschlag und mit höchstens 50 € Abzug · unter der Zielzeit.
- Werkstatt-Shop: Automatik-Abisolierzange, Profi-Bohrhammer, Kabelabroller, Erste-Hilfe-Kasten, LED-Stirnlampe Pro.

## Werkzeuge
Hand · Leiter · Leitungssucher · Bohrer · Kabel · Abisolierzange · Schraubendreher · Spannungsprüfer · Messgerät · Stirnlampe

## Technik
- `game.js` – Spiel (three.js r128, prozedurale Gebäude und Texturen, Tageszeit)
- `assets/props.glb` – Modelle aus Blender (Reiheneinbaugeräte, Schalterprogramm, Wallbox, Wechselrichter, Bewegungsmelder, Außengeräte, Stehleiter, Auto, Werkzeuge); `assets/props.glb.js` ist dieselbe Datei als Base64
- `blender/build_assets.py` – erzeugt das GLB neu: `pip install bpy && python3 blender/build_assets.py`
