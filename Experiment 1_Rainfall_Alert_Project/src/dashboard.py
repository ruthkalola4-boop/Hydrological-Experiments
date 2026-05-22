import altair as alt
import pandas as pd
import streamlit as st
from collections.abc import Callable
from datetime import datetime
from src.api_client import fetch_current_weather, parse_weather_response
from src.alert_manager import (
    classify_rainfall,
    log_alert,
    run_threshold_tests,
    validate_physical_reasonableness,
)
from src.utils import load_api_key, load_sample_weather_data


ALERT_LOG_FILE = "alert_log.txt"
DEFAULT_CITY = "Beijing"

# ── Alert level colour scheme ───────────────────────────────────────────
_ALERT_STYLES = {
    "Green":  {"border": "#2e7d32", "bg": "#e8f5e9",  "icon": "NORMAL",      "label": "Normal"},
    "Yellow": {"border": "#f57f17", "bg": "#fff8e1",  "icon": "MODERATE",    "label": "Moderate"},
    "Red":    {"border": "#c62828", "bg": "#ffebee",  "icon": "HEAVY ALERT", "label": "Heavy Rain Alert"},
}


def _get_style_for_rainfall(rainfall_mm: float) -> dict[str, str]:
    """Return the matching _ALERT_STYLES dict for a given rainfall value.
    Thresholds: <10 -> Green, 10-20 -> Yellow, >=20 -> Red."""
    _, color = classify_rainfall(rainfall_mm)
    return _ALERT_STYLES.get(color, _ALERT_STYLES["Green"])


# ── Custom CSS for professional card-based layout ───────────────────────
def _apply_custom_css() -> None:
    """Inject custom CSS for card containers, typography, and section styling."""
    st.markdown("""
    <style>
        /* ── Global defaults ─────────────────────────────────────── */
        *, *::before, *::after { box-sizing: border-box; }
        .stApp { background: #f5f7fa; }
        .stButton > button {
            border-radius: 8px; font-weight: 600;
            transition: all 0.2s ease;
        }
        .stButton > button:hover {
            transform: translateY(-1px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        }

        /* ── Header area ────────────────────────────────────────── */
        .header-accent {
            background: linear-gradient(90deg, #1a237e, #3949ab, #5c6bc0);
            height: 4px; border-radius: 2px; margin-bottom: 6px;
        }
        .main-header {
            font-size: 2.2em; font-weight: 700; color: #1a237e;
            margin-bottom: 0; padding-bottom: 0; letter-spacing: -0.5px;
        }
        .main-subtitle {
            font-size: 1em; color: #5c6bc0; margin-top: -6px;
            font-weight: 400;
        }
        .timestamp-badge {
            font-size: 0.82em; color: #455a64; text-align: right;
            background: linear-gradient(135deg, #eceff1, #cfd8dc);
            padding: 5px 14px; border-radius: 14px;
            display: inline-block; font-weight: 500;
            border: 1px solid #b0bec5;
        }

        /* ── Section cards ──────────────────────────────────────── */
        .section-card {
            background: #ffffff; border: 1px solid #e8eaed;
            border-radius: 14px; padding: 20px 24px;
            margin: 16px 0;
            box-shadow: 0 1px 3px rgba(0,0,0,0.04), 0 4px 16px rgba(0,0,0,0.02);
            transition: box-shadow 0.25s ease;
        }
        .section-card:hover {
            box-shadow: 0 2px 8px rgba(0,0,0,0.06), 0 8px 24px rgba(0,0,0,0.04);
        }
        .section-title {
            font-size: 1.1em; font-weight: 600; color: #37474f;
            margin-bottom: 10px;
            border-bottom: 2px solid #e8eaf6;
            padding-bottom: 8px;
            display: flex; align-items: center; gap: 8px;
        }
        .section-title::before {
            content: "";
            display: inline-block; width: 4px; height: 1.1em;
            background: linear-gradient(180deg, #3949ab, #5c6bc0);
            border-radius: 2px; margin-right: 6px;
        }

        /* ── Metric cards ───────────────────────────────────────── */
        .metric-card {
            background: #f8f9fc; padding: 16px; border-radius: 12px;
            text-align: center; min-height: 112px;
            border: 1px solid #e8eaed;
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }
        .metric-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 16px rgba(0,0,0,0.06);
        }
        .metric-value {
            font-size: 2em; font-weight: 700;
        }
        .metric-label {
            font-size: 0.85em; font-weight: 600; margin-top: 6px; color: #37474f;
        }
        .metric-unit {
            font-size: 0.75em; color: #78909c;
        }

        /* ── Alert card ─────────────────────────────────────────── */
        .alert-card {
            border-left: 6px solid; padding: 16px 20px;
            border-radius: 10px; margin: 16px 0;
        }
        .alert-card-header {
            font-size: 1.15em; font-weight: 700;
        }

        /* ── Status banner ──────────────────────────────────────── */
        .status-banner {
            border-radius: 14px; padding: 20px 28px; margin: 4px 0;
            text-align: center; position: relative; overflow: hidden;
        }

        /* ── Sidebar styling ────────────────────────────────────── */
        section[data-testid="stSidebar"] .stSidebar {
            background: #ffffff;
        }
        section[data-testid="stSidebar"] .sidebar-header {
            font-size: 1.25em; font-weight: 700; color: #ffffff;
            background: linear-gradient(135deg, #1a237e, #3949ab);
            padding: 12px 16px; border-radius: 10px; margin-bottom: 16px;
            text-align: center;
        }
        section[data-testid="stSidebar"] .sidebar-section-label {
            font-size: 0.78em; font-weight: 700; color: #5c6bc0;
            text-transform: uppercase; letter-spacing: 1.2px;
            margin-top: 14px; margin-bottom: 4px; padding-bottom: 2px;
            border-bottom: 1.5px solid #e8eaf6;
        }
        section[data-testid="stSidebar"] .stTextInput label,
        section[data-testid="stSidebar"] .stNumberInput label {
            font-weight: 600; color: #37474f;
        }

        /* ── Expander styling ───────────────────────────────────── */
        .streamlit-expanderHeader {
            font-weight: 600; color: #37474f;
            background: #f8f9fc; border-radius: 8px;
            border: 1px solid #e8eaed;
        }
        .streamlit-expanderHeader:hover {
            background: #eef0f6;
        }

        /* ── DataFrame styling ──────────────────────────────────── */
        .stDataFrame [data-testid="stStyledDataFrame"] {
            border-radius: 10px; overflow: hidden;
            border: 1px solid #e8eaed;
        }

        /* ── Footer ─────────────────────────────────────────────── */
        .footer-note {
            text-align: center; color: #90a4ae; font-size: 0.82em;
            margin-top: 32px; padding-top: 18px;
            border-top: 1px solid #e0e0e0; line-height: 1.6;
        }

        /* ── Caption and divider refinements ────────────────────── */
        .stCaption {
            color: #78909c; font-size: 0.82em;
        }
        hr {
            margin: 18px 0; opacity: 0.35;
        }

        /* ── Badge / chip helper ────────────────────────────────── */
        .alert-badge {
            display: inline-block; font-weight: 700; font-size: 0.82em;
            padding: 4px 14px; border-radius: 12px;
            border: 1.5px solid; margin: 2px 0;
        }

        /* ── Responsive adjustments for smaller screens ─────────── */
        @media screen and (max-width: 768px) {
            .main-header {
                font-size: 1.6em; letter-spacing: 0;
            }
            .main-subtitle {
                font-size: 0.85em;
            }
            .timestamp-badge {
                font-size: 0.72em; padding: 3px 10px;
            }
            .section-card {
                padding: 14px 16px;
            }
            .section-title {
                font-size: 1em;
            }
            .metric-value {
                font-size: 1.5em;
            }
            .metric-card, [style*="min-height:112px"] {
                min-height: 80px;
            }
            .status-banner {
                padding: 14px 18px;
            }
            .status-banner div:first-child {
                font-size: 1.15em;
            }
            .alert-card {
                padding: 12px 14px;
            }
            .alert-card-header {
                font-size: 1em;
            }
            .footer-note {
                font-size: 0.72em;
            }
        }

        @media screen and (max-width: 480px) {
            .main-header {
                font-size: 1.3em;
            }
            .section-card {
                padding: 10px 12px; margin: 10px 0;
            }
            .metric-value {
                font-size: 1.3em;
            }
            .metric-card, [style*="min-height:112px"] {
                min-height: 64px; padding: 10px;
            }
            .status-banner {
                padding: 10px 14px;
            }
            .status-banner div:first-child {
                font-size: 1em;
            }
        }
    </style>
    """, unsafe_allow_html=True)


