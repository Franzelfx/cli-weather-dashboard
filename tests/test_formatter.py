"""Tests für die Formatierung."""

from src.formatter import describe_weather_code, format_weather


def test_describe_weather_code_bekannt():
    description, emoji = describe_weather_code(0)
    assert description == "Klarer Himmel"
    assert emoji  # irgendein Emoji ist gesetzt


def test_describe_weather_code_unbekannt():
    description, _ = describe_weather_code(12345)
    assert description == "Unbekannt"


def test_describe_weather_code_none():
    description, _ = describe_weather_code(None)
    assert description == "Unbekannt"


def test_format_weather_enthaelt_kernwerte(weather_data):
    output = format_weather(weather_data)

    assert "Berlin" in output
    assert "Deutschland" in output
    assert "18.3" in output  # Temperatur
    assert "65" in output  # Luftfeuchte
    assert "Bedeckt" in output  # weather_code 3


def test_format_weather_ohne_optionale_felder(weather_data):
    # Felder entfernen, die optional sind – darf nicht crashen.
    weather_data["weather"]["apparent_temperature"] = None
    weather_data["weather"]["wind_speed"] = None

    output = format_weather(weather_data)

    assert "Gefühlt" not in output
    assert "Wind" not in output
    assert "Temperatur" in output


def test_format_weather_ist_eine_box(weather_data):
    output = format_weather(weather_data)
    lines = output.splitlines()
    assert lines[0].startswith("┌")
    assert lines[-1].startswith("└")
