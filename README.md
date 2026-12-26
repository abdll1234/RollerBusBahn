# RollerBusBahn

Schnellste Kombination aus E-Scooter, StadtRAD, Bus und Bahn in Hamburg.
Privates, nicht-kommerzielles Projekt.

## Stand

- [x] Bus und Bahn: Routen mit MOTIS (nur Soll-Fahrplan, keine Verspätungen)
- [ ] Strecken mit der hvv-App vergleichen
- [ ] Eigene Website
- [ ] Simulierte E-Scooter (GBFS)
- [ ] StadtRAD
- [ ] Parkverbotszonen und Zeitpuffer

## Starten

    ./routing/start.sh

Danach http://localhost:8080 öffnen. Beenden mit Ctrl+C.

## Dateien unter `routing/` (nicht in Git)

| Pfad | Quelle |
|---|---|
| `motis/v2.9.2/` | https://github.com/motis-project/motis/releases/tag/v2.9.2 (`motis-macos-arm64`) |
| `daten/osm/hamburg.osm.pbf` | https://download.geofabrik.de/europe/germany/hamburg.html |
| `daten/gtfs/hvv.gtfs.zip` | https://suche.transparenz.hamburg.de/ ("hvv Fahrplandaten (GTFS)", Stand 22.12.2026) |

MOTIS 2.10.2 und 2.11.4 starten auf macOS 14 nicht, deshalb 2.9.2.
Der Import umfasst 60 Tage ab dem Importtag (`num_days` in `config.yml`).

## Quellenangaben

- Fahrplan: Hamburger Verkehrsverbund (hvv), Datenlizenz Deutschland Namensnennung 2.0
- Karte: © OpenStreetMap-Mitwirkende, ODbL