# ── Helper: render a section container with title ──────────────────────
def _section(title: str, content_fn: Callable[[], None], key: str = "") -> None:
    """Wrap content in a styled card section with an optional title."""
    st.markdown(f'<div class="section-card">', unsafe_allow_html=True)
    if title:
        st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    content_fn()
    st.markdown('</div>', unsafe_allow_html=True)


# ── Helper: alert status card (HTML) ────────────────────────────────────

def _alert_card_html(level: str, color: str, rainfall: float, city: str) -> str:
    """Build an HTML snippet for the custom alert status card."""
    style = _ALERT_STYLES.get(color, _ALERT_STYLES["Green"])
    explanation = {
        "Green":  "No action needed. Conditions are dry or very light.",
        "Yellow": "Monitor conditions. Moderate rainfall expected.",
        "Red":    "Take precautions. Heavy rainfall detected.",
    }
    note = explanation.get(color, "")
    return f"""
    <div class="alert-card" style="border-left:6px solid {style['border']};
                background:{style['bg']};padding:16px 22px;">
        <div class="alert-card-header" style="color:{style['border']}">
            {style['icon']}
        </div>
        <div style="margin:8px 0;font-size:0.95em;color:#37474f">
            <strong>Current rainfall:</strong> {rainfall:.1f} mm/h &mdash; {note}
        </div>
        <div style="margin:4px 0 6px 0;font-size:0.85em;color:#546e7a">
            City: <strong>{city}</strong> &middot; Level: <strong>{level}</strong>
        </div>
        <hr style="margin:12px 0;opacity:0.25;border:none;border-top:1px solid #ccc">
        <div style="font-size:0.85em;line-height:1.8;color:#37474f">
            <strong>Threshold Reference</strong><br>
            <span style="color:#2e7d32;font-weight:600">&#9632; GREEN</span> &lt; 10 mm/h &rarr; Normal
                <span style="color:#2e7d32;font-size:0.9em">&#10003;</span><br>
            <span style="color:#f57f17;font-weight:600">&#9632; YELLOW</span> 10 &ndash; 19.9 mm/h &rarr; Moderate<br>
            <span style="color:#c62828;font-weight:600">&#9632; RED</span> &ge; 20 mm/h &rarr; Heavy Rain Alert
        </div>
    </div>
    """


# ── Helper: metric cards (HTML) ─────────────────────────────────────────

def _build_metric_card_html(value: str, label: str, subtitle: str) -> str:
    """HTML for a single clean metric card (neutral grey background)."""
    return f"""
    <div class="metric-card">
        <div class="metric-value" style="color:#1a237e">{value}</div>
        <div class="metric-label">{label}</div>
        <div class="metric-unit">{subtitle}</div>
    </div>
    """


