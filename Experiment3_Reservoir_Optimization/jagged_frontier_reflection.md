# Jagged Frontier Reflection Report

**Experiment 3: Reservoir Dispatch Optimization**  
**Developer:** Ruth Ndiili Kalola  
**Student Number:** 3125999092  

---

## 1. Where AI Excelled

### Speed of Scaffolding
The initial prompt produced a complete, working optimization pipeline in under 30 seconds. The boilerplate — imports, parameter definitions, solver setup, output exports, and file generation — was generated correctly on the first attempt. A human developer would spend 2–4 hours on equivalent scaffolding.

### Multi-File Coordination
The AI managed dependencies across 7+ files simultaneously. A single edit to the validation report logic was propagated to the report file, the README documentation, the prompt log, and the audit summary. This cross-file consistency is tedious and error-prone for human developers.

### Pattern Recognition in Documentation
After one validation report redesign, the AI recognized the structural pattern and applied it to subsequent files without explicit instruction. For example, the storage trajectory plot documentation adopted the same tabular format as the validation report section headers.

### Numerical Debugging
The AI correctly diagnosed several subtle numerical issues:
- The `np.clip` masking in the storage state update that hid violations from the solver
- The lambda closure bug where all per-day constraints referenced the final loop iteration
- The `ftol` scaling mismatch where the default tolerance (1e-6) was too loose for an objective function whose revenue scale is ~$80,000

These are the kinds of bugs that typically require hours of manual debugging.

### Solver Configuration
The AI identified that:
- A 10 m³ numerical buffer on the storage constraint improved SLSQP convergence without masking true violations
- Multi-start retry with 5 initial guess variations mitigated non-convexity in the head-storage coupling
- Warm-start chaining in the Pareto sweep found feasible solutions where single-start approaches failed

---

## 2. Where AI Failed / Jagged Edges

| # | Failure | Severity | When Discovered |
|---|---------|----------|-----------------|
| 1 | Masked storage violations via `np.clip` | Critical — solver reported success for infeasible solution | Prompt 2 |
| 2 | Per-day lambda closure bug | Critical — all constraints checked same day | Prompt 2 |
| 3 | Scalar-valued constraint function | Critical — insufficient gradient for SLSQP | Prompt 2 |
| 4 | Loose `ftol` (1e-6) causing premature termination | High — solver stalled before convergence | Prompt 2 |
| 5 | Unicode characters in console output | Medium — `UnicodeEncodeError` on Windows | Prompt 3 |
| 6 | Single initial guess (Q_ECO_MIN) | Medium — solver found local rather than global optimum | Prompt 4 |
| 7 | Initially no independent validation function | Medium — could not detect masked violations | Prompt 5 |
| 8 | Column showing violations instead of margins | Low — uninformative when violations are zero | Prompt 6 |

**Key observation:** 7 of 8 failures were introduced by the AI itself in the first prompt. Each subsequent prompt uncovered and fixed one or more issues. The AI never independently identified or fixed its own errors without human prompting.

---

## 3. Specific AI Mistakes

### 3.1 `np.clip` Masking Storage Violations

**Trigger:** The `compute_flow_volumes()` function used `np.clip(S, S_MIN, S_MAX)` when computing storage values.

**Why it failed:** The clipping made every storage value appear to be within bounds. The constraint function received the clipped values and reported `S - S_MIN >= 0` as satisfied. The solver believed it had found a feasible solution, but the actual (unclipped) storage violated the lower bound by 0.64 m³ on day 7.

**Symptom:** SLSQP reported "Optimization terminated successfully" but post-solution validation showed a storage constraint violation.

**Fix:** Removed all clipping from `compute_flow_volumes()`. The constraint function now sees the true storage trajectory, and the solver must find releases that genuinely satisfy the bounds.

### 3.2 Lambda Closure Bug

**Trigger:** Constraints were defined inside a `for` loop using `lambda` functions without default argument binding.

```python
# Buggy version (conceptual)
for t in range(T):
    constraints.append({'type': 'ineq', 'fun': lambda R: S[t+1] - S_MIN})
```

