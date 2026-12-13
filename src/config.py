"""Configuration et constantes du pipeline météo."""

import os
from pathlib import Path

# Configuration de la ville par défaut
CITY: str = os.getenv("CITY", "Anglet")
LAT: float = float(os.getenv("LAT", "43.48"))
LON: float = float(os.getenv("LON", "-1.52"))

# API Open-Meteo
API_URL: str = "https://api.open-meteo.com/v1/forecast"

# Chemins des données
RAW_DIR: Path = Path("data/raw")
DB_PATH: Path = Path("data/warehouse.db")

# Seuils de qualité
TEMP_MIN: float = -40.0
TEMP_MAX: float = 50.0
