"""Orchestration du pipeline météo avec Prefect."""

from prefect import flow

from .extract import extract
from .transform import transform
from .quality import quality_check
from .load import load


@flow(name="pipeline-meteo", log_prints=True)
def weather_pipeline() -> int:
    """
    Flow Prefect qui orchestre le pipeline ETL météo complet.
    
    Le pipeline enchaîne les étapes :
    1. Extract : récupération des données depuis l'API
    2. Transform : transformation en DataFrame
    3. Quality Check : validation des règles de qualité
    4. Load : chargement dans SQLite
    
    Si quality_check échoue, load ne sera jamais exécuté.
    
    Returns:
        int: Nombre de lignes chargées dans la base de données.
    """
    raw_path = extract()
    df = transform(raw_path)
    df_validated = quality_check(df)
    rows_loaded = load(df_validated)
    
    return rows_loaded
