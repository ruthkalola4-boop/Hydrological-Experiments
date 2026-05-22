# Hydrological Experiments

## Student Information

- Name: Ruth Ndiili Kalola
- Student Number: 3125999092
- Institution: Xi'an Jiaotong University

A collection of four practical hydrological engineering experiments submitted for a master's-level course. Each experiment demonstrates real-world hydrological modeling, monitoring, and optimization using Python-based tools and scientific computing libraries.

## Repository Overview

This repository contains four self-contained experiments that span the hydrological workflow:

- **Experiment 1** -- Real-time rainfall monitoring and alert system using a live weather API
- **Experiment 2** -- SCS-CN rainfall-runoff estimation and sensitivity analysis
- **Experiment 3** -- Reservoir dispatch optimization for hydropower revenue under ecological constraints
- **Experiment 4** -- DEM-based flood inundation analysis and water-level simulation

The projects demonstrate API integration, scientific computing, constrained optimization, validation and testing, data visualization, Streamlit dashboard development, and AI-assisted software engineering using OpenCode.

Every experiment was validated through unit testing, physical reasonableness checks, sensitivity analysis, cross-file verification, and visual output inspection.

## Technologies Used

| Technology | Purpose |
|---|---|
| **Python 3.12+** | Core programming language for all experiments |
| **Streamlit** | Interactive web dashboard for the rainfall alert system |
| **Pandas** | Data manipulation and CSV processing |
| **NumPy** | Numerical array operations and DEM data handling |
| **Matplotlib** | Plot generation for runoff, optimization, and flood maps |
| **SciPy** | Constrained optimization (SLSQP) for reservoir dispatch |
| **OpenWeatherMap API** | Live weather data retrieval for rainfall monitoring |
| **OpenCode** | AI-assisted code generation and project scaffolding |
| **Jupyter Notebook** | Interactive workflow for SCS-CN runoff analysis |
| **GitHub** | Version control and project submission |

## Experiment Summaries

### Experiment 1: Short-term Rainfall Forecasting & Alert System

**Objective:** Build a real-time rainfall monitoring and alert system using the OpenWeatherMap API and a Streamlit dashboard.

**Main Features:**
- OpenWeatherMap API integration for live weather data
- Rainfall threshold classification (Green < 10 mm/h, Yellow 10-20 mm/h, Red >= 20 mm/h)
- Interactive Streamlit dashboard with auto-refresh every 5 minutes
- Alert logging with timestamps
- Multi-city rainfall comparison
- Demo mode using `sample_weather.json` for offline testing
- Historical rainfall trend visualization

**Key Files:**
- `weather_monitor.py` -- Main Streamlit application
- `sample_weather.json` -- Demo data for offline testing
- `alert_log.txt` -- Logged alert history
- `Screenshots/dashboard_screenshot.png` -- Dashboard screenshot
- `Screenshots/Heavy_Rainfall_Alert.png` -- Heavy rainfall alert screenshot
- `Screenshots/Historical_Rainfall.png` -- Historical rainfall trend screenshot
- `Screenshots/Multi_City_Rainfall.png` -- Multi-city rainfall comparison screenshot
- `submission_checklist.md` -- Submission verification
- `AGENTS.md` -- AI agent configuration
- `requirements.txt` -- Python dependencies
- `src/api_client.py` -- API communication module
- `src/alert_manager.py` -- Alert classification logic
- `src/dashboard.py` -- Dashboard rendering functions
- `src/utils.py` -- Utility helpers
- `src/forecast_engine.py` -- Rainfall forecasting logic
- `src/__init__.py` -- Package initializer
- `tests/test_api_client.py` -- API client tests
- `tests/test_alert_manager.py` -- Alert threshold boundary tests
- `tests/test_dashboard.py` -- Dashboard rendering tests
- `tests/test_forecast_engine.py` -- Forecast engine tests

**Validation & Testing:**
- 6 rainfall threshold boundary tests (edge cases around 10 and 20 mm/h)
- Physical reasonableness checks on rainfall values
- Timestamp verification for alert logging
- Multi-city data consistency testing
- Demo mode end-to-end validation
- Alert deduplication logic testing

