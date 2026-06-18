"""Kommandozeilen-Interface für das Weather Dashboard.

Parst die Argumente mit ``argparse``, ruft den API-Client auf und gibt das
Ergebnis formatiert aus. Dieses Modul ist der Einstiegspunkt der Anwendung.
"""

from __future__ import annotations

import argparse
import json
import sys

from config import settings
from src.api_client import WeatherAPIError, fetch_weather
from src.formatter import format_weather


def build_parser() -> argparse.ArgumentParser:
    """Definiert das CLI-Interface."""
    parser = argparse.ArgumentParser(
        prog="weather",
        description="🌤️  Zeigt das aktuelle Wetter für eine Stadt im Terminal an.",
    )
    parser.add_argument(
        "city",
        nargs="?",
        default=settings.DEFAULT_CITY,
        help=f"Name der Stadt (Standard: {settings.DEFAULT_CITY}).",
    )
    parser.add_argument(
        "-u",
        "--units",
        choices=["metric", "imperial"],
        default=settings.DEFAULT_UNITS,
        help="Einheiten: metric (°C, km/h) oder imperial (°F, mph).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Rohdaten als JSON statt formatierter Box ausgeben.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Programmeinstieg. Gibt einen Exit-Code zurück (0 = Erfolg)."""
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
