# LANZER – FSK-18-Ski-Horror (Arbeitstitel)

## Kernidee
Gemütliche Abfahrt bei Sonnenuntergang. Du stürzt. Neben dir zischt eine Schneelanze,
reißt sich aus dem Boden, bekommt Spinnenbeine. Du musst aufstehen, bevor sie frei ist.
Schaffst du es nicht, jagt sie dich, spießt dich auf und pumpt dich mit Schnee voll, bis du platzt.

## Designregel, die alles trägt
Bergab auf Skiern bist du schneller als der Lanzer. Darum gilt: **Wer bei einem Lanzer stürzt,
verliert einen Ski.** Die Jagd findet zu Fuß statt, du musst den Ski wiederfinden.
- Zu Fuß: 3,5 m/s, Lanzer: 6 m/s, auf Skiern: bis 22 m/s.
- Spannung = Distanz zum verlorenen Ski gegen die Geschwindigkeit des Lanzers.

## Rechtliches
Kein echter Herstellername (TechnoAlpin o. Ä.) und kein echtes Skigebiet. Die Firma im Spiel heißt **Firnwerk Schneesysteme**.

## Technik
- Unity 6 (6000.x), URP, 3D
- Physik: Rigidbody-Skifahrer, NavMesh für den Lanzer
- Input: altes Input-System (Project Settings → Player → Active Input Handling = **Both**)

## Meilensteine
| # | Ziel | Inhalt | Status |
|---|------|--------|--------|
| 1 | **Vertical Slice** | Hang, Skifahren, Sturz, Aufsteh-Wettlauf, Jagd, Tod durch Aufblähen, Neustart | Skripte da |
| 2 | Kreatur | Modell: Lanze + Polster-Maul + 8 Beine, prozedurale Bein-IK, Düsen-Augen mit Dampf | offen |
| 3 | Atmosphäre | Dämmerungslicht, Nebel, Kompressor-Zischen, Schneekanonen gehen bei Sonnenuntergang an, stehender Lift | offen |
| 4 | Welt | Masten wandern zwischen den Abfahrten, schiefe Masten sind wach, Buckel sind Opfer, Fangnetze als Netze | offen |
| 5 | Systeme | Kälte-Ausdauer, Eisflächen (schnell, wenig Grip), Schaltkästen zum Abschalten (zischen laut) | offen |
| 6 | Story | Notizen des Vorgängers (zugenähtes Polster), Pumpstation als Herz des Netzes | offen |
| 7 | Ende | wird später festgelegt | offen |

## Skripte (Meilenstein 1)
| Datei | Aufgabe |
|-------|---------|
| `SkierController.cs` | Skifahren, Kanten-Grip, Sturz bei Aufprall, Aufstehen per Tastenhämmern, zu Fuß gehen, Ski aufheben |
| `LanzerAI.cs` | Schläft → reißt sich raus (Wettlauf) → jagt per NavMesh → spießt auf |
| `SnowInflationDeath.cs` | Spieler wird aufgebläht, zittert, platzt, roter Krater, Neustart |
| `SkiPickup.cs` | Verlorener Ski, Trigger zum Aufheben |
| `ChaseCamera.cs` | Kamera, wackelt bei Nähe des Lanzers |
| `PrototypeHUD.cs` | Aufsteh-Balken, Statushinweise (OnGUI, ohne Canvas) |

## Szene für den Prototyp einrichten
**Automatisch:** Menü **Lanzer → Prototyp-Szene bauen** (`Editor/LanzerSceneBuilder.cs`) baut alles unten in einem Schritt. Siehe `PROMPT_FUER_CLAUDE_CODE.md`.

Manuell (ca. 15 min):
1. **Hang:** Plane (Scale 10, 1, 40), um X 20° kippen. Physic Material mit Friction 0 zuweisen. Layer `Ground`.
2. **NavMesh:** Package *AI Navigation* installieren, auf dem Hang `NavMeshSurface` hinzufügen, dann *Bake*.
3. **Spieler:** Capsule oben am Hang, Tag `Player`. `Rigidbody` (Mass 80, Interpolate) und `SkierController` (Ground Mask = Ground) hinzufügen, außerdem `SnowInflationDeath` (Body = Capsule-Mesh).
   Kind-Objekt **Skis** (2 flache Cubes) im Feld `Ski Visual` eintragen.
4. **Ski-Prefab:** Cube (0,05 × 0,05 × 1,7), BoxCollider *Is Trigger*, Rigidbody, `SkiPickup`. Als Prefab im Feld `Ski Pickup Prefab` des Spielers eintragen.
5. **Lanzer:** Leeres Objekt mit `NavMeshAgent` (deaktiviert lassen) und `LanzerAI`. Kinder:
   - `Pole`: Cylinder (0,15 × 4 × 0,15), um 15° geneigt, CapsuleCollider
   - `Pad`: gelber Cube (0,8 × 1,2 × 0,4) am Fuß, BoxCollider, Tag `Lanzer`
   - `Legs`: leeres Objekt (vorerst 8 dünne Cubes), deaktiviert
   - AudioSource mit Zisch-Loop
   Mehrere Lanzer im Hang verteilen.
6. **Kamera:** `ChaseCamera` auf der Main Camera, Target = Spieler.
7. **HUD:** `PrototypeHUD` auf ein leeres Objekt.
8. Starten: **A/D** lenken, **S** bremsen, **Leertaste** hämmern zum Aufstehen, **WASD** zu Fuß.

## Offene Fragen
- Ego- oder Third-Person-Perspektive? Der Prototyp nutzt Third Person. In Ego-Perspektive wäre es gruseliger, aber man sieht den Sturz schlechter.
- Gibt es Multiplayer? Bisher nicht vorgesehen, das würde den Umfang vervielfachen.
