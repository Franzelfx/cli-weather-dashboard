"""Tests für den API-Client.

Wir testen OHNE echte Netzwerkaufrufe, indem wir ``requests.get`` mocken.
So sind die Tests schnell, offline lauffähig und unabhängig vom Wetter. ;-)
"""

import pytest

from src import api_client
from src.api_client import (
    CityNotFoundError,
    WeatherAPIError,
    geocode_city,
    get_current_weather,
)


class _FakeResponse:
    """Minimaler Ersatz für ein ``requests.Response``-Objekt."""

    def __init__(self, json_data, status_ok=True):
        self._json = json_data
        self._status_ok = status_ok

    def json(self):
        return self._json

    def raise_for_status(self):
        if not self._status_ok:
            import requests

            raise requests.HTTPError("500 Server Error")


def test_geocode_city_parst_koordinaten(monkeypatch, geocoding_response):
    monkeypatch.setattr(
        api_client.requests, "get", lambda *a, **k: _FakeResponse(geocoding_response)
    )

    result = geocode_city("Berlin")

    assert result["name"] == "Berlin"
    assert result["country"] == "Deutschland"
    assert result["latitude"] == pytest.approx(52.52437)
    assert result["longitude"] == pytest.approx(13.41053)


def test_geocode_city_ohne_treffer_wirft_fehler(monkeypatch):
    monkeypatch.setattr(
        api_client.requests, "get", lambda *a, **k: _FakeResponse({"results": []})
    )

    with pytest.raises(CityNotFoundError):
        geocode_city("Atlantis-XYZ")


def test_get_current_weather_parst_felder(monkeypatch, forecast_response):
    monkeypatch.setattr(
        api_client.requests, "get", lambda *a, **k: _FakeResponse(forecast_response)
    )

    weather = get_current_weather(52.52, 13.41)

    assert weather["temperature"] == 18.3
    assert weather["humidity"] == 65
    assert weather["weather_code"] == 3
    assert weather["units"]["temperature"] == "°C"


def test_http_fehler_wird_zu_weatherapierror(monkeypatch):
    monkeypatch.setattr(
        api_client.requests,
        "get",
        lambda *a, **k: _FakeResponse({}, status_ok=False),
    )

    with pytest.raises(WeatherAPIError):
        geocode_city("Berlin")


def test_imperial_units_setzen_richtige_params(monkeypatch, forecast_response):
    captured = {}

    def fake_get(url, params=None, timeout=None):
        captured["params"] = params
        return _FakeResponse(forecast_response)

    monkeypatch.setattr(api_client.requests, "get", fake_get)

    get_current_weather(52.52, 13.41, units="imperial")

    assert captured["params"]["temperature_unit"] == "fahrenheit"
    assert captured["params"]["wind_speed_unit"] == "mph"
