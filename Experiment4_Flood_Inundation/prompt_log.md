# Prompt Log – AI Collaboration Documentation

## Experiment Title
**Experiment 4: Flood Inundation Analysis (DEM-Based)**

## Main Aim
To develop and validate a DEM-based flood inundation analysis system using
Python and AI-assisted software engineering.

## AI Tool Used
**OpenCode** – an AI coding assistant that operates via a CLI chat interface
and can read, write, and execute code in the user's workspace.

---

## Prompt 1: Initial Full Project Generation

**Purpose:** Generate the complete starter project in a single request, including
all source code, documentation, and configuration files.

**Action taken:**
- Requested OpenCode to create all required files for Experiment 4:
  `flood_inundation.py`, `requirements.txt`, `README.md`, and `prompt_log.md`.
- The AI generated the full `flood_inundation.py` with six functions
  (`load_dem`, `calculate_flood`, `visualize_flood`, `simulate_rising_water`,
  `validate_results`, `main`), a synthetic DEM generator, flood logic,
  validation checks, and visualisation code.
- The AI also created `requirements.txt`, `README.md`, and this prompt log.

**Important:** This was a single, large prompt. The output was **not accepted
blindly**. Every part of the generated code was reviewed, tested, and corrected
in the steps below.

---

## Prompt 2: Code Inspection and Review

**Purpose:** Read through the generated code carefully before running it, to
catch obvious errors and understand the logic.

**Action taken:**
- Read the full `flood_inundation.py` source to understand each function.
- Checked that `load_dem()` produces a 100x100 array with values near 30-80 m.
- Verified that `calculate_flood()` uses the correct rule
  (`elevation < water_level`) and that `np.where` correctly assigns zero depth
  to non-flooded cells.
- Confirmed that `simulate_rising_water()` loops from 40 m to 50 m.
- Noted that `import os` was unused (a minor code-quality issue).
- Decided to run the script and inspect the actual output before making any
  changes.

**Finding at this stage:** The code structure looked sound, but a few
cosmetic issues were noted. No changes were made yet.

---

## Prompt 3: Debugging and Targeted Corrections

**Purpose:** Run the script, observe errors, and fix them.

**Action taken:**
- Ran `python flood_inundation.py` for the first time.
- The script crashed with a `UnicodeEncodeError` — the Windows terminal
  (cp1252 encoding) could not print Unicode emoji characters (✅, ❌) and
  special dashes (→, –, ≤) used in the validation report and docstrings.
- **Correction:** Replaced all Unicode characters with plain ASCII
  equivalents (`[PASS]`/`[FAIL]` instead of ✅/❌, `->` instead of `→`,
  `-` instead of `–`, `<=` instead of `≤`).
- Re-ran the script successfully. All 8 validation checks passed.
- Verified that `dem_data.npy`, `flood_extent_40m.png`, `flood_extent_50m.png`,
  and `flood_curve.png` were generated.
- Removed the unused `import os` for cleaner code.

**Why this step matters:** This shows that AI-generated code does not always
run correctly on the first try. Platform-specific issues (terminal encoding,
character support) must be caught and fixed by the developer.

---

## Prompt 4: Visualisation Improvement

**Purpose:** Improve the plots to make them clearer and more suitable for
presentation/demo.

**Action taken:**
- Reviewed `flood_extent_40m.png` and `flood_extent_50m.png`.
- The initial colour map for inundation depth was `"viridis"`, which is not
  intuitive for water. Changed to `"Blues"`.
- Non-flooded areas were invisible (white space). Added a semi-transparent
  terrain overlay using a masked array to show elevation context for dry cells.
- The flood curve plot had no y-axis limits, so the scale could be misleading.
  Added `ax.set_ylim(0, 100)` to show the full possible range.
- The flood curve x-axis had no padding (data range 40–50 m matched axis range
  exactly), making the line touch the plot edges. Added `ax.set_xlim(38, 52)`
  for visual breathing room.
- Confirmed that titles, labels, colorbars, and the contour line on the DEM
  panel were all present and clear.

