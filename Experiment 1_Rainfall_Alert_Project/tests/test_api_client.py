import pytest
from src.api_client import parse_weather_response


class TestParseWeatherResponse:
    def test_parses_full_response(self):
        raw = {
            "name": "Beijing",
            "dt": 1700000000,
            "main": {"temp": 19.5, "humidity": 65},
            "weather": [{"description": "clear sky"}],
            "rain": {"1h": 2.5},
        }
        result = parse_weather_response(raw)
        assert result["city"] == "Beijing"
        assert result["temperature_c"] == 19.5
        assert result["humidity_pct"] == 65
        assert result["description"] == "clear sky"
        assert result["rainfall_mm_per_hour"] == 2.5

    def test_defaults_missing_rain_to_zero(self):
        raw = {
            "name": "Beijing",
            "dt": 1700000000,
            "main": {"temp": 19.5, "humidity": 65},
            "weather": [{"description": "clear sky"}],
        }
        result = parse_weather_response(raw)
        assert result["rainfall_mm_per_hour"] == 0.0

    def test_handles_empty_weather_list(self):
        raw = {
            "name": "Test",
            "dt": 1700000000,
            "main": {"temp": 20.0, "humidity": 50},
            "weather": [],
        }
        result = parse_weather_response(raw)
        assert result["description"] == "N/A"

    def test_handles_missing_main(self):
        raw = {"name": "Test", "dt": 1700000000, "weather": [{}]}
        result = parse_weather_response(raw)
        assert result["temperature_c"] is None
        assert result["humidity_pct"] is None
        assert result["rainfall_mm_per_hour"] == 0.0

    def test_handles_missing_name(self):
        raw = {
            "dt": 1700000000,
            "main": {"temp": 20.0, "humidity": 50},
            "weather": [{"description": "cloudy"}],
        }
        result = parse_weather_response(raw)
        assert result["city"] == "Unknown"

    def test_rainfall_defaults_with_empty_rain_dict(self):
        raw = {
            "name": "Test",
            "dt": 1700000000,
            "main": {"temp": 20.0, "humidity": 50},
            "weather": [{"description": "cloudy"}],
            "rain": {},
        }
        result = parse_weather_response(raw)
        assert result["rainfall_mm_per_hour"] == 0.0
