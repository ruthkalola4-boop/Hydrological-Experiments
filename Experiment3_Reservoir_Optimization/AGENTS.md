# AGENTS.md — AI Collaboration Protocol

## Project Context

**Experiment 3: Reservoir Dispatch Optimization** — A 7-day hydropower scheduling problem that maximizes revenue using `scipy.optimize.minimize` with the SLSQP method. The reservoir (S0=500,000 m³) must satisfy ecological release (≥10 m³/s), storage bounds (100,000–1,000,000 m³), and mass balance under time-varying inflows and electricity prices.

## AI Role During Development

The AI assistant (opencode) acts as a co-developer responsible for:
- Generating and modifying project source code and documentation
- Debugging constraint formulation and solver convergence issues
- Producing all 9 project output files in a reproducible manner
- Running validation and audit checks after every code change
- Ensuring cross-platform compatibility (ASCII-only console output)

## Coding Rules

### Constraint Formulation
- **Never clip storage inside `compute_flow_volumes()`** — masking storage violates the solver's constraint perception.
- **Return a full array of constraint values** — scalar returns or per-day lambdas lose gradient information.
- **Use a single vectorized constraint function** (`storage_con_all`) returning 2×T values (lower + upper bounds).
- **Add a numerical buffer** (≥10 m³) to the lower storage bound to give SLSQP convergence headroom; the validation report checks against the true limit.

### Solver Configuration
- Use `method='SLSQP'` with `tol=1e-9` and `ftol=1e-12`.
- Always apply multi-start retry (≥5 initial guess variations) to mitigate non-convexity.
- Set `bounds` explicitly; do not rely on clipping in the objective function.

### Console Output
- **Never use Unicode characters** (em dashes, checkmarks, bullets) in console output — use ASCII equivalents (`--`, `[X]`, `*`).
- Use `pandas.DataFrame.to_string()` for aligned console tables.

### Initial Guesses
- Start from `mean(INFLOW)` scaled by [1.0, 0.8, 1.2, 1.5, 0.6].
- For Pareto sweeps, warm-start from the previous feasible solution.

## Prohibitions

| # | Prohibited Practice | Why |
|---|-------------------|-----|
| 1 | Clipping storage inside `compute_flow_volumes()` | Masks constraint violations from solver |
| 2 | Per-day lambda constraints with loop variables | Closure bug: all lambdas reference final iteration |
| 3 | Unicode characters in `print()` statements | `UnicodeEncodeError` on Windows cp1252 terminals |
| 4 | Scalar-valued constraint functions | Insufficient gradient information for SLSQP |
| 5 | Default `ftol` (1e-6) without problem-specific tuning | Premature termination on ~$80K revenue scale |
| 6 | Loose version pins (`>=`) in `requirements.txt` | Heisenbugs from dependency drift |
| 7 | Adding fake/infeasible Pareto frontier points | Plot must reflect only validated feasible solutions |

## Verification Protocol

After every code change that affects optimization logic or output files:

1. **Run the script** — `python reservoir_optimize.py`
2. **Check exit status** — must be 0 with "Optimization terminated successfully"
3. **Check constraint violations** — `validate_solution()` must return 0 violations
4. **Regenerate all outputs** — CSV, validation report, both PNG plots, audit summary
5. **Cross-file audit** — verify revenue, storage, releases, mass balance error match across all files
6. **Package consistency** — `pip list` must match `requirements.txt`

### Validation Layers
1. **Inline** — SLSQP `result.success` and constraint evaluation at solution point
2. **Post-solution** — Independent mass balance and revenue recalculation
3. **Report audit** — 7-section validation report with per-day margin tracking

## Required Output Files

After every successful run, the following files must be present and up to date:

| File | Description | Auto-generated |
|------|-------------|:---:|
| `reservoir_optimize.py` | Main optimization script | Source |
| `optimal_schedule.csv` | 7-day release schedule (10 columns) | Yes |
| `validation_report.txt` | 7-section constraint verification | Yes |
| `tradeoff_analysis.png` | Pareto frontier + release schedule (2 panels) | Yes |
| `storage_trajectory.png` | Storage path with min/max limits | Yes |
| `README.md` | Project documentation | Source |
| `prompt_log.md` | AI collaboration log | Source |
| `AGENTS.md` | AI collaboration protocol | Source |
| `requirements.txt` | Pinned dependencies | Source |
| `audit_summary.txt` | Final cross-file audit report | Yes |

## Cross-File Consistency Checks

| Value | Source of Truth | Verified Against |
|-------|----------------|-----------------|
| Total revenue | Validation report ($83,804.48) | CSV sum, audit summary, prompt_log |
| Final storage | Validation report (100,031.5 m³) | CSV, audit summary, prompt_log |
| Release schedule | CSV / Validation report | Cross-check 7 daily values |
| Package versions | `requirements.txt` | README, audit summary |
| Mass balance error | Validation report (1.164153e-10 m³) | Audit summary |
| Constraint violations | Validation report (0) | Audit summary |
