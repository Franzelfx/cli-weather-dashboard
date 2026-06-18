"""Formatierung der Wetterdaten für die Terminal-Ausgabe.

Trennt die Darstellung (Text, Emojis, Box) sauber vom Datenabruf. Dadurch lässt
sich die Ausgabe leicht testen und ändern, ohne den API-Client anzufassen.

👉 AUFGABE: Implementiere die markierten TODO-Stellen. Die Tabelle WEATHER_CODES
   ist nur teilweise vorgegeben – ergänze sie nach Bedarf
   (siehe https://open-meteo.com/en/docs, "WMO Weather code").
"""

from __future__ import annotations

# WMO Weather interpretation codes -> (Beschreibung, Emoji)
# (teilweise vorgegeben – gern erweitern)
WEATHER_CODES: dict[int, tuple[str, str]] = {
    0: ("Klarer Himmel", "☀️"),
    1: ("Überwiegend klar", "🌤️"),
    2: ("Teilweise bewölkt", "⛅"),
    3: ("Bedeckt", "☁️"),
    61: ("Leichter Regen", "🌦️"),
    63: ("Regen", "🌧️"),
    65: ("Starker Regen", "🌧️"),
    # TODO: weitere Codes ergänzen (Nebel 45/48, Schnee 71/73/75, Gewitter 95 …)
}


def describe_weather_code(code: int | None) -> tuple[str, str]:
    """Übersetzt einen WMO-Wettercode in (Beschreibung, Emoji).

    Unbekannter Code oder ``None`` -> ("Unbekannt", "❓").
    """
    # TODO: code in WEATHER_CODES nachschlagen, sonst ("Unbekannt", "❓").
    raise NotImplementedError("describe_weather_code ist noch nicht implementiert")


def format_weather(data: dict) -> str:
    """Baut die Ausgabe für das Terminal.

    Args:
        data: Ergebnis von :func:`src.api_client.fetch_weather`, also ein Dict
            mit ``location`` und ``weather``.

    Returns:
        Mehrzeiliger String, der direkt mit ``print`` ausgegeben werden kann.
    """
    # TODO:
    #  1. location/weather/units aus data holen.
    #  2. describe_weather_code(weather["weather_code"]) für Text + Emoji nutzen.
    #  3. Zeilen mit Ort, Beschreibung, Temperatur, (Gefühlt), (Luftfeuchte),
    #     (Wind) bauen – optionale Felder nur, wenn sie nicht None sind.
    #  4. Als Box-String zurückgeben (Rahmen mit ┌ ┐ │ └ ┘). Der Test
    #     test_format_weather_ist_eine_box prüft, dass die erste Zeile mit "┌"
    #     und die letzte mit "└" beginnt. _display_width hilft bei der Breite.
    raise NotImplementedError("format_weather ist noch nicht implementiert")


def _display_width(text: str) -> int:
    """Annäherung an die sichtbare Breite (Emojis zählen ~2 Zellen).

    Hilfsfunktion für eine optionale Box-Ausgabe – darf so bleiben.
    """
    width = 0
    for char in text:
        code = ord(char)
        if code in (0xFE0F, 0x200D):  # Variation Selector / Zero-Width-Joiner
            continue
        width += 2 if code > 0x2500 else 1
    return width
