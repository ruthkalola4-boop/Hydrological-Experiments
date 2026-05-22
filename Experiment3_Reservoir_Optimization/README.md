# Experiment 3: Reservoir Dispatch Optimization

**AI-Augmented Software Engineering**  
*Developed by Ruth Ndiili Kalola — Student Number: 3125999092*

---

## Overview

This project solves a **7-day reservoir dispatch optimization problem** using numerical optimization (`scipy.optimize.minimize` with the SLSQP algorithm). The goal is to maximize hydropower revenue from a reservoir while respecting ecological flow constraints and physical storage limits.

### Problem Statement

Given a 7-day inflow forecast and time-varying electricity prices, determine the optimal daily release schedule that:

1. **Maximizes** total hydropower revenue
2. **Maintains** minimum ecological flow of 10 m³/s downstream
3. **Respects** storage bounds (100,000 – 1,000,000 m³)
4. **Satisfies** mass balance (continuity equation)

### Reservoir Parameters

| Parameter | Value |
|-----------|-------|
| Initial Storage | 500,000 m³ |
| Minimum Storage | 100,000 m³ |
| Maximum Storage | 1,000,000 m³ |
| Ecological Release | 10 m³/s |
| Max Release | 100 m³/s |

### Inflow & Price Forecast

| Day | Inflow (m³/s) | Price ($/kWh) |
|-----|---------------|---------------|
| 1 | 15 | 0.08 |
| 2 | 12 | 0.08 |
| 3 | 10 | 0.08 |
| 4 | 8 | 0.08 |
| 5 | 12 | 0.10 |
| 6 | 15 | 0.12 |
| 7 | 18 | 0.10 |

---

## Mathematical Formulation

### Decision Variables

\[
R_t \quad t = 1, \dots, 7
\]

Daily release rate (m³/s) on day \(t\). All subsequent quantities are derived from \(R_t\) via the storage balance and hydropower equations.

### Objective Function

Maximize total revenue over the 7-day horizon:

\[
\max_{R_t} \; \sum_{t=1}^{7} \; p_t \cdot \frac{\eta \, \rho \, g \, H_t \, R_t}{1000} \cdot 24
\]

where:
- \(p_t\) = electricity price on day \(t\) (\$/kWh)
- \(\eta = 0.85\) = turbine-generator efficiency
- \(\rho = 1000\) kg/m³ = water density
- \(g = 9.81\) m/s² = gravitational acceleration
- \(H_t\) = hydraulic head (m), linearly interpolated from storage:
  \[
  H_t = H_{\min} + \frac{S_t - S_{\min}}{S_{\max} - S_{\min}} (H_{\max} - H_{\min})
  \]
  with \(H_{\min} = 20\) m, \(H_{\max} = 50\) m.

### Storage Balance (Mass Balance)

\[
S_{t+1} = S_t + (I_t - R_t) \cdot \Delta t, \qquad t = 0, \dots, 6
\]

- \(S_0 = 500{,}000\) m³ = initial storage
- \(I_t\) = inflow on day \(t\) (m³/s)
- \(\Delta t = 86{,}400\) s = seconds per day
- \(S_t\) = storage at the **start** of day \(t\)

### Release Constraints

\[
Q_{\text{eco}} \le R_t \le Q_{\max}, \qquad t = 1, \dots, 7
\]

- \(Q_{\text{eco}} = 10\) m³/s = minimum ecological release
- \(Q_{\max} = 100\) m³/s = maximum release capacity

### Storage Constraints

\[
S_{\min} \le S_t \le S_{\max}, \qquad t = 1, \dots, 7
\]

- \(S_{\min} = 100{,}000\) m³ = minimum storage (conservation pool)
- \(S_{\max} = 1{,}000{,}000\) m³ = maximum storage (flood control limit)

A 10 m³ numerical buffer is applied to the lower bound during optimization to aid SLSQP convergence; the validation report checks against the true \(S_{\min}\).

