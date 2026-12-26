# Lolli: Roboterarm, der Kindern einen Lutscher gibt

Der RoArm-M2-S steht auf einem Tisch, die Kamera sitzt auf dem Unterarm, die Kassette mit 12 Lutschern dahinter.
Er sieht ein Kind, winkt, wartet auf den grünen Knopf, holt einen Lutscher, wartet auf die offene Hand und legt ihn hinein.

**Stand: läuft in der Simulation. An echter Hardware noch nicht getestet.**

![Video](ausgabe/lutscher.mp4)

## Regeln, ohne die er nicht laufen darf

1. **Immer ein Erwachsener direkt daneben**, Hand am Not-Aus. Ein Gerät, das Kinder mit Süßem anlockt, gehört nie unbeaufsichtigt irgendwohin.
2. **Eltern vorher fragen**: Allergien, Diabetes, und Lutscher sind für Kleinkinder eine Erstickungsgefahr.
3. Lutscher bleiben eingewickelt.
4. Kein Gesicht, kein Bild und kein Ton wird gespeichert oder verschickt. Trotzdem gehört ein Schild hin: „Hier schaut eine Kamera“.
5. Der Not-Aus schaltet die Motoren ab, dann **sinkt der Arm herunter**. Vorher ausprobieren.

## Wie bekommt niemand zwei?

| Weg | Sicher? | Haken |
|---|---|---|
| **Chip**: Erwachsener gibt jedem Kind einen Chip, Schlitz ersetzt den Knopf (`--chip`) | ja | ein Schlitz mit Schalter nötig |
| Merkliste (eingebaut): Farbe von Oberteil und Hose + Größe, 4 Stunden | nur Hilfe | Jacke aus = neue Person; ähnlich gekleidete Kinder werden verwechselt (Taste N gibt trotzdem einen) |
| Gesichtserkennung | nein, absichtlich nicht | biometrische Daten von Kindern |

## Am Laptop starten (Windows oder Linux, RTX 4060)

    pip install numpy scipy opencv-python mediapipe pyserial
    python laptop.py --port COM5                  # trocken, Arm bewegt sich nicht
    python laptop.py --port COM5 --los --probe    # nur greifen, zum Ausrichten der Kassette
    python laptop.py --port COM5 --los            # richtig

Beim ersten Start werden die Erkennungsmodelle geladen (etwa 17 MB), danach läuft alles ohne Internet.

Tasten: Leertaste oder USB-Buzzer = Knopf, N = trotzdem geben, K = Kassette voll, S/Esc = Not-Aus.

**Er spricht nicht und hört nicht zu**, er zeigt alles mit Gesten: winken = komm her, nicken = ich hole einen, hinhalten = Hand auf.
Dazu ein Schild mit drei Bildern: Knopf drücken, Hand aufhalten, Lutscher nehmen.
Wer doch eine Stimme will: `pip install sounddevice faster-whisper piper-tts` und `--stimme` (nur feste Sätze, kein freier Chatbot).

## Maße (Meter, Armmitte = 0, x nach vorn, y nach links)

- Tischplatte 0,75 hoch. Kinder stehen vorn (+x).
- Kassette: Fächer bei x = -0,235 / -0,283 / -0,331 und y = ±0,03 / ±0,09. Kugelmitte 0,097 über dem Tisch.
- Lutscher: Kugel 28 mm, Stiel 71 mm unter der Kugelmitte. Bei anderen Maßen `KUGEL` und `STIEL` ändern.
- Kamera: 8 cm über dem Unterarm, 15 cm vor dem Ellbogengelenk, Blick entlang des Unterarms, Bildwinkel etwa 95 Grad.
- Knopf: x = 0,285, y = 0,235.

## Simulation und Tests

    python simulation.py lauf 100 && python simulation.py bilder 0 1 && python simulation.py video
    python test_uebergabe.py          # nur Übergabe, schnell
    python test_stand.py 4            # ganze Begegnungen mit Bilderkennung
    python test_laptop.py             # Laptop-Programm gegen nachgebauten Arm

### Ergebnisse (nur Simulation)

| Test | Ergebnis |
|---|---|
| Kind drückt, Lutscher landet in der offenen Hand | 10/10, dazu 30/30 im schnellen Übergabetest |
| Dasselbe Kind kommt gleich wieder: erkannt, kein zweiter | 8/8 |
| Anderes Kind danach: bekommt einen | 4/4 |
| Nur Erwachsener da: winkt nicht | 2/2 |
| Will nicht / drückt nicht / geht weiter / Faust / keine Hand: kein Lutscher | je 1/1 |
| Fragt zurück: Antwort, dann Lutscher | 1/1 |
| Zieht die Hand kurz weg und hält sie wieder hin | 2/2 |
| Größte Kraft auf die (nachgiebige) Hand | 8,2 N, etwa wie 800 g |
| Spracherkennung mit künstlicher Stimme (nur mit `--stimme`) | 10/10 Sätze |

Die ganzen Begegnungen liefen noch mit Stimme; die simulierten Kinder reagieren dort auf die Ansagen.
Die Einstellungen sind an einem Teil dieser Fälle entstanden, auf dem Übergabetest mit neuen Zufallszahlen aber bestätigt.
Bei 24 Kleidungsfarben verwechselt die Merkliste 1,5 % der Paare verschiedener Kinder (dunkelgraue und schwarze Hose).

### Was er nicht kann

- Beim Ablegen verdeckt der Greifer die Hand, etwa 10 Sekunden lang. Zieht das Kind sie dann endgültig weg, fällt der Lutscher
  daneben und er merkt es nicht. Dann Taste N.
- Mehrere Kinder gleichzeitig: Er schaut nur auf das nächste.

Die Figuren sind Spielzeugfiguren in gutem Licht. Echte Kinder zappeln, schubsen und kommen zu dritt. Das ist nicht simuliert.

Stimme: Piper „Thorsten“ (CC0). Erkennung: MediaPipe (Google, Apache 2.0), Whisper (OpenAI, MIT).