**Why this step matters:** AI can generate working plots, but visual design
choices (colours, overlays, axis limits) require human judgement. A hydrologist
or reviewer would expect blue for water — the AI did not choose this
automatically.

---

## Prompt 5: README Review and File Name Verification

**Purpose:** Check that the README correctly lists all project files and
accurately describes each one before submission.

**Action taken:**
- Compared the "Expected Output Files" table in `README.md` against the
  actual files in the project directory.
- Found that `flood_inundation.py` was missing from the table — it was only
  mentioned in the run command, not described as the main implementation file.
- **Correction:** Added `flood_inundation.py` to the output files table with
  the description "Main Python implementation script (run this)".
- Verified that all file names in the table (`dem_data.npy`,
  `flood_extent_40m.png`, `flood_extent_50m.png`, `flood_curve.png`,
  `prompt_log.md`) match the actual filenames exactly.

**Why this step matters:** Documentation must accurately reflect the project.
A mismatch between documentation and deliverables could cause confusion during
assessment. The AI generated the initial README, but only a human could verify
it against the actual file listing.

---

## Prompt 6: Physical Validation

**Purpose:** Confirm that the flood model respects basic hydrological and
physical principles.

**Action taken:**
- Reviewed `validate_results()` to check which rules are tested:
  1. Flooded percentage between 0% and 100%.
  2. Monotonic increase in flooded area as water rises.
  3. No negative inundation depths.
  4. Non-flooded cells have depth exactly 0.
  5. Water level below min DEM → 0% flooded.
  6. Water level above max DEM → 100% flooded.
  7. Maximum inundation depth is within theoretical bounds.
  8. Flood extent at 50 m is greater than at 40 m.
- Noted that check #8 used hard-coded index positions (`results[0]`,
  `results[-1]`) rather than looking up by `water_level` value. This is
  fragile — if input ordering ever changes, the check would silently test
  the wrong levels.
- **Correction:** Rewrote check #8 to use value-based lookup
  (`next(r for r in results if r["water_level"] == 40.0)`).
- Confirmed all 8 checks still pass after the change.
- Manually verified edge cases:
  - At 25 m (below min DEM): 0.00% flooded.
  - At 84.6 m (above max DEM): 100.00% flooded.

**Why this step matters:** The AI included the validation checks, but the
implementation of one check was fragile. A human reviewer with attention to
correctness was needed to spot and fix the issue.

---

## Prompt 7: Final Verification

**Purpose:** Confirm that all deliverables are complete, correct, and ready for
submission.

**Action taken:**
- Listed all files in the project directory and confirmed all 8 required files
  are present:
  - `flood_inundation.py`
  - `dem_data.npy`
  - `flood_extent_40m.png`
  - `flood_extent_50m.png`
  - `flood_curve.png`
  - `prompt_log.md`
  - `README.md`
  - `requirements.txt`
- Re-ran `python flood_inundation.py` one final time to confirm clean
  execution.
- Checked that the DEM is 100x100 (verified with `np.load` + `.shape`).
- Checked that both PNG images are valid and non-empty.
- Reviewed `README.md` for accuracy and completeness.
- Reviewed this prompt log for honesty — ensuring it documents the real
  workflow (single generation + iterative review/fix) rather than pretending
  each step was a separate AI prompt.

**Why this step matters:** A submission checklist prevents missing files,
broken code, or incorrect documentation. AI cannot be trusted to self-verify;
the student must perform the final check.

---

## Prompt 8: Optional Improvements (Post-Requirements)

**Purpose:** Add non-required enhancements to improve code quality and
visualisation without altering the core flood logic or required deliverables.

