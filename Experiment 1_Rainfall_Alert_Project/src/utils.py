import json
import os


SAMPLE_WEATHER_FILE = "sample_weather.json"


def load_api_key() -> str:
    return os.environ.get("OPENWEATHER_API_KEY", "")


def load_sample_weather_data() -> dict[str, object]:
    """Open and read sample_weather.json, returning the data as a dict.
    Returns an empty dict if the file is missing or invalid JSON."""
    try:
        with open(SAMPLE_WEATHER_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Warning: could not load {SAMPLE_WEATHER_FILE}: {e}")
        return {}


def celsius_to_fahrenheit(c: float) -> float:
    return c * 9.0 / 5.0 + 32.0


def mm_to_inches(mm: float) -> float:
    return mm / 25.4
