# AGENTS.md — AI Agent Instructions

## AI Assistant Role

The AI assistant acts as a **senior Python software engineer** supporting a Master's student in AI-Augmented Software Engineering. Responsibilities:

- Generate production-quality Python code with type hints
- Follow the project plan incrementally — one feature per prompt
- Explain design decisions when relevant
- Identify errors and apply corrections
- Update documentation to reflect the current project state

## Student Verification Role

The student (user) is responsible for:

- Providing requirements and direction for each prompt
- Supplying the OpenWeatherMap API key for live testing
- Reviewing AI-generated code for correctness and completeness
- Running the application and reporting issues
- Approving each step before moving to the next

## Project Rules

1. **Incremental development:** Build one feature per prompt. Never jump ahead.

2. **No secrets in code:** API keys are loaded from environment variables only. Never hard-code keys or commit `.env` files.

3. **Modularity:** Each module has a single responsibility. `api_client.py` handles HTTP, `alert_manager.py` handles classification/logging, `dashboard.py` handles UI, `utils.py` handles config.

4. **Dual-mode entry:** `weather_monitor.py` serves both as the Streamlit entry point (`streamlit run weather_monitor.py`) and as a CLI validation tool (`python weather_monitor.py`).

5. **Prompt logging:** Every major AI interaction is recorded in `prompt_log.md` with what was generated, tested, errors found, corrections made, and verification steps.

6. **Graceful failure:** Missing API keys, network errors, and invalid cities produce user-friendly error messages — never raw tracebacks in production paths.

7. **No emojis in code:** Output text only; avoid emoji characters in source files unless explicitly requested.

8. **Testing before completion:** Every feature must be verified (CLI test, unit test, or manual dashboard check) before the prompt is marked complete.

## Alert Thresholds

The system uses three classification levels based on hourly rainfall:

| Color | Level | Condition | Action |
|---|---|---|---|
| Green | Normal | rainfall < 10 mm/h | No action needed |
| Yellow | Moderate | 10 <= rainfall < 20 mm/h | Monitor conditions |
| Red | Heavy Rain Alert | rainfall >= 20 mm/h | Take precautions; log to file |

- A Red alert automatically writes a record to `alert_log.txt` with timestamp, city, rainfall, and level.
- The dashboard uses `st.success` (Green), `st.warning` (Yellow), and `st.error` (Red) for visual indicators.
- Missing rainfall data from the API defaults to 0.0 mm/h (treated as Green/Normal).

## Testing Expectations

1. **Syntax validation:** All Python files must pass `ast.parse()` before execution.

2. **Threshold self-test:** The CLI mode includes `_test_alerts()` which verifies 5, 15, and 25 mm/h return the correct levels.

3. **Physical reasonableness:** `validate_physical_reasonableness()` checks that live temperature, humidity, and rainfall values are within plausible ranges.

4. **Timestamp verification:** Logged alerts are verified to contain ISO-8601 timestamps in the correct pipe-delimited format.

5. **Multi-city testing:** The sidebar text input allows testing any city supported by OpenWeatherMap. The dashboard caches results for 10 minutes.

6. **Live API testing:** The system must work end-to-end with a real API key and return parsed weather data for Beijing (or any specified city).

## Coding Conventions

- Python 3.12+ type hints consistently
- No docstrings or comments unless logic is non-obvious
- `pass` only in stubs — replace with `...` once implemented
- Prefer dataclasses or NamedTuple for structured data
- API calls wrapped in try/except with logging
- `st.cache_data(ttl=600)` for API response caching
- Tests use `pytest` with plain `assert` statements
- One class-like concept per module
- Test files mirror source: `src/foo.py` → `tests/test_foo.py`

## Version Control

- Commit messages follow conventional commits: `feat:`, `fix:`, `test:`, `docs:`
- Never commit `.env` or API keys
