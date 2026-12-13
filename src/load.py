"""Étape de chargement des données dans SQLite."""

import logging
import sqlite3
from pathlib import Path

import pandas as pd
from prefect import task
from prefect.logging import get_run_logger
from prefect.exceptions import MissingContextError

from .config import DB_PATH


@task
def load(df: pd.DataFrame) -> int:
    """
    Charge les données dans la base SQLite avec upsert idempotent.
    
    Args:
        df: DataFrame à charger.
    
    Returns:
        int: Nombre de lignes chargées.
    """
    try:
        logger = get_run_logger()
    except MissingContextError:
        logger = logging.getLogger(__name__)
    
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS weather (
                city TEXT NOT NULL,
                datetime TEXT NOT NULL,
                temperature_c REAL,
                precipitation_mm REAL,
                wind_kmh REAL,
                is_rainy INTEGER,
                ingested_at TEXT,
                PRIMARY KEY (city, datetime)
            )
        """)
        
        df_to_insert = df.copy()
        df_to_insert["datetime"] = df_to_insert["datetime"].dt.strftime("%Y-%m-%d %H:%M:%S")
        df_to_insert["is_rainy"] = df_to_insert["is_rainy"].astype(int)
        
        rows = df_to_insert[[
            "city", "datetime", "temperature_c", "precipitation_mm",
            "wind_kmh", "is_rainy", "ingested_at"
        ]].values.tolist()
        
        cursor.executemany("""
            INSERT OR REPLACE INTO weather 
            (city, datetime, temperature_c, precipitation_mm, wind_kmh, is_rainy, ingested_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, rows)
        
        conn.commit()
        rows_loaded = len(rows)
        logger.info(f"Chargement terminé : {rows_loaded} ligne(s) chargée(s) dans {DB_PATH}")
        
        return rows_loaded
        
    finally:
        conn.close()
