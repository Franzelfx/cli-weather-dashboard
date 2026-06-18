# ✅ Lösung: CLI Weather Dashboard

Hier ist die komplette Musterlösung mit Erklärungen. Der identische, lauffähige
Code liegt auch im Branch `loesung` (`git checkout loesung`).

> 🧑‍🏫 **Für Trainer:innen:** Geh die drei Module in der Reihenfolge
> API-Client → Formatter → CLI durch. Jedes Modul ist für sich testbar, das
> macht die Live-Demo angenehm.

---

## 🧠 Architektur in einem Satz

> **CLI** parst Argumente → **API-Client** holt die Daten → **Formatter** macht
> sie hübsch. Jede Schicht weiß nur das Nötigste über die nächste.

Diese Trennung (Separation of Concerns) ist der eigentliche Lerninhalt:

- `config/settings.py` – **was** ist konfigurierbar (URLs, Defaults, Timeout).
- `src/api_client.py` – **woher** kommen die Daten (HTTP, JSON).
- `src/formatter.py` – **wie** sehen die Daten aus (Text, Emojis).
- `src/cli.py` – **wie** bedient man das Tool (Argumente, Exit-Codes).

---

## 1️⃣ `config/settings.py`

Bereits vorgegeben. Kernidee: Konfiguration kommt aus der Umgebung bzw. `.env`,
mit sinnvollen Defaults. `load_dotenv()` lädt die `.env`-Datei in `os.environ`.

```python
import os

from dotenv import load_dotenv

load_dotenv()  # liest .env, überschreibt aber keine echten Umgebungsvariablen

GEOCODING_URL = os.getenv("GEOCODING_URL", "https://geocoding-api.open-meteo.com/v1/search")
FORECAST_URL = os.getenv("FORECAST_URL", "https://api.open-meteo.com/v1/forecast")
API_KEY = os.getenv("OPENMETEO_API_KEY", "")

DEFAULT_CITY = os.getenv("DEFAULT_CITY", "Berlin")
DEFAULT_UNITS = os.getenv("DEFAULT_UNITS", "metric")
LANGUAGE = os.getenv("LANGUAGE", "de")
REQUEST_TIMEOUT = float(os.getenv("REQUEST_TIMEOUT", "10"))
```

> 🔐 **Secrets-Regel:** Echte Keys gehören in `.env` – und `.env` steht in
> `.gitignore`. Eingecheckt wird nur `.env.example` als Vorlage.

---

## 2️⃣ `src/api_client.py`

```python
from __future__ import annotations

import requests

from config import settings


class WeatherAPIError(Exception):
    """Allgemeiner Fehler bei der Kommunikation mit der Wetter-API."""


class CityNotFoundError(WeatherAPIError):
    """Wird ausgelöst, wenn zu einem Städtenamen kein Ort gefunden wird."""


def geocode_city(city: str) -> dict:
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
    location = geocode_city(city)
    weather = get_current_weather(
        location["latitude"], location["longitude"], units=units
    )
    return {"location": location, "weather": weather}
```

**Worauf es ankommt:**

- **Eigene Exceptions** (`WeatherAPIError`, `CityNotFoundError`) statt nackter
  `requests`-Fehler nach oben durchzureichen. Die CLI fängt nur *eine* Sorte
  Fehler ab und bleibt sauber.
- **Timeout** nie vergessen – sonst hängt das Tool bei Netzwerkproblemen ewig.
- Das **JSON-Parsing** bleibt hier gekapselt. Die nächste Schicht bekommt ein
  klares Python-Dict, keine API-Eigenheiten.

---

## 3️⃣ `src/formatter.py`

