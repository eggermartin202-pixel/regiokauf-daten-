# Unter Spannung – Elektriker-Simulator

Spielt in Österreich: Lehrling statt Azubi, Jause, Stiege, Mistkübel, Kornspitz, Prüfbefund nach ÖVE/ÖNORM E 8101.

3D-Browserspiel fürs Handy (Querformat). Öffnen: `index.html` über einen Webserver, z. B. GitHub Pages.

## Level
1. **Altbau-Zimmer** – Verteiler vorhanden, 3 Stromkreise
2. **Neubau-Wohnung** – Verteiler selbst bestücken, Wechselschaltung, Dosen bohren
3. **Einfamilienhaus EG** – 7 Stromkreise, Herdanschluss 400 V, zwei FI nötig
4. **Büroetage** – 9 Stromkreise, LED-Felder, Teeküche, Serverkreis
5. **Haus mit Garage & PV** (Abenddämmerung) – Wallbox 11 kW mit FI Typ B, PV-Wechselrichter, Kreuzschaltung mit 3 Schaltern, Bewegungsmelder mit Außenleuchte, Außensteckdose IP44
6. **Zweifamilienhaus – 2 Etagen** – Erdgeschoß und Obergeschoß mit Stiege, Steigleitung, Stiegenhaus-Wechselschaltung über zwei Etagen
7. **Kundendienst – Nachtschicht** – Fehlersuche statt Neubau: FI löst aus (N/PE vertauscht), tote Steckdose (lockere Durchgangsklemme), Wechselschaltung falsch geklemmt

Die Neubau-Level enden mit dem Prüfbefund (Isolationsmessung, Schleifenimpedanz, FI-Test).

## Ablauf
- **Werkstatt (Lobby):** Auftragstafel, Material & Upgrades, Kaffeemaschine (−20 Stress beim nächsten Auftrag), Feierabendbier, Koop-Funk, Transporter.
- **Transporter-Fahrt (Minispiel):** Vor jedem Auftrag fährt man zur Baustelle. Man weicht Autos, Pylonen, Mistkübeln, Radfahrern und einer Oma mit Rollator aus. Jede Delle kostet Nerven, manche auch Geld. Verlängerter vom Bäcker und Kornspitz liegen unterwegs.
- **Stress:** Steigt mit der Zeit, bei Fehlern und bei Stromschlägen. Bei 100 gibt es einen Nervenzusammenbruch mit 30 s Zwangspause. Jause (Wurstsemmel, Thermoskanne) senkt ihn.
- **Bier:** Senkt den Stress, aber das Bild verschwimmt, man schwankt, die Minispiele werden schwerer und die Kundin erwischt einen vielleicht. Wer nach dem Feierabendbier losfährt, nimmt das Taxi (−30 €).
- **Pfusch-Modus 😈:** Kabel quer über die Decke, gebrauchte Sicherungen, Lüsterklemmen statt Wago und ein ausgedachter Prüfbefund sparen Geld und Zeit. Bei der Abnahme schaut Prüfer Pingelig nach (je Pfusch 15–35 % Risiko). Was er findet, kostet das Dreifache der Ersparnis (mindestens 30 €), und der Chef wird angerufen.
- **Der Chef kommt:** Wird man beim Pfusch erwischt, braucht man mehr als das 1,5-Fache der Zielzeit (vorher ruft er zweimal an) oder wird dreimal gegrillt, stürmt der Chef durch die Haustür, brüllt herum und haut einem das Klemmbrett über den Schädel. Danach heißt es **GEFEUERT**: Der Lohn des Auftrags ist weg (bei Zeit oder Stromschlägen zusätzlich −100 €), und man darf auf Bewährung zurück in die Werkstatt.
- **Wago oder Lüsterklemme:** Beim Anklemmen von Lampen wählbar. Wago kostet 3 €, mit dem Upgrade „Wago-Großpackung“ nichts.
- **Koop (Echtzeit):** Über den Koop-Funk in der Werkstatt öffnet einer einen Raum und gibt den 5-stelligen Code weiter, der andere tritt bei. Der Gastgeber („Chef“) wählt den Auftrag. Beide fahren hin und arbeiten auf derselben Baustelle; Arbeitsschritte werden abgeglichen und der Kollege ist als Figur zu sehen. Die Verbindung läuft direkt zwischen den Handys (WebRTC über den öffentlichen PeerJS-Vermittlungsserver); in manchen Mobilfunk- oder Firmennetzen kommt keine Verbindung zustande.

