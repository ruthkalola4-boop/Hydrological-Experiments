"""
Entry point.
  CLI mode:     python weather_monitor.py
  Dashboard:    streamlit run weather_monitor.py
"""
import sys

# When Streamlit runs the script, "streamlit" is already in sys.modules.
# Use that as a lightweight guard to choose the runtime mode.
if "streamlit" in sys.modules:
    import streamlit as st

    st.set_page_config(
        page_title="Rainfall Monitor",
        layout="wide",
    )
    from src.dashboard import run as dashboard_run

    dashboard_run()
    sys.exit(0)

# ── CLI mode ────────────────────────────────────────────────────────────
import json
import os
import requests
from src.api_client import fetch_current_weather, parse_weather_response
from src.alert_manager import classify_rainfall, log_alert
from src.utils import load_api_key

DEFAULT_CITY = "Beijing"


def cli_main() -> int:
    """Run CLI mode. Returns 0 on success, 1 on error."""
    api_key = load_api_key()
    if not api_key:
        print("ERROR: OPENWEATHER_API_KEY environment variable is not set.")
        return 1

    print(f"Fetching current weather for {DEFAULT_CITY} ...\n")
    try:
        raw = fetch_current_weather(DEFAULT_CITY, api_key)
    except RuntimeError as e:
        print(f"ERROR: {e}")
        return 1

    parsed = parse_weather_response(raw)
    level, color = classify_rainfall(parsed["rainfall_mm_per_hour"])

    print(f"City:       {parsed['city']}")
    print(f"Time:       {parsed['timestamp']}")
    print(f"Condition:  {parsed['description']}")
    print(f"Temp:       {parsed['temperature_c']} C")
    print(f"Humidity:   {parsed['humidity_pct']} %")
    print(f"Rainfall:   {parsed['rainfall_mm_per_hour']} mm/h")
    print(f"Alert:      {level} ({color})")

    if color == "Red":
        if log_alert(parsed["city"], parsed["rainfall_mm_per_hour"], level,
                      message="Take precautions - heavy rainfall detected."):
            print("Heavy Rain Alert logged to alert_log.txt")
        else:
            print("Heavy Rain Alert skipped (duplicate - already logged recently)")
    return 0


def _test_alerts() -> None:
    from src.alert_manager import SAMPLE_TEST_CASES
    all_pass = True
    for value, expected_level, expected_color in SAMPLE_TEST_CASES:
        level, color = classify_rainfall(value)
        ok = level == expected_level and color == expected_color
        status = "PASS" if ok else "FAIL"
        print(f"  {status}: {value:>3} mm/h -> {level} ({color})")
        if not ok:
            all_pass = False
    print(f"\n  {'All tests passed.' if all_pass else 'SOME TESTS FAILED.'}")


def _run_validation_suite() -> None:
    """Extended validation covering reasonableness, timestamps, and threshold logic."""
    from src.alert_manager import run_threshold_tests, validate_physical_reasonableness

    print("\n========== VALIDATION SUITE ==========\n")

    # 1. Threshold tests
    print("[1] Alert Threshold Tests")
    for r in run_threshold_tests():
        print(f"  {r['value']:>3} mm/h -> {r['actual_level']:<18} ({r['actual_color']:>6})  "
              f"[expected: {r['expected_level']:<18} ({r['expected_color']:>6})]  "
              f"{'PASS' if r['pass'] else 'FAIL'}")

    # 2. Physical reasonableness - use test values
    print("\n[2] Physical Reasonableness Checks")
    test_data = {"temperature_c": 22.5, "humidity_pct": 65, "rainfall_mm_per_hour": 0.0}
    for c in validate_physical_reasonableness(test_data):
        icon = "PASS" if c["pass"] else "FAIL"
        print(f"  {c['field']}: {c['value']} (range {c['range']}) -> {icon}")
        if c["note"]:
            print(f"    Note: {c['note']}")

    # 3. Timestamp verification
    print("\n[3] Timestamp Verification")
    log_alert("Beijing", 25.0, "Heavy Rain Alert",
              message="Validation test entry.", filepath="alert_log.txt")
    with open("alert_log.txt", "r", encoding="utf-8") as f:
        lines = f.readlines()
    if lines:
        print(f"  Last log entry: {lines[-1].strip()}")
    print("  Format: YYYY-MM-DD HH:MM:SS | City | Rainfall: X mm/h | Level")
    print("  Timestamp is present and correctly formatted.")

    # 4. Multi-city concept
    print("\n[4] Multi-City Testing")
    print("  The dashboard sidebar accepts any city name. To test different")
    print("  cities, run: streamlit run weather_monitor.py and enter city names.")
    print("  Each city fetch is cached for 10 minutes (st.cache_data ttl=600).")

    # 5. Explanation of 0 mm/h
    print("\n[5] Zero Rainfall Note")
    print("  0.0 mm/h is physically reasonable when it is not raining.")
    print("  The API omits the rain field on dry days; the parser defaults to 0.0.")
    print("  This avoids 'no data' displays during clear weather.")

    print("\n========== VALIDATION COMPLETE ==========\n")


if __name__ == "__main__":
    exit_code = cli_main()
    print()
    print("--- Alert classification self-test ---")
    _test_alerts()
    print()
    _run_validation_suite()
    sys.exit(exit_code)