```python
from __future__ import annotations

WEATHER_CODES: dict[int, tuple[str, str]] = {
    0: ("Klarer Himmel", "☀️"),
    1: ("Überwiegend klar", "🌤️"),
    2: ("Teilweise bewölkt", "⛅"),
    3: ("Bedeckt", "☁️"),
    45: ("Nebel", "🌫️"), 48: ("Reifnebel", "🌫️"),
    51: ("Leichter Nieselregen", "🌦️"), 53: ("Nieselregen", "🌦️"),
    55: ("Starker Nieselregen", "🌧️"),
    61: ("Leichter Regen", "🌦️"), 63: ("Regen", "🌧️"), 65: ("Starker Regen", "🌧️"),
    71: ("Leichter Schneefall", "🌨️"), 73: ("Schneefall", "🌨️"),
    75: ("Starker Schneefall", "❄️"),
    80: ("Leichte Regenschauer", "🌦️"), 81: ("Regenschauer", "🌧️"),
    82: ("Heftige Regenschauer", "⛈️"),
    95: ("Gewitter", "⛈️"), 96: ("Gewitter mit leichtem Hagel", "⛈️"),
    99: ("Gewitter mit starkem Hagel", "⛈️"),
    # … vollständige Tabelle im Branch `loesung`
}


def describe_weather_code(code: int | None) -> tuple[str, str]:
    if code is None:
        return ("Unbekannt", "❓")
    return WEATHER_CODES.get(code, ("Unbekannt", "❓"))


def format_weather(data: dict) -> str:
    location = data["location"]
    weather = data["weather"]
    units = weather["units"]

    description, emoji = describe_weather_code(weather["weather_code"])

    place = location["name"]
    if location.get("country"):
        place = f"{place}, {location['country']}"

    lines = [
        f"{emoji}  Wetter in {place}",
        f"   {description}",
        "",
        f"   🌡️  Temperatur:    {weather['temperature']} {units['temperature']}",
    ]
    if weather.get("apparent_temperature") is not None:
        lines.append(
            f"   🤚 Gefühlt:       {weather['apparent_temperature']} "
            f"{units['temperature']}"
        )
    if weather.get("humidity") is not None:
        lines.append(f"   💧 Luftfeuchte:   {weather['humidity']} {units['humidity']}")
    if weather.get("wind_speed") is not None:
        lines.append(f"   💨 Wind:          {weather['wind_speed']} {units['wind_speed']}")

    inner = max(_display_width(line) for line in lines) + 1
    top = "┌" + "─" * (inner + 1) + "┐"
    bottom = "└" + "─" * (inner + 1) + "┘"
    boxed = [top]
    for line in lines:
        padding = inner - _display_width(line)
        boxed.append("│ " + line + " " * padding + "│")
    boxed.append(bottom)
    return "\n".join(boxed)


def _display_width(text: str) -> int:
    """Annäherung an die sichtbare Breite (Emojis zählen ~2 Zellen)."""
    width = 0
    for char in text:
        code = ord(char)
        if code in (0xFE0F, 0x200D):  # Variation Selector / Zero-Width-Joiner
            continue
        width += 2 if code > 0x2500 else 1
    return width
```

**Worauf es ankommt:**

- Der Formatter macht **keine** API-Aufrufe – er bekommt fertige Daten und gibt
  einen String zurück. Dadurch ist er ohne Netzwerk testbar.
- Optionale Felder defensiv mit `.get(...)` / `is not None` behandeln.
- Die exakte Terminalbreite von Emojis ist knifflig – die kleine Heuristik
  `_display_width` reicht fürs Workshop-Ziel. (Ein schönes Bonus-Refactoring!)

---

## 4️⃣ `src/cli.py`

```python
from __future__ import annotations

import argparse
import json
import sys

from config import settings
from src.api_client import WeatherAPIError, fetch_weather
from src.formatter import format_weather


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="weather",
        description="🌤️  Zeigt das aktuelle Wetter für eine Stadt im Terminal an.",
    )
    parser.add_argument("city", nargs="?", default=settings.DEFAULT_CITY,
                        help=f"Name der Stadt (Standard: {settings.DEFAULT_CITY}).")
    parser.add_argument("-u", "--units", choices=["metric", "imperial"],
                        default=settings.DEFAULT_UNITS,
                        help="Einheiten: metric (°C, km/h) oder imperial (°F, mph).")
    parser.add_argument("--json", action="store_true",
                        help="Rohdaten als JSON statt formatierter Box ausgeben.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        data = fetch_weather(args.city, units=args.units)
    except WeatherAPIError as exc:
        print(f"❌ Fehler: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(format_weather(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

**Worauf es ankommt:**

- `nargs="?"` macht `city` optional und greift auf den `.env`-Default zurück.
- Fehler landen auf **stderr**, Erfolg auf **stdout** – so kann man die Ausgabe
  z.B. nach `jq` pipen, ohne dass Fehlermeldungen stören.
- `main()` gibt einen **Exit-Code** zurück (`0`/`1`). `raise SystemExit(main())`
  reicht ihn ans Betriebssystem weiter (`echo $?`).
- `argv` als Parameter macht `main` **testbar** (man kann Argumente injizieren).

---

## 🧪 Die Tests verstehen

Der Trick bei den API-Tests: Wir ersetzen `requests.get` per `monkeypatch`
durch eine Fake-Funktion, die ein vorbereitetes Objekt zurückgibt. So laufen die
Tests **offline, schnell und deterministisch** – unabhängig vom echten Wetter.

```python
def test_geocode_city_parst_koordinaten(monkeypatch, geocoding_response):
    monkeypatch.setattr(
        api_client.requests, "get", lambda *a, **k: _FakeResponse(geocoding_response)
    )
    result = geocode_city("Berlin")
    assert result["latitude"] == pytest.approx(52.52437)
```

> 💡 **Lehrmoment:** Genau *weil* die HTTP-Aufrufe im API-Client gekapselt sind,
> lässt sich hier sauber mocken. Gutes Design macht Tests einfach.

---

## ▶️ Verifikation

```bash
$ pytest
11 passed ✅

$ python -m src.cli Berlin
┌───────────────────────────────────┐
│ ☁️  Wetter in Berlin, Deutschland │
│ ...                               │
└───────────────────────────────────┘

$ python -m src.cli Quatschstadt123; echo "Exit: $?"
❌ Fehler: Keine Stadt gefunden für: 'Quatschstadt123'
Exit: 1
```

Geschafft! 🎉
