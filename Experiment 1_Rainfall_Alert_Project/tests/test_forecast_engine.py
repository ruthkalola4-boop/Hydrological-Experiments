from datetime import datetime
from src.forecast_engine import (
    extract_rainfall_forecast,
    compute_short_term_forecast,
    classify_intensity,
)


class TestExtractRainfallForecast:
    def test_extracts_entries_from_valid_data(self):
        data = {
            "list": [
                {"dt": 1700000000, "rain": {"3h": 2.5}},
                {"dt": 1700000000 + 3 * 3600, "rain": {"3h": 5.0}},
            ]
        }
        result = extract_rainfall_forecast(data)
        assert len(result) == 2
        assert result[0]["rainfall_mm"] == 2.5
        assert result[1]["rainfall_mm"] == 5.0

    def test_defaults_missing_rain_to_zero(self):
        data = {"list": [{"dt": 1700000000}]}
        result = extract_rainfall_forecast(data)
        assert result[0]["rainfall_mm"] == 0.0

    def test_returns_empty_list_for_empty_data(self):
        assert extract_rainfall_forecast({}) == []


class TestComputeShortTermForecast:
    def test_all_zero_series_returns_zeros(self):
        series = [
            {"timestamp": datetime(2026, 5, 18, 12, 0), "rainfall_mm": 0.0},
            {"timestamp": datetime(2026, 5, 18, 15, 0), "rainfall_mm": 0.0},
            {"timestamp": datetime(2026, 5, 18, 18, 0), "rainfall_mm": 0.0},
        ]
        result = compute_short_term_forecast(series, horizon_hours=6)
        assert len(result) == 2  # 6 hours / 3-hour intervals = 2
        assert all(r["rainfall_mm"] == 0.0 for r in result)

    def test_positive_series_produces_positive_forecast(self):
        series = [
            {"timestamp": datetime(2026, 5, 18, 12, 0), "rainfall_mm": 10.0},
            {"timestamp": datetime(2026, 5, 18, 15, 0), "rainfall_mm": 12.0},
            {"timestamp": datetime(2026, 5, 18, 18, 0), "rainfall_mm": 15.0},
        ]
        result = compute_short_term_forecast(series, horizon_hours=6)
        assert len(result) == 2
        assert all(r["rainfall_mm"] > 0 for r in result)

    def test_empty_series_returns_empty(self):
        assert compute_short_term_forecast([]) == []

    def test_horizon_12_hours(self):
        series = [
            {"timestamp": datetime(2026, 5, 18, 12, 0), "rainfall_mm": 5.0},
            {"timestamp": datetime(2026, 5, 18, 15, 0), "rainfall_mm": 5.0},
            {"timestamp": datetime(2026, 5, 18, 18, 0), "rainfall_mm": 5.0},
        ]
        result = compute_short_term_forecast(series, horizon_hours=12)
        assert len(result) == 4  # 12 / 3 = 4 intervals


class TestClassifyIntensity:
    def test_none_zero(self):
        assert classify_intensity(0) == "None"

    def test_light_under_5(self):
        assert classify_intensity(2.5) == "Light"

    def test_moderate_5_to_15(self):
        assert classify_intensity(5) == "Moderate"
        assert classify_intensity(10) == "Moderate"
        assert classify_intensity(14.9) == "Moderate"

    def test_heavy_15_to_30(self):
        assert classify_intensity(15) == "Heavy"
        assert classify_intensity(20) == "Heavy"
        assert classify_intensity(29.9) == "Heavy"

    def test_very_heavy_30_plus(self):
        assert classify_intensity(30) == "Very Heavy"
        assert classify_intensity(50) == "Very Heavy"

    def test_negative_returns_invalid(self):
        assert classify_intensity(-1) == "Invalid"
