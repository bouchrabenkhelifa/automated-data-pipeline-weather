"""Étape de transformation des données JSON en DataFrame."""

import json
import logging
from datetime import datetime
from pathlib import Path

import pandas as pd
from prefect import task
from prefect.logging import get_run_logger
from prefect.exceptions import MissingContextError

from .config import CITY


@task
def transform(raw_path: Path) -> pd.DataFrame:
    """
    Transforme le JSON brut en DataFrame pandas nettoyé.
    
    Args:
        raw_path: Chemin du fichier JSON brut.
    
    Returns:
        pd.DataFrame: Données transformées avec colonnes renommées et dérivées.
    """
    try:
        logger = get_run_logger()
    except MissingContextError:
        logger = logging.getLogger(__name__)
    
    with open(raw_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    df = pd.DataFrame(data["hourly"])
    
    df = df.rename(columns={
        "time": "datetime",
        "temperature_2m": "temperature_c",
        "precipitation": "precipitation_mm",
        "wind_speed_10m": "wind_kmh"
    })
    
    df["datetime"] = pd.to_datetime(df["datetime"])
    
    df["city"] = CITY
    df["is_rainy"] = df["precipitation_mm"] > 0.1
    df["ingested_at"] = datetime.now().isoformat()
    
    logger.info(f"Transformation terminée : {len(df)} lignes, {len(df.columns)} colonnes")
    return df
