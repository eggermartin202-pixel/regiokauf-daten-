# Prompt für Claude Code auf deinem PC

**Voraussetzungen:** Unity Hub mit **Unity 6 (6000.x)** ist installiert. Außerdem ein leeres Projekt aus der Vorlage
**„Universal 3D“**, angelegt über Unity Hub → New Project. Entpacke den Ordner `Assets/Scripts` aus dem ZIP in den
`Assets`-Ordner dieses Projekts. Öffne dann im Projektordner ein Terminal, starte `claude` und füge den Text unten ein.

---

```
Du arbeitest in einem Unity-6-Projekt (URP). Unter Assets/Scripts liegen Skripte für einen
Ski-Horror-Prototyp: SkierController, LanzerAI, SnowInflationDeath, SkiPickup, ChaseCamera,
PrototypeHUD und Editor/LanzerSceneBuilder. Mach das Spiel spielbar:

1. Füge in Packages/manifest.json das Paket "com.unity.ai.navigation" hinzu (aktuelle 2.x-Version),
   falls es fehlt.
2. Setze in ProjectSettings/ProjectSettings.asset den Wert activeInputHandler auf 2 (= Both),
   denn die Skripte nutzen UnityEngine.Input.
3. Starte Unity im Batchmode, um zu kompilieren und die Szene zu bauen. Den Editor-Pfad findest du
   über den Unity Hub, unter Windows meist
   "C:\Program Files\Unity\Hub\Editor\<Version>\Editor\Unity.exe":
   Unity -batchmode -quit -projectPath . -executeMethod LanzerSceneBuilder.Build -logFile build.log
   Das Unity-Fenster muss dafür geschlossen sein.
4. Lies build.log. Behebe jeden Kompilierfehler direkt in den Skripten und wiederhole Schritt 3,
   bis "Lanzer: Prototyp-Szene gebaut" im Log steht. Ändere dabei nicht das Spieldesign: Wer bei
   einem Lanzer stürzt, verliert einen Ski. Zu Fuß ist man langsamer als der Lanzer, auf Skiern schneller.
5. Sag mir danach, dass ich Unity öffnen, Assets/Scenes/Prototyp.unity laden und Play drücken soll.
   Steuerung: A/D lenken, S bremsen, Leertaste hämmern zum Aufstehen, WASD zu Fuß.

Wenn ich dir später beschreibe, was sich beim Spielen falsch anfühlt (zu schnell, Sturz löst
nicht aus, Lanzer bleibt hängen), passe die Werte in den Skripten oder im LanzerSceneBuilder an
und baue die Szene neu. Plan und Meilensteine stehen in PLAN.md.
```
