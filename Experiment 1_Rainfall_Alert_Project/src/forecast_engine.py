from datetime import datetime


def extract_rainfall_forecast(forecast_data: dict[str, object]) -> list[dict[str, object]]:
    """Parse OpenWeatherMap 5-day/3-hour forecast data and extract
    rainfall values with timestamps. Returns a list of dicts with keys
    'timestamp' (datetime) and 'rainfall_mm' (float, 0.0 if missing).
    Each entry represents the rainfall accumulated over the preceding 3 hours."""
    entries: list[dict] = []
    for item in forecast_data.get("list", []):
        ts = datetime.fromtimestamp(item.get("dt", 0))
        rain_block = item.get("rain", {})
        rainfall_mm = rain_block.get("3h", 0.0)
        entries.append({"timestamp": ts, "rainfall_mm": rainfall_mm})
    return entries


def compute_short_term_forecast(
    rainfall_series: list[dict[str, object]],
    horizon_hours: int = 6,
) -> list[dict[str, object]]:
    """Given a list of dicts with 'timestamp' and 'rainfall_mm' (sorted
    chronologically), produce a simple short-term forecast for the next
    `horizon_hours` hours (one entry per 3-hour interval).

    Strategy:
      - If the last 3 readings are all zero, forecast zeros.
      - Otherwise, use a weighted average of the last 3 readings (weights
        0.5, 0.3, 0.2, most recent first) as the predicted rate.
      - Clamp predictions to >= 0.
    """
    if not rainfall_series:
        return []

    last_ts = rainfall_series[-1]["timestamp"]
    recent = rainfall_series[-3:]

    all_zero = all(r["rainfall_mm"] == 0.0 for r in recent)
    if all_zero:
        predicted_rate = 0.0
    else:
        weights = [0.5, 0.3, 0.2]
        # Pad with the most recent value if fewer than 3 readings
        padded = recent[-3:] if len(recent) >= 3 else [recent[0]] * (3 - len(recent)) + recent
        predicted_rate = max(0.0, sum(w * r["rainfall_mm"] for w, r in zip(weights, padded)))

    result: list[dict] = []
    for i in range(1, horizon_hours // 3 + 1):
        next_ts = last_ts.replace(hour=((last_ts.hour // 3) + i) * 3 % 24)
        # Handle day rollover
        if next_ts.hour < last_ts.hour:
            next_ts = next_ts.replace(day=next_ts.day + 1)
        result.append({"timestamp": next_ts, "rainfall_mm": round(predicted_rate, 1)})

    return result


def classify_intensity(precip_mm_per_3h: float) -> str:
    """Classify 3-hour precipitation intensity into a descriptive label."""
    if precip_mm_per_3h < 0:
        return "Invalid"
    if precip_mm_per_3h == 0:
        return "None"
    if precip_mm_per_3h < 5:
        return "Light"
    if precip_mm_per_3h < 15:
        return "Moderate"
    if precip_mm_per_3h < 30:
        return "Heavy"
    return "Very Heavy"
