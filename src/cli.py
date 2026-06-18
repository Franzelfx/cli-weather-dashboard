"""Kommandozeilen-Interface für das Weather Dashboard.

Parst die Argumente mit ``argparse``, ruft den API-Client auf und gibt das
Ergebnis formatiert aus. Dieses Modul ist der Einstiegspunkt der Anwendung.

👉 AUFGABE: Implementiere build_parser() und main().
"""

from __future__ import annotations

import argparse
import json
import sys

from config import settings
from src.api_client import WeatherAPIError, fetch_weather
from src.formatter import format_weather


def build_parser() -> argparse.ArgumentParser:
    """Definiert das CLI-Interface.

    Erwartet:
      - positionales Argument ``city`` (optional, Default settings.DEFAULT_CITY)
      - ``-u/--units`` mit choices ["metric", "imperial"] (Default DEFAULT_UNITS)
      - ``--json`` als Flag (store_true)
    """
    parser = argparse.ArgumentParser(
        prog="weather",
        description="🌤️  Zeigt das aktuelle Wetter für eine Stadt im Terminal an.",
    )
    # TODO: Argumente city / --units / --json hinzufügen (siehe Docstring).
    return parser


def main(argv: list[str] | None = None) -> int:
    """Programmeinstieg. Gibt einen Exit-Code zurück (0 = Erfolg, 1 = Fehler)."""
    parser = build_parser()
    args = parser.parse_args(argv)

    # TODO:
    #  1. fetch_weather(args.city, units=args.units) aufrufen.
    #  2. WeatherAPIError abfangen -> Meldung auf sys.stderr, return 1.
    #  3. Bei args.json: json.dumps(...) ausgeben, sonst format_weather(...).
    #  4. return 0.
    raise NotImplementedError("main ist noch nicht implementiert")


if __name__ == "__main__":
    raise SystemExit(main())