## Zusammen spielen (ohne Sprachchat)
- **Schnellchat 💬:** Servus, Passt, Komm her, Hilfe, Prost, Hahaha, Pfuschen wir?, Der Chef kommt!, High Five. Erscheint als Sprechblase über dem Kollegen.
- **Ping 📍:** „Komm her!“ setzt einen leuchtenden Marker dort, wo man hinschaut – auch durch Wände sichtbar.
- **High Five ✋:** Beide drücken innerhalb von 3 Sekunden nah beieinander – Konfetti und −15 Stress.
- **Teamwork-Lohn:** Im Koop gibt es +15 % pro Stromkreis, und beide bekommen den Lohn, egal wer ihn fertig macht.
- **Mitgehangen, mitgefangen:** Wird einer gefeuert, fliegt der andere gleich mit.
- Über dem Kollegen steht, welches Werkzeug er gerade hält.

## Spielgefühl
- **Effekte:** Bohrstaub, Funken beim Stromschlag, Konfetti bei fertigen Stromkreisen und Abnahmen, Bierschaum, Dampf beim Nervenzusammenbruch, Trümmer bei Unfällen.
- **Akkord:** Stromkreise kurz hintereinander (unter 90 s, ohne Stromschlag dazwischen) bringen einen steigenden Bonus: ×2 +10 €, ×3 +20 € … bis +40 €.
- **Baustellen-Ereignisse:** Alle 1,5–2 Minuten passiert etwas – Kaffee von der Kundin, Kipferl von der Oma, der Nachbar stemmt Fliesen, Kupferreste für den Schrotthändler, das Lieblingslied im Radio oder ein Anruf vom Chef (der lobt, wenn du im Akkord bist).
- **Abisolieren:** Der grüne Bereich ist breit, die Markierung langsam, der Knopf reagiert schon beim Antippen. Nach jedem Fehlschnitt (−2 €) wird der Bereich breiter und die Markierung langsamer.
- **Erstes Level:** Die Stehleiter steht schon unter der Deckenleuchte, der Deckenauslass ist als Rosette sichtbar.
- **Geld-Popups:** Jede Kontobewegung fliegt als +/− am Kontostand vorbei.
- **Karriere:** Sterne bringen Ränge (Lehrling → Geselle → Partieführer → Meister → Chef vom Ganzen). Jeder Rang erhöht den Lohn pro Auftrag (bis ×1,2). Rang und Urkunde hängen in der Werkstatt.
- **Fahrt:** Gegenverkehr auf der linken Spur, knappe Ausweichmanöver senken den Stress, eine Fahrt ohne Delle bringt einen Pünktlichkeitsbonus. Motorgeräusch und Sichtfeld passen sich der Geschwindigkeit an. Straßenlaternen, Zebrastreifen und Schilder säumen die Straße.
- **Einstellungen:** Ton an/aus, Grafik Hoch/Mittel/Schnell (Handys starten auf Mittel) und FPS-Anzeige im Pausemenü.
- **Echte Materialien:** Wände, Estrich, Asphalt und die Ziegelmauer der Werkstatt sind Fototexturen (Farbe, Normal- und Rauheitskarte). Die Leitungen sind NYM-J mit Aufdruck („NYM-J 3×1,5 mm² … ÖVE 300/500 V“) und werden mit Nagelschellen befestigt.
- **Verteiler wie echt:** weißes Gehäuse, Abdeckung mit Ausschnitten pro Hutschiene, Blindabdeckungen auf freien Plätzen, Beschriftungsstreifen, Aufdruck auf jedem Gerät (B16, 40 A 30 mA, 0–I 63 A), Tür mit Rauchglas, Warnaufkleber und Stromlaufplan auf der Innenseite.
- **Figuren:** Kollege aus organisch verschmolzenen Formen (Metaballs) mit Latzhose, Knieschonern, Werkzeuggurt und Helm. Deine eigene Hand im Montagehandschuh hält jedes Werkzeug.
- **Ton:** Raumhall (leere Rohbauräume hallen, die Fahrt nicht), Schritte, Bohrhammer mit Schlagwerk, schnappender LS-Hebel, knisternder Stromschlag, raschelnde Kabelrolle, leiser Raumton.
- **Aufgeräumte Oberfläche:** Zeit, Stress, Leben und Geld stehen in einer Leiste. Jause, Pfusch, Stirnlampe und Chat liegen klein am rechten Rand. Die Werkzeugleiste zeigt nur Symbole, der Name erscheint kurz beim Wechseln. Die Auftragskarte zeigt nur den nächsten Schritt; antippen klappt die Details auf. Meldungen erscheinen oben statt mitten im Bild. Im Hochformat ordnet sich alles neu.
- **Mehr Realismus:** FI mit Prüftaste „T“ (einmal pro Auftrag drücken bringt +10 €). Ein gebrauchter Flohmarkt-LS fliegt schon bei normaler Last raus. Verputzte Schlitze sind erst nass-dunkel und trocknen in etwa 20 s. Auf der Baustelle liegen Gipssäcke, Staub und Schuhabdrücke. Steckdosen haben Kinderschutz und Befestigungsschraube.
- **Räume wirken echter:** weiche Schattenkanten, wo Wand auf Boden und Decke trifft, ein echter Wolkenhimmel, Parkett und Türzargen im fertigen Haus, Fenstergriffe, Werkbank und Kisten aus Sperrholz.
- **Blick nach draußen:** Um jede Baustelle stehen echte 3D-Nachbarhäuser mit Fenstern, Fensterläden und Kaminen, dazu eine Straße mit Gehsteig, geparkte Autos, Bäume und ein Gartenzaun. Durch sonnige Fenster fallen sichtbare Lichtbahnen mit schwebendem Staub.
- **Bäume und Horizont:** Laubbäume mit Ästen und klumpiger Krone in zwei Grüntönen und Tannen (Blender). Am Horizont liegen dunstige Hügel statt einer gemalten Häuserkulisse.
- **Draußen und oben:** Ziegeldächer als Fototextur (rot und anthrazit), Fassaden mit echter Putzstruktur, im Rohbau eine Betondecke statt glatter Farbe.
- **Leiter und Bierkisterl:** Stehleiter mit C-Profil, Antirutsch-Rillen, Stufenkappen, Gelenken, Spreizgurten und Werkzeugablage. Bierkisterl mit Rippen und Grifföffnungen, Flaschen mit Schulter, Etikett und Halsschleife.
- **Werkzeuge im Detail:** VDE-Schraubendreher mit Softgrip-Einlagen, zweipoliger Prüfer mit LED-Skala, Messgerät im Gummi-Holster mit Display, Akku-Bohrhammer mit Ladeanzeige, Lüftungsschlitzen und Gürtelclip (Fantasiemarke „VOLTA“), Kabelring mit NYM-Aufdruck.
- **Leistung:** Ausgeschaltete Lampen und Stirnlampe kosten keine Lichtberechnung, Schatten werden nur bei Bedarf neu gerendert, Fenster, Fensterläden, Hecken und Fahrbahnmarkierungen der Fahrt sind instanziert.

