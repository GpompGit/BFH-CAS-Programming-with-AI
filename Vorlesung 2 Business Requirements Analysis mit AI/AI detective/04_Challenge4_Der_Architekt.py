"""
Architektur-Vorschlag: Strategie-Spiel (CAS-Projekt, 2–3 Personen, 3 Monate)
Kontext-Realismus zuerst
3 Monate × 2–3 Leute mit Mischbackground heisst netto ca. 120–180 Personenstunden produktiv. Das ist kein Civilization, kein StarCraft. Realistisch ist ein rundenbasiertes 2D-Strategiespiel (à la "Into the Breach", "Slay the Spire" mit Hex-Grid, oder ein simples 4X-Light). Echtzeit-Multiplayer mit Netcode killt das Projekt.

1. Welche Komponenten

┌─────────────────────────────────────────────────────────┐
│  Client (Single-Page-Spiel im Browser)                  │
│  ├── Rendering / UI                                     │
│  ├── Input-Handling                                     │
│  └── Game-State-Anzeige                                 │
├─────────────────────────────────────────────────────────┤
│  Game Engine (Kernlogik, deterministisch)               │
│  ├── World/Map-Modell                                   │
│  ├── Turn-Manager                                       │
│  ├── Unit/Action-System                                 │
│  ├── KI-Gegner (heuristisch, kein ML!)                  │
│  └── Ruleset (Kosten, Kämpfe, Sieg-Bedingung)           │
├─────────────────────────────────────────────────────────┤
│  Persistenz                                             │
│  ├── Savegame (JSON, lokal in IndexedDB)                │
│  └── optional: Cloud-Save / Highscore-Service           │
├─────────────────────────────────────────────────────────┤
│  Assets                                                 │
│  └── Sprites, Sounds, Maps (statisch ausgeliefert)      │
└─────────────────────────────────────────────────────────┘
Bewusst weggelassen: Account-System, Echtzeit-Multiplayer, Matchmaking, Anti-Cheat, In-App-Käufe, eigene Engine.

2. Technologien (mit Begründung)
Komponente	Empfehlung	Warum
Engine	Phaser 3 (JS/TS) oder Godot 4	Phaser wenn Team JS-stark ist und Browser-only reicht (Zero-Install, einfaches Deployment). Godot wenn Team Lust auf Tooling-Editor hat — sein Scene-System nimmt euch viel Architektur-Arbeit ab. Nicht Unity/Unreal — Lernkurve frisst euer halbes Projekt.
Sprache	TypeScript (Phaser) oder GDScript (Godot)	TS gibt dem JS-Teil Typsicherheit, was bei Game-State entscheidend ist. Python wäre charmant (Pygame), aber Deployment & Performance sind Nachteile, und ihr findet später kaum jemanden, der's weiterführt.
State-Management	Reines Datenmodell + Reducer (kein Redux-Boilerplate)	Game-State als plain object, alle Aktionen gehen durch eine applyAction(state, action) Funktion. Macht Savegames, Undo und Tests trivial.
Build / Hosting	Vite + GitHub Pages oder Cloudflare Pages	Statisches Hosting, gratis, in 5 Minuten live. Kein Server nötig für Einzelspieler.
Cloud (optional)	Supabase oder Firebase für Highscores/Cloud-Save	Falls "etwas Cloud" genutzt werden soll: Auth + Postgres/Firestore in einem. Nicht AWS/Azure mit eigenem Backend — das ist allein ein Monatsprojekt.
Assets	Kenney.nl (CC0) + itch.io free packs	Eigene Pixel-Art zu zeichnen frisst Wochen. Asset-Beschaffung ist oft der heimliche Killer von Hobby-Spieleprojekten.
Tests	Vitest für die Engine-Logik, keine UI-Tests	Game-Logik ist deterministisch → super testbar. UI-Tests in Spielen sind den Aufwand nicht wert.
Projekt-Mgmt	GitHub Issues + Projects, wöchentlicher Sync	Kein Jira, kein Notion-Wiki-Wahn.
3. Grösstes technisches Risiko
Scope Creep über die Game-Loop hinaus.

Konkret: Das eigentliche Risiko ist nicht eine bestimmte Library oder Architekturentscheidung — es ist, dass das Team Monat 1 mit "schöner Architektur" verbringt (Map-Editor, Mod-System, Multiplayer-Vorbereitung, fancy ECS), und am Ende kein spielbares Spiel hat.

Mitigation: Nach Woche 4 muss eine spielbare Runde laufen — auch wenn sie hässlich ist, nur 3 Einheitstypen hat und der Gegner zufällig zieht. Erst wenn das steht, kommen Polish, KI-Verbesserung, mehr Inhalte.

Das zweitgrösste Risiko ist die KI des Gegners. Strategie-Spiele leben oder sterben damit. Plant von Anfang an 2 Wochen für eine simple, aber faire Heuristik-KI ein (Minimax mit Alpha-Beta auf einer reduzierten Repräsentation, oder regelbasiert nach "Bedrohung → reagieren"). Kein Reinforcement Learning in diesem Zeitrahmen.

4. Was ich für dieses Team NICHT empfehle
❌ Vermeiden	Warum
Unity oder Unreal	Engine-Lernkurve > Projektzeitrahmen. Asset-Pipeline und C#-/Blueprint-Setup fressen Wochen.
Eigene Engine / WebGL from scratch	Ihr baut ein Spiel, keine Engine. Hatten schon zu viele CAS-Projekte hier ihr Grab.
Echtzeit-Multiplayer	Netcode + Synchronisation + Cheat-Schutz = eigenes Diplom-Projekt. Falls Multiplayer: asynchron, rundenbasiert (Spielzustand wird nach jedem Zug serialisiert hochgeladen).
Microservices / Kubernetes	Ein Strategie-Spiel ist ein Frontend-Problem. Backend (falls überhaupt) ist ein einziger Cloud-Function-Endpoint.
ECS-Frameworks (bevy-ecs, ape-ecs)	Klingt cool, aber wenn ihr nicht aus dem Game-Dev kommt, baut ihr eine Woche Boilerplate, bevor irgendwas auf den Bildschirm kommt. Ein simpler state.units: Unit[] reicht für 1000 Einheiten locker.
Eigene Asset-Erstellung als Pflicht	Falls niemand im Team Pixel-Art-affin ist: Free-Asset-Packs nehmen, Logo selbst machen.
ML-basierte Gegner-KI	Trainings-Pipeline + Reward-Tuning sprengt jede Zeitplanung. Heuristik schlägt schlechtes ML jederzeit.
"Wir entscheiden Engine später"	Engine-Wahl in Woche 1 treffen, danach nicht mehr anfassen. Engine-Wechsel mid-project = Projekt tot.
TL;DR Empfehlung
TypeScript + Phaser 3 + Vite, gehostet auf GitHub Pages. Rundenbasiertes 2D-Strategiespiel, Hex- oder Quadrat-Grid, 3–5 Einheitstypen, heuristische Gegner-KI, Savegame als JSON. Free-Asset-Packs. Spielbarer Prototyp nach 4 Wochen, Rest ist Polish und Inhalte.

Wenn ihr wollt, kann ich daraus einen konkreten Wochenplan für die 12 Wochen ableiten oder das Skelett-Repo (Vite + Phaser + TS + ein erster Hex-Grid-Renderer) erstellen.




"""