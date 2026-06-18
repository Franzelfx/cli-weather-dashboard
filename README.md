# 🌤️ CLI Weather Dashboard – Workshop

Ein kleines Kommandozeilen-Tool, das aktuelle Wetterdaten von einer öffentlichen
API abruft und hübsch formatiert im Terminal ausgibt.

Dieses Repo ist ein **Hands-on-Workshop**: Das Grundgerüst (Skeleton) ist
vorgegeben, die eigentliche Logik füllst du selbst aus. Die komplette Lösung
liegt in [`LOESUNG.md`](LOESUNG.md) bzw. im Branch [`loesung`](#lösung-anschauen).

```text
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

---

## 🎯 Lernziele

- Saubere Projektstruktur (`src/`, `config/`, `tests/`)
- Einen **API-Client als eigenes Modul** kapseln
- **Konfiguration & Secrets** über eine `.env`-Datei laden
- Ein **CLI-Interface** mit `argparse` bauen
- **Tests** mit `pytest` schreiben – inkl. Mocking von Netzwerkaufrufen

---

## 🧰 Voraussetzungen

- Python **3.10+** (`python3 --version`)
- Internetzugang (für den Live-Abruf der Wetterdaten)
- Es wird **kein API-Key benötigt** – wir nutzen die kostenlose
  [Open-Meteo](https://open-meteo.com/)-API.

---

## 🚀 Setup (einmalig)

```bash
# 1. Repo klonen
git clone <REPO-URL>
cd cli-weather-dashboard

# 2. Virtuelle Umgebung anlegen & aktivieren
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Abhängigkeiten installieren
pip install -r requirements.txt

# 4. Konfiguration anlegen
cp .env.example .env
```

---

## 🏃 Benutzung

```bash
# Standard-Stadt (aus .env, Default: Berlin)
python -m src.cli

# Eine konkrete Stadt
python -m src.cli Hamburg

# Mehrwortige Namen in Anführungszeichen
python -m src.cli "New York"

# Imperiale Einheiten (°F, mph)
python -m src.cli London --units imperial

# Rohdaten als JSON
python -m src.cli Tokyo --json

# Hilfe
python -m src.cli --help
```

> 💡 Im Skeleton-Zustand funktioniert das noch **nicht** – das ist deine
> Aufgabe! Siehe [`AUFGABE.md`](AUFGABE.md).

---

## ✅ Tests ausführen

```bash
pytest                 # alle Tests
pytest -v              # ausführlich
pytest tests/test_formatter.py   # nur eine Datei
```

Im Skeleton-Zustand sind die Tests **rot**. Ziel des Workshops: alle Tests
**grün** bekommen. 🟢

---

## 📁 Projektstruktur

```text
cli-weather-dashboard/
├── config/
│   ├── __init__.py
│   └── settings.py        # Konfiguration aus .env (fertig)
├── src/
│   ├── __init__.py
│   ├── api_client.py      # 👈 TODO: API-Aufrufe
│   ├── formatter.py       # 👈 TODO: Ausgabe-Formatierung
│   └── cli.py             # 👈 TODO: argparse-Interface
├── tests/
│   ├── conftest.py        # Test-Fixtures (fertig)
│   ├── test_api_client.py # Tests (fertig)
│   └── test_formatter.py  # Tests (fertig)
├── .env.example           # Vorlage für .env
├── .gitignore
├── pyproject.toml         # pytest-Konfiguration
├── requirements.txt
├── AUFGABE.md             # 📋 Die Aufgabenstellung
└── LOESUNG.md             # ✅ Die Musterlösung
```

---

## 🧭 Aufgabe & Lösung

- **Aufgabe:** [`AUFGABE.md`](AUFGABE.md) – Schritt-für-Schritt-Anleitung.
- **Lösung:** [`LOESUNG.md`](LOESUNG.md) – kompletter Code mit Erklärungen.

### Lösung anschauen

Die fertige, lauffähige Lösung liegt zusätzlich im Branch `loesung`:

```bash
git checkout loesung
pytest        # alles grün ✅
python -m src.cli Berlin
```

Zurück zum Aufgaben-Stand: `git checkout main`.

---

## 🌐 Über die API

Wir nutzen zwei kostenlose Endpunkte von [Open-Meteo](https://open-meteo.com/):

1. **Geocoding** – wandelt einen Städtenamen in Koordinaten um.
2. **Forecast** – liefert die aktuellen Wetterdaten zu den Koordinaten.

Kein Account, kein API-Key, kein Rate-Limit-Stress. Perfekt für Workshops.

Viel Spaß! 🎉
