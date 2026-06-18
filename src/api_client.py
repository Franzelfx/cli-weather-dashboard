"""API-Client für Open-Meteo.

Kapselt alle HTTP-Aufrufe gegen die Wetter-API in einem eigenen Modul. Der Rest
der Anwendung weiß dadurch nichts über `requests`, URLs oder JSON-Strukturen –
er bekommt nur saubere Python-Dicts zurück.

👉 AUFGABE: Implementiere die markierten TODO-Stellen. Die Tests in
   tests/test_api_client.py verraten dir das genaue erwartete Verhalten.
"""

from __future__ import annotations

import requests

from config import settings


class WeatherAPIError(Exception):
    """Allgemeiner Fehler bei der Kommunikation mit der Wetter-API."""


class CityNotFoundError(WeatherAPIError):
    """Wird ausgelöst, wenn zu einem Städtenamen kein Ort gefunden wird."""


def geocode_city(city: str) -> dict:
    """Wandelt einen Städtenamen in Geokoordinaten um.

    Args:
        city: Name der Stadt, z.B. "Berlin".

    Returns:
        Dict mit den Schlüsseln ``name``, ``country``, ``latitude`` und
        ``longitude``.

    Raises:
        CityNotFoundError: Wenn kein Ort gefunden wurde.
        WeatherAPIError: Bei Netzwerk-/HTTP-Fehlern.
    """
    # TODO:
    #  1. Request an settings.GEOCODING_URL mit params
    #     {"name": city, "count": 1, "language": settings.LANGUAGE,
    #      "format": "json"} und timeout=settings.REQUEST_TIMEOUT.
    #  2. response.raise_for_status() – HTTP-Fehler in WeatherAPIError umwandeln
    #     (try/except requests.RequestException).
    #  3. results = response.json().get("results"); ist es leer -> CityNotFoundError.
    #  4. Das erste Ergebnis als Dict mit name/country/latitude/longitude zurückgeben.
    raise NotImplementedError("geocode_city ist noch nicht implementiert")


def get_current_weather(latitude: float, longitude: float, units: str = "metric") -> dict:
    """Holt die aktuellen Wetterdaten für eine Koordinate.

    Args:
        latitude: Breitengrad.
        longitude: Längengrad.
        units: "metric" (°C, km/h) oder "imperial" (°F, mph).

    Returns:
        Dict mit ``temperature``, ``apparent_temperature``, ``humidity``,
        ``wind_speed``, ``weather_code`` und ``units`` (selbst ein Dict mit den
        Einheiten-Strings).

    Raises:
        WeatherAPIError: Bei Netzwerk-/HTTP-Fehlern oder unerwarteter Antwort.
    """
    # TODO:
    #  1. params bauen: latitude, longitude,
    #     current="temperature_2m,apparent_temperature,relative_humidity_2m,"
    #             "wind_speed_10m,weather_code",
    #     timezone="auto".
    #  2. Bei units == "imperial": temperature_unit="fahrenheit",
    #     wind_speed_unit="mph" (sonst celsius / kmh).
    #  3. Request mit timeout, raise_for_status -> WeatherAPIError bei Fehler.
    #  4. payload["current"] und payload["current_units"] auslesen und das
    #     Ergebnis-Dict (siehe Docstring) zusammenbauen.
    raise NotImplementedError("get_current_weather ist noch nicht implementiert")


def fetch_weather(city: str, units: str = "metric") -> dict:
    """Komfort-Funktion: Geocoding + Wetterabruf in einem Schritt.

    Returns:
        Dict mit ``location`` (Ergebnis von :func:`geocode_city`) und
        ``weather`` (Ergebnis von :func:`get_current_weather`).
    """
    # TODO: geocode_city + get_current_weather kombinieren und
    #       {"location": ..., "weather": ...} zurückgeben.
    raise NotImplementedError("fetch_weather ist noch nicht implementiert")