**Action taken:**
- The original experiment already satisfied all requirements. The following
  improvements were made as optional extras:
  1. **Python type hints** — Added to all function signatures (`load_dem()`,
     `calculate_flood()`, `visualize_flood()`, `simulate_rising_water()`,
     `validate_results()`, `plot_flood_curve()`, `print_validation_report()`,
     `main()`) for better IDE support and code readability.
  2. **Docstring examples** — `calculate_flood()` now includes a worked
     NumPy example (`dem = np.array([[50, 60], [70, 80]])` with
     `water_level = 65`) showing expected flood map, depth map, and 50.0%
     flooded percentage.
  3. **DEM reference lines** — `plot_flood_curve()` now accepts `dem_min`
     and `dem_max` parameters and draws green/red dashed vertical lines on
     the flood curve, labelled with exact elevation values.
  4. **Flood volume calculation** — Added `calculate_flood_volume()` as an
     optional function that computes total flood volume from a depth array.
     Volumes at 40 m and 50 m are printed with an `[Optional]` label.
- After each change, `python flood_inundation.py` was re-run to confirm that
  all required deliverables are still generated and all 8 validation checks
  still pass.
- No core flood logic (`elevation < water_level`) was modified. No required
  output files were renamed or removed.

**Why this step matters:** Optional enhancements demonstrate that the
developer understands the code well enough to extend it safely. Each change
was verified independently to ensure it did not break existing functionality.
This mirrors real-world practice where features are added incrementally with
regression testing at each step.

---

## Optional Improvements Added After Verification

After the core experiment was complete and all required deliverables were
confirmed working, additional optional improvements were added to strengthen
presentation, data analysis, and record-keeping. The original required files
were not removed, renamed, or modified in any way that would affect their
function.

### Improvements Made

1. **Flood comparison plot (`flood_comparison_40m_50m.png`)**
   A new function `create_comparison_plot()` generates a side-by-side figure
   showing flood extent at both 40 m and 50 m in a single image. This makes
   it easier to visually compare the two water levels during a presentation
   without switching between separate files.

2. **CSV data export (`flood_percentages.csv`)**
   A new function `save_percentages_to_csv()` exports all simulated water
   levels and their corresponding flooded percentages to a CSV file. This allows
   the data to be opened in spreadsheet software or used for further analysis
   without re-running the simulation.

3. **Validation report file (`validation_report.txt`)**
   The `print_validation_report()` function was extended to write the same
   validation results to a plain-text file in addition to printing them to
   the terminal. This provides a persistent record of the validation outcome
   that can be submitted or reviewed offline.

4. **Standalone DEM generator (`generate_dem.py`)**
   A separate helper script was created that replicates the DEM generation
   logic from `flood_inundation.py`. Running `python generate_dem.py`
   regenerates only `dem_data.npy`, which is useful if the file is
   accidentally deleted or if the user wants to inspect the raw elevation
   data without running the full flood simulation.

### Important Notes

- These files are **optional**. They are not required by the original
  experiment specification and are not part of the grading checklist.
- The core flood logic (`elevation < water_level`) was not changed.
- No required files were removed or renamed.
- After each addition, `python flood_inundation.py` was re-run and all
  8 physical validation checks continued to pass. All required output
  files were still generated correctly.
---

## Final Correction: Regenerated Flood Curve

A final cross-file consistency check revealed that `flood_curve.png` appeared
to originate from an older run and did not match the current
`flood_percentages.csv` data. Although the CSV and validation report were
correct, the plotted curve was stale.

The following correction was applied:

1. The old `flood_curve.png` was overwritten by regenerating it using the
   current `dem_data.npy` and the existing `plot_flood_curve()` function.
2. The new curve was produced from the same `simulate_rising_water()`
   simulation that drives the CSV export and validation report.
3. The flooded area at 40 m is approximately 3.07%.
4. The flooded area at 50 m is approximately 28.86%.
5. The updated curve rises smoothly from approximately 3% to 29% and is
   visually consistent with the tabulated data.
6. This correction improved end-to-end consistency among the DEM data, CSV
   output, validation report, and plotted curve. No code was changed; only
   the stale image file was replaced.

---

## AI Mistakes or Weaknesses Identified

