"""Formatierung der Wetterdaten für die Terminal-Ausgabe.

Trennt die Darstellung (Text, Emojis, Box) sauber vom Datenabruf. Dadurch lässt
sich die Ausgabe leicht testen und ändern, ohne den API-Client anzufassen.
"""

from __future__ import annotations

# WMO Weather interpretation codes -> (Beschreibung, Emoji)
# Quelle: https://open-meteo.com/en/docs (WMO Weather code)
WEATHER_CODES: dict[int, tuple[str, str]] = {
    0: ("Klarer Himmel", "☀️"),
    1: ("Überwiegend klar", "🌤️"),
    2: ("Teilweise bewölkt", "⛅"),
    3: ("Bedeckt", "☁️"),
    45: ("Nebel", "🌫️"),
    48: ("Reifnebel", "🌫️"),
    51: ("Leichter Nieselregen", "🌦️"),
    53: ("Nieselregen", "🌦️"),
    55: ("Starker Nieselregen", "🌧️"),
    56: ("Leichter gefrierender Nieselregen", "🌧️"),
    57: ("Gefrierender Nieselregen", "🌧️"),
    61: ("Leichter Regen", "🌦️"),
    63: ("Regen", "🌧️"),
    65: ("Starker Regen", "🌧️"),
    66: ("Leichter gefrierender Regen", "🌧️"),
    67: ("Gefrierender Regen", "🌧️"),
    71: ("Leichter Schneefall", "🌨️"),
    73: ("Schneefall", "🌨️"),
    75: ("Starker Schneefall", "❄️"),
    77: ("Schneegriesel", "🌨️"),
    80: ("Leichte Regenschauer", "🌦️"),
    81: ("Regenschauer", "🌧️"),
    82: ("Heftige Regenschauer", "⛈️"),
    85: ("Leichte Schneeschauer", "🌨️"),
    86: ("Starke Schneeschauer", "❄️"),
    95: ("Gewitter", "⛈️"),
    96: ("Gewitter mit leichtem Hagel", "⛈️"),
    99: ("Gewitter mit starkem Hagel", "⛈️"),
}


def describe_weather_code(code: int | None) -> tuple[str, str]:
    """Übersetzt einen WMO-Wettercode in (Beschreibung, Emoji)."""
    if code is None:
        return ("Unbekannt", "❓")
    return WEATHER_CODES.get(code, ("Unbekannt", "❓"))


def format_weather(data: dict) -> str:
    """Baut die hübsche Box-Ausgabe für das Terminal.

    Args:
        data: Ergebnis von :func:`src.api_client.fetch_weather`, also ein Dict
            mit ``location`` und ``weather``.

    Returns:
        Mehrzeiliger String, der direkt mit ``print`` ausgegeben werden kann.
    """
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
        lines.append(
            f"   💧 Luftfeuchte:   {weather['humidity']} {units['humidity']}"
        )
    if weather.get("wind_speed") is not None:
        lines.append(
            f"   💨 Wind:          {weather['wind_speed']} {units['wind_speed']}"
        )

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
    """Annäherung an die sichtbare Breite (Emojis zählen ~2 Zellen).

    Eine exakte Terminalbreite ist nicht-trivial; für den Workshop reicht diese
    einfache Heuristik, damit der Rahmen halbwegs sitzt.
    """
    width = 0
    for char in text:
        code = ord(char)
        if code in (0xFE0F, 0x200D):  # Variation Selector / Zero-Width-Joiner
            continue
        width += 2 if code > 0x2500 else 1
    return width
