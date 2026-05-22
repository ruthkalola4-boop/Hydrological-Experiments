import os
import pandas as pd
from src.alert_manager import classify_rainfall
from src.dashboard import (
    _color_alert_cell,
    _get_style_for_rainfall,
    _build_rainfall_card_html,
    _build_status_banner_html,
    _build_alert_badge_html,
    _generate_sample_rainfall,
    load_alert_history,
    ALERT_LOG_FILE,
)


class TestColorAlertCell:
    def test_normal_returns_green_style(self):
        css = _color_alert_cell("Normal")
        assert "background-color: #e8f5e9" in css
        assert "color: #2e7d32" in css

    def test_moderate_returns_yellow_style(self):
        css = _color_alert_cell("Moderate")
        assert "background-color: #fff8e1" in css
        assert "color: #f57f17" in css

    def test_heavy_rain_returns_red_style(self):
        css = _color_alert_cell("Heavy Rain Alert")
        assert "background-color: #ffebee" in css
        assert "color: #c62828" in css

    def test_unknown_returns_empty(self):
        assert _color_alert_cell("Unknown") == ""

    def test_partial_match_works(self):
        css = _color_alert_cell("Error: Heavy Rain Alert detected")
        assert "background-color: #ffebee" in css


class TestGetStyleForRainfall:
    def test_green_below_10(self):
        style = _get_style_for_rainfall(5.0)
        assert style["icon"] == "NORMAL"

    def test_yellow_10_to_20(self):
        style = _get_style_for_rainfall(15.0)
        assert style["icon"] == "MODERATE"

    def test_red_20_plus(self):
        style = _get_style_for_rainfall(25.0)
        assert style["icon"] == "HEAVY ALERT"

    def test_edge_10_is_yellow(self):
        style = _get_style_for_rainfall(10.0)
        assert style["icon"] == "MODERATE"

    def test_edge_20_is_red(self):
        style = _get_style_for_rainfall(20.0)
        assert style["icon"] == "HEAVY ALERT"


class TestBuildRainfallCardHtml:
    def test_contains_rainfall_value(self):
        html = _build_rainfall_card_html(12.5)
        assert "12.5" in html

    def test_contains_normal_badge_for_low(self):
        html = _build_rainfall_card_html(5.0)
        assert "NORMAL" in html

    def test_contains_moderate_badge(self):
        html = _build_rainfall_card_html(15.0)
        assert "MODERATE" in html

    def test_contains_heavy_badge(self):
        html = _build_rainfall_card_html(25.0)
        assert "HEAVY ALERT" in html


class TestBuildStatusBannerHtml:
    def test_green_banner_for_low_rainfall(self):
        html = _build_status_banner_html(5.0)
        assert "NORMAL" in html
        assert "No action needed" in html

    def test_yellow_banner_for_moderate(self):
        html = _build_status_banner_html(15.0)
        assert "MODERATE" in html

    def test_red_banner_for_heavy(self):
        html = _build_status_banner_html(25.0)
        assert "HEAVY ALERT" in html
        assert "Flood risk" in html


class TestBuildAlertBadgeHtml:
    def test_green_badge(self):
        html = _build_alert_badge_html("Normal", "Green")
        assert "Normal" in html
        assert "#e8f5e9" in html

    def test_yellow_badge(self):
        html = _build_alert_badge_html("Moderate", "Yellow")
        assert "Moderate" in html
        assert "#fff8e1" in html

    def test_red_badge(self):
        html = _build_alert_badge_html("Heavy Rain Alert", "Red")
        assert "Heavy Rain Alert" in html
        assert "#ffebee" in html


class TestGenerateSampleRainfall:
    def test_returns_24_rows(self):
        df = _generate_sample_rainfall("Beijing")
        assert len(df) == 24

    def test_has_expected_columns(self):
        df = _generate_sample_rainfall("Beijing")
        assert "time" in df.columns
        assert "rainfall_mm (mm/h)" in df.columns

    def test_deterministic_same_city(self):
        df1 = _generate_sample_rainfall("Shanghai")
        df2 = _generate_sample_rainfall("Shanghai")
        assert df1["rainfall_mm (mm/h)"].tolist() == df2["rainfall_mm (mm/h)"].tolist()

    def test_different_cities_different_patterns(self):
        df1 = _generate_sample_rainfall("Beijing")
        df2 = _generate_sample_rainfall("Shanghai")
        assert df1["rainfall_mm (mm/h)"].tolist() != df2["rainfall_mm (mm/h)"].tolist()


class TestLoadAlertHistory:
    def test_loads_alert_log(self):
        if os.path.exists(ALERT_LOG_FILE):
            df = load_alert_history()
            assert isinstance(df, pd.DataFrame)
            if not df.empty:
                assert "timestamp" in df.columns
                assert "city" in df.columns
                assert "rainfall_mm" in df.columns
                assert "level" in df.columns

    def test_missing_file_returns_empty(self):
        original = ALERT_LOG_FILE
        try:
            from src.dashboard import ALERT_LOG_FILE as LOG_FILE
            if os.path.exists(LOG_FILE):
                os.rename(LOG_FILE, LOG_FILE + ".bak")
            df = load_alert_history()
            assert df.empty
        finally:
            bak = LOG_FILE + ".bak"
            if os.path.exists(bak):
                os.rename(bak, LOG_FILE)
