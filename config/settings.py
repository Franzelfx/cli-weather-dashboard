"""Zentrale Konfiguration für das CLI Weather Dashboard.

Liest Einstellungen aus Umgebungsvariablen (bzw. der `.env`-Datei) und stellt
sie als einfache Python-Konstanten bereit. So liegt die Konfiguration an einer
Stelle und nicht verstreut im Code.
"""

import os

from dotenv import load_dotenv

# Lädt Variablen aus einer .env-Datei im Projektverzeichnis in die Umgebung.
# Vorhandene echte Umgebungsvariablen werden NICHT überschrieben.
load_dotenv()


def _get_bool(name: str, default: bool) -> bool:
    """Liest eine Umgebungsvariable als Boolean ('1', 'true', 'yes')."""
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


# --- API-Endpunkte (Open-Meteo, kein API-Key nötig) ---------------------------
GEOCODING_URL = os.getenv(
    "GEOCODING_URL", "https://geocoding-api.open-meteo.com/v1/search"
)
FORECAST_URL = os.getenv("FORECAST_URL", "https://api.open-meteo.com/v1/forecast")

# Optionaler API-Key: Open-Meteo braucht keinen, aber wir zeigen hier, wie man
# einen Key sauber aus der .env zieht (z.B. für die kommerzielle API-Variante).
API_KEY = os.getenv("OPENMETEO_API_KEY", "")

# --- Standardwerte für die CLI ------------------------------------------------
DEFAULT_CITY = os.getenv("DEFAULT_CITY", "Berlin")
DEFAULT_UNITS = os.getenv("DEFAULT_UNITS", "metric")  # "metric" oder "imperial"
LANGUAGE = os.getenv("LANGUAGE", "de")

# Timeout für HTTP-Requests in Sekunden.
REQUEST_TIMEOUT = float(os.getenv("REQUEST_TIMEOUT", "10"))

# Farbige Ausgabe im Terminal an/aus.
USE_COLOR = _get_bool("USE_COLOR", True)
