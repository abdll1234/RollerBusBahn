"""Sucht 1000 Fahrten durch Hamburg, bei denen sich ein Scooter lohnen könnte,
und vergleicht sie mit und ohne Scooter.

Eine Fahrt wird aufgenommen, wenn OHNE Scooter eines davon gilt:
  - langer_fussweg:   der Weg bis zur ersten Haltestelle ist lang
  - kurze_erste_fahrt: die erste Fahrt ist kurz und danach steigt man um

Ausgewählt wird nur nach der Route ohne Scooter. Deshalb zeigt das Ergebnis
ehrlich, wie oft der Scooter wirklich hilft. Scooter sind nur am Anfang erlaubt
(oder für die ganze Strecke), nicht nach der letzten Bahn.

Vorher starten: Scooter-Server (Port 8081) und MOTIS (Port 8080).
Aufruf:         python3 teste_fahrten.py
Ergebnis:       testfahrten.csv
"""

import csv
import json
import random
import statistics
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

MOTIS = "http://localhost:8080"
DATEI = "testfahrten.csv"

ANZAHL = 20
MAX_VERSUCHE = 20000
LANGER_FUSSWEG = 10     # Minuten bis zur ersten Haltestelle
KURZE_FAHRT = 8         # Minuten, die die erste Fahrt höchstens dauert
MAX_FUSSWEG = 30        # so weit darf MOTIS zu einer Haltestelle laufen
MAX_DAUER = 120         # längere Fahrten sind unrealistisch (z. B. Nachtpause)

# Montag. Muss im importierten Fahrplan liegen (60 Tage ab Import).
TAG = datetime(2026, 12, 28, tzinfo=ZoneInfo("Europe/Berlin"))

# Rechteck um Hamburg, wie in erzeuge.py
SUED, NORD = 53.45, 53.65
WEST, OST = 9.80, 10.20


def frage_motis(pfad, **parameter):
    adresse = f"{MOTIS}{pfad}?{urllib.parse.urlencode(parameter)}"
    with urllib.request.urlopen(adresse, timeout=60) as antwort:
        return json.load(antwort)


