# Prompt Log — SCS-CN Runoff Experiment

## AI Prompts Used

| # | Prompt | Purpose |
|---|--------|---------|
| 1 | "Create `scscn_runoff.py` implementing the SCS-CN `calculate_runoff(P, CN)` function with S, Ia, and Q formulas, boundary checks, type hints, docstring, and a main block testing P=50, CN=80." | Core formula implementation |
| 2 | "Create `test_scscn.py` testing boundary conditions: P=0, P<Ia, P=Ia, P=50/CN=80 reference, CN=100, Q<=P invariant, and monotonicity of CN." | Boundary-condition tests |
| 3 | "Create `sensitivity_analysis.py` fixing P=50 mm, sweeping CN=[60,70,80,90,95,100], building a pandas DataFrame, printing the table, and saving a line plot as `runoff_comparison.png`." | Sensitivity analysis |
| 4 | "Create `prompt_log.md` documenting AI prompts, corrections, validations, boundary testing, scientific verification, Q<=P check, and monotonicity check." | Process documentation |
| 5 | "Create `README.md` describing the experiment, files, formula, usage, reference result, validation rules, and scientific conclusion." | User-facing documentation |

## Corrections Made

- Changed `matplotlib` backend to `Agg` in `sensitivity_analysis.py` to avoid interactive display issues in headless / script environments.
- Applied `min(Q, P)` in `calculate_runoff()` to enforce the physical constraint that runoff cannot exceed rainfall.
- Fixed CN <= 0 guard to return `0.0` early (avoids division by zero in `S = 25400 / CN`).

## Validation Steps

1. **Boundary testing** — `test_scscn.py` verifies:
   - Zero rainfall → zero runoff.
   - Rainfall below initial abstraction → zero runoff.
   - Rainfall exactly at initial abstraction → zero runoff.
   - Known reference: P = 50 mm, CN = 80 → Q ≈ 13.8 mm.
   - High curve number (CN = 100) → positive runoff.

2. **Scientific verification**:
   - **Q ≤ P invariant** — Tested across every combination of P ∈ {0, 1, 10, 50, 100, 200} and CN ∈ {1, 30, 50, 70, 80, 90, 100}. All pass.
   - **Monotonicity** — Higher CN always produces greater or equal runoff for a fixed P. Verified for P = 50 mm across the CN sweep.
   - **Formula correctness** — The SCS-CN equations are implemented exactly as specified:
     - S = (25400 / CN) − 254
     - Ia = 0.2 × S
     - Q = (P − Ia)² / (P − Ia + S)

3. **Reference result confirmation**:
   - P = 50 mm, CN = 80 → S = 63.5 mm, Ia = 12.7 mm → Q = (50 − 12.7)² / (50 − 12.7 + 63.5) ≈ 13.78 mm. Output matches expected ≈13.8 mm.

## Mistakes and Corrections

| # | Error | Symptom | Fix |
|---|---|---|---|
| 1 | Missing Q ≤ P enforcement | Runoff could exceed rainfall | Added min(Q, P) validation |
| 2 | matplotlib interactive backend issue | Plot generation problems in headless environments | Set matplotlib.use("Agg") |
| 3 | Missing CN ≤ 0 guard | Potential division by zero | Added early return 0.0 |
| 4 | Missing rainfall vs runoff comparison plot | Partial sensitivity visualization coverage | Added rainfall_vs_runoff_comparison.png |

All AI-generated outputs were scientifically validated using hydrological constraints and physical reasoning to ensure the correctness and reliability of the final implementation.

## Final Verification Before Submission

### 1. Files Checked

| File | Status |
|------|--------|
| `experiment2_SCSCN_Runoff.ipynb` | Present, JSON valid, 29 cells |
| `scscn_runoff.py` | Present, implements `calculate_runoff(P, CN)` |
| `test_scscn.py` | Present, 7 boundary-condition tests |
| `sensitivity_analysis.py` | Present, sensitivity sweep + plot generation |
| `runoff_comparison.png` | Present, 50,890 bytes, valid image |
| `rainfall_vs_runoff_comparison.png` | Present, 112,076 bytes, valid image |
| `prompt_log.md` | Present, AI documentation complete |
| `README.md` | Present, all sections complete |

### 2. Tests Run

All 7 pytest tests in `test_scscn.py` passed:
- `test_no_rainfall`
- `test_rainfall_below_initial_abstraction`
- `test_rainfall_equals_initial_abstraction`
- `test_known_reference`
- `test_high_cn`
- `test_runoff_never_exceeds_rainfall`
- `test_higher_cn_gives_higher_runoff`

### 3. PNG Files Verified

Both plot files were opened with PIL and validated:
- `runoff_comparison.png` — 1200×750 px, RGBA, non-white plot content confirmed.
- `rainfall_vs_runoff_comparison.png` — 1350×900 px, RGBA, multiple line series confirmed.

### 4. Boundary Conditions Confirmed

| Condition | Result |
|-----------|--------|
| P = 0 → Q = 0 | Passed |
| P < Ia → Q = 0 | Passed |
| P = Ia → Q = 0 | Passed |
| P = 50, CN = 80 → Q ≈ 13.8 mm | Passed (13.80 mm) |
| CN = 100 → maximum runoff | Passed (Q = P) |

### 5. Physical Constraints Confirmed

- **Q = 0 when rainfall is below initial abstraction** — Verified via `test_rainfall_below_initial_abstraction` and `test_rainfall_equals_initial_abstraction`.
- **Q never exceeds rainfall** — Verified via `test_runoff_never_exceeds_rainfall` (42 (P, CN) combinations) and `min(Q, P)` enforcement in `calculate_runoff`.
- **Higher CN produces higher runoff** — Verified via `test_higher_cn_gives_higher_runoff` for CN ∈ {60, 70, 80, 90, 95, 100} at P = 50 mm.

### 6. Errors Found and Fixed

| Error | Fix |
|-------|-----|
| Runoff could exceed rainfall | Added `min(Q, P)` to `calculate_runoff()` |
| `matplotlib` interactive backend failure in scripts | Set `matplotlib.use("Agg")` in `sensitivity_analysis.py` |
| Division by zero when CN ≤ 0 | Added early return `0.0` guard |
| Missing multi-CN comparison plot | Added `plot_rainfall_vs_runoff()` and `rainfall_vs_runoff_comparison.png` |

### 7. Final Submission Readiness

The SCS-CN Runoff Calculation project has been fully verified. All validation rules pass, all test cases succeed, both plots are valid and correctly rendered, and all source files are structurally sound. The implementation satisfies all hydrological constraints and is ready for postgraduate submission.
