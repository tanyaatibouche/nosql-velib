# nosql-velib

Pipeline d'ingestion et de visualisation des données Vélib' en temps réel, basé sur une stack NoSQL orientée séries temporelles.

## Contexte

Ce projet collecte toutes les 2 minutes les données de disponibilité des stations Vélib' Métropole (Paris) depuis l'API Open Data de la Ville de Paris, les stocke dans **InfluxDB** (base de données NoSQL time-series) et les expose dans **Grafana** pour la visualisation.

### Données collectées par station

| Champ | Description |
|---|---|
| `bikes_available` | Nombre total de vélos disponibles |
| `docks_available` | Nombre de bornes libres |
| `mechanical` | Vélos mécaniques disponibles |
| `ebike` | Vélos électriques disponibles |
| `capacity` | Capacité totale de la station |
| `is_renting` | Station en service (1) ou non (0) |

Tags : `station_id`, `station_name`, `arrondissement`

### Architecture

```
API Open Data Paris
        │
        ▼
   ingest.py (Python)
        │  toutes les 2 min
        ▼
   InfluxDB 2.7
        │
        ▼
     Grafana
```

## Prérequis

- [Docker](https://docs.docker.com/get-docker/) + Docker Compose
- Python 3.10+

## Installation

### 1. Cloner le dépôt

```bash
git clone https://github.com/tanyaatibouche/nosql-velib.git
cd nosql-velib
```

### 2. Configurer les variables d'environnement

Créer un fichier `.env` à la racine du projet :

```env
INFLUXDB_USERNAME=admin
INFLUXDB_PASSWORD=motdepasse
INFLUXDB_ORG=velib
INFLUXDB_BUCKET=velib
INFLUXDB_TOKEN=mon-token-secret
INFLUXDB_URL=http://localhost:8086

GF_SECURITY_ADMIN_PASSWORD=motdepassegrafana
```

> Le `.env` est ignoré par git.

### 3. Démarrer les services (InfluxDB + Grafana)

```bash
docker compose -p influxdb-velib up -d
```

Vérifier que les conteneurs tournent :

```bash
docker ps
```

- InfluxDB : [http://localhost:8086](http://localhost:8086)
- Grafana : [http://localhost:3000](http://localhost:3000) (admin / mot de passe du `.env`)

### 4. Installer les dépendances Python

```bash
python -m venv venv
source venv/bin/activate      # Linux/macOS
# ou : venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 5. Lancer l'ingestion

```bash
python ingest.py
```

Le script tourne en boucle et affiche une confirmation à chaque cycle :

```
[2026-06-24 10:00:00] Récupération des données Vélib'...
[2026-06-24 10:00:01] 100 stations insérées ✓
```

## Utilisation de Grafana

1. Ouvrir [http://localhost:3000](http://localhost:3000)
2. Se connecter avec `admin` et le mot de passe défini dans `.env`
3. Ajouter une source de données **InfluxDB** :
   - URL : `http://influxdb:8086`
   - Organisation : valeur de `INFLUXDB_ORG`
   - Token : valeur de `INFLUXDB_TOKEN`
   - Bucket par défaut : valeur de `INFLUXDB_BUCKET`
4. Créer des dashboards avec des requêtes Flux, par exemple :

```flux
from(bucket: "velib")
  |> range(start: -1h)
  |> filter(fn: (r) => r._measurement == "velib")
  |> filter(fn: (r) => r._field == "bikes_available")
```

## Arrêter les services

```bash
docker compose -p influxdb-velib down
```

Pour supprimer également les volumes (données perdues) :

```bash
docker compose -p influxdb-velib down -v
```

## Structure du projet

```
nosql-velib/
├── docker-compose.yml   # Services InfluxDB et Grafana
├── ingest.py            # Script d'ingestion (boucle toutes les 2 min)
├── requirements.txt     # Dépendances Python
└── .env                 # Variables d'environnement (non versionné)
```

## Source des données

API Open Data Ville de Paris — jeu de données [`velib-disponibilite-en-temps-reel`](https://opendata.paris.fr/explore/dataset/velib-disponibilite-en-temps-reel)