| # | Issue | How It Was Found |
|---|-------|------------------|
| 1 | Unicode characters (✅, ❌, →, –, ≤) caused `UnicodeEncodeError` on Windows cp1252 terminal. | First run crashed. Caught by executing the code. |
| 2 | `import os` was declared but never used anywhere in the script. | Noticed during code review. |
| 3 | Validation check #8 used index positions (`results[0]`, `results[-1]`) instead of value-based lookup. | Identified during validation-logic review. |
| 4 | Flood depth used `"viridis"` colormap (not intuitive for water). | Caught by visual inspection of output PNG. |
| 5 | Non-flooded areas were invisible (white) in the flood extent plots, reducing spatial context. | Caught by visual inspection of output PNG. |
| 6 | Flood curve y-axis auto-scaled instead of showing the full 0%–100% range. | Caught during plot review. |
| 7 | `load_dem()` docstring said "Generate or load" but only generates. | Noticed during code review. |
| 8 | No explanation for `np.random.seed(42)` — a beginner might not understand why results are reproducible. | Noticed during code review. |
| 9 | `README.md` output files table did not list `flood_inundation.py`. | Cross-checked against project directory listing. |
| 10 | Flood curve x-axis had no padding (line touched plot edges). | Caught during plot review. |

## Corrections Made

1. **Unicode → ASCII in print output:** Replaced ✅/❌ with `[PASS]`/`[FAIL]`,
   and special dashes/arrows with plain ASCII equivalents so the script runs
   on any terminal encoding.
2. **Removed unused import:** Deleted `import os`.
3. **Check #8 robustness:** Changed from index-based to value-based lookup
   using `water_level` key.
4. **`load_dem()` docstring:** Changed "Generate or load" to "Generate" to
   match actual behaviour; added comment explaining the fixed random seed.
5. **Colour map:** Changed flood-depth colormap from `"viridis"` to `"Blues"`.
6. **Terrain overlay:** Added masked `imshow` with `"terrain"` colormap and
   `alpha=0.7` to show non-flooded areas.
7. **Flood curve y-axis:** Added `ax.set_ylim(0, 100)`.
8. **Code comments:** Expanded docstrings and added inline comments for
   clarity.
9. **README table:** Added `flood_inundation.py` entry to the Expected Output
   Files table with description "Main Python implementation script".
10. **Flood curve x-axis:** Added `ax.set_xlim(38, 52)` for padding around the
    data range.

## Reflection on AI-Assisted Software Engineering

This experiment demonstrated both the strengths and the limitations of using AI
for scientific software development. The central lesson is that **AI-generated
code should not be accepted blindly. It must be tested, verified, corrected, and
documented before submission.**

**Strengths observed:**
- The AI generated a complete, working project from a single prompt in under a
  minute. The code structure was logical, the functions were modular, docstrings
  were present, and the validation checks were comprehensive.
- Iterative refinement was fast — each correction prompt produced an immediate
  update to the code.

**Weaknesses observed:**
- The AI made platform-specific mistakes (Unicode characters that crash on
  Windows). It did not know the terminal encoding of my system.
- The AI chose a non-intuitive colour map (`"viridis"` for water). Domain
  knowledge (blue = water) had to come from the human.
- The AI wrote a fragile validation check (index-based instead of value-based).
  The logic looked correct superficially but would break under reordering.
- The AI included unused code (`import os`) and slightly misleading docstrings.
- The AI omitted `flood_inundation.py` from the README output files table,
  requiring a human to cross-check documentation against actual deliverables.

**Key lesson learned:**
AI-assisted software engineering is not a substitute for careful human review.
The most effective workflow was:

> **Generate → Review → Test → Identify issues → Fix → Re-test → Verify**

The AI handled the boilerplate, syntax, and initial structure, which saved time.
But every output — code, plots, documentation — had to be inspected by the
student for correctness, robustness, and domain appropriateness. The human
must ask: "Is this truly correct? Does it handle edge cases? Does it match the
specification? Is it appropriate for this scientific context?"

Without these verification steps, the project would have contained fragile code,
platform-specific bugs, a missing README entry, and presentation-quality issues
despite the AI's confident output. AI is a powerful accelerator, but **the
student remains responsible for quality**. The final deliverable is only as
strong as the human review behind it.
