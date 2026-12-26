#!/bin/bash
# Startet den Routen-Server auf http://localhost:8080 (Beenden: Ctrl+C)
set -e
cd "$(dirname "$0")"
MOTIS=motis/v2.9.2/motis
"$MOTIS" import   # aktualisiert die Daten, falls nötig
exec "$MOTIS" server
