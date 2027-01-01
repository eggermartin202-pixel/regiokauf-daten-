# Fotos zu PDF, mit Dokumentenscanner

- **PC:** `index.html` herunterladen und im Browser öffnen. Funktioniert ohne Internet.
- **Android-Handy (ab Android 10):** die App aus `android/` installieren. Sie zeigt dieselbe `index.html`.

## Scanner

„Dokument scannen“ öffnet die Kamera. Das Blatt wird live umrahmt, bei ruhiger Hand automatisch aufgenommen, zugeschnitten, entzerrt und geglättet (Wölbung und Schatten). Danach das nächste Blatt hinlegen oder „Fertig“ tippen. Ecken und Aussehen lassen sich bei jeder Seite über „Zuschneiden“ ändern, auch bei Fotos aus der Galerie. Alles wird auf dem Gerät berechnet.

## Was sie schützt

- **Kein Upload:** Es gibt keinen Server. Die Content-Security-Policy sperrt Netzwerkanfragen der Seite.
- **Kein fremder Code:** Keine Bibliotheken. Der Browser führt nur das Skript aus, dessen SHA-256-Prüfsumme in der Datei steht.
- **Metadaten weg:** Jedes Foto wird aus seinen Bildpunkten neu erzeugt. GPS, Kamera und Aufnahmezeit landen nicht im PDF.
- **Geprüfte Dateien:** Typ und Maße werden vor dem Dekodieren aus den Bytes gelesen (höchstens 60 MB, 110 Megapixel, 100 Fotos).
- **Passwort (freiwillig):** AES-256 nach PDF 2.0 (Revision 6). Sehr alte PDF-Programme können das nicht öffnen.
- **Keine Speicherung:** Keine Cookies, kein dauerhafter Browser-Speicher. Bei sehr vielen Fotos kann der Browser vorübergehend auf den eigenen Zwischenspeicher ausweichen.

Zusätzlich in der Android-App:

- **Nur die Kamera-Berechtigung**, kein Internet: Android selbst verhindert jeden Upload. Ohne Kamera-Erlaubnis funktioniert alles außer dem Scanner.
- **Aufnahmen landen nicht in der Galerie.** Die Kamera geht aus, sobald die App in den Hintergrund wechselt.
- **Fotoauswahl von Android:** Ab Android 13 sieht die App nur die Fotos, die du antippst.
- **Keine Screenshots** und keine Vorschau in der App-Übersicht, kein Backup in die Cloud.
- Die Tastatur wird gebeten, Eingaben nicht zu lernen.

## Was sie nicht schützt

- Ein PDF ohne Passwort kann jeder lesen, der die Datei bekommt.
- Was auf dem Foto zu sehen ist (Gesichter, Adressen, Kennzeichen), bleibt sichtbar.
- Fertige PDFs liegen unter „Downloads“ und sind dort für dich und Apps mit Dateizugriff lesbar.
- Ein verseuchtes Gerät oder eine bösartige Browser-Erweiterung kann mitlesen.
- Wer `index.html` austauscht, kann auch die Prüfsummen ändern. Nur aus einer Quelle laden, der du vertraust.

## Ändern

Nach jeder Änderung an Skript oder Stil `python3 hashes.py` ausführen, sonst blockiert der Browser die Seite.

Android-App bauen: `KEYSTORE=/pfad/schluessel.jks KEYPASS=... android/build.sh`. Dabei werden Seite und Java-Code verdichtet (terser, esbuild, R8, Zopfli; nur Bauwerkzeuge, nichts davon landet in der App). Der Schlüssel gehört nicht ins Repository. Mit einem neuen Schlüssel muss die alte App vor dem Update deinstalliert werden; gespeicherte PDFs bleiben dabei erhalten.