def zeitpunkt(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def beste_route(start, ziel, abfahrt, mit_scooter):
    """Gibt die Route zurück, die am frühesten ankommt (oder None)."""
    am_anfang = "WALK,RENTAL" if mit_scooter else "WALK"
    antwort = frage_motis(
        "/api/v5/plan",
        fromPlace=start,
        toPlace=ziel,
        time=abfahrt.isoformat(),
        preTransitModes=am_anfang,
        postTransitModes="WALK",
        directModes=am_anfang,
        maxPreTransitTime=MAX_FUSSWEG * 60,
        maxPostTransitTime=MAX_FUSSWEG * 60,
    )
    routen = antwort["itineraries"] + antwort["direct"]
    return min(routen, key=lambda r: zeitpunkt(r["endTime"]), default=None)


def minuten_bis_ankunft(route, abfahrt):
    """Zeit ab der gewünschten Abfahrt, also mit Warten am Anfang."""
    return round((zeitpunkt(route["endTime"]) - abfahrt).total_seconds() / 60)


def finde_grund(route):
    """Prüft, ob sich am Anfang der Route ein Scooter lohnen könnte."""
    abschnitte = route["legs"]
    fahrten = [a for a in abschnitte if a["mode"] != "WALK"]
    if not fahrten:
        return None  # nur zu Fuß

    fussweg = 0
    for abschnitt in abschnitte:
        if abschnitt["mode"] != "WALK":
            break
        fussweg += abschnitt["duration"]

    if fussweg >= LANGER_FUSSWEG * 60:
        return "langer_fussweg"
    if len(fahrten) >= 2 and fahrten[0]["duration"] <= KURZE_FAHRT * 60:
        return "kurze_erste_fahrt"
    return None


def beschreibe(route):
    teile = []
    for abschnitt in route["legs"]:
        minuten = round(abschnitt["duration"] / 60)
        if abschnitt["mode"] == "WALK":
            name = "Fuß"
        elif abschnitt["mode"] == "RENTAL":
            name = "Scooter"
        else:
            name = abschnitt.get("routeShortName") or abschnitt["mode"]
        teile.append(f"{name} {minuten}min")
    return " > ".join(teile)


def zufallspunkt():
    return f"{random.uniform(SUED, NORD):.5f},{random.uniform(WEST, OST):.5f}"


def pruefe_scooter():
    try:
        antwort = frage_motis(
            "/api/v1/rentals", min=f"{SUED},{WEST}", max=f"{NORD},{OST}")
    except urllib.error.URLError:
        sys.exit("MOTIS ist nicht erreichbar. Starte zuerst routing/start.sh")
    anzahl = len(antwort["vehicles"])
    if anzahl == 0:
        sys.exit("MOTIS kennt keine Scooter. Läuft der Server auf Port 8081?")
    print(anzahl, "Scooter in MOTIS geladen")


def sammle_fahrten():
    fahrten = []
    for _ in range(MAX_VERSUCHE):
        if len(fahrten) == ANZAHL:
            break
        start, ziel = zufallspunkt(), zufallspunkt()
        # Zufällige Abfahrt zwischen 7:00 und 19:59 Uhr
        abfahrt = TAG + timedelta(minutes=random.randint(7 * 60, 20 * 60 - 1))

        ohne = beste_route(start, ziel, abfahrt, mit_scooter=False)
        grund = finde_grund(ohne) if ohne else None
        if grund is None or minuten_bis_ankunft(ohne, abfahrt) > MAX_DAUER:
            continue
        mit = beste_route(start, ziel, abfahrt, mit_scooter=True)
        if mit is None:
            continue

        minuten_ohne = minuten_bis_ankunft(ohne, abfahrt)
        minuten_mit = minuten_bis_ankunft(mit, abfahrt)
        fahrten.append({
            "nr": len(fahrten) + 1,
            "grund": grund,
            "start": start,
            "ziel": ziel,
            "abfahrt": abfahrt.strftime("%Y-%m-%d %H:%M"),
            "minuten_ohne": minuten_ohne,
            "minuten_mit": minuten_mit,
            "ersparnis": minuten_ohne - minuten_mit,
            "scooter_am_anfang": "ja" if scooter_am_anfang(mit) else "nein",
            "route_ohne": beschreibe(ohne),
            "route_mit": beschreibe(mit),
        })
        if len(fahrten) % 100 == 0:
            print(len(fahrten), "Fahrten gefunden")
    return fahrten


def scooter_am_anfang(route):
    """Wahr, wenn das erste Fahrzeug der Route ein Scooter ist."""
    for abschnitt in route["legs"]:
        if abschnitt["mode"] != "WALK":
            return abschnitt["mode"] == "RENTAL"
    return False


def zeige_ergebnis(fahrten):
    print()
    for grund in ("langer_fussweg", "kurze_erste_fahrt"):
        gruppe = [f for f in fahrten if f["grund"] == grund]
        if not gruppe:
            continue
        am_anfang = sum(f["scooter_am_anfang"] == "ja" for f in gruppe)
        lohnt = sum(f["ersparnis"] >= 5 for f in gruppe)
        mitte = statistics.median(f["ersparnis"] for f in gruppe)
        print(f"{grund}: {len(gruppe)} Fahrten")
        print(f"  Scooter am Anfang:        {am_anfang}")
        print(f"  mindestens 5 min Vorteil: {lohnt}")
        print(f"  typische Ersparnis:       {mitte:.0f} min (Median)")


def main():
    random.seed(42)  # immer dieselben Fahrten, damit man vergleichen kann
    pruefe_scooter()
    fahrten = sammle_fahrten()
    if not fahrten:
        sys.exit("Keine Fahrten gefunden. Liegt TAG im importierten Fahrplan?")
    if len(fahrten) < ANZAHL:
        print("Achtung: nur", len(fahrten), "passende Fahrten gefunden")

    with open(DATEI, "w", newline="", encoding="utf-8") as datei:
        schreiber = csv.DictWriter(datei, fieldnames=fahrten[0].keys())
        schreiber.writeheader()
        schreiber.writerows(fahrten)

    zeige_ergebnis(fahrten)
    print("\nAlle Fahrten stehen in", DATEI)


if __name__ == "__main__":
    main()
