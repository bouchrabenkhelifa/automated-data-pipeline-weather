"""Tests de l'étape de transformation."""

import json
from pathlib import Path

import pandas as pd
import pytest

from src.transform import transform


@pytest.fixture
def sample_json_file(tmp_path):
    """Crée un fichier JSON d'exemple."""
    data = {
        "hourly": {
            "time": [
                "2024-01-01T00:00",
                "2024-01-01T01:00",
                "2024-01-01T02:00"
            ],
            "temperature_2m": [10.5, 11.0, 10.8],
            "precipitation": [0.0, 0.5, 2.5],
            "wind_speed_10m": [15.0, 16.0, 14.5]
        }
    }
    
    json_path = tmp_path / "test_meteo.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f)
    
    return json_path


def test_transform_columns(sample_json_file):
    """Test que la transformation renomme correctement les colonnes."""
    df = transform.fn(sample_json_file)
    
    expected_columns = [
        "datetime", "temperature_c", "precipitation_mm", 
        "wind_kmh", "city", "is_rainy", "ingested_at"
    ]
    
    assert list(df.columns) == expected_columns


def test_transform_types(sample_json_file):
    """Test que les types de données sont corrects."""
    df = transform.fn(sample_json_file)
    
    assert pd.api.types.is_datetime64_any_dtype(df["datetime"])
    assert pd.api.types.is_float_dtype(df["temperature_c"])
    assert pd.api.types.is_float_dtype(df["precipitation_mm"])
    assert pd.api.types.is_float_dtype(df["wind_kmh"])
    assert pd.api.types.is_bool_dtype(df["is_rainy"])
    assert pd.api.types.is_string_dtype(df["city"])


def test_transform_is_rainy(sample_json_file):
    """Test de la colonne dérivée is_rainy."""
    df = transform.fn(sample_json_file)
    
    # Première ligne : 0.0 mm → False
    assert df.iloc[0]["is_rainy"] == False
    # Deuxième ligne : 0.5 mm → True
    assert df.iloc[1]["is_rainy"] == True
    # Troisième ligne : 2.5 mm → True
    assert df.iloc[2]["is_rainy"] == True


def test_transform_city_and_ingested_at(sample_json_file):
    """Test de la présence des colonnes city et ingested_at."""
    df = transform.fn(sample_json_file)
    
    assert "city" in df.columns
    assert "ingested_at" in df.columns
    assert all(df["city"].notna())
    assert all(df["ingested_at"].notna())


def test_transform_row_count(sample_json_file):
    """Test que le nombre de lignes est préservé."""
    df = transform.fn(sample_json_file)
    
    assert len(df) == 3