**Outputs Generated:**
- Live Streamlit dashboard
- Multi-city rainfall comparison chart
- Timestamped alert logs
- Dashboard screenshot (PNG)

**API Key Security:**
- No API keys are hardcoded in the source code.
- The OpenWeatherMap API key can be entered directly in the Streamlit sidebar at runtime.
- Alternatively, set the API key as an environment variable:
  - Windows PowerShell: `$env:OPENWEATHER_API_KEY="your_key_here"`
  - Linux/Mac: `export OPENWEATHER_API_KEY="your_key_here"`

---

### Experiment 2: SCS-CN Runoff Calculation

**Objective:** Implement the SCS Curve Number (SCS-CN) method for estimating runoff from rainfall, a widely used technique in hydrologic engineering.

**Main Features:**
- SCS-CN runoff equation implementation: Q = (P - Ia)^2 / (P - Ia + S)
- Initial abstraction calculation (Ia = 0.2S)
- Boundary condition handling (P <= Ia yields zero runoff)
- Sensitivity analysis across CN values (60, 70, 80, 90, 95, and 100) with P = 50 mm
- Runoff curve visualization
- Rainfall vs. runoff comparison plots

**Key Files:**
- `scscn_runoff.py` -- Core SCS-CN implementation
- `test_scscn.py` -- Unit test suite with 7 tests
- `sensitivity_analysis.py` -- Sensitivity analysis across parameter ranges
- `experiment2_SCSCN_Runoff.ipynb` -- Jupyter Notebook with full workflow
- `runoff_comparison.png` -- Runoff curve comparison plot
- `rainfall_vs_runoff_comparison.png` -- Rainfall-runoff relationship plot
- `submission_checklist.md` -- Submission verification
- `prompt_log.md` -- AI interaction log
- `README.md` -- Experiment README

**Validation & Testing:**
- 7 boundary condition tests covering edge cases
- Q <= P invariant verified for all inputs
- Monotonicity check (Q increases with P for fixed CN)
- Reference calculation validated: P = 50 mm, CN = 80 yields Q = 13.8 mm

**Outputs Generated:**
- `runoff_comparison.png`
- `rainfall_vs_runoff_comparison.png`
- Jupyter Notebook with full workflow

---

### Experiment 3: Reservoir Dispatch Optimization

**Objective:** Optimize reservoir release scheduling to maximize hydropower revenue while maintaining ecological flow constraints.

**Main Features:**
- Reservoir optimization using SciPy's SLSQP algorithm
- Storage mass-balance constraint handling
- Multi-start optimization to avoid local minima
- Tradeoff analysis between revenue and ecological flow
- Revenue optimization across a 7-day planning horizon
- Storage trajectory visualization

**Key Files:**
- `reservoir_optimize.py` -- Optimization engine
- `optimal_schedule.csv` -- Optimal 7-day release schedule
- `validation_report.txt` -- 8 automated validation checks
- `tradeoff_analysis.png` -- Revenue vs. ecological flow tradeoff
- `storage_trajectory.png` -- Reservoir storage over time
- `audit_summary.txt` -- Cross-file consistency audit
- `jagged_frontier_reflection.md` -- Frontier analysis documentation
- `requirements.txt` -- Python dependencies
- `AGENTS.md` -- AI agent configuration
- `prompt_log.md` -- AI interaction log
- `README.md` -- Experiment README

**Validation & Testing:**
- 8 automated validation checks
- Mass balance verification (storage continuity)
- Revenue consistency verification
- Storage bounds validation (min/max storage respected)
- Ecological release constraint validation
- Cross-file audit checks for data consistency

**Outputs Generated:**
- `optimal_schedule.csv` -- Optimal release schedule
- `validation_report.txt` -- Full validation results
- `tradeoff_analysis.png`
- `storage_trajectory.png`

---

### Experiment 4: Flood Inundation Analysis (DEM-Based)

**Objective:** Analyze flood inundation extents and depths using a Digital Elevation Model (DEM) with variable water-level scenarios.

