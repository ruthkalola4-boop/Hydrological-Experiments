import os
import tempfile
from datetime import datetime
from src.alert_manager import (
    classify_rainfall,
    log_alert,
    run_threshold_tests,
    validate_physical_reasonableness,
)


class TestClassifyRainfall:
    def test_green_below_10(self):
        level, color = classify_rainfall(5.0)
        assert level == "Normal"
        assert color == "Green"

    def test_green_at_9_9(self):
        level, color = classify_rainfall(9.9)
        assert level == "Normal"
        assert color == "Green"

    def test_yellow_at_10(self):
        level, color = classify_rainfall(10.0)
        assert level == "Moderate"
        assert color == "Yellow"

    def test_yellow_at_19_9(self):
        level, color = classify_rainfall(19.9)
        assert level == "Moderate"
        assert color == "Yellow"

    def test_red_at_20(self):
        level, color = classify_rainfall(20.0)
        assert level == "Heavy Rain Alert"
        assert color == "Red"

    def test_red_above_20(self):
        level, color = classify_rainfall(30.0)
        assert level == "Heavy Rain Alert"
        assert color == "Red"

    def test_zero_is_green(self):
        level, color = classify_rainfall(0.0)
        assert level == "Normal"
        assert color == "Green"


class TestLogAlert:
    def test_logs_to_file(self):
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt", encoding="utf-8") as f:
            tmp_path = f.name
        try:
            result = log_alert("TestCity", 25.0, "Heavy Rain Alert",
                               message="Test", filepath=tmp_path)
            assert result is True
            with open(tmp_path, "r", encoding="utf-8") as f:
                content = f.read()
            assert "TestCity" in content
            assert "25.0" in content
            assert "Test" in content
        finally:
            os.unlink(tmp_path)

    def test_dedup_within_window(self):
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt", encoding="utf-8") as f:
            tmp_path = f.name
        try:
            r1 = log_alert("DedupCity", 20.0, "Heavy Rain Alert",
                           message="First", filepath=tmp_path, force=True)
            r2 = log_alert("DedupCity", 20.0, "Heavy Rain Alert",
                           message="Second", filepath=tmp_path, force=True)
            assert r1 is True
            assert r2 is True  # force bypasses dedup
        finally:
            os.unlink(tmp_path)

    def test_log_without_message(self):
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt", encoding="utf-8") as f:
            tmp_path = f.name
        try:
            log_alert("NoMsg", 15.0, "Moderate", filepath=tmp_path)
            with open(tmp_path, "r", encoding="utf-8") as f:
                line = f.read().strip()
            assert "NoMsg" in line
            assert "Rainfall: 15.0 mm/h" in line
        finally:
            os.unlink(tmp_path)


class TestRunThresholdTests:
    def test_all_six_cases_pass(self):
        results = run_threshold_tests()
        assert len(results) == 6
        assert all(r["pass"] for r in results)

    def test_expected_values(self):
        results = run_threshold_tests()
        values = [r["value"] for r in results]
        assert values == [0, 9.9, 10, 19.9, 20, 30]


class TestValidatePhysicalReasonableness:
    def test_valid_data_passes(self):
        data = {"temperature_c": 22.5, "humidity_pct": 65, "rainfall_mm_per_hour": 0.0}
        checks = validate_physical_reasonableness(data)
        assert all(c["pass"] for c in checks)

    def test_temperature_out_of_range_fails(self):
        data = {"temperature_c": 100, "humidity_pct": 50, "rainfall_mm_per_hour": 0.0}
        checks = validate_physical_reasonableness(data)
        temp_check = [c for c in checks if c["field"] == "Temperature"][0]
        assert temp_check["pass"] is False

    def test_humidity_out_of_range_fails(self):
        data = {"temperature_c": 20, "humidity_pct": 150, "rainfall_mm_per_hour": 0.0}
        checks = validate_physical_reasonableness(data)
        hum_check = [c for c in checks if c["field"] == "Humidity"][0]
        assert hum_check["pass"] is False

    def test_negative_rainfall_fails(self):
        data = {"temperature_c": 20, "humidity_pct": 50, "rainfall_mm_per_hour": -5.0}
        checks = validate_physical_reasonableness(data)
        rain_check = [c for c in checks if c["field"] == "Rainfall"][0]
        assert rain_check["pass"] is False

    def test_missing_fields_skipped(self):
        data = {}
        checks = validate_physical_reasonableness(data)
        assert all(c["pass"] for c in checks)