def _build_colored_metric_card_html(
    value: str, label: str, subtitle: str,
    bg_color: str = "#f5f7fa", border_color: str = "#cfd8dc",
    text_color: str = "#37474f",
) -> str:
    """HTML for a metric card with a coloured background and border accent."""
    return f"""
    <div style="background:{bg_color};padding:16px;border-radius:12px;
                text-align:center;margin:4px;min-height:112px;
                border:1.5px solid {border_color};
                transition:transform 0.2s ease, box-shadow 0.2s ease;"
         onmouseover="this.style.transform='translateY(-2px)';this.style.boxShadow='0 6px 16px rgba(0,0,0,0.08)'"
         onmouseout="this.style.transform='';this.style.boxShadow=''">
        <div style="font-size:1.9em;font-weight:700;color:{text_color}">{value}</div>
        <div style="font-size:0.85em;font-weight:600;margin-top:6px;color:{text_color}">
            {label}</div>
        <div style="font-size:0.75em;color:{border_color};margin-top:2px">{subtitle}</div>
    </div>
    """


def _build_condition_card_html(description: str, icon_emoji: str = "") -> str:
    """HTML card showing the weather condition with a soft indigo theme."""
    return f"""
    <div style="background:linear-gradient(145deg, #e8eaf6, #c5cae9);
                padding:16px;border-radius:12px;text-align:center;
                margin:4px;min-height:112px;
                border:1.5px solid #7986cb;
                transition:transform 0.2s ease;"
         onmouseover="this.style.transform='translateY(-2px)'"
         onmouseout="this.style.transform=''">
        <div style="font-size:1.15em;font-weight:700;color:#283593;
                    margin-top:10px;line-height:1.4">
            {description.capitalize()}</div>
        <div style="font-size:0.85em;font-weight:600;margin-top:8px;color:#3949ab">
            Condition</div>
        <div style="font-size:0.75em;color:#7986cb;margin-top:2px">
            weather description</div>
    </div>
    """


# ── Alert card style helper ──────────────────────────────────────────

def _get_alert_card_styles(rainfall_mm: float) -> dict[str, str]:
    """Return the style dict for the current rainfall alert level.
    Keys: bg (background), border, icon."""
    return _get_style_for_rainfall(rainfall_mm)


def _build_alert_badge(icon: str, border_color: str, bg_color: str) -> str:
    """HTML for the coloured alert-level badge pill inside the rainfall card."""
    return f"""
    <div style="margin-top:10px;font-size:0.78em;font-weight:700;
                color:{border_color};background:{bg_color};
                padding:4px 12px;border-radius:20px;
                border:1.5px solid {border_color};display:inline-block">
        {icon}
    </div>
    """


def _build_rainfall_display(rainfall_mm: float, color: str) -> str:
    """HTML for the rainfall value, label, and unit inside the metric card."""
    return f"""
    <div style="font-size:2em;font-weight:700;color:{color}">
        {rainfall_mm:.1f}
    </div>
    <div style="font-size:0.85em;font-weight:600;margin-top:4px;color:#37474f">
        Rainfall
    </div>
    <div style="font-size:0.75em;color:#78909c">mm per hour</div>
    """


def _build_metric_card_container(content: str, bg_color: str, border_color: str) -> str:
    """HTML wrapper for a metric card with dynamic background and hover effect."""
    return f"""
    <div style="background:{bg_color};padding:16px;border-radius:12px;
                text-align:center;margin:4px;min-height:112px;
                border:2px solid {border_color};
                transition:transform 0.2s ease, box-shadow 0.2s ease;"
         onmouseover="this.style.transform='translateY(-2px)';this.style.boxShadow='0 6px 16px rgba(0,0,0,0.10)'"
         onmouseout="this.style.transform='';this.style.boxShadow=''">
        {content}
    </div>
    """


def _build_rainfall_card_html(rainfall_mm: float) -> str:
    """HTML for the rainfall metric card with dynamic colour and alert label.
    - Green background + 'NORMAL' when < 10 mm/h
    - Yellow background + 'MODERATE' when 10-20 mm/h
    - Red background + 'HEAVY ALERT' when >= 20 mm/h"""
    styles = _get_alert_card_styles(rainfall_mm)
    display = _build_rainfall_display(rainfall_mm, styles["border"])
    badge = _build_alert_badge(styles["icon"], styles["border"], styles["bg"])
    return _build_metric_card_container(display + badge, styles["bg"], styles["border"])


# ── Helper: sample historical data ──────────────────────────────────────

def _generate_sample_rainfall(city: str) -> pd.DataFrame:
    """Generate 24-hour sample rainfall data for chart demonstration.
    Uses a deterministic seed based on the city name so the pattern
    stays consistent between page loads."""
    import random
    rng = random.Random(city)
    now = pd.Timestamp.now().floor("h")
    times = [now - pd.Timedelta(hours=i) for i in range(23, -1, -1)]
    values = []
    for _ in range(24):
        base = rng.uniform(0, 1.5)
        if rng.random() < 0.15:
            base += rng.uniform(3, 18)
        values.append(round(base, 1))
    return pd.DataFrame({"time": times, "rainfall_mm (mm/h)": values})


def _generate_multi_city_historical(cities: list[str]) -> pd.DataFrame:
    """Generate 7-hour historical rainfall samples for multiple cities.
    Uses a deterministic seed per city so each city's pattern is consistent.
    Returns a long-form DataFrame suitable for Altair multi-line charts."""
    import random
    all_rows = []
    now = pd.Timestamp.now().floor("h")
    times = [now - pd.Timedelta(hours=i) for i in range(6, -1, -1)]
    for city_name in cities:
        rng = random.Random(city_name)
        for t in times:
            base = rng.uniform(0, 1.5)
            if rng.random() < 0.15:
                base += rng.uniform(3, 18)
            all_rows.append({
                "time": t,
                "rainfall_mm": round(base, 1),
                "city": city_name,
            })
    return pd.DataFrame(all_rows)


# ── Helper: alert log parser ────────────────────────────────────────────

