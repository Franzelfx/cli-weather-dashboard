# 📋 Aufgabe: CLI Weather Dashboard

Baue ein Kommandozeilen-Tool, das zu einer Stadt das **aktuelle Wetter** abruft
und schön formatiert ausgibt. Das Grundgerüst ist vorhanden – du füllst die
markierten `# TODO`-Stellen aus, bis **alle Tests grün** sind und das Tool
live funktioniert.

> ⏱️ Richtwert: 60–90 Minuten
> 🧩 Schwierigkeit: Einsteiger → Fortgeschrittene Einsteiger

---

## 🎯 Ziel

Am Ende soll das hier funktionieren:

```bash
$ python -m src.cli Berlin
┌───────────────────────────────────┐
│ ☁️  Wetter in Berlin, Deutschland │
│    Bedeckt                        │
│                                   │
│    🌡️  Temperatur:    21.5 °C     │
│    🤚 Gefühlt:       22.1 °C      │
│    💧 Luftfeuchte:   72 %         │
│    💨 Wind:          10.9 km/h    │
└───────────────────────────────────┘
```

Und:

```bash
$ pytest
11 passed ✅
```

---

## 🧰 Setup

Siehe [README.md](README.md). Kurzfassung:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Tipp: Lass dir die Tests im Watch-Modus anzeigen und arbeite dich von rot zu
grün vor.

---

## 🌐 Die API (Open-Meteo, kein Key nötig)

Wir brauchen zwei Aufrufe:

### 1. Geocoding – Stadtname → Koordinaten

```
GET https://geocoding-api.open-meteo.com/v1/search?name=Berlin&count=1&language=de&format=json
```

Antwort (gekürzt):

```json
{
  "results": [
    { "name": "Berlin", "country": "Deutschland",
      "latitude": 52.52437, "longitude": 13.41053 }
  ]
}
```

> Gibt es keinen Treffer, fehlt der Schlüssel `results` (oder er ist leer).

### 2. Forecast – Koordinaten → aktuelles Wetter

```
GET https://api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.41&current=temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m,weather_code&timezone=auto
```

Antwort (gekürzt):

```json
{
  "current": {
    "temperature_2m": 18.3, "apparent_temperature": 17.1,
    "relative_humidity_2m": 65, "wind_speed_10m": 12.4, "weather_code": 3
  },
  "current_units": { "temperature_2m": "°C", "wind_speed_10m": "km/h",
                     "relative_humidity_2m": "%" }
}
```

Für imperiale Einheiten zusätzlich `&temperature_unit=fahrenheit&wind_speed_unit=mph`.

Der `weather_code` ist ein **WMO-Code** (0 = klar, 3 = bedeckt, 61 = Regen …).

---

## 📝 Deine Aufgaben

### Teil 1 – API-Client (`src/api_client.py`)

Implementiere drei Funktionen plus zwei Exceptions:

1. **`geocode_city(city) -> dict`**
   - Ruft den Geocoding-Endpunkt mit `requests.get` auf (Timeout aus
     `settings.REQUEST_TIMEOUT`!).
   - Bei HTTP-Fehlern (`raise_for_status`) eine `WeatherAPIError` werfen.
   - Ohne Treffer eine `CityNotFoundError` werfen.
   - Gibt ein Dict mit `name`, `country`, `latitude`, `longitude` zurück.

2. **`get_current_weather(latitude, longitude, units="metric") -> dict`**
   - Ruft den Forecast-Endpunkt auf.
   - Bei `units == "imperial"` die Parameter `temperature_unit=fahrenheit`
     und `wind_speed_unit=mph` setzen.
   - Gibt ein Dict mit `temperature`, `apparent_temperature`, `humidity`,
     `wind_speed`, `weather_code` und `units` (Dict mit den Einheiten) zurück.

3. **`fetch_weather(city, units="metric") -> dict`**
   - Komfort-Funktion: `geocode_city` + `get_current_weather`.
   - Gibt `{"location": ..., "weather": ...}` zurück.

> 💡 **Warum ein eigenes Modul?** Der Rest der App soll nichts über URLs, JSON
> oder `requests` wissen. So kannst du die API später austauschen, ohne CLI
> oder Formatter anzufassen – und die Tests können die Funktion bequem mocken.

### Teil 2 – Formatter (`src/formatter.py`)

1. **`describe_weather_code(code) -> (beschreibung, emoji)`**
   - Mappt einen WMO-Code auf Text + Emoji (Tabelle teilweise vorgegeben).
   - Unbekannter Code oder `None` → `("Unbekannt", "❓")`.

2. **`format_weather(data) -> str`**
   - Baut die mehrzeilige **Box-Ausgabe** aus dem Beispiel (Rahmen mit
     `┌ ┐ │ └ ┘`). Der Test prüft, dass die Ausgabe mit `┌` beginnt und mit `└`
     endet – die Hilfsfunktion `_display_width` ist dafür schon vorgegeben.
   - Optionale Felder (`apparent_temperature`, `wind_speed`) nur anzeigen,
     wenn sie nicht `None` sind.

### Teil 3 – CLI (`src/cli.py`)

1. **`build_parser()`** – ein `argparse.ArgumentParser` mit:
   - positionalem Argument `city` (optional, Default aus `settings.DEFAULT_CITY`),
   - `--units {metric,imperial}` (Default aus `settings.DEFAULT_UNITS`),
   - `--json` (Flag für Rohdaten-Ausgabe).

2. **`main(argv=None) -> int`**
   - Argumente parsen, `fetch_weather` aufrufen.
   - Bei `WeatherAPIError` eine Fehlermeldung auf **stderr** und Exit-Code `1`.
   - Sonst: bei `--json` JSON ausgeben, sonst `format_weather`. Exit-Code `0`.

---

## ✅ Abnahmekriterien

- [ ] `pytest` → **11 passed**
- [ ] `python -m src.cli Berlin` zeigt eine formatierte Wetter-Box
- [ ] `python -m src.cli "New York" --units imperial` zeigt °F / mph
- [ ] `python -m src.cli Quatschstadt123` gibt eine saubere Fehlermeldung
      (kein Traceback) und Exit-Code 1
- [ ] `.env` wird gelesen (ändere `DEFAULT_CITY` und ruf ohne Argument auf)

---

## 🌟 Bonus (für die Schnellen)

- `--forecast N`: Vorhersage für die nächsten N Tage (Open-Meteo: `daily=...`).
- Caching: identische Anfragen für 10 Minuten zwischenspeichern.
- Farbige Ausgabe je nach Temperatur (z.B. via `colorama`), gesteuert über
  `USE_COLOR` aus der `.env`.
- Mehrere Städte in einem Aufruf: `python -m src.cli Berlin Hamburg München`.
- `pytest --cov` einrichten und die Testabdeckung erhöhen.

---

## 🆘 Festgefahren?

- Schau in [`tests/`](tests/) – die Tests verraten dir die genauen Signaturen
  und das erwartete Verhalten.
- Die komplette Musterlösung steht in [`LOESUNG.md`](LOESUNG.md) bzw. im Branch
  `loesung` (`git checkout loesung`).

Viel Erfolg! 🚀
