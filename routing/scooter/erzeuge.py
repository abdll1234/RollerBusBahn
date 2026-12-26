import json
import random
import time

ADRESSE = "http://localhost:8081"

# Um diese Orte herum werden Scooter verteilt
ORTE = [
    ("Stellingen", 53.5995, 9.9334),
    ("Jungfernstieg", 53.5525, 9.9930),
    ("Altona", 53.5521, 9.9352),
    ("Dammtor", 53.5607, 9.9896),
    ("Billstedt", 53.5407, 10.1070),
]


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
scooter = []
for ort, lat, lon in ORTE:
    for nummer in range(20):
        scooter.append({
            "bike_id": f"{ort}-{nummer}",
            "lat": round(lat + random.uniform(-0.005, 0.005), 6),
            "lon": round(lon + random.uniform(-0.008, 0.008), 6),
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
