"""Tests de l'étape d'extraction."""

import json
from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from src.extract import extract


def test_extract_success(tmp_path):
    """Test extraction réussie avec mock HTTP."""
    # Mock de la réponse API
    mock_response = Mock()
    mock_response.json.return_value = {
        "hourly": {
            "time": ["2024-01-01T00:00", "2024-01-01T01:00"],
            "temperature_2m": [10.5, 11.0],
            "precipitation": [0.0, 0.5],
            "wind_speed_10m": [15.0, 16.0]
        }
    }
    mock_response.raise_for_status.return_value = None
    
    # Patch de requests.get et du dossier RAW_DIR
    with patch("src.extract.requests.get", return_value=mock_response), \
         patch("src.extract.RAW_DIR", tmp_path):
        
        # Exécuter la tâche via .fn() pour éviter le moteur Prefect
        result_path = extract.fn()
        
        # Vérifications
        assert result_path.exists()
        assert result_path.parent == tmp_path
        assert result_path.name.startswith("meteo_")
        assert result_path.suffix == ".json"
        
        # Vérifier le contenu du fichier
        with open(result_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert "hourly" in data
        assert len(data["hourly"]["time"]) == 2


def test_extract_http_error(tmp_path):
    """Test extraction avec erreur HTTP."""
    # Mock d'une erreur HTTP
    mock_response = Mock()
    mock_response.raise_for_status.side_effect = Exception("HTTP 500")
    
    with patch("src.extract.requests.get", return_value=mock_response), \
         patch("src.extract.RAW_DIR", tmp_path):
        
        # Doit lever une exception
        with pytest.raises(Exception, match="HTTP 500"):
            extract.fn()
