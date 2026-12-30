# Fotos zu PDF

Eine einzige Datei: `index.html` herunterladen, im Browser öffnen, fertig. Funktioniert ohne Internet.

## Was sie schützt

- **Kein Upload:** Es gibt keinen Server. Die Content-Security-Policy sperrt Netzwerkanfragen der Seite.
- **Kein fremder Code:** Keine Bibliotheken. Der Browser führt nur das Skript aus, dessen SHA-256-Prüfsumme in der Datei steht.
- **Metadaten weg:** Jedes Foto wird aus seinen Bildpunkten neu erzeugt. GPS, Kamera und Aufnahmezeit landen nicht im PDF.
- **Geprüfte Dateien:** Typ und Maße werden vor dem Dekodieren aus den Bytes gelesen (höchstens 60 MB, 110 Megapixel, 100 Fotos).
- **Passwort (freiwillig):** AES-256 nach PDF 2.0 (Revision 6). Sehr alte PDF-Programme können das nicht öffnen.
- **Keine Speicherung:** Keine Cookies, kein Browser-Speicher.

## Was sie nicht schützt

- Ein PDF ohne Passwort kann jeder lesen, der die Datei bekommt.
- Was auf dem Foto zu sehen ist (Gesichter, Adressen, Kennzeichen), bleibt sichtbar.
- Ein verseuchtes Gerät oder eine bösartige Browser-Erweiterung kann mitlesen.
- Wer `index.html` austauscht, kann auch die Prüfsummen ändern. Nur aus einer Quelle laden, der du vertraust.

## Ändern

Nach jeder Änderung an Skript oder Stil `python3 hashes.py` ausführen, sonst blockiert der Browser die Seite.
