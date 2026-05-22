# Specialized Experiment 2: SCS-CN Runoff Calculation

## Objective
Implement the Soil Conservation Service Curve Number (SCS-CN) method to estimate direct runoff from rainfall depth, validate the implementation against physical boundary conditions, perform sensitivity analysis, and create runoff visualisations.

## Files

| File | Description |
|------|-------------|
| `experiment2_SCSCN_Runoff.ipynb` | Main Jupyter Notebook containing the full scientific workflow, explanations, visualizations, and validation process |
| `scscn_runoff.py` | Core SCS-CN function `calculate_runoff(P, CN)` |
| `test_scscn.py` | Boundary-condition and scientific-invariant tests |
| `sensitivity_analysis.py` | Sensitivity sweep of CN vs runoff with plot output |
| `runoff_comparison.png` | Line plot of CN vs runoff (generated) |
| `rainfall_vs_runoff_comparison.png` | Comparison plot of rainfall vs runoff for different CN values |
| `prompt_log.md` | AI prompt log, corrections, and validation record |
| `README.md` | This file |

## SCS-CN Formula

```
S  = (25400 / CN) − 254       [potential maximum retention, mm]
Ia = 0.2 × S                  [initial abstraction, mm]
If P ≤ Ia  →  Q = 0
Otherwise  →  Q = (P − Ia)² / (P − Ia + S)
```

## How to Run

```bash
# 1. Run the core module (standalone test)
python scscn_runoff.py

# 2. Run all boundary-condition tests
python test_scscn.py

# 3. Run sensitivity analysis
# Generates:
# - runoff_comparison.png
# - rainfall_vs_runoff_comparison.png
python sensitivity_analysis.py
```

## Reference Result

```
P = 50 mm,  CN = 80   →   Q ≈ 13.8 mm
```

Manual check:  
S = (25400 / 80) − 254 = 63.5 mm  
Ia = 0.2 × 63.5 = 12.7 mm  
Q = (50 − 12.7)² / (50 − 12.7 + 63.5) ≈ **13.78 mm**

## Validation Rules

| Rule | Description |
|------|-------------|
| CN > 0 | Curve number must be positive |
| P ≥ 0 | Rainfall depth must be non-negative |
| P > Ia | Runoff only occurs after initial abstraction is satisfied |
| Q ≤ P | Runoff can never exceed rainfall (conservation of mass) |
| Monotonicity | Higher CN → higher runoff for the same rainfall |

## Scientific Conclusion

The SCS-CN method provides a simple, physically plausible estimate of direct runoff. Runoff increases non-linearly with the curve number: as CN approaches 100 (fully impervious), nearly all rainfall becomes runoff; as CN decreases (pervious, high-infiltration surfaces), runoff approaches zero. The implementation satisfies all physical boundary conditions and conservation constraints.
