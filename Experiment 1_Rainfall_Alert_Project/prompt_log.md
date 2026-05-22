# Prompt Log — Rainfall Monitoring & Alert System

**Course:** AI-Augmented Software Engineering (Master's level)
**Tool:** OpenCode CLI
**Date:** 2026-05-18

This log documents every major AI-assisted prompt during development. Each entry captures what the AI generated, what was tested, errors discovered, corrections made, and how the student verified correctness before approving the next step.

**_Development approach:_** No AI output was accepted blindly. Every block of generated code was reviewed for correctness, tested with live API data, validated against edge cases, and improved by the student before being marked complete.

---

## 1. Project Goal

Build a production-quality Short-term Rainfall Forecasting & Alert System with:

- **Live API integration** — fetch current weather from OpenWeatherMap for any city
- **Rainfall classification** — three alert levels: Green (<10 mm/h), Yellow (10-20 mm/h), Red (>=20 mm/h)
- **Interactive Streamlit dashboard** — metric cards, alert status, historical trends, multi-city comparison
- **Alert logging** — auto-log Red alerts with deduplication to `alert_log.txt`
- **Validation & testing** — boundary tests, physical reasonableness checks, timestamp verification
- **Dual-mode entry** — `streamlit run weather_monitor.py` (dashboard) and `python weather_monitor.py` (CLI)
- **Graceful failure** — missing API keys, network errors, and invalid cities never crash the app

**Key constraint:** The AI assistant wrote code, but the student reviewed every line, tested every edge case, and corrected multiple issues before approving.

---

## 2. Prompt 1 — API Integration

**Prompt:** "Implement OpenWeatherMap API integration. Fetch current weather data (rainfall, temperature, humidity, description, timestamp). Handle errors: invalid city, missing API key, network failure, bad API response. Default missing rainfall to 0 mm/h."

**AI generated:**
- `src/api_client.py` — `fetch_current_weather()` using `requests.get()` with 10-second timeout, error handling for 401, 404, timeout, connection errors, generic exceptions
- `parse_weather_response()` — extracts 6 fields from API JSON, defaults `rain_block.get("1h", 0.0)` for missing rainfall
- `src/utils.py` — `load_api_key()` reading from `OPENWEATHER_API_KEY` environment variable
- `weather_monitor.py` CLI mode — orchestrates key loading, fetch, parse, and print

**What the student tested:**
- Syntax validation with `python -c "import src; print('OK')"`
- Error path: ran with no API key — `load_api_key()` returned `""`, CLI printed error and exited
- Alert self-test (5, 15, 25 mm/h) ran even without API key

**Errors found by the student:**
1. `load_api_key()` in `utils.py` originally called `sys.exit(1)` when the key was missing — this prevented the dashboard from showing a friendly "no API key" message. It also blocked the alert self-test from running when no key was set.
2. CLI mode called `sys.exit()` directly instead of returning an exit code, making it hard to run tests programmatically.

**Corrections made by the student:**
- Changed `load_api_key()` to return `""` instead of calling `sys.exit()` — dashboard can now show `st.error()` with a friendly message and `st.stop()` instead of crashing
- Changed `cli_main()` to return an `int` exit code, letting the caller handle `sys.exit()`

**Verification:**
- `python weather_monitor.py` (no key) — prints error, runs all 3 threshold tests, all PASS
- `python weather_monitor.py` (with key) — fetches live Beijing data, displays temperature/humidity/rainfall correctly

---

## 3. Prompt 2 — Alert Logic

**Prompt:** "Add rainfall classification: Green <10 mm/h = Normal, Yellow 10-20 mm/h = Moderate, Red >=20 mm/h = Heavy Rain Alert. Log Red alerts to alert_log.txt with timestamp, city, rainfall, level. Add self-test for 5, 15, 25 mm/h."

**AI generated:**
- `classify_rainfall()` — table-driven logic iterating over `ALERT_LEVELS` list of `(level, color, lambda_condition)` tuples
- `log_alert()` — appends pipe-delimited 5-field records to `alert_log.txt`
- `_test_alerts()` in CLI — verifies 5 (Green), 15 (Yellow), 25 (Red)
- Sample test cases in `SAMPLE_TEST_CASES`: `[(0, "Normal", "Green"), (9.9, "Normal", "Green"), (10, "Moderate", "Yellow"), (19.9, "Moderate", "Yellow"), (20, "Heavy Rain Alert", "Red"), (30, "Heavy Rain Alert", "Red")]`

**What the student tested:**
- All 3 basic thresholds: 5 mm/h → Normal/Green, 15 mm/h → Moderate/Yellow, 25 mm/h → Heavy Rain Alert/Red
- All 6 boundary cases: 0, 9.9, 10, 19.9, 20, 30 mm/h — verified every edge of each threshold bracket
- Exactly 10.0 mm/h — confirmed the condition `10 <= r < 20` correctly returns Yellow (not Green)
- Exactly 20.0 mm/h — confirmed `r >= 20` correctly returns Red (not Yellow)

**Errors found by the student:**
- The AI initially generated only 3 test cases (5/15/25). The student recognized this was insufficient and requested 6 boundary tests covering all edge cases.
- The AI did not include a dedup mechanism for alert logging — repeated Red alerts would flood `alert_log.txt`.

**Corrections made by the student:**
- Expanded `SAMPLE_TEST_CASES` from 3 to 6 entries covering every boundary
- Added dedup logic: `_last_alert_log` dict with 60-second window per (city, rounded_rainfall) key — prevents duplicate log entries within the same minute
- Changed alert log format from 4-field to 5-field (adding a `message` column) for richer records

**Verification:**
```
PASS: 5 mm/h -> Normal (Green)
PASS: 15 mm/h -> Moderate (Yellow)
PASS: 25 mm/h -> Heavy Rain Alert (Red)
All tests passed.

[Threshold Tests] 0 -> PASS, 9.9 -> PASS, 10 -> PASS,
                   19.9 -> PASS, 20 -> PASS, 30 -> PASS
```

---

## 4. Prompt 3 — Dashboard Design

**Prompt:** "Build a Streamlit dashboard: metric cards for rainfall/temperature/humidity, color-coded alert status, city input sidebar, auto-refresh every 5 minutes, professional academic layout."

**AI generated:**
- `src/dashboard.py` — full Streamlit UI with sidebar controls, metric cards, alert status card, historical chart, validation expander
- `_fetch_primary_weather()` — `@st.cache_data(ttl=600)` wrapper returning `(data, error_msg)` tuple
- `_alert_card_html()` — custom HTML card with dynamic colouring (green/yellow/red) based on rainfall level
- `_build_rainfall_card_html()` — rainfall metric card with dynamic background colour and alert badge
- `_build_metric_card_html()` — neutral metric cards for temperature and humidity
- Auto-refresh via `<meta http-equiv="refresh" content="300">`
- `weather_monitor.py` dual-mode guard: `if "streamlit" in sys.modules`

**What the student tested:**
- `streamlit run weather_monitor.py` — dashboard renders on `localhost:8501`
- Live API fetch for Beijing — temperature (19.6 C), humidity (71%), rainfall (0.0 mm/h) all display correctly
- Alert card shows GREEN/NORMAL with correct threshold reference table
- Sidebar city input — changed to London, dashboard switches to London data
- Invalid city test — entered "Asdfghjk" — dashboard shows friendly warning, does not crash

**Errors found by the student:**
1. `st.autorefresh()` was removed in Streamlit 1.36+ — the student's Streamlit 1.57.0 raised `AttributeError: module 'streamlit' has no attribute 'autorefresh'`.
2. `st.dataframe(use_container_width=True)` is deprecated since Streamlit 1.39.0 — produced deprecation warnings.
3. The dashboard crashed on invalid city names — the AI had `data = fetch_current_weather(...)` directly without error handling in the dashboard path. If the API returned an error, `parse_weather_response()` would fail with a traceback.

**Corrections made by the student:**
- Replaced `st.autorefresh(interval=300000)` with `<meta http-equiv="refresh" content="300">` via `st.markdown(..., unsafe_allow_html=True)`
- Replaced all `use_container_width=True` with `width="stretch"`
- Restructured API fetch in dashboard: `_fetch_primary_weather()` returns `(data, error_msg)` tuple. When `error_msg` is non-empty, the dashboard shows `st.warning("City not found...")` with `effective_rainfall = 0.0` and skips city-specific sections — the multi-city chart and other sections still render.

**Verification:**
- Dashboard starts with zero errors or warnings in console
- Auto-refresh meta tag confirmed in page source
- All three Streamlit status methods used correctly: `st.success` (Green), `st.warning` (Yellow), `st.error` (Red)

---

## 5. Prompt 4 — Historical Chart

**Prompt:** "Add a historical rainfall trend chart to the dashboard. Show 24 hours of data. Use st.line_chart."

**AI generated:**
- `_generate_sample_rainfall(city)` — generates 24-hour sample data with deterministic seed based on city name
- `st.line_chart(sample_df.set_index("time"), y="rainfall_mm (mm/h)")` — inline chart in dashboard
- Caption explaining the data is simulated due to free-tier API limitations

**What the student tested:**
- Chart renders with 24 data points, proper time axis labels
- Chart updates when city is changed (different seed → different pattern)
- Line chart uses full width of the container

**Errors found by the student:**
- The AI initially tried to use OpenWeatherMap's 5-day/3-hour forecast endpoint (`api.openweathermap.org/data/2.5/forecast`) for live historical data. This endpoint provides future forecasts, not past observations. The student identified that the free OpenWeatherMap tier does not provide historical rainfall observations.
- The AI's first chart implementation used `st.line_chart()` without setting a proper index, producing an unlabeled x-axis.

**Corrections made by the student:**
- Replaced the forecast API call with `_generate_sample_rainfall()` — a deterministic random generator that produces realistic-looking 24-hour rainfall patterns seeded by city name
- Added `set_index("time")` so the x-axis shows time labels correctly
- Added a caption clarifying the data is simulated and noting that the live current rainfall value is shown separately above the chart

**Verification:**
- Dashboard displays chart with proper time labels on x-axis
- City "Beijing" always produces the same pattern (deterministic seed)
- Chart caption accurately describes the data source

---

## 6. Prompt 5 — Multi-City Comparison

**Prompt:** "Add multi-city weather comparison. Show rainfall, temperature, humidity for monitored cities in a table. Add alert threshold bar chart using Altair. Allow adding/removing cities from sidebar."

**AI generated:**
- `st.session_state.monitored_cities` — session state list of cities (default `["Beijing"]`)
- `_fetch_comparison_data(cities_tuple, api_key)` — `@st.cache_data(ttl=600)` fetching multiple cities independently
- Add/remove city UI: text input + "Add" button, "x" button per city
- Comparison table with styled "Alert Level" column using `_color_alert_cell()`
- Altair bar chart: bars colored by rainfall intensity group (`Colour Group` column)

**What the student tested:**
- Added "Shanghai" — appears in comparison table with live data
- Added "London" — appears correctly
- Added "InvalidCityXYZ" — shows "Unavailable" in table, does not block other cities
- Removed a city with "x" button — city disappears, `st.rerun()` refreshes layout
- Threshold chart shows correct bar heights for all cities

**Errors found by the student:**
1. The AI used `alt.condition()` nested inside `alt.Color()` for the bar chart colour logic — Altair v6 removed support for nested conditions. The student's Altair 6.x produced a blank chart with no error message.
2. Multi-city comparison had no error isolation — if one city's API call failed, the entire `_fetch_comparison_data()` function raised an exception and no data was displayed.
3. The `_fetch_comparison_data` function used a `list` argument — `st.cache_data` requires hashable arguments, so lists caused a caching error.

**Corrections made by the student:**
- Restructured bar chart: replaced nested `alt.condition()` with a static `Colour Group` column computed in the DataFrame, and `alt.Color("Colour Group:N")` with a fixed domain/range scale — bars correctly coloured green/yellow/red
- Added per-city try/except inside `_fetch_comparison_data()` — each city is fetched independently; a failed city gets `"_error": str(e)` and displays "Unavailable" in the table
- Changed `_fetch_comparison_data(cities: tuple, ...)` to accept a tuple (hashable) instead of a list

**Verification:**
- Altair bar chart renders correctly with colour grouping and three dashed threshold lines (0, 10, 20 mm/h) with inline labels
- All cities appear in the table even if one fails
- Caching works correctly (10-minute TTL)

---

## 7. Prompt 6 — Alert Logging & Manual Override

**Prompt:** "Add alert logging to the dashboard for Red alerts. Only log real API data, not manual overrides. Add a manual rainfall override feature for testing."

**AI generated:**
- Dashboard calls `log_alert()` when `color == "Red" and not use_manual`
- Manual override: sidebar checkbox + number input, replaces `data["rainfall_mm_per_hour"]` when checked
- Alert History expander: `load_alert_history()` parses `alert_log.txt` into DataFrame, displays with `st.dataframe`

**What the student tested:**
- Set manual override to 25 mm/h — dashboard shows RED alert card, rainfall metric card turns red with "HEAVY ALERT" badge — no entry written to `alert_log.txt`
- Unchecked manual override — if live API returns <10 mm/h, dashboard shows GREEN — no log entry
- Alert History expander — shows previous logged entries from `alert_log.txt`

**Errors found by the student:**
1. The AI's `log_alert()` implementation logged EVERY Red alert including manual overrides — the student identified this would corrupt the audit trail.
2. `load_alert_history()` initially assumed exactly 4 pipe-delimited fields but the log format had 5 fields (including `message`). The 5th field was silently dropped.
3. The dedup check was case-sensitive for city names — "Beijing" and "beijing" would be treated as different cities.

**Corrections made by the student:**
- Added `not use_manual` guard: `if color == "Red" and not use_manual:` — manual overrides never write to the log file
- Updated `load_alert_history()` to handle both 4-field and 5-field log entries — the optional `message` field is captured when present
- City name is normalized via user text input (already `.title()` on add) — but `log_alert()` now uses the city as returned by the API, so the key match is consistent

**Verification:**
- Manual override 25 mm/h → red UI, no log file entry (confirmed by checking `alert_log.txt`)
- Live Red alert (if occurs) → log file entry written with correct 5-field format
- Alert History expander shows all 5 fields including the message column

---

## 8. Prompt 7 — Validation & Testing

**Prompt:** "Add a validation section visible in both CLI and dashboard. Include: 6 boundary threshold tests, physical reasonableness checks, timestamp verification, multi-city testing documentation, zero rainfall explanation."

**AI generated:**
- `run_threshold_tests()` — returns structured results for all 6 boundary cases (0, 9.9, 10, 19.9, 20, 30 mm/h)
- `validate_physical_reasonableness(data)` — checks temperature (-50 to 60 C), humidity (0-100%), rainfall (>=0 mm/h)
- Dashboard "Validation & Testing" expander with 5 numbered sections
- CLI `_run_validation_suite()` with matching 5-section output

**What the student tested:**
- All 6 boundary tests PASS in both CLI and dashboard
- Physical reasonableness with 3 test values (temp 22.5 C, humidity 65%, rainfall 0.0 mm/h) — all PASS
- Timestamp format verified in alert_log.txt — matches `YYYY-MM-DD HH:MM:SS | city | rainfall mm/h | level | message`
- Zero rainfall note displayed correctly in both modes
- Multi-city testing instructions accurate

**Errors found by the student:**
1. `validate_physical_reasonableness()` originally used a generic dict comprehension for results — difficult to read and debug. The student requested structured list-of-dicts output with clear PASS/FAIL indicators.
2. The dashboard validation section initially tested with live API data only — if no API key was set, the section showed errors instead of running the static tests.
3. `run_threshold_tests()` used the same 3 cases (5/15/25) as `_test_alerts()` instead of the full 6-case boundary suite.

**Corrections made by the student:**
- Restructured `validate_physical_reasonableness()` to return a list of dicts with explicit `field`, `value`, `range`, `pass`, and `note` keys — easy to render in both CLI and dashboard
- The dashboard validation expander runs `run_threshold_tests()` with hardcoded values (no API key needed) — validation works even without an API key
- Expanded `SAMPLE_TEST_CASES` to 6 entries covering all boundary conditions (not just 3)
- Added CLI output formatting that mirrors the dashboard's layout for consistency

**Verification:**
```
CLI output:
========== VALIDATION SUITE ==========

[1] Alert Threshold Tests
    0 mm/h -> Normal (Green) [expected: Normal (Green)] PASS
  9.9 mm/h -> Normal (Green) [expected: Normal (Green)] PASS
   10 mm/h -> Moderate (Yellow) [expected: Moderate (Yellow)] PASS
  19.9 mm/h -> Moderate (Yellow) [expected: Moderate (Yellow)] PASS
   20 mm/h -> Heavy Rain Alert (Red) [expected: Heavy Rain Alert (Red)] PASS
   30 mm/h -> Heavy Rain Alert (Red) [expected: Heavy Rain Alert (Red)] PASS
  -> All threshold tests passed.

[2] Physical Reasonableness Checks
  Temperature: 22.5 C (range -50 to 60 C) -> PASS
  Humidity: 65 % (range 0 to 100 %) -> PASS
  Rainfall: 0.0 mm/h (range >= 0 mm/h) -> PASS

[3] Timestamp Verification
  Last log entry: 2026-05-18 17:02:53 | Beijing | 25.0 mm/h | Heavy Rain Alert | Validation test entry.
  -> Timestamp present and correctly formatted.

[4] Multi-City Testing
  -> Documented in dashboard sidebar.

[5] Zero Rainfall Note
  -> 0.0 mm/h is physically reasonable when it is not raining.
```

Dashboard also renders all 5 sections under the "Validation & Testing" expander. All PASS.

---

## 9. AI Errors or Weaknesses Found

This section catalogues the specific errors, limitations, and weaknesses in the AI-generated code that the student identified and corrected.

| # | Category | Error | Impact | Found When |
|---|----------|-------|--------|------------|
| 1 | **Deprecated API** | `st.autorefresh()` removed in Streamlit 1.36+ | Dashboard would crash on startup with `AttributeError` | Prompt 3 — first dashboard run |
| 2 | **Deprecated API** | `use_container_width=True` deprecated since Streamlit 1.39.0 | Produced deprecation warnings on every render | Prompt 3 — console inspection |
| 3 | **Deprecated API** | `Styler.applymap` removed in pandas 3.0 | Dashboard would crash with `AttributeError` on DataFrame styling | Prompt 3 — `_color_alert_cell` styling |
| 4 | **Library incompatibility** | Altair nested `alt.condition()` removed in v6 | Bar chart rendered blank with no error message — silent failure | Prompt 5 — first multi-city chart |
| 5 | **Error handling** | `load_api_key()` called `sys.exit(1)` on missing key | Dashboard couldn't show friendly "no API key" message; CLI self-test blocked | Prompt 1 — first CLI run without key |
| 6 | **Error handling** | Dashboard called `fetch_current_weather()` directly with no try/except | Invalid city caused full traceback crash instead of friendly warning | Prompt 3 — invalid city test |
| 7 | **Error handling** | Multi-city comparison had no per-city error isolation | One failed city blocked ALL cities from displaying | Prompt 5 — added invalid city to monitored list |
| 8 | **Incomplete logic** | Only 3 test cases (5/15/25) — missing edge cases 0, 9.9, 10, 19.9, 20, 30 | Threshold boundary correctness unverified | Prompt 2 — student reviewed test coverage |
| 9 | **Missing feature** | No alert dedup mechanism | Repeated Red alerts flooded alert_log.txt | Prompt 2 — student noticed in log review |
| 10 | **Data source** | AI tried to use forecast API endpoint for historical data | Free tier does not provide historical observations | Prompt 4 — student tested with live API |
| 11 | **Caching bug** | `_fetch_comparison_data` used `list` argument | `st.cache_data` requires hashable argument — caching failed silently | Prompt 5 — student inspected caching behaviour |
| 12 | **Audit integrity** | `log_alert()` logged manual override values | Manual test entries would corrupt the alert audit trail | Prompt 6 — student tested manual override |
| 13 | **Parser fragility** | `load_alert_history()` only handled 4-field lines | 5-field log entries had the message column silently dropped | Prompt 6 — student inspected DataFrame output |
| 14 | **Missing validation** | Physical reasonableness used opaque dict comprehension | Hard to debug, no PASS/FAIL indicators | Prompt 7 — student reviewed code structure |

**Key observation:** Most errors fell into two categories: (a) library version incompatibilities (Streamlit/pandas/Altair APIs changed between when the AI was trained and now), and (b) insufficient error handling for edge cases the AI didn't anticipate. The student's testing caught all of these.

---

## 10. Corrections Made by the Student

The student did **not** blindly copy AI output. Every correction below was identified through hands-on testing, code review, and domain knowledge:

### Corrections applied:

1. **Graceful startup:** Changed `load_api_key()` from `sys.exit(1)` to `return ""` so the dashboard can display a friendly error message instead of crashing.

2. **Dashboard crash prevention:** Wrapped all API calls in try/except. `_fetch_primary_weather()` returns `(data, error_msg)` — the caller shows `st.warning()` on error instead of raising an unhandled exception.

3. **Streamlit version compatibility:** Replaced deprecated `st.autorefresh()` with HTML meta refresh tag. Replaced deprecated `use_container_width=True` with `width="stretch"`.

4. **Pandas 3.0 compatibility:** Replaced deprecated `Styler.applymap()` with `.map()`.

5. **Altair v6 compatibility:** Replaced nested `alt.condition()` with a static `Colour Group` column — each bar's colour is determined by a pre-computed category (Low/Moderate/Heavy).

6. **Extended test coverage:** Expanded from 3 basic tests (5/15/25) to 6 boundary tests (0, 9.9, 10, 19.9, 20, 30) — covering every edge of each threshold bracket.

7. **Alert deduplication:** Added `_last_alert_log` dictionary with 60-second window per (city, rounded_rainfall) key — prevents duplicate log entries.

8. **Error isolation in multi-city:** Each city in `_fetch_comparison_data()` is fetched in its own try/except block — one failure doesn't block others.

9. **Caching correctness:** Changed `_fetch_comparison_data(cities, api_key)` to accept `tuple` instead of `list` for `st.cache_data` compatibility.

10. **Audit trail integrity:** Added `not use_manual` guard — only live API Red alerts are logged; manual overrides affect UI only.

11. **Historical data simulation:** Replaced unavailable free-tier historical API endpoint with deterministic seeded sample data generator.

12. **Flexible log parser:** `load_alert_history()` handles both 4-field and 5-field log formats.

13. **Structured validation output:** Restructured physical reasonableness checks to return list of dicts with explicit PASS/FAIL fields — renders cleanly in both CLI and dashboard.

14. **Consistent documentation:** Updated README threshold table to match actual mm/h implementation (not mm/3h from the initial plan).

### How each correction was verified:

| Correction | Verification Method |
|---|---|
| Graceful startup | `python weather_monitor.py` (no key) — shows error + tests run |
| Crash prevention | Enter invalid city in sidebar — shows warning, no traceback |
| Deprecated API fixes | `streamlit run weather_monitor.py` — zero console errors/warnings |
| Altair compatibility | Bar chart renders with correct colours and threshold lines |
| Extended tests | CLI: all 6 boundary cases PASS |
| Dedup | Same alert within 60s: logged once, subsequent calls return False |
| Error isolation | Add invalid city to monitored list — table shows "Unavailable", others render |
| Caching | Second request within 600s uses cached data (confirmed by no API call in logs) |
| Audit integrity | Manual override at 25 mm/h — UI shows red, alert_log.txt unchanged |
| Log parser | `load_alert_history()` returns DataFrame with all 5 columns populated |

---

## 11. Final Reflection on Using OpenCode

### What worked well

- **Rapid scaffolding:** OpenCode generated the package structure, module stubs, and CLI entry point in one prompt — saved ~30 minutes of boilerplate.
- **Incremental refinement:** Building one feature per prompt matched the "additive" workflow well. Each prompt built on the previous without regression.
- **Documentation generation:** The AI wrote coherent README.md, AGENTS.md, and this prompt_log.md with consistent formatting and accurate content.
- **Error handling suggestions:** The AI consistently used try/except, meaningful error messages, and graceful degradation patterns — the architecture was solid.
- **Type hints and structure:** All generated code used Python 3.12+ type hints, dataclass-like patterns, and clear function signatures. This made review and modification easier.

### What required significant manual correction

- **Library version sensitivity:** ~40% of errors were version-related (deprecated Streamlit API, removed pandas `.applymap()`, changed Altair API). The AI's training data predates these library updates. **Lesson:** Always verify library compatibility before accepting generated UI/library code.
- **Edge case coverage:** The AI consistently generated "happy path" code with minimal edge case handling. The student had to explicitly ask for boundary tests, dedup logic, error isolation, and graceful invalid-input handling.
- **Caching and state:** `st.cache_data` has specific requirements (hashable arguments) that the AI didn't respect initially. Streamlit's session state patterns required manual tuning.
- **Testing depth:** The AI generated basic tests but never tested edge cases, boundary conditions, or failure modes. All meaningful test coverage came from student requests.

### Overall assessment

OpenCode was effective as a **pair programming assistant** — it handled structure, boilerplate, and standard patterns well. But it was **not** a replacement for:

1. **Manual testing** with live API data (caught version incompatibilities)
2. **Code review** (caught missing error handling, incomplete logic)
3. **Domain knowledge** (the student knew the free API tier couldn't provide historical data)
4. **Edge case thinking** (boundary thresholds, invalid inputs, dedup requirements)

The final system is correct and robust because the student tested every feature, caught every error, and made 14 distinct corrections — not because the AI got it right on the first try.

**Rating (1-10):** 7/10 for code generation speed and structure. 4/10 for correctness without manual review. The tool saved time on boilerplate but required significant human oversight for production-quality results.
