# Ultraschall-Sensor – 30 s, 1080×1920

## Geschichte (Sprechertext, ElevenLabs, Stimme „George“, eleven_multilingual_v2)
Max baut einen Abstandssensor mit zwei großen Augen (getrennter Sender + Empfänger, wie HC-SR04) → alle lachen („Frosch!“).
Rivale Rex baut ihn „schöner“ mit einem einzigen glatten Wandler → gewinnt Runde 1 (Wand weit weg).
Finale: Wand ganz nah → Rex kracht rein. Grund: Ein einzelner Wandler schwingt nach dem Senden nach (Blindzone),
Max hat Mund (Sender) + Ohr (Empfänger) → hört das nahe Echo sofort, stoppt einen Fingerbreit vor der Wand.

## Faktencheck (2 Quellen)
- Texas Instruments, App-Note SLAA907D („Ultrasonic Sensing Basics“): Nachschwingen (ringing decay) des Wandlers
  verhindert Messungen im Nahbereich; mit bistatischer Anordnung (getrenntes Sende-/Empfangselement) lässt sich das umgehen.
  https://www.ti.com/document-viewer/lit/html/SLAA907D/GUID-E5FF8744-B065-4DEB-8F27-3755B59C3CA0
- Same Sky (CUI Devices), „The Basics of Ultrasonic Sensors“: Einzel-Transceiver haben typ. ≥ ~30 cm Blindzone,
  getrennte Sender/Empfänger-Paare deutlich kleinere (0–20 cm).
  https://sameskydevices.com/blog/the-basics-of-ultrasonic-sensors
- Ergänzend: DigiKey „Understanding Ultrasonic Sensors“, Microchip-Doku „Working Principle“.
Vereinfachung im Video: Rex' Sieg in Runde 1 ist dramaturgisch, nicht physikalisch begründet.

## Technik
- Three.js r187 (lokal als IIFE gebündelt) in `compositions/film.html`, deterministisch aus Zeit t gerendert,
  30 Einstellungen à exakt 1 s (`S[0]…S[29]`).
- Stimme: Pausen > ~70 ms herausgeschnitten, per atempo (×1.10) auf 29,5 s gebracht, loudnorm −15 LUFS.
  Wort-Zeitstempel aus der ElevenLabs-Alignment-API, mitgemappt → `assets/words.json`.
- Untertitel: `tools/build_captions.py` erzeugt `compositions/captions.html`; jedes Wort erscheint zu seinem Zeitpunkt,
  aktives Wort gelb. In der TikTok/Reels/Shorts-Safe-Zone (x 120–780, Unterkante y 1240).

## Review-Stand
- 3 Snapshot-Runden. Behoben: schwarzes Bild (Kamera hinter der Wand), Wand-füllende Einstellungen 12/13/19/24/26/27,
  abgeschnittene Köpfe 0/14/28, fehlende Wortabstände in den Untertiteln.
- Schwächste Einstellungen: 1 und 2 (zweimal Sensor-Nahaufnahme hintereinander), 25 (Hinterkamera auf Roboter).
- Ton: nur Stimme, keine Musik/SFX (keine Musikquelle verfügbar). Lautheit gemessen, nicht gehört.
- Behaltene Warnungen: `canvas_content_at_edge` (3D füllt bewusst das Bild), `line_unread` für das Label „EMPFÄNGER“
  (Label, keine Schlusszeile; das Wort steht parallel im Untertitel).