**Main Features:**
- Synthetic DEM generation and loading from `dem_data.npy`
- Flood inundation logic (cells below water level are flooded)
- Water-level simulation across a range of elevations
- Inundation depth calculation per cell
- Flooded area percentage analysis
- Dynamic flood progression simulation
- Flood extent visualization with color mapping

**Key Files:**
- `flood_inundation.py` -- Main flood analysis engine
- `generate_dem.py` -- DEM generation script
- `dem_data.npy` -- DEM elevation data (NumPy binary)
- `flood_extent_40m.png` -- Flood map at 40 m water level
- `flood_extent_50m.png` -- Flood map at 50 m water level
- `flood_comparison_40m_50m.png` -- Side-by-side comparison
- `flood_curve.png` -- Flood area vs. water level curve
- `flood_percentages.csv` -- Tabulated flood percentages
- `validation_report.txt` -- 8 physical validation checks
- `requirements.txt` -- Python dependencies
- `prompt_log.md` -- AI interaction log
- `README.md` -- Experiment README

**Validation & Testing:**
- 8 physical validation checks
- Monotonic flood increase verified (higher water level = more flooding)
- Edge-case testing (water level below min elevation yields zero flood)
- Flood percentage range validation (0-100% of domain)
- Water-level sensitivity verification

**Outputs Generated:**
- `flood_extent_40m.png`
- `flood_extent_50m.png`
- `flood_comparison_40m_50m.png`
- `flood_curve.png`
- `flood_percentages.csv`

## Repository Structure

```
Hydrological experiments/
|
|-- README.md                              (this file)
|
|-- Experiment 1.  Rainfall_Alert_Project/
|   |-- weather_monitor.py                 (main Streamlit app)
|   |-- sample_weather.json                (demo weather data)
|   |-- alert_log.txt                      (alert history)
|   |-- requirements.txt                   (dependencies)
|   |-- submission_checklist.md            (verification)
|   |-- AGENTS.md                          (AI agent config)
|   |-- prompt_log.md                      (AI interaction log)
|   |-- src/
|   |   |-- __init__.py
|   |   |-- api_client.py
|   |   |-- alert_manager.py
|   |   |-- dashboard.py
|   |   |-- forecast_engine.py
|   |   |-- utils.py
|   |-- tests/
|   |   |-- __init__.py
|   |   |-- test_api_client.py
|   |   |-- test_alert_manager.py
|   |   |-- test_dashboard.py
|   |   |-- test_forecast_engine.py
|   |-- Screenshots/
|       |-- dashboard_screenshot.png
|       |-- Heavy_Rainfall_Alert.png
|       |-- Historical_Rainfall.png
|       |-- Multi_City_Rainfall.png
|
|-- Experiment2_SCSCN_Runoff/
|   |-- scscn_runoff.py                    (SCS-CN implementation)
|   |-- test_scscn.py                      (unit tests)
|   |-- sensitivity_analysis.py            (parameter sweep)
|   |-- experiment2_SCSCN_Runoff.ipynb     (Jupyter Notebook)
|   |-- runoff_comparison.png              (runoff curves)
|   |-- rainfall_vs_runoff_comparison.png  (rainfall-runoff plot)
|   |-- submission_checklist.md            (verification)
|   |-- prompt_log.md                      (AI interaction log)
|   |-- README.md                          (experiment README)
|
|-- Experiment3_Reservoir_Optimization/
|   |-- reservoir_optimize.py              (optimization engine)
|   |-- optimal_schedule.csv               (optimal releases)
|   |-- validation_report.txt              (8 validation checks)
|   |-- tradeoff_analysis.png              (revenue vs. ecology)
|   |-- storage_trajectory.png             (storage over time)
|   |-- audit_summary.txt                  (cross-file audit)
|   |-- jagged_frontier_reflection.md      (frontier analysis)
|   |-- requirements.txt                   (dependencies)
|   |-- AGENTS.md                          (AI agent config)
|   |-- prompt_log.md                      (AI interaction log)
|   |-- README.md                          (experiment README)
|
|-- Experiment4_Flood_Inundation/
    |-- flood_inundation.py                (flood analysis engine)
    |-- generate_dem.py                    (DEM generator)
    |-- dem_data.npy                       (DEM elevation array)
    |-- flood_extent_40m.png               (flood map at 40 m)
    |-- flood_extent_50m.png               (flood map at 50 m)
    |-- flood_comparison_40m_50m.png       (side-by-side comparison)
    |-- flood_curve.png                    (flood area curve)
    |-- flood_percentages.csv              (tabulated percentages)
    |-- validation_report.txt              (8 physical checks)
    |-- requirements.txt                   (dependencies)
    |-- prompt_log.md                      (AI interaction log)
    |-- README.md                          (experiment README)
```