### Summary of the Complete Model

\[
\begin{aligned}
\max_{R_t} & \sum_{t=1}^{7} p_t \, \frac{\eta \rho g H_t R_t}{1000} \cdot 24 \\[4pt]
\text{s.t.} \quad & S_{t+1} = S_t + (I_t - R_t) \cdot 86400, \quad t = 0, \dots, 6 \\[4pt]
& Q_{\text{eco}} \le R_t \le Q_{\max}, \quad t = 1, \dots, 7 \\[4pt]
& S_{\min} \le S_t \le S_{\max}, \quad t = 1, \dots, 7 \\[4pt]
& S_0 = 500{,}000
\end{aligned}
\]

The problem is solved with `scipy.optimize.minimize` using the **SLSQP** (Sequential Least Squares Programming) method, which handles the nonlinear objective (via head-storage coupling) and the inequality constraints.

---

## Installation

### Prerequisites

- Python 3.12 or later (tested on 3.12.0)
- pip package manager

### Setup

```bash
# Clone or navigate to the project directory
cd Experiment3_Reservoir_Optimization

# (Recommended) Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate      # Windows
# source .venv/bin/activate # macOS / Linux

# Install exact pinned dependencies
pip install -r requirements.txt
```

### Dependencies

All package versions are **exactly pinned** in `requirements.txt` for full reproducibility.

| Package | Version | Purpose |
|---------|---------|---------|
| **NumPy** | 1.26.4 | Numerical array operations |
| **SciPy** | 1.11.4 | SLSQP optimization solver |
| **Pandas** | 2.2.2 | Data export and console table formatting |
| **Matplotlib** | 3.8.4 | Pareto tradeoff and storage trajectory plots |

The pinned versions ensure reproducible dependency resolution across installations.

---

## Usage

Run the main script from the project directory:

```bash
python reservoir_optimize.py
```

The script will:
1. Solve the optimization problem
2. Validate the solution against all constraints
3. Export results to the output files
4. Display a summary in the console

---

## Generated Outputs

> **Note on expected revenue:** The experiment guide mentions a sample revenue of approximately $45,000. This is only a reference value, not a required target. Actual revenue depends on the optimization approach and parameter decisions. This project achieves $83,804.48 because the optimizer stores water during low-price days (1–4, $0.08/kWh), maintaining high reservoir storage and thus high hydraulic head. Higher head combined with high-price periods on days 6 ($0.12/kWh) and 7 ($0.10/kWh) produces greater hydropower output. All constraints (storage bounds, ecological release, mass balance) remain satisfied, confirming that the higher revenue is valid.

| File | Description |
|------|-------------|
| `optimal_schedule.csv` | Daily release schedule with inflows, storage, power, and revenue |
| `validation_report.txt` | Detailed constraint & revenue verification report |
| `tradeoff_analysis.png` | Pareto tradeoff plot (revenue vs. ecological constraint) + release schedule |
| `storage_trajectory.png` | Reservoir storage trajectory over 7 days with min/max limits |
| `prompt_log.md` | AI collaboration log documenting prompts, debugging, and reflections |
| `requirements.txt` | Python library dependencies |

### optimal_schedule.csv

Contains 7 days of results with columns: Day, Inflow, Release, Storage Start, Storage End, Head, Power, Energy, Price, Revenue.

### validation_report.txt

Comprehensive 6-section validation report:

| Section | Content |
|---------|---------|
| **1. Validation Summary** | Quick overview table: PASS/FAIL for storage, eco flow, max release, mass balance, revenue |
| **2. Storage Constraint Verification** | Day-by-day table: inflows, releases, storage levels, status, margin to nearest bound |
| **3. Ecological Release Verification** | Day-by-day table: release vs. minimum requirement, shortfall, YES/NO compliance column |
| **4. Mass Balance Verification** | Continuity equation check: initial storage, total inflow/release volumes, expected vs. computed final storage |
| **5. Revenue Verification** | Day-by-day breakdown: head, power, energy, price, revenue per day with grand total comparison |
| **6. Final Feasibility Conclusion** | Overall verdict with tolerances, max deviations, and detailed check results |

