# Submission Checklist

## Required Files

- [x] `weather_monitor.py` included
- [x] `alert_log.txt` included
- [x] `prompt_log.md` included
- [x] `README.md` included
- [x] `requirements.txt` included
- [x] `sample_weather.json` included
- [x] `AGENTS.md` included
- [x] `dashboard_screenshot.png` included

## Validation Checks

- [x] Streamlit dashboard tested (running on localhost:8501)
- [x] API key not hardcoded (no matches in any source file)
- [x] All 62 validation tests passed (pytest)
- [x] alert log timestamps verified (pipe-delimited, ISO-8601 format)
- [x] CLI mode works with API key (live data for Beijing)
- [x] CLI mode works without API key (graceful error, all validations run)
- [x] Demo mode falls back to sample_weather.json when no API key
- [x] Sidebar API key input overrides env variable
- [x] Live mode indicator badge visible in header
- [x] Unicode: all em dashes replaced with regular hyphens
- [x] Historical chart caption updated per requirement
- [x] alert_log.txt cleared of old test entries (comment header added)

---

**Reminder:** Take a fresh screenshot of the working dashboard and save as `dashboard_screenshot.png` before submission.
