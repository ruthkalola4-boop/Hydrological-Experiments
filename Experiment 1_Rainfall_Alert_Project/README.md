# Short-term Rainfall Forecasting & Alert System

**Specialized Experiment 1** - AI-Augmented Software Engineering (Master's level)

## Project Overview

This project implements a real-time rainfall monitoring and alert system. It fetches live weather data from the OpenWeatherMap API, classifies rainfall intensity into three alert levels (Green / Yellow / Red), and displays results through an interactive Streamlit dashboard. The system also logs heavy rain events, supports multi-city comparison, and includes built-in validation to verify threshold correctness and physical reasonableness.

## Tools Used

- **OpenCode** - AI-assisted code generation and iterative development
- **Python 3.12+** - core programming language
- **Streamlit** - interactive dashboard framework
- **requests** - HTTP library for API calls
- **pandas** - data manipulation and chart data preparation
- **OpenWeatherMap API** - live weather and forecast data source

## Main Features

- **Live weather API integration** - fetches current temperature, humidity, rainfall, and weather description for any city
- **Demo mode** - checkbox in the sidebar loads `sample_weather.json` instead of the live API; works without an API key
- **Rainfall alert logic** - classifies rainfall into three levels (Normal / Moderate / Heavy Rain Alert) using configurable thresholds
- **Streamlit dashboard** - professional UI with metric cards, color-coded alert panel, historical trend chart, and auto-refresh
- **Alert logging** - heavy rain events (>= 20 mm/h) are logged to `alert_log.txt` with timestamps, with deduplication to prevent repeated entries. The file begins with comment lines explaining the pipe-delimited format. `alert_log.txt` includes example entries generated during validation and testing of the rainfall alert system.
- **Multi-city comparison** - compares live rainfall, temperature, and humidity across Beijing, Shanghai, Guangzhou, and Shenzhen with a color-coded bar chart showing alert thresholds
- **Validation tests** - six boundary test cases (0, 9.9, 10, 19.9, 20, 30 mm/h) verify the classification logic, plus physical reasonableness checks for temperature, humidity, and rainfall ranges

## How to Run

### 1. Install dependencies

```bash
pip install requests pandas streamlit altair
```

### 2. Set your API key

The OpenWeatherMap API key must be set as an environment variable before running:

**Windows (PowerShell)**
```powershell
$env:OPENWEATHER_API_KEY = "your_api_key_here"
```

**Linux / macOS**
```bash
export OPENWEATHER_API_KEY="your_api_key_here"
```

You can also enter the API key directly in the dashboard sidebar.

### 3. Launch the dashboard

```bash
streamlit run weather_monitor.py
```

Opens at `http://localhost:8501` with auto-refresh every 5 minutes.

### Demo mode (no API key required)

```bash
streamlit run weather_monitor.py
# Then check "Use demo sample data" in the sidebar
```

Loads data from `sample_weather.json` instead of the live API. Useful for dashboard testing without an API key.

### CLI mode (validation)

```bash
python weather_monitor.py
```

Prints current weather data, runs the six boundary threshold tests, and executes the full validation suite.

## Alert Thresholds

| Color | Level | Rainfall (mm/h) | Dashboard Display | Action |
|---|---|---|---|---|
| Green | Normal | < 10 | `st.success` - No action needed | Conditions are dry or very light |
| Yellow | Moderate | 10 to < 20 | `st.warning` - Monitor conditions | Moderate rainfall expected |
| Red | Heavy Rain Alert | >= 20 | `st.error` - Take precautions | Alert logged to `alert_log.txt` |

When rainfall is 20 mm/h or above, the dashboard:
- Displays a red error banner
- Writes a timestamped record to `alert_log.txt`
- Prevents duplicate logging for the same city and rainfall value within 60 seconds

## API Key Security

API keys should **never** be shared publicly, committed to version control, or hard-coded in source files. This project loads the key from the `OPENWEATHER_API_KEY` environment variable only. The `.env` file (if used) must be listed in `.gitignore` and never committed.

## Project Structure

```
Rainfall_Alert_Project/
├── weather_monitor.py     # Dual-mode entry point (CLI + Streamlit)
├── requirements.txt       # Python dependencies
├── alert_log.txt          # Auto-generated alert records
├── prompt_log.md          # AI prompt experiment record
├── AGENTS.md              # AI agent instructions
├── README.md              # This file
├── sample_weather.json    # Demo mode sample data
├── submission_checklist.md # Pre-submission checklist
├── dashboard_screenshot.png # Working dashboard screenshot
├── src/
│   ├── __init__.py
│   ├── api_client.py      # OpenWeatherMap API calls
│   ├── alert_manager.py   # Rainfall classification, logging, validation
│   ├── dashboard.py       # Streamlit UI
│   ├── forecast_engine.py # Reserved for future forecast expansion
│   └── utils.py           # API key loader, unit conversions
└── tests/
    ├── __init__.py
    ├── test_api_client.py
    ├── test_alert_manager.py
    ├── test_dashboard.py
    └── test_forecast_engine.py
```

## Deliverables

| Deliverable | Location |
|---|---|
| Source code (modular Python package) | `src/` directory |
| Streamlit dashboard entry point | `weather_monitor.py` |
| CLI validation mode | `python weather_monitor.py` |
| Alert log (auto-generated) | `alert_log.txt` |
| AI prompt experiment record | `prompt_log.md` |
| AI agent instructions | `AGENTS.md` |
| Project documentation | `README.md` |
| Demo mode sample data | `sample_weather.json` |
| Pre-submission checklist | `submission_checklist.md` |
| Working dashboard screenshot | `dashboard_screenshot.png` | |
