"""Étape d'extraction des données depuis l'API Open-Meteo."""

import json
import logging
from datetime import datetime
from pathlib import Path

import requests
from prefect import task
from prefect.logging import get_run_logger
from prefect.exceptions import MissingContextError

from .config import API_URL, CITY, LAT, LON, RAW_DIR


@task(retries=3, retry_delay_seconds=10)
def extract() -> Path:
    """
    Extrait les données météo depuis l'API Open-Meteo.
    
    Returns:
        Path: Chemin du fichier JSON brut sauvegardé.
    """
    try:
        logger = get_run_logger()
    except MissingContextError:
        logger = logging.getLogger(__name__)
    
    params = {
        "latitude": LAT,
        "longitude": LON,
        "hourly": "temperature_2m,precipitation,wind_speed_10m",
        "timezone": "Europe/Paris",
        "forecast_days": 2
    }
    
    logger.info(f"Extraction des données météo pour {CITY} ({LAT}, {LON})")
    response = requests.get(API_URL, params=params, timeout=30)
    response.raise_for_status()
    
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    raw_path = RAW_DIR / f"meteo_{timestamp}.json"
    
    with open(raw_path, "w", encoding="utf-8") as f:
        json.dump(response.json(), f, indent=2, ensure_ascii=False)
    
    logger.info(f"Données brutes sauvegardées : {raw_path}")
    return raw_path
