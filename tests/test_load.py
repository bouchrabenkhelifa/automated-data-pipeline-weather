"""Tests de l'étape de chargement."""

import sqlite3
from pathlib import Path

import pandas as pd
import pytest

from src.load import load


@pytest.fixture
def sample_dataframe():
    """Crée un DataFrame d'exemple."""
    return pd.DataFrame({
        "city": ["Anglet", "Anglet", "Anglet"],
        "datetime": pd.to_datetime([
            "2024-01-01 00:00",
            "2024-01-01 01:00",
            "2024-01-01 02:00"
        ]),
        "temperature_c": [10.5, 11.0, 10.8],
        "precipitation_mm": [0.0, 0.5, 2.5],
        "wind_kmh": [15.0, 16.0, 14.5],
        "is_rainy": [False, True, True],
        "ingested_at": ["2024-01-01T12:00:00"] * 3
    })


def test_load_creates_table(tmp_path, sample_dataframe):
    """Test que load crée la table si elle n'existe pas."""
    db_path = tmp_path / "test_warehouse.db"
    
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr("src.load.DB_PATH", db_path)
        rows_loaded = load.fn(sample_dataframe)
    
    assert rows_loaded == 3
    assert db_path.exists()
    
    # Vérifier que la table existe
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='weather'")
    result = cursor.fetchone()
    conn.close()
    
    assert result is not None


def test_load_inserts_data(tmp_path, sample_dataframe):
    """Test que les données sont correctement insérées."""
    db_path = tmp_path / "test_warehouse.db"
    
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr("src.load.DB_PATH", db_path)
        rows_loaded = load.fn(sample_dataframe)
    
    # Vérifier le contenu de la table
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM weather")
    count = cursor.fetchone()[0]
    conn.close()
    
    assert count == 3


def test_load_idempotence(tmp_path, sample_dataframe):
    """Test de l'idempotence : recharger les mêmes données ne crée pas de doublons."""
    db_path = tmp_path / "test_warehouse.db"
    
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr("src.load.DB_PATH", db_path)
        
        # Première insertion
        rows_loaded_1 = load.fn(sample_dataframe)
        
        # Deuxième insertion (mêmes données)
        rows_loaded_2 = load.fn(sample_dataframe)
    
    assert rows_loaded_1 == 3
    assert rows_loaded_2 == 3
    
    # Vérifier qu'il n'y a toujours que 3 lignes (pas de doublons)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM weather")
    count = cursor.fetchone()[0]
    conn.close()
    
    assert count == 3


def test_load_upsert_updates(tmp_path):
    """Test que l'upsert met à jour les lignes existantes."""
    db_path = tmp_path / "test_warehouse.db"
    
    # Première version des données
    df1 = pd.DataFrame({
        "city": ["Anglet"],
        "datetime": pd.to_datetime(["2024-01-01 00:00"]),
        "temperature_c": [10.5],
        "precipitation_mm": [0.0],
        "wind_kmh": [15.0],
        "is_rainy": [False],
        "ingested_at": ["2024-01-01T12:00:00"]
    })
    
    # Deuxième version avec température différente
    df2 = pd.DataFrame({
        "city": ["Anglet"],
        "datetime": pd.to_datetime(["2024-01-01 00:00"]),
        "temperature_c": [12.0],  # Température mise à jour
        "precipitation_mm": [0.0],
        "wind_kmh": [15.0],
        "is_rainy": [False],
        "ingested_at": ["2024-01-01T13:00:00"]
    })
    
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr("src.load.DB_PATH", db_path)
        
        load.fn(df1)
        load.fn(df2)
    
    # Vérifier qu'il n'y a qu'une seule ligne avec la température mise à jour
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT temperature_c FROM weather WHERE city='Anglet' AND datetime='2024-01-01 00:00:00'")
    temperature = cursor.fetchone()[0]
    conn.close()
    
    assert temperature == 12.0