def load_alert_history() -> pd.DataFrame:
    """Parse the pipe-delimited alert_log.txt into a DataFrame.
    Handles two formats (with or without message field):
      4-field: timestamp | city | Rainfall: X mm/h | level
      5-field: timestamp | city | Rainfall: X mm/h | level | message"""
    records = []
    try:
        with open(ALERT_LOG_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = [p.strip() for p in line.split("|")]
                if len(parts) >= 4:
                    raw_rain = parts[2].replace("Rainfall: ", "").replace(" mm/h", "").strip()
                    try:
                        rainfall = float(raw_rain)
                    except ValueError:
                        rainfall = 0.0
                    records.append({
                        "timestamp": parts[0],
                        "city": parts[1],
                        "rainfall_mm": rainfall,
                        "level": parts[3],
                        "message": parts[4] if len(parts) >= 5 else "",
                    })
    except FileNotFoundError:
        pass
    return pd.DataFrame(records)


# ── Cached API wrappers ─────────────────────────────────────────────────

@st.cache_data(ttl=600, show_spinner="Fetching weather data ...")
def _fetch_primary_weather(city: str, key: str) -> tuple[dict | None, str]:
    """Cached fetch for the primary city. Returns (data_dict, error_msg).
    Does NOT call st.error() so the caller can show a friendly message."""
    try:
        raw = fetch_current_weather(city, key)
        return parse_weather_response(raw), ""
    except RuntimeError as e:
        return None, str(e)


@st.cache_data(ttl=600)
def _fetch_comparison_data(cities: tuple[str, ...], api_key: str) -> list[dict[str, object]]:
    """Fetch current weather for multiple cities independently.
    One failure does not block the other cities."""
    results = []
    for city_name in cities:
        try:
            raw = fetch_current_weather(city_name, api_key)
            parsed = parse_weather_response(raw)
            level, color = classify_rainfall(parsed["rainfall_mm_per_hour"])
            # Simple demonstration prediction: a rough estimate based on
            # current rainfall. This is NOT a scientific forecast.
            curr_rain = parsed["rainfall_mm_per_hour"]
            if curr_rain >= 20:
                demo_prediction = round(curr_rain * 0.9 + 2, 1)
            elif curr_rain >= 10:
                demo_prediction = round(curr_rain * 1.1 + 1, 1)
            elif curr_rain > 0:
                demo_prediction = round(curr_rain * 0.5, 1)
            else:
                demo_prediction = 0.0

            results.append({
                "City": parsed["city"],
                "Rainfall (mm/h)": curr_rain,
                "Prediction (mm/h, next 3h)": demo_prediction,
                "Temp (C)": parsed["temperature_c"],
                "Humidity (%)": parsed["humidity_pct"],
                "Alert Level": level,
                "Alert Color": color,
                "Timestamp": parsed["timestamp"],
                "_error": None,
            })
        except RuntimeError as e:
            results.append({
                "City": city_name,
                "Rainfall (mm/h)": None,
                "Temp (C)": None,
                "Humidity (%)": None,
                "Alert Level": f"Error: {e}",
                "Alert Color": "Gray",
                "Timestamp": "",
                "_error": str(e),
            })
    return results


def _color_alert_cell(val: str) -> str:
    """CSS style for DataFrame cells based on alert level text."""
    color_map = {
        "Normal": "background-color: #e8f5e9; color: #2e7d32; font-weight: 700; border-radius: 4px; padding: 2px 8px",
        "Moderate": "background-color: #fff8e1; color: #f57f17; font-weight: 700; border-radius: 4px; padding: 2px 8px",
        "Heavy Rain Alert": "background-color: #ffebee; color: #c62828; font-weight: 700; border-radius: 4px; padding: 2px 8px",
    }
    for keyword, style in color_map.items():
        if keyword in val:
            return style
    return ""


def _build_status_banner_html(rainfall_mm: float) -> str:
    """Build a large coloured status banner for the current alert level."""
    _, color = classify_rainfall(rainfall_mm)
    if color == "Green":
        bg = "linear-gradient(135deg, #e8f5e9, #c8e6c9)"
        border = "#2e7d32"
        text_color = "#1b5e20"
        status = "NORMAL"
        message = "Rainfall is below 10 mm/h. No action needed."
    elif color == "Yellow":
        bg = "linear-gradient(135deg, #fff8e1, #ffecb3)"
        border = "#f57f17"
        text_color = "#e65100"
        status = "MODERATE"
        message = "Rainfall is increasing. Continue monitoring."
    else:
        bg = "linear-gradient(135deg, #ffebee, #ffcdd2)"
        border = "#c62828"
        text_color = "#b71c1c"
        status = "HEAVY ALERT"
        message = "Heavy rainfall detected. Flood risk warning."
    return f"""
    <div class="status-banner"
         style="background:{bg};border:2px solid {border};">
        <div style="font-size:1.4em;font-weight:700;color:{text_color};">
            Status: {status}
        </div>
        <div style="font-size:0.95em;color:{text_color};margin-top:6px;opacity:0.9">
            {message} <strong>({rainfall_mm:.1f} mm/h)</strong>
        </div>
    </div>
    """


def _build_alert_badge_html(alert_level: str, alert_color: str) -> str:
    """Build an inline colored badge HTML span for a given alert level."""
    bg_map = {"Green": "#e8f5e9", "Yellow": "#fff8e1", "Red": "#ffebee"}
    text_map = {"Green": "#2e7d32", "Yellow": "#f57f17", "Red": "#c62828"}
    label_map = {"Green": "Normal", "Yellow": "Moderate", "Red": "Heavy Rain Alert"}
    bg = bg_map.get(alert_color, "#f0f2f6")
    tc = text_map.get(alert_color, "#333")
    label = label_map.get(alert_color, alert_level)
    return f"""
    <span class="alert-badge" style="background:{bg};color:{tc};border-color:{tc}">
        {label}</span>"""


# ── Main dashboard ──────────────────────────────────────────────────────

def run() -> None:
    """Main dashboard entry point, called by weather_monitor.py."""
    api_key = load_api_key()

    # ── Apply custom CSS for card-based professional layout ─────────────
    _apply_custom_css()

    # ═════════════════════════════════════════════════════════════════
    #  SIDEBAR - Controls, monitored cities, manual test
    # ═════════════════════════════════════════════════════════════════

    st.sidebar.markdown(
        '<div class="sidebar-header">Settings</div>',
        unsafe_allow_html=True,
    )

    # ── Section 1: Controls (primary city + API key) ───────────────
    st.sidebar.markdown(
        '<div class="sidebar-section-label">&#9679; Primary Controls</div>',
        unsafe_allow_html=True,
    )
    city = st.sidebar.text_input("Primary city", value=DEFAULT_CITY)
    manual_key = st.sidebar.text_input("OpenWeatherMap API Key", type="password").strip()
    active_key = manual_key or api_key

    # ── Section 2: Monitored Cities (add/remove list) ──────────────
    st.sidebar.markdown(
        '<div class="sidebar-section-label">&#9679; Monitored Cities</div>',
        unsafe_allow_html=True,
    )
    if "monitored_cities" not in st.session_state:
        st.session_state.monitored_cities = ["Beijing"]

    # Input row: text box + Add button
    add_col1, add_col2 = st.sidebar.columns([3, 1])
    new_city = add_col1.text_input(
        "Add city", label_visibility="collapsed",
        placeholder="Type a city name", key="new_city_input",
    )
    if add_col2.button("Add", use_container_width=True):
        normalized = new_city.strip().title()
        if normalized and normalized not in st.session_state.monitored_cities:
            st.session_state.monitored_cities.append(normalized)
            st.rerun()

    # List each monitored city with a remove "x" button
    for i, mc in enumerate(st.session_state.monitored_cities[:]):
        mc_col1, mc_col2 = st.sidebar.columns([5, 1])
        mc_col1.text(mc)
        if mc_col2.button("x", key=f"rm_{i}_{mc}"):
            st.session_state.monitored_cities.remove(mc)
            st.rerun()

    # ── Section 3: Manual Test (rainfall override for demo) ────────
    st.sidebar.markdown(
        '<div class="sidebar-section-label">&#9679; Manual Test</div>',
        unsafe_allow_html=True,
    )
    override_val = st.sidebar.number_input(
        "Override rainfall (mm/h)",
        min_value=0.0, max_value=100.0, value=0.0, step=0.5,
    )
    use_manual = st.sidebar.checkbox("Use manual rainfall test")
    if use_manual:
        st.sidebar.caption(
            "For demonstration, set rainfall override to 25 mm/h "
            "to trigger a Red Alert."
        )

    # ── Section 4: Demo Mode (bypass API, use sample data) ─────────
    st.sidebar.markdown(
        '<div class="sidebar-section-label">&#9679; Demo Mode</div>',
        unsafe_allow_html=True,
    )
    use_demo = st.sidebar.checkbox("Use demo sample data")
    if use_demo:
        st.sidebar.info(
            "Demo Mode is using sample_weather.json, not live API data."
        )

    # ── Section 5: System Info (auto-refresh, last updated) ────────
    st.sidebar.markdown(
        '<div class="sidebar-section-label">&#9679; System Info</div>',
        unsafe_allow_html=True,
    )
    st.sidebar.markdown(
        f"**Auto-refresh:** ON (every 5 minutes)"
    )
    st.sidebar.markdown(
        f"**Last updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )

    # ═════════════════════════════════════════════════════════════════
    #  MAIN BODY - Header row with title, subtitle, and timestamp
    # ═════════════════════════════════════════════════════════════════

    st.markdown(
        '<meta http-equiv="refresh" content="300">',
        unsafe_allow_html=True,
    )

    # Determine effective mode for the indicator badge
    is_live = bool(active_key) and not use_demo
    mode_label = "LIVE API" if is_live else "DEMO MODE"
    mode_color = "#2e7d32" if is_live else "#e65100"
    mode_bg = "#e8f5e9" if is_live else "#fff8e1"

    # Render header: large title left, mode + timestamp badges right
    header_col1, header_col2 = st.columns([3, 1])
    with header_col1:
        st.markdown(
            f'<div class="main-header">Rainfall Monitor &mdash; {city}</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="main-subtitle">Real-time rainfall monitoring and alert system</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="header-accent"></div>',
            unsafe_allow_html=True,
        )
    with header_col2:
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        st.markdown(
            f'<div style="text-align:right;margin-top:12px">'
            f'<span class="timestamp-badge">&#9200; Last updated: {now_str}</span><br>'
            f'<span style="display:inline-block;margin-top:6px;background:{mode_bg};'
            f'color:{mode_color};font-weight:700;font-size:0.72em;'
            f'padding:3px 10px;border-radius:10px;border:1px solid {mode_color};">'
            f'&#9679; {mode_label}</span></div>',
            unsafe_allow_html=True,
        )

    # ── API key guard (auto-fallback to demo mode) ──────────────────
    if not active_key:
        use_demo = True
        st.warning(
            "No API key found. Demo Mode: sample_weather.json is being used "
            "because no API key is available. Enter an API key in the sidebar "
            "to use live OpenWeatherMap data."
        )
    elif use_demo:
        st.info(
            "Demo Mode is using sample_weather.json, not live API data."
        )

    # ── Fetch primary city weather ──────────────────────────────────
    data, err = None, ""
    if use_demo:
        # Load from sample_weather.json instead of live API
        sample_raw = load_sample_weather_data()
        if not sample_raw:
            st.error(
                "Demo Mode: sample_weather.json is missing or could not be "
                "loaded. Please ensure the file exists and contains valid JSON."
            )
            st.stop()
        city_info = sample_raw.get(city)
        if city_info is None:
            # Fall back to the first available city entry
            city_info = next(iter(sample_raw.values()))
            fallback = city_info.get("city", "")
            st.info(
                f"City '{city}' not found in sample data. "
                f"Showing data for '{fallback}'."
            )
        data = {
            "city": city_info.get("city", city),
            "temperature_c": city_info.get("temperature_c"),
            "humidity_pct": city_info.get("humidity_pct"),
            "description": city_info.get("weather", "N/A"),
            "rainfall_mm_per_hour": city_info.get("rainfall_mm_h", 0.0),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        err = ""
    else:
        data, err = _fetch_primary_weather(city, active_key)

    if err:
        # Show an appropriate message depending on the error type
        if "Invalid API key" in err:
            st.error(f"API Error: {err}")
        elif "HTTP 404" in err or "not found" in err.lower():
            st.warning(
                f"City '{city}' not found. Please check the spelling or try another city."
            )
        elif "timed out" in err.lower():
            st.error(f"Timeout: {err}")
        elif "network failure" in err.lower():
            st.error(f"Network Error: {err}")
        else:
            st.warning(f"Could not load weather data: {err}")
        effective_rainfall = 0.0
        city_data = None
    else:
        # Apply manual override if enabled, otherwise use live API data
        if use_manual:
            effective_rainfall = override_val
            city_data = dict(data)
            city_data["rainfall_mm_per_hour"] = override_val
        else:
            effective_rainfall = data["rainfall_mm_per_hour"]
            city_data = data

    # ═════════════════════════════════════════════════════════════════
    #  SECTION - Current Weather Metrics
    # ═════════════════════════════════════════════════════════════════

    if city_data is not None:

        def _render_metrics():
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.markdown(
                    _build_rainfall_card_html(city_data["rainfall_mm_per_hour"]),
                    unsafe_allow_html=True,
                )
            with col2:
                st.markdown(
                    _build_colored_metric_card_html(
                        f"{city_data['temperature_c']:.1f}",
                        "Temperature",
                        "degrees Celsius",
                        bg_color="#e3f2fd", border_color="#42a5f5", text_color="#1565c0",
                    ),
                    unsafe_allow_html=True,
                )
            with col3:
                st.markdown(
                    _build_colored_metric_card_html(
                        f"{city_data['humidity_pct']}",
                        "Humidity",
                        "percent",
                        bg_color="#e0f2f1", border_color="#26a69a", text_color="#00695c",
                    ),
                    unsafe_allow_html=True,
                )
            with col4:
                st.markdown(
                    _build_condition_card_html(city_data["description"]),
                    unsafe_allow_html=True,
                )

        _section("Current Weather", _render_metrics)

        # ═════════════════════════════════════════════════════════════
        #  SECTION - Alert Status
        # ═════════════════════════════════════════════════════════════

        def _render_alert():
            level, color = classify_rainfall(city_data["rainfall_mm_per_hour"])

            # Large prominent status banner
            st.markdown(
                _build_status_banner_html(city_data["rainfall_mm_per_hour"]),
                unsafe_allow_html=True,
            )

            # Detailed alert info card below the banner
            st.markdown(
                _alert_card_html(
                    level, color, city_data["rainfall_mm_per_hour"], city_data["city"]
                ),
                unsafe_allow_html=True,
            )

            # Prominent warning for manual Red Alert demonstration
            if use_manual and override_val >= 25:
                st.error(
                    "RED ALERT - Manual demonstration mode. "
                    f"Rainfall set to {override_val:.1f} mm/h, "
                    "classified as Heavy Rain Alert. "
                    "This event is for UI demonstration only and has NOT been logged."
                )

            # Log Red alerts: only live API data, never manual overrides
            if color == "Red" and not use_manual:
                log_alert(
                    city_data["city"], city_data["rainfall_mm_per_hour"], level,
                    message="Take precautions - heavy rainfall detected.",
                )

        _section("Alert Status", _render_alert)

    # ═════════════════════════════════════════════════════════════════
    #  SECTION - Historical Rainfall Trend (Last 7 Hours)
    # ═════════════════════════════════════════════════════════════════

    def _render_historical():
        # Build list of city names with live data (fall back to primary if error)
        hist_cities = [DEFAULT_CITY]
        if not err and city_data is not None:
            hist_cities = [city_data["city"]]
        # Also include monitored cities when available
        for mc in st.session_state.monitored_cities:
            if mc not in hist_cities:
                hist_cities.append(mc)

        hist_df = _generate_multi_city_historical(hist_cities)
        city_colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b"]

        line_chart = alt.Chart(hist_df).mark_line(point=True, size=2).encode(
            x=alt.X("time:T", title="Time", axis=alt.Axis(format="%H:%M")),
            y=alt.Y("rainfall_mm:Q", title="Rainfall (mm/h)",
                     scale=alt.Scale(domain=[0, max(hist_df["rainfall_mm"].max() + 2, 10)])),
            color=alt.Color(
                "city:N", title="City",
                scale=alt.Scale(
                    domain=hist_cities,
                    range=city_colors[:len(hist_cities)],
                ),
            ),
            tooltip=["city:N", "time:T", alt.Tooltip("rainfall_mm:Q", title="Rainfall")],
        ).properties(
            title="Historical Rainfall Trend (Last 7 Hours)",
            height=350,
        )

        st.altair_chart(line_chart, width="stretch")
        st.caption(
            "Simulated example data - not actual historical observations. "
            "This chart is used only for dashboard testing because "
            "the free current-weather API does not provide "
            "historical rainfall observations."
        )

    _section("Historical Rainfall Trend (Last 7 Hours)", _render_historical)

    # ═════════════════════════════════════════════════════════════════
    #  SECTION - Multi-City Rainfall Comparison
    # ═════════════════════════════════════════════════════════════════

    sample_raw = load_sample_weather_data()
    comparison_data = []
    for city_name, city_info in sample_raw.items():
        rain_val = city_info.get("rainfall_mm_h", 0.0)
        level, color = classify_rainfall(rain_val)
        comparison_data.append({
            "City": city_info.get("city", city_name),
            "Country": city_info.get("country", ""),
            "Rainfall (mm/h)": rain_val,
            "Alert Level": level,
            "Alert Color": color,
            "Temp (C)": city_info.get("temperature_c"),
            "Humidity (%)": city_info.get("humidity_pct"),
            "Weather": city_info.get("weather", ""),
            "Longitude": city_info.get("longitude"),
            "Latitude": city_info.get("latitude"),
            "_error": None,
        })

    def _render_comparison():
        if comparison_data:
            # Row of colored alert badges, one per city
            badge_cols = st.columns(len(comparison_data))
            for idx, row_data in enumerate(comparison_data):
                with badge_cols[idx]:
                    city_name = row_data["City"]
                    st.markdown(f"**{city_name}**")
                    st.markdown(
                        _build_alert_badge_html(row_data["Alert Level"], row_data["Alert Color"]),
                        unsafe_allow_html=True,
                    )
                    st.caption(f"{row_data['Rainfall (mm/h)']:.1f} mm/h")

            st.divider()

            # Detailed comparison table
            display_rows = []
            for row in comparison_data:
                display_rows.append({
                    "City": row["City"],
                    "Country": row["Country"],
                    "Rainfall (mm/h)": f"{row['Rainfall (mm/h)']:.1f}",
                    "Alert Level": row["Alert Level"],
                    "Temp (C)": f"{row['Temp (C)']:.1f}" if row["Temp (C)"] is not None else "-",
                    "Humidity (%)": f"{row['Humidity (%)']}" if row["Humidity (%)"] is not None else "-",
                    "Weather": row["Weather"],
                    "Longitude": f"{row['Longitude']}" if row["Longitude"] is not None else "-",
                    "Latitude": f"{row['Latitude']}" if row["Latitude"] is not None else "-",
                })
            display_df = pd.DataFrame(display_rows)
            column_order = [
                "City", "Country", "Rainfall (mm/h)", "Alert Level",
                "Temp (C)", "Humidity (%)", "Weather",
                "Longitude", "Latitude",
            ]
            display_df = display_df[column_order]
            styled = display_df.style.map(_color_alert_cell, subset=["Alert Level"])
            st.dataframe(styled, width="stretch")
            st.caption(
                "Sample weather data is used for multi-city demonstration "
                "and dashboard testing."
            )
        else:
            st.warning("Could not load comparison data. Check sample_weather.json.")

    _section("Multi-City Rainfall Comparison", _render_comparison)

    # ═════════════════════════════════════════════════════════════════
    #  SECTION - Multi-City Rainfall Comparison (Current)
    # ═════════════════════════════════════════════════════════════════

    chart_rows = [
        r for r in comparison_data
        if not r["_error"] and r["Rainfall (mm/h)"] is not None
    ]

    def _render_threshold_chart():
        if chart_rows:
            chart_df = pd.DataFrame(chart_rows)

            chart_df["Colour Group"] = chart_df["Rainfall (mm/h)"].apply(
                lambda r: "Normal (< 10)" if r < 10
                          else ("Moderate (10-20)" if r < 20
                          else "Heavy (>= 20)")
            )

            y_max = max(25, chart_df["Rainfall (mm/h)"].max() + 5)

            bars = alt.Chart(chart_df).mark_bar(size=40).encode(
                x=alt.X("City:N", title=None, sort=list(chart_df["City"])),
                y=alt.Y("Rainfall (mm/h):Q",
                        title="Rainfall (mm/h)",
                        scale=alt.Scale(domain=[0, y_max])),
                color=alt.Color("Colour Group:N",
                                scale=alt.Scale(
                                    domain=["Normal (< 10)", "Moderate (10-20)", "Heavy (>= 20)"],
                                    range=["#2e7d32", "#f57f17", "#c62828"],
                                ),
                                legend=alt.Legend(title="Rainfall Level")),
            )

            # Value labels above each bar
            bar_labels = alt.Chart(chart_df).mark_text(
                align="center", baseline="bottom", dy=-6, fontSize=11, fontWeight=700,
            ).encode(
                x=alt.X("City:N", sort=list(chart_df["City"])),
                y=alt.Y("Rainfall (mm/h):Q", scale=alt.Scale(domain=[0, y_max])),
                text=alt.Text("Rainfall (mm/h):Q", format=".1f"),
                color=alt.Color("Colour Group:N", scale=None, legend=None),
            )

            threshold_chart = alt.layer(bars, bar_labels).properties(
                title="Multi-City Rainfall Comparison",
                height=400,
            )

            st.altair_chart(threshold_chart, width="stretch")
            st.caption(
                "Bar colours reflect rainfall intensity. "
                "Sample weather data is used for multi-city demonstration "
                "and dashboard testing."
            )

    _section("Multi-City Rainfall Comparison (Bar Chart)", _render_threshold_chart)

    # ═════════════════════════════════════════════════════════════════
    #  SECTION - Recent Alert Log
    # ═════════════════════════════════════════════════════════════════

    def _style_alert_log(df: pd.DataFrame) -> pd.DataFrame:
        """Apply soft red background to alert log rows."""
        return df.style.map(
            lambda _: "background-color: #ffebee",
            subset=pd.IndexSlice[:] if not df.empty else [],
        )

    with st.expander("Recent Alert Log"):
        history = load_alert_history()
        if history.empty:
            st.caption("No red alerts recorded yet.")
        else:
            display_cols = ["timestamp", "city", "rainfall_mm", "level", "message"]
            display_log = (
                history[display_cols]
                if all(c in history.columns for c in display_cols)
                else history
            )
            st.dataframe(
                _style_alert_log(display_log) if not display_log.empty else display_log,
                width="stretch",
                column_order=["timestamp", "city", "rainfall_mm", "level", "message"]
                if "message" in display_log.columns else None,
            )
            if not display_log.empty and "rainfall_mm" in display_log.columns:
                st.subheader("Past alert rainfall values")
                st.line_chart(display_log.set_index("timestamp")["rainfall_mm"])

    # ═════════════════════════════════════════════════════════════════
    #  SECTION - Validation and Testing
    # ═════════════════════════════════════════════════════════════════

    def _style_test_results(val: str) -> str:
        """Highlight PASS cells green with bold text, FAIL cells red with bold white text."""
        if val == "FAIL":
            return "background-color: #d32f2f; color: #ffffff; font-weight: 700"
        if val == "PASS":
            return "background-color: #a5d6a7; color: #1b5e20; font-weight: 700"
        return ""

    def _style_sample_value(val: float) -> str:
        """Colour the Sample (mm/h) cell based on the alert threshold:
        - Green background when < 10 mm/h
        - Yellow/Orange when 10 <= val < 20 mm/h
        - Red when >= 20 mm/h"""
        if val >= 20:
            return "background-color: #ffcdd2; color: #b71c1c; font-weight: 700"
        if val >= 10:
            return "background-color: #fff9c4; color: #f57f17; font-weight: 700"
        return "background-color: #c8e6c9; color: #1b5e20; font-weight: 700"

    with st.expander("Validation and Testing", expanded=False):
        st.subheader("1. Alert Threshold Boundary Tests")
        st.caption(
            "Verifies that each boundary value returns the correct "
            "classification. Each row is colour-coded by alert level: "
            "green for Normal (<10 mm/h), yellow for Moderate (10-20 mm/h), "
            "red for Heavy (>=20 mm/h). Test cases cover all three alert "
            "levels including the exact thresholds (10 and 20 mm/h)."
        )
        demo_results = run_threshold_tests()
        demo_df = pd.DataFrame([
            {
                "Sample (mm/h)": r["value"],
                "Expected Level": r["expected_level"],
                "Expected Color": r["expected_color"],
                "Actual Level": r["actual_level"],
                "Actual Color": r["actual_color"],
                "Result": "PASS" if r["pass"] else "FAIL",
            }
            for r in demo_results
        ])
        # Apply colour styling to each column based on its content
        styled_tests = demo_df.style.map(_style_sample_value, subset=["Sample (mm/h)"])
        # Expected/Actual Level columns: colour by alert level keyword
        styled_tests = styled_tests.map(_color_alert_cell, subset=["Expected Level", "Actual Level"])
        # Expected/Actual Color columns: colour by colour name keyword
        styled_tests = styled_tests.map(_color_alert_cell, subset=["Expected Color", "Actual Color"])
        # Result column: green for PASS, red for FAIL
        styled_tests = styled_tests.map(_style_test_results, subset=["Result"])
        st.dataframe(styled_tests, width="stretch")
        all_pass = all(r["pass"] for r in demo_results)
        if all_pass:
            st.success("All threshold boundary tests passed - classification logic is correct.")
        else:
            st.error("Some threshold tests failed - review classification rules.")

        st.divider()
        st.subheader("2. Physical Validation Notes")
        st.markdown(
            "The following notes explain why the observed and test "
            "values are physically reasonable:"
        )
        st.markdown(
            "- **0.0 mm/h is physically reasonable when it is not raining.** "
            "OpenWeatherMap omits the `rain` field from the API response "
            "on dry days. The parser detects this and defaults to 0.0 mm/h "
            "so the dashboard never shows missing data for clear weather."
        )
        st.markdown(
            "- **Rainfall above 20 mm/h is treated as a heavy rainfall alert.** "
            "This threshold is configurable but defaults to 20 mm/h for "
            "this experiment. At this level the dashboard logs an alert "
            "record and displays a red warning banner."
        )
        st.markdown(
            "- **OpenWeatherMap may omit the rain field when there is no rain.** "
            "When there is no precipitation the API response simply "
            "lacks a `rain` key. The `parse_weather_response` function "
            "handles this with `.get(\"rain\", {}).get(\"1h\", 0.0)`."
        )

        st.divider()
        st.subheader("3. Timestamp Verification (alert_log.txt)")
        st.caption(
            "Each alert record includes an ISO-8601 timestamp. "
            "Below is the raw content of alert_log.txt for audit."
        )
        try:
            with open(ALERT_LOG_FILE, "r", encoding="utf-8") as f:
                raw_log = f.read()
            if raw_log.strip():
                st.text(raw_log)
            else:
                st.caption(
                    "alert_log.txt is currently empty. "
                    "A new record will appear here when a Red alert is triggered."
                )
        except FileNotFoundError:
            st.caption(
                "alert_log.txt does not exist yet. "
                "It will be created automatically on the first Red alert."
            )

        st.divider()
        st.subheader("4. Multi-City Testing")
        st.caption(
            "Enter any city name in the sidebar text input. "
            "The dashboard fetches live data from OpenWeatherMap for that city. "
            "Try switching between cities to compare rainfall conditions."
        )

    # ── Student identification footer ────────────────────────────────────
    st.markdown(
        '<div class="footer-note">'
        "Rainfall Monitor &mdash; Developed by Ruth Ndiili Kalola &mdash; "
        "AI-Augmented Software Engineering &mdash; "
        '<span style="color:#b0bec5">Data source: OpenWeatherMap</span>'
        "</div>",
        unsafe_allow_html=True,
    )