## Regeln
- Arbeiten unter Spannung, falscher Schutzleiter oder eine angebohrte verdeckte Leitung kosten ein Leben (3, mit Erste-Hilfe-Kasten 4).
- Markierte Bohrstellen zuerst mit dem Leitungssucher prüfen. Liegt eine Leitung dahinter, wird die Markierung versetzt.
- Deckenauslässe und hohe Außengeräte erreicht man nur von der Stehleiter.
- Fertig verlegte Stromkreise werden automatisch verputzt.
- Sterne: geschafft · ohne Stromschlag und mit höchstens 50 € Abzug · unter der Zielzeit.
- Werkstatt-Shop: Automatik-Abisolierzange, Profi-Bohrhammer, Kabelabroller, Erste-Hilfe-Kasten, LED-Stirnlampe Pro, Wago-Großpackung, Jausenbox XXL, Baustellenradio (weniger Stress), Transporter-Tuning.
- Kabel kostet Geld pro Meter (3×1,5: 0,90 €, 5×1,5: 1,40 €, 5×2,5: 2,20 €).

## Werkzeuge
Hand · Leiter · Leitungssucher · Bohrer · Kabel · Abisolierzange · Schraubendreher · Spannungsprüfer · Messgerät · Stirnlampe

## Technik
- `game.js` – Spiel (three.js r128, prozedurale Gebäude und Texturen, Tageszeit)
- `assets/props.glb` – Modelle aus Blender (Reiheneinbaugeräte, Schalterprogramm, Wallbox, Wechselrichter, Bewegungsmelder, Außengeräte, Stehleiter, Auto, Transporter mit Dachträger, Bierkisterl, Kaffeemaschine, Pylon, Funkgerät, Kollege, Pensionistin mit Rollator, Radfahrer, Mistkübel, Werkzeuge, Kabeltrommel, Werkzeugkoffer; Auto aus Seitenprofilen mit Radläufen, Baustellenradio mit Überrollkäfig, Kaffeevollautomat, Feuchtraumsteckdose mit Klappdeckel, Bewegungsmelder mit facettierter Linse, Kombizange). Bodenobjekte haben ihren Ursprung am Boden, damit nichts im Boden versinkt; `assets/props.draco.glb` ist dieselbe Datei Draco-komprimiert (0,75 statt 4,4 MB, wird zuerst geladen; `props.draco.glb.js` ist sie als Base64 für Hosts ohne .glb); `assets/props.glb.js` ist das Base64-Notfallpaket für das Öffnen per `file://`
- `assets/tex/` – Fototexturen von [Poly Haven](https://polyhaven.com) (CC0): beige_wall_001, concrete_floor_worn_001, brick_wall_001, asphalt_02, plywood, sparse_grass, laminate_floor_02, clay_roof_tiles_02 sowie der Himmel kloofendal_48d_partly_cloudy_puresky. Fehlen sie, nimmt das Spiel automatisch die prozeduralen Texturen
- `blender/build_assets.py` – erzeugt das GLB neu: `pip install bpy && python3 blender/build_assets.py`, danach `npx @gltf-transform/cli draco assets/props.glb assets/props.draco.glb`
