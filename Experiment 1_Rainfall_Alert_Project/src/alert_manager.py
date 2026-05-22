from datetime import datetime


ALERT_LEVELS = [
    ("Normal",          "Green",  lambda r: r < 10),
    ("Moderate",        "Yellow", lambda r: 10 <= r < 20),
    ("Heavy Rain Alert", "Red",   lambda r: r >= 20),
]


def classify_rainfall(rainfall_mm: float) -> tuple[str, str]:
    for level, color, condition in ALERT_LEVELS:
        if condition(rainfall_mm):
            return level, color
    return "Unknown", "Gray"


# Dedup tracker: maps (city, rainfall_mm) -> last-logged datetime.
# Prevents logging the same alert repeatedly within the dedup window.
_last_alert_log: dict[tuple[str, float], datetime] = {}
_DEDUP_SECONDS = 60


def log_alert(
    city: str,
    rainfall_mm: float,
    level: str,
    message: str = "",
    filepath: str = "alert_log.txt",
    force: bool = False,
) -> bool:
    """Log an alert to file. Returns True if logged, False if skipped (duplicate).
    When force=True, the dedup window is bypassed. Only live API data should
    trigger alerts - manual overrides never write to the log file."""
    now = datetime.now()
    key = (city, round(rainfall_mm, 1))

    if not force:
        last_time = _last_alert_log.get(key)
        if last_time and (now - last_time).total_seconds() < _DEDUP_SECONDS:
            return False

    _last_alert_log[key] = now
    timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
    if message:
        line = f"{timestamp} | {city} | Rainfall: {rainfall_mm:.1f} mm/h | {level} | {message}\n"
    else:
        line = f"{timestamp} | {city} | Rainfall: {rainfall_mm:.1f} mm/h | {level}\n"
    with open(filepath, "a", encoding="utf-8") as f:
        f.write(line)
    return True


# ── Validation helpers ──────────────────────────────────────────────────

SAMPLE_TEST_CASES = [
    (0,   "Normal",          "Green"),
    (9.9, "Normal",          "Green"),
    (10,  "Moderate",        "Yellow"),
    (19.9,"Moderate",        "Yellow"),
    (20,  "Heavy Rain Alert", "Red"),
    (30,  "Heavy Rain Alert", "Red"),
]


def run_threshold_tests() -> list[dict[str, object]]:
    results = []
    for value, exp_level, exp_color in SAMPLE_TEST_CASES:
        act_level, act_color = classify_rainfall(value)
        passed = (act_level == exp_level) and (act_color == exp_color)
        results.append({
            "value": value,
            "expected_level": exp_level,
            "expected_color": exp_color,
            "actual_level": act_level,
            "actual_color": act_color,
            "pass": passed,
        })
    return results


def validate_physical_reasonableness(data: dict[str, object]) -> list[dict[str, object]]:
    checks = []
    t = data.get("temperature_c")
    if t is not None:
        ok = -50 <= t <= 60
        checks.append({
            "field": "Temperature",
            "value": f"{t:.1f} C",
            "range": "-50 to 60 C",
            "pass": ok,
            "note": "",
        })

    h = data.get("humidity_pct")
    if h is not None:
        ok = 0 <= h <= 100
        checks.append({
            "field": "Humidity",
            "value": f"{h:.0f} %",
            "range": "0 to 100 %",
            "pass": ok,
            "note": "",
        })

    r = data.get("rainfall_mm_per_hour", 0.0)
    ok = r >= 0
    note = "A value of 0 mm/h is physically reasonable when it is not raining." if r == 0 else ""
    checks.append({
        "field": "Rainfall",
        "value": f"{r:.1f} mm/h",
        "range": ">= 0 mm/h",
        "pass": ok,
        "note": note,
    })
    return checks
