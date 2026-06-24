import os
from dotenv import load_dotenv
import requests

load_dotenv()
import time
from datetime import datetime, timezone
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS

INFLUXDB_URL = os.environ.get("INFLUXDB_URL", "http://localhost:8086")
INFLUXDB_TOKEN = os.environ["INFLUXDB_TOKEN"]
INFLUXDB_ORG = os.environ["INFLUXDB_ORG"]
INFLUXDB_BUCKET = os.environ["INFLUXDB_BUCKET"]

client = InfluxDBClient(url=INFLUXDB_URL, token=INFLUXDB_TOKEN, org=INFLUXDB_ORG)
write_api = client.write_api(write_options=SYNCHRONOUS)

def fetch_velib():
    url = "https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/velib-disponibilite-en-temps-reel/records?limit=100"
    response = requests.get(url, timeout=10)
    return response.json()["results"]

def ingest():
    print(f"[{datetime.now()}] Récupération des données Vélib'...")
    stations = fetch_velib()

    points = []
    for s in stations:
        point = (
            Point("velib")
            .tag("station_id", s["stationcode"])
            .tag("station_name", s["name"])
            .tag("arrondissement", s["nom_arrondissement_communes"])
            .field("bikes_available", s["numbikesavailable"])
            .field("docks_available", s["numdocksavailable"])
            .field("mechanical", s["mechanical"])
            .field("ebike", s["ebike"])
            .field("capacity", s["capacity"])
            .field("is_renting", 1 if s["is_renting"] == "OUI" else 0)
            .time(datetime.now(timezone.utc), WritePrecision.NS)
        )
        points.append(point)

    write_api.write(bucket=INFLUXDB_BUCKET, org=INFLUXDB_ORG, record=points)
    print(f"[{datetime.now()}] {len(points)} stations insérées ✓")

if __name__ == "__main__":
    while True:
        try:
            ingest()
        except Exception as e:
            print(f"Erreur : {e}")
        time.sleep(120)