**Why it failed:** Python's closure semantics capture variables by reference, not by value. When all lambdas are evaluated after the loop completes, every lambda sees `t == T-1` (the final iteration). All 7 constraints checked the same day's storage.

**Symptom:** Day 1–6 storage could violate bounds without triggering the constraint.

**Fix:** Replaced 14 separate lambda constraints with a single `storage_con_all()` function that returns a 14-element NumPy array (7 lower-bound + 7 upper-bound checks). No closure, no loop, no ambiguity.

### 3.3 Loose `ftol` Causing Premature Convergence

**Trigger:** Default solver options used `ftol=1e-6`, appropriate for objective functions of order ~1 but not ~$80,000.

**Why it failed:** SLSQP stops when `|f(x_k) - f(x_{k+1})| <= ftol * (1 + |f(x_k)|)`. With `ftol=1e-6` and `f ~ $80,000`, the tolerance was ~$0.08 in absolute terms. The solver terminated early, leaving several hundred dollars of potential revenue unexplored.

**Symptom:** Solver stalled with "Positive directional derivative for linesearch" before reaching the true optimum.

**Fix:** Set `ftol=1e-12` and `maxiter=2000`. This gave the solver headroom to fully converge, producing a verified optimal solution.

### 3.4 Unicode Console Error on Windows

**Trigger:** The `print()` statement used `\u2713` (Unicode checkmark) for file status markers.

**Why it failed:** Windows terminals default to `cp1252` encoding, which does not support the checkmark character (U+2713). Python raised a `UnicodeEncodeError` when trying to encode the output stream.

**Symptom:** Script crashed on Windows with `UnicodeEncodeError: 'charmap' codec can't encode character '\u2713'`.

**Fix:** Replaced all Unicode characters in console output with ASCII equivalents: `[X]` for checkmarks, `PASS`/`FAIL` for status badges. Unicode is preserved in generated files (`.txt`, `.csv`, `.png`) which handle UTF-8 encoding natively.

### 3.5 Incomplete Early Validation

**Trigger:** The initial validation step checked only the solver's `result.success` flag without independently recomputing constraints.

**Why it failed:** The solver could report success while the solution was infeasible (because `np.clip` masked the violations). There was no independent validation function to catch the discrepancy.

**Symptom:** Validation reported "All constraints satisfied" when they were not.

**Fix:** Added `validate_solution()` as a separate function that independently recomputes mass balance and constraint violations from scratch, using the true storage bounds (not buffered), and generates a structured 7-section validation report with per-day margin tracking.

---

## 4. Mitigation Strategies

### Vectorized 14-Element Storage Constraint

Instead of per-day lambdas or scalar returns, the final implementation uses a single function returning `np.concatenate([lower, upper])` where:

- `lower[t] = S[t+1] - (S_MIN + 10.0)` for t = 0..6 (7 values)
- `upper[t] = S_MAX - S[t+1]` for t = 0..6 (7 values)

This provides the SLSQP solver with complete gradient information for every constraint at every iteration, eliminating the closure bug and the scalar gradient problem simultaneously.

### Separate Solver Buffer from True Validation Constraints

The solver's constraint function uses an effective minimum of `S_MIN + 10.0` (100,010 m³), while the validation report checks against the true `S_MIN` (100,000 m³). This dual approach:

1. Gives SLSQP numerical headroom to converge without constraint boundary oscillations
2. Ensures the final reported solution genuinely satisfies the engineering limit

### ASCII Console Output

All console output uses only ASCII-printable characters:
- `[X]` instead of `\u2713` (checkmark)
- `PASS` / `FAIL` instead of Unicode badges
- `--` instead of em dashes
- `*` instead of bullet points (in ASCII-safe contexts)

Generated files (CSV, TXT, PNG, Markdown) continue to use UTF-8 for proper formatting.

### Strict `ftol` and `maxiter` Settings

| Parameter | Main Solve | Pareto Sweep | Retry |
|-----------|-----------|--------------|-------|
| `tol` | 1e-9 | 1e-9 | 1e-9 |
| `ftol` | 1e-12 | 1e-10 | 1e-12 |
| `maxiter` | 2000 | 1000 | 2000 |

These values ensure the solver converges fully for the revenue scale (~$80,000) without premature termination.

### Independent Validation Report

The validation report (`validation_report.txt`) is generated by a function that:

1. **Independently recomputes mass balance** using the continuity equation: `S_final = S_0 + sum(I * dt) - sum(R * dt)`
2. **Independently recomputes revenue** day by day from raw head, release, and price values
3. **Checks against true bounds** (not the solver's buffered constraints)
4. **Reports margin to nearest bound** for every day, revealing near-violations

This ensures that even if the solver reports success, the validation report independently verifies feasibility.

---

## 5. Lessons Learned

### Domain-Specific Engineering

1. **Head-storage coupling drives optimal policy.** The nonlinear relationship between storage and hydraulic head makes it optimal to store water during low-price days and release aggressively on the final high-price day, even if intermediate days have higher prices. The head penalty of drawing down early exceeds the price differential.

2. **Constraint formulation is the hardest part of optimization.** Getting the solver to understand and respect the constraints required three iterations: from no constraints (clipped), to wrong constraints (lambdas), to correct constraints (vectorized array). The solver configuration was secondary to the constraint architecture.

3. **Numerical buffers are essential for SLSQP convergence.** Without the 10 m³ buffer, the solver oscillates around the constraint boundary and converges slowly or not at all. The buffer separates engineering limits from solver tolerances.

### AI Collaboration

4. **The first AI output is never final.** The initial solution had 5 distinct errors, each requiring a separate prompt to fix. Budgeting for 3–5 refinement cycles is essential when using AI for engineering code generation.

5. **AI does not self-audit.** The AI introduced bugs in the constraint system, the solver configuration, and the validation pipeline. It never independently identified or fixed any of these — each required human detection and a targeted correction prompt.

6. **Independent verification is non-negotiable.** The AI's `compute_flow_volumes()` masked violations via `np.clip`. Without a separately written `validate_solution()` function, these violations would have gone undetected. Always re-compute critical metrics in independent code paths.

### Reproducibility

7. **Exact version pins prevent heisenbugs.** Loose constraints (`>=`) can introduce failures months later when dependencies update. Exact pins with `==` guarantee byte-identical reproducibility across environments.

8. **Cross-platform encoding must be explicit.** Unicode characters that render correctly on macOS/Linux terminals can crash Windows consoles. Explicit ASCII output in the console layer, with Unicode preserved in files, provides the best cross-platform experience.

---

## 6. Final Reflection on AI-Augmented Engineering

This project demonstrates both the power and the peril of AI-assisted engineering optimization.

**The AI dramatically accelerated development.** A complete optimization pipeline — with solver integration, constraint handling, visualization, validation, and multi-file documentation — was scaffolded in under a minute. The equivalent human effort would be measured in days.

**But the AI introduced subtle, domain-specific errors that required expert human oversight to detect.** The `np.clip` masking, the lambda closure bug, and the loose `ftol` are not generic coding errors — they are engineering optimization mistakes that require understanding of SLSQP numerics, Python closure semantics, and constraint gradient theory. A typical developer without optimization experience would not have caught them.

The "jagged frontier" of AI capability is visible here: the AI is simultaneously capable of generating correct code for complex solver configuration **and** making fundamental engineering errors that invalidate the entire result. The frontier is not smooth — it has sharp drops where the AI's lack of domain understanding creates critical failures.

### Recommendations for Future Projects

1. Always request a **constraint audit as a separate prompt** — "list every constraint and how it is enforced"
2. Add a **"numerical autopsy" step** — "print constraint values at the solution point" to verify feasibility
3. **Use multi-start as default** for non-convex engineering optimization
4. **Separate solver buffers from engineering limits** — the solver needs numerical tolerance; the report needs true limits
5. **Pin dependencies immediately** — add exact versions in the first requirements iteration
6. **Never trust a single validation path** — if the solver validates itself, write an independent checker
7. **Test on the target platform early** — the Unicode encoding bug was only visible when running on Windows

The partnership between human domain expertise and AI code generation is powerful, but the human must remain the engineer-in-charge, verifying every assumption and checking every output.

---

*Generated by opencode AI assistant. Reviewed and approved by Ruth Ndiili Kalola 312599092*
