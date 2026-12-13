"""Étape de contrôle qualité des données."""

import logging

import pandas as pd
from prefect import task
from prefect.logging import get_run_logger
from prefect.exceptions import MissingContextError

from .config import TEMP_MIN, TEMP_MAX


@task
def quality_check(df: pd.DataFrame) -> pd.DataFrame:
    """
    Vérifie la qualité des données selon plusieurs règles.
    
    Args:
        df: DataFrame à vérifier.
    
    Returns:
        pd.DataFrame: Le DataFrame inchangé si toutes les règles sont respectées.
    
    Raises:
        ValueError: Si une ou plusieurs règles de qualité ne sont pas respectées.
    """
    try:
        logger = get_run_logger()
    except MissingContextError:
        logger = logging.getLogger(__name__)
    errors = []
    
    if df.empty:
        errors.append("DataFrame vide : aucune donnée à charger")
    
    if not df.empty:
        critical_columns = ["temperature_c", "precipitation_mm", "wind_kmh"]
        for col in critical_columns:
            if col in df.columns:
                null_count = df[col].isnull().sum()
                if null_count > 0:
                    errors.append(f"Colonne '{col}' : {null_count} valeur(s) nulle(s) détectée(s)")
        
        if "temperature_c" in df.columns:
            out_of_range = df[
                (df["temperature_c"] < TEMP_MIN) | (df["temperature_c"] > TEMP_MAX)
            ]
            if len(out_of_range) > 0:
                errors.append(
                    f"Température hors plage [{TEMP_MIN}, {TEMP_MAX}]°C : "
                    f"{len(out_of_range)} ligne(s) invalide(s)"
                )
        
        if "precipitation_mm" in df.columns:
            negative_precip = df[df["precipitation_mm"] < 0]
            if len(negative_precip) > 0:
                errors.append(
                    f"Précipitations négatives : {len(negative_precip)} ligne(s) invalide(s)"
                )
        
        if "city" in df.columns and "datetime" in df.columns:
            duplicates = df.duplicated(subset=["city", "datetime"], keep=False)
            duplicate_count = duplicates.sum()
            if duplicate_count > 0:
                errors.append(
                    f"Doublons sur (city, datetime) : {duplicate_count} ligne(s) dupliquée(s)"
                )
    
    if errors:
        error_message = "Contrôle qualité échoué :\n- " + "\n- ".join(errors)
        logger.error(error_message)
        raise ValueError(error_message)
    
    logger.info(f"Contrôle qualité OK ({len(df)} lignes)")
    return df