Key metrics reported:
- Maximum storage deviation (m³) from limits
- Maximum ecological shortfall (m³/s)
- Mass balance error (m³)
- Revenue consistency error ($)
- Numerical tolerances for all checks

### tradeoff_analysis.png

Two-panel figure:
- **Left panel:** Pareto frontier showing how total revenue decreases as the minimum ecological release constraint tightens. Feasible solutions are plotted with a connected blue line and circular markers. The red shaded region marks infeasible ecological values where no release schedule can satisfy all constraints simultaneously. The feasible region is limited (qe ≈ 2–12 m³/s) because higher ecological constraints require releases that exceed available inflow during the drought period (days 3–4, inflows 10 and 8 m³/s), causing storage to drop below the minimum. An annotation explains this drought-driven limitation.
- **Right panel:** Optimal release schedule with inflows, constraints, and key metrics annotated

### storage_trajectory.png

Reservoir storage over the 7-day horizon with S_min and S_max bounds. Shows that storage stays within limits at all times.

---

## Output Verification

Before submission, verify all generated files manually:

| File | Verification Step |
|------|------------------|
| `optimal_schedule.csv` | Open in spreadsheet viewer; confirm 7 rows x 10 columns |
| `validation_report.txt` | Read "OVERALL: PASS" on line 7; confirm 0 violations |
| `tradeoff_analysis.png` | Open locally to confirm two panels, axis labels, legend, and grid are readable |
| `storage_trajectory.png` | Open locally to confirm storage trajectory, min/max bounds, and the final-storage annotation are clearly visible |

**Note:** PNG files should be opened in a local image viewer before submission. Chat previews or browser-based rendering may introduce artifacts (scaling, color shifts, garbled text) that do not reflect the actual file quality. Both PNG files have been verified to pass structural validation (valid PNG header, correct chunk structure, full decode via PIL) and contain correctly formatted plots with proper axis labels, legends, and units.

---

## Project Structure

```
Experiment3_Reservoir_Optimization/
├── reservoir_optimize.py      # Main optimization script
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── prompt_log.md              # AI collaboration documentation
├── optimal_schedule.csv       # Generated: optimal daily schedule
├── validation_report.txt      # Generated: constraint validation
├── tradeoff_analysis.png      # Generated: Pareto tradeoff plot
└── storage_trajectory.png     # Generated: storage trajectory plot
```

---

## Final Submission Checklist

The following 11 files constitute the complete project deliverable:

| File | Purpose |
|------|---------|
| `reservoir_optimize.py` | Main optimization script — model, solver, validation, export, and plotting functions |
| `optimal_schedule.csv` | Generated 7-day optimal release schedule with storage, revenue, and head columns |
| `validation_report.txt` | Generated 7-section constraint verification with per-day margin tracking |
| `tradeoff_analysis.png` | Generated Pareto frontier (11 feasible points) with infeasible region annotation |
| `storage_trajectory.png` | Generated storage path over 7 days with S_min/S_max bounds |
| `prompt_log.md` | AI collaboration log documenting all prompts, outputs, and 8 identified AI mistakes |
| `README.md` | Project documentation (this file) — problem description, formulation, usage |
| `requirements.txt` | Pinned reproducible Python dependencies (4 packages) |
| `audit_summary.txt` | Final cross-file audit verifying revenue, storage, and mass balance consistency |
| `AGENTS.md` | AI collaboration protocol — coding rules, prohibitions, verification protocol |
| `jagged_frontier_reflection.md` | AI failure analysis with 8 lessons learned for future optimization projects |

---

## Author

**Ruth Ndiili Kalola**  
Student Number: 3125999092  
AI-Augmented Software Engineering — Experiment 3
