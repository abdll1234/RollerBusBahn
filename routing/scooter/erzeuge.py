import json
import random
import time

ADRESSE = "http://localhost:8081"

ANZAHL = 5000

# Rechteck um Hamburg
SUED, NORD = 53.45, 53.65
WEST, OST = 9.80, 10.20


def speichern(name, daten):
    # Jede GBFS-Datei hat denselben Rahmen, nur "data" ist anders
    inhalt = {
        "last_updated": int(time.time()),
        "ttl": 60,
        "version": "2.3",
        "data": daten,
    }
    with open(f"feed/{name}.json", "w", encoding="utf-8") as datei:
        json.dump(inhalt, datei, indent=2, ensure_ascii=False)


random.seed(1)  # immer dieselben Positionen, gut zum Testen

# zufällige Generierung von 5000 Rollern in Hamburg
# Unrealistische Standorte können vorkommen, da nur ein Rechteck und keine genauen Geodaten von Hamburg gegeben sind. 
scooter = []
for nummer in range(ANZAHL):
    scooter.append({
        "bike_id": f"scooter-{nummer}",
        "lat": round(random.uniform(SUED, NORD), 6),
        "lon": round(random.uniform(WEST, OST), 6),
        "is_reserved": False,
        "is_disabled": False,
        "vehicle_type_id": "scooter",
        "current_range_meters": random.randint(5000, 30000),
    })


speichern("system_information", {
    "system_id": "test-scooter",
    "language": "de",
    "name": "Test-Scooter (simuliert)",
    "timezone": "Europe/Berlin",
})

speichern("vehicle_types", {"vehicle_types": [{
    "vehicle_type_id": "scooter",
    "form_factor": "scooter_standing",
    "propulsion_type": "electric",
    "max_range_meters": 30000,
    "name": "E-Scooter",
}]})

speichern("free_bike_status", {"bikes": scooter})

namen = ["system_information", "vehicle_types", "free_bike_status"]
speichern("gbfs", {"de": {"feeds": [
    {"name": n, "url": f"{ADRESSE}/{n}.json"} for n in namen
]}})

print(len(scooter), "Scooter gespeichert")
