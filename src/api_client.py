"""API-Client für Open-Meteo.

Kapselt alle HTTP-Aufrufe gegen die Wetter-API in einem eigenen Modul. Der Rest
der Anwendung weiß dadurch nichts über `requests`, URLs oder JSON-Strukturen –
er bekommt nur saubere Python-Dicts zurück.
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
    params = {
        "name": city,
        "count": 1,
        "language": settings.LANGUAGE,
        "format": "json",
    }
    try:
        response = requests.get(
            settings.GEOCODING_URL, params=params, timeout=settings.REQUEST_TIMEOUT
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise WeatherAPIError(f"Geocoding fehlgeschlagen: {exc}") from exc

    results = response.json().get("results")
    if not results:
        raise CityNotFoundError(f"Keine Stadt gefunden für: {city!r}")

    place = results[0]
    return {
        "name": place["name"],
        "country": place.get("country", ""),
        "latitude": place["latitude"],
        "longitude": place["longitude"],
    }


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
    imperial = units == "imperial"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,apparent_temperature,relative_humidity_2m,"
            "wind_speed_10m,weather_code"
        ),
        "temperature_unit": "fahrenheit" if imperial else "celsius",
        "wind_speed_unit": "mph" if imperial else "kmh",
        "timezone": "auto",
    }
    if settings.API_KEY:
        params["apikey"] = settings.API_KEY

    try:
        response = requests.get(
            settings.FORECAST_URL, params=params, timeout=settings.REQUEST_TIMEOUT
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise WeatherAPIError(f"Wetterabruf fehlgeschlagen: {exc}") from exc

    payload = response.json()
    current = payload.get("current")
    current_units = payload.get("current_units", {})
    if not current:
        raise WeatherAPIError("Antwort der API enthielt keine aktuellen Wetterdaten.")

    return {
        "temperature": current["temperature_2m"],
        "apparent_temperature": current.get("apparent_temperature"),
        "humidity": current.get("relative_humidity_2m"),
        "wind_speed": current.get("wind_speed_10m"),
        "weather_code": current.get("weather_code"),
        "units": {
            "temperature": current_units.get("temperature_2m", "°C"),
            "wind_speed": current_units.get("wind_speed_10m", "km/h"),
            "humidity": current_units.get("relative_humidity_2m", "%"),
        },
    }


def fetch_weather(city: str, units: str = "metric") -> dict:
    """Komfort-Funktion: Geocoding + Wetterabruf in einem Schritt.

    Returns:
        Dict mit ``location`` (Ergebnis von :func:`geocode_city`) und
        ``weather`` (Ergebnis von :func:`get_current_weather`).
    """
    location = geocode_city(city)
    weather = get_current_weather(
        location["latitude"], location["longitude"], units=units
    )
    return {"location": location, "weather": weather}
