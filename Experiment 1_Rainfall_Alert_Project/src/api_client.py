import requests
from datetime import datetime


CURRENT_WEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
METRIC_UNITS = "metric"


def fetch_current_weather(city: str, api_key: str) -> dict[str, object]:
    """
    Call the OpenWeatherMap current weather endpoint.
    Returns the raw JSON response as a dict, or raises an exception on failure.
    """
    params = {
        "q": city,
        "appid": api_key,
        "units": METRIC_UNITS,
    }
    try:
        resp = requests.get(CURRENT_WEATHER_URL, params=params, timeout=10)
    except requests.exceptions.Timeout:
        raise RuntimeError("Request timed out - the API did not respond within 10 seconds.")
    except requests.exceptions.ConnectionError:
        raise RuntimeError("Network failure - could not connect to the OpenWeatherMap API.")
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Unexpected request error: {e}")

    if resp.status_code == 401:
        raise RuntimeError("Invalid API key - the request was rejected (HTTP 401).")
    if resp.status_code == 404:
        raise RuntimeError(f"City '{city}' not found (HTTP 404). Check the spelling.")
    if resp.status_code != 200:
        raise RuntimeError(f"Bad API response (HTTP {resp.status_code}): {resp.text[:200]}")

    return resp.json()


def parse_weather_response(raw: dict[str, object]) -> dict[str, object]:
    """
    Extract relevant fields from OpenWeatherMap JSON.
    Rainfall is optional - default to 0 mm/h when absent.
    """
    # OpenWeatherMap nests temperature/humidity under "main"
    main_block = raw.get("main", {})
    # "weather" is a list; take the first entry's description
    weather_block = raw.get("weather", [{}])[0] if raw.get("weather") else {}
    # Rainfall lives under rain["1h"] (mm over the last hour)
    rain_block = raw.get("rain", {})

    temperature = main_block.get("temp")
    humidity = main_block.get("humidity")
    description = weather_block.get("description", "N/A")
    # Default to 0.0 when the rain field is entirely absent (dry weather)
    rainfall_mm = rain_block.get("1h", 0.0)
    # "dt" is a Unix timestamp; convert to a readable local-time string
    timestamp = datetime.fromtimestamp(raw.get("dt", 0)).strftime("%Y-%m-%d %H:%M:%S")

    return {
        "city": raw.get("name", "Unknown"),
        "temperature_c": temperature,
        "humidity_pct": humidity,
        "description": description,
        "rainfall_mm_per_hour": rainfall_mm,
        "timestamp": timestamp,
    }
