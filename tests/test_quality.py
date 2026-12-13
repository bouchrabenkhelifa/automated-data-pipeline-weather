"""Tests de l'étape de contrôle qualité."""

import pandas as pd
import pytest

from src.quality import quality_check


def test_quality_check_valid_data():
    """Test avec des données valides."""
    df = pd.DataFrame({
        "city": ["Anglet", "Anglet"],
        "datetime": pd.to_datetime(["2024-01-01 00:00", "2024-01-01 01:00"]),
        "temperature_c": [10.5, 11.0],
        "precipitation_mm": [0.0, 0.5],
        "wind_kmh": [15.0, 16.0],
        "is_rainy": [False, True],
        "ingested_at": ["2024-01-01T12:00:00", "2024-01-01T12:00:00"]
    })
    
    # Ne doit pas lever d'exception
    result = quality_check.fn(df)
    assert len(result) == 2


def test_quality_check_empty_dataframe():
    """Test avec un DataFrame vide."""
    df = pd.DataFrame()
    
    with pytest.raises(ValueError, match="DataFrame vide"):
        quality_check.fn(df)


def test_quality_check_null_values():
    """Test avec des valeurs nulles dans les colonnes critiques."""
    df = pd.DataFrame({
        "city": ["Anglet", "Anglet"],
        "datetime": pd.to_datetime(["2024-01-01 00:00", "2024-01-01 01:00"]),
        "temperature_c": [10.5, None],  # Valeur nulle
        "precipitation_mm": [0.0, 0.5],
        "wind_kmh": [15.0, 16.0],
        "is_rainy": [False, True],
        "ingested_at": ["2024-01-01T12:00:00", "2024-01-01T12:00:00"]
    })
    
    with pytest.raises(ValueError, match="valeur\\(s\\) nulle\\(s\\)"):
        quality_check.fn(df)


def test_quality_check_temperature_out_of_range():
    """Test avec température hors plage."""
    df = pd.DataFrame({
        "city": ["Anglet", "Anglet"],
        "datetime": pd.to_datetime(["2024-01-01 00:00", "2024-01-01 01:00"]),
        "temperature_c": [10.5, 60.0],  # 60°C hors plage
        "precipitation_mm": [0.0, 0.5],
        "wind_kmh": [15.0, 16.0],
        "is_rainy": [False, True],
        "ingested_at": ["2024-01-01T12:00:00", "2024-01-01T12:00:00"]
    })
    
    with pytest.raises(ValueError, match="Température hors plage"):
        quality_check.fn(df)


def test_quality_check_negative_precipitation():
    """Test avec précipitations négatives."""
    df = pd.DataFrame({
        "city": ["Anglet", "Anglet"],
        "datetime": pd.to_datetime(["2024-01-01 00:00", "2024-01-01 01:00"]),
        "temperature_c": [10.5, 11.0],
        "precipitation_mm": [0.0, -1.5],  # Précipitation négative
        "wind_kmh": [15.0, 16.0],
        "is_rainy": [False, True],
        "ingested_at": ["2024-01-01T12:00:00", "2024-01-01T12:00:00"]
    })
    
    with pytest.raises(ValueError, match="Précipitations négatives"):
        quality_check.fn(df)


def test_quality_check_duplicates():
    """Test avec doublons sur (city, datetime)."""
    df = pd.DataFrame({
        "city": ["Anglet", "Anglet"],
        "datetime": pd.to_datetime(["2024-01-01 00:00", "2024-01-01 00:00"]),  # Doublon
        "temperature_c": [10.5, 11.0],
        "precipitation_mm": [0.0, 0.5],
        "wind_kmh": [15.0, 16.0],
        "is_rainy": [False, True],
        "ingested_at": ["2024-01-01T12:00:00", "2024-01-01T12:00:00"]
    })
    
    with pytest.raises(ValueError, match="Doublons"):
        quality_check.fn(df)