## How to Run the Projects

### Experiment 1: Rainfall Alert System

```bash
cd "Experiment 1.  Rainfall_Alert_Project"
streamlit run weather_monitor.py
python weather_monitor.py
python -m pytest tests/
```

### Experiment 2: SCS-CN Runoff

```bash
cd Experiment2_SCSCN_Runoff
python test_scscn.py
python sensitivity_analysis.py
```

### Experiment 3: Reservoir Optimization

```bash
cd Experiment3_Reservoir_Optimization
python reservoir_optimize.py
```

### Experiment 4: Flood Inundation

```bash
cd Experiment4_Flood_Inundation
python flood_inundation.py
python generate_dem.py
```

## Validation Summary

| Experiment | Validation Check | Status |
|---|---|---|
| Experiment 1 | 6 rainfall threshold boundary tests | PASS |
| Experiment 1 | Physical reasonableness checks | PASS |
| Experiment 1 | Timestamp verification | PASS |
| Experiment 1 | Alert deduplication | PASS |
| Experiment 2 | Q <= P invariant | PASS |
| Experiment 2 | P <= Ia gives Q = 0 | PASS |
| Experiment 2 | Higher CN gives higher runoff | PASS |
| Experiment 2 | Reference calculation P=50, CN=80 gives Q approximately 13.8 mm | PASS |
| Experiment 3 | Mass balance verification | PASS |
| Experiment 3 | Storage bounds validation | PASS |
| Experiment 3 | Ecological release validation | PASS |
| Experiment 3 | Revenue consistency validation | PASS |
| Experiment 4 | Monotonic flood increase | PASS |
| Experiment 4 | Water below minimum DEM gives 0% flooded | PASS |
| Experiment 4 | Water above maximum DEM gives 100% flooded | PASS |
| Experiment 4 | Flood percentage range is between 0% and 100% | PASS |

## AI-Assisted Development Reflection

This repository was developed with the assistance of OpenCode, an AI-powered coding assistant. The collaboration followed a structured workflow:

**AI Strengths:**
- Rapid generation of boilerplate code and project scaffolding
- Efficient implementation of standard algorithms and data-processing pipelines
- Consistent code structure and documentation formatting
- Quick iteration on visualization and dashboard components
- Automated test case generation for boundary conditions

**Human Responsibilities:**
- Problem formulation and experiment design
- Scientific validation of all outputs against physical principles
- Debugging and correcting errors introduced by AI-generated code
- Fine-tuning optimization parameters and constraints
- Cross-file consistency verification and auditing
- Final submission review and quality assurance

AI-generated code occasionally introduced subtle errors in boundary condition handling, constraint logic, and numerical precision that required human correction. Each experiment was manually validated for physical reasonableness, ensuring that outputs respect hydrological principles and engineering constraints. The experiments demonstrate a responsible and effective use of AI-assisted software engineering where the AI serves as an accelerator while the human retains full scientific oversight.

## Final Submission Note

All four experiments were validated before submission. Each experiment folder contains:

- Plots and visualizations (PNG format)
- Screenshots where applicable (Experiment 1)
- Jupyter Notebooks where applicable (Experiment 2)
- Log files and validation reports
- Prompt logs documenting AI interactions (`prompt_log.md`)
- Submission checklists (`submission_checklist.md`)

No API keys are hardcoded in the source code. All experiments are organized on GitHub for reproducibility, transparency, and ease of review.
