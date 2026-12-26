# AGENTS.md: Arbeitsregeln für RollerBusBahn

Für KI-Assistenten (Claude Code, Codex, Cursor, Copilot) und für alle, die neu ins Projekt kommen.
Bewusst kurz, weil die Datei in jede Sitzung geladen wird. Der Stand steht in der README, nicht hier.

## Was das Projekt ist

Routenplaner für Hamburg: die schnellste Kombination aus E-Scooter, StadtRAD, Bus und Bahn.
Privat und nicht kommerziell. Entwickelt auf macOS mit Apple Silicon (`motis-macos-arm64`).

Bisher gibt es nur `routing/`: einen lokalen MOTIS-Server für Bus und Bahn (Soll-Fahrplan, keine
Verspätungen) und einen simulierten Scooter-Feed im GBFS-Format.

## Befehle

```
./routing/start.sh                          # MOTIS: Daten importieren, dann Server auf http://localhost:8080
cd routing/scooter && python3 erzeuge.py    # Scooter-Feed neu erzeugen, schreibt nach feed/
```

`erzeuge.py` muss aus `routing/scooter/` laufen, der Zielpfad `feed/` ist relativ.

MOTIS erwartet den Feed unter `http://localhost:8081/gbfs.json` (`config.yml`). Wie der Feed dort
bereitgestellt wird, steht noch nicht im Repo: nachfragen, nicht raten.

## Aufbau

```
routing/config.yml           MOTIS-Konfiguration, Pfade relativ zu routing/
routing/start.sh             Import und Serverstart
routing/scooter/erzeuge.py   erzeugt den simulierten Feed
routing/scooter/feed/        erzeugte GBFS-Dateien
.github/workflows/           automatische Prüfung bei jedem Push
```

Nicht in Git, Quellen und Versionen stehen in der README:
`routing/motis/`, `routing/daten/`, `routing/data/`.

## Regeln

- **Große Dateien bleiben draußen.** Das MOTIS-Programm, die OSM-Karte und der hvv-Fahrplan werden
  nie eingecheckt und nicht ohne Rückfrage heruntergeladen.
- **MOTIS bleibt auf 2.9.2.** 2.10.2 und 2.11.4 starten auf macOS 14 nicht. Die Version steht in
  `config.yml`, `start.sh` und der README. Bei einem Wechsel alle drei Stellen ändern.
- **Der Server bleibt lokal.** `host: 127.0.0.1` in `config.yml` ist Absicht.
- **Den Feed nicht von Hand ändern.** `feed/*.json` entsteht aus `erzeuge.py`. Erst das Skript
  ändern, dann neu erzeugen, beides zusammen committen. Die Prüfung auf GitHub vergleicht beide.
- **Simuliert bleibt als simuliert erkennbar.** Die Scooter sind erfunden (`random.seed(1)`), der
  Feed heißt deshalb „Test-Scooter (simuliert)“. Nie als echte Anbieterdaten ausgeben.
- **Jede Datenquelle bekommt eine Quellenangabe.** Neue Quelle heißt neuer Eintrag mit Lizenz unter
  „Quellenangaben“ in der README.
- **Keine Schlüssel ins Repo.** `.env` ist in `.gitignore`, nur `.env.example` darf hinein.
- **Keine neuen Abhängigkeiten ohne Rückfrage.** `erzeuge.py` kommt mit der
  Python-Standardbibliothek aus.

## Prüfen

- Nach Änderungen an `erzeuge.py`: neu erzeugen. Das Skript meldet, wie viele Scooter es
  gespeichert hat.
- Nach Änderungen an `config.yml` oder `start.sh`: `./routing/start.sh` starten und
  http://localhost:8080 öffnen. Das geht nur mit den großen Dateien aus der README.
- Bei jedem Push prüft `.github/workflows/pruefen.yml` die Syntax aller Skripte und ob der Feed
  zum Skript passt. Der zweite Teil geht auch lokal:

```
cd routing/scooter && python3 erzeuge.py
git diff --exit-code -I '"last_updated"' -- feed
```

## Sprache

Deutsch: README, Kommentare, Namen im Code (`speichern`, `ADRESSE`) und Commit-Nachrichten.
