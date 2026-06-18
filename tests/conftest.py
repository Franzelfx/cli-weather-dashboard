"""Gemeinsame Test-Fixtures und Beispiel-Daten."""

import pytest


@pytest.fixture
def geocoding_response() -> dict:
    """Beispielantwort der Open-Meteo Geocoding-API für 'Berlin'."""
    return {
        "results": [
            {
                "name": "Berlin",
                "country": "Deutschland",
                "latitude": 52.52437,
                "longitude": 13.41053,
            }
        ]
    }


@pytest.fixture
def forecast_response() -> dict:
    """Beispielantwort der Open-Meteo Forecast-API (current weather)."""
    return {
        "current": {
            "temperature_2m": 18.3,
            "apparent_temperature": 17.1,
            "relative_humidity_2m": 65,
            "wind_speed_10m": 12.4,
            "weather_code": 3,
        },
        "current_units": {
            "temperature_2m": "°C",
            "wind_speed_10m": "km/h",
            "relative_humidity_2m": "%",
        },
    }


@pytest.fixture
def weather_data() -> dict:
    """Aufbereitete Daten, wie sie der Formatter erwartet."""
    return {
        "location": {
            "name": "Berlin",
            "country": "Deutschland",
            "latitude": 52.52,
            "longitude": 13.41,
        },
        "weather": {
            "temperature": 18.3,
            "apparent_temperature": 17.1,
            "humidity": 65,
            "wind_speed": 12.4,
            "weather_code": 3,
            "units": {
                "temperature": "°C",
                "wind_speed": "km/h",
                "humidity": "%",
            },
        },
    }
