# Experiment 4: Flood Inundation Analysis (DEM-Based)

## Main Aim

To develop and validate a DEM-based flood inundation analysis system using
Python and AI-assisted software engineering. The system identifies flooded
areas at different water levels, calculates inundation depth and flooded area
percentage, generates clear flood visualisations, verifies hydrological and
physical correctness, and documents AI collaboration through a prompt log.

---

## What Is a DEM?

A **Digital Elevation Model (DEM)** is a 3D raster representation of a
terrain surface. Each cell in the grid stores an elevation value (in metres).
In this experiment a synthetic 100 x 100 DEM is generated with elevations
ranging from approximately **30 m to 80 m**. The terrain is constructed by
combining sinusoidal patterns with Gaussian noise, producing realistic-looking
hills and valleys without requiring real-world survey data.

---

## Flood Logic

Flooding is determined by comparing each DEM cell's elevation to a given water
level. The rules are:

### 1. Flood Identification

```
flood_map[i, j] = True   if   dem[i, j] < water_level
flood_map[i, j] = False  otherwise
```

A cell is considered **flooded** when its elevation is strictly less than the
water level. Cells at or above the water level remain dry.

### 2. Inundation Depth

```
depth_map[i, j] = water_level - dem[i, j]   if flooded
depth_map[i, j] = 0.0                        if not flooded
```

Flooded cells are assigned a positive depth equal to the difference between
the water surface and the ground elevation. Non-flooded cells receive a depth
of zero.

### 3. Flooded Area Percentage

```
flooded_pct = (number of flooded cells / total number of cells) x 100
```

This gives the percentage of the domain that is underwater at a given water
level.

---

## Required Libraries

| Library      | Purpose                           |
|-------------|-----------------------------------|
| **numpy**   | Numerical array operations (DEM storage, flood calculation) |
| **matplotlib** | Plotting and visualisation (flood maps, flood curve)       |

Install with:

```bash
pip install -r requirements.txt
```

---

## How to Run

### 1. Main Experiment

```bash
python flood_inundation.py
```

No command-line arguments are needed. The script runs the full workflow
automatically: DEM generation, flood simulation at 40 m and 50 m,
rising-water simulation, visualisation, validation, and optional outputs.

### 2. Optional DEM Generation

```bash
python generate_dem.py
```

This helper script regenerates only `dem_data.npy` without running the
full simulation. Useful if the DEM file is accidentally deleted or if you
want to inspect the raw elevation data.

---

## Output Files

### A. Required Experiment Deliverables

| File | Description |
|------|-------------|
| `flood_inundation.py` | Main Python implementation script (run this) |
| `dem_data.npy` | 100 x 100 synthetic DEM (NumPy binary file) |
| `flood_extent_40m.png` | Flood extent map at 40 m water level |
| `flood_extent_50m.png` | Flood extent map at 50 m water level |
| `flood_curve.png` | Graph of water level (m) vs. flooded area (%) |
| `prompt_log.md` | AI collaboration documentation |

### B. Supporting Files

| File | Description |
|------|-------------|
| `README.md` | This file — project documentation |
| `requirements.txt` | Python dependency list (numpy, matplotlib) |

### C. Optional Extra Outputs

The following files are generated as optional enhancements. They improve
presentation, data analysis, and record-keeping but are **not** required
for assessment.

| File | Description |
|------|-------------|
| `flood_comparison_40m_50m.png` | Side-by-side comparison of flood extents at 40 m and 50 m |
| `flood_percentages.csv` | Water levels and flooded percentages exported as CSV data |
| `validation_report.txt` | Validation results saved as a plain-text file |
| `generate_dem.py` | Standalone script to regenerate `dem_data.npy` independently |

---

## Validation Checks

The script performs **eight automated checks** to confirm physical and
hydrological correctness. These are printed to the terminal at the end of
execution.

| # | Check | Why It Matters |
|---|-------|----------------|
| 1 | **Flooded percentage is between 0% and 100%** | A percentage outside this range is mathematically impossible. |
| 2 | **Flooded area increases monotonically** as water level rises from 40 m to 50 m | Water cannot "un-flood" as the level rises. A decrease would indicate a logic error. |
| 3 | **Inundation depth is never negative** | Negative depth would mean water is below the ground, which is physically meaningless. |
| 4 | **Non-flooded cells have depth exactly 0** | Dry ground cannot have positive inundation depth. |
| 5 | **Water level below min DEM gives 0% flooded** | If the water surface is lower than every cell, no flooding should occur. |
| 6 | **Water level above max DEM gives 100% flooded** | If the water surface is higher than every cell, the entire domain should be underwater. |
| 7 | **Maximum inundation depth is physically reasonable** | The deepest floodwater cannot exceed (water level) - (min elevation). |
| 8 | **Flood extent at 50 m is greater than at 40 m** | A higher water level must flood at least as many cells as a lower one. |

---

## Explanation for Demo / Presentation

When presenting this experiment, the following points explain the key outputs:

1. **DEM (digital elevation model):** The left panel of each flood map shows
   the terrain surface. The dashed blue contour marks where elevation equals
   the water level — everything below this line is flooded.

2. **Flood extent maps:** The right panel shows flooded cells in blue, with
   darker blue indicating deeper water. Non-flooded areas retain their terrain
   colour for context. The 50 m map visibly floods more area than the 40 m map.

3. **Flood curve:** This graph plots water level (x-axis) against flooded area
   percentage (y-axis). The curve rises monotonically, demonstrating that
   flooded area increases with water level — a fundamental hydrological
   principle.

4. **Validation report:** The terminal output confirms all eight physical
   checks pass, proving that the model behaves correctly even at extreme
   water levels (below min DEM and above max DEM).

5. **Prompt log (`prompt_log.md`):** This file documents the AI-assisted
   development process, showing that the AI generated the initial project
   but all output was reviewed, tested, corrected, and verified by the
   student before submission.

---

## Optional Enhancements

The following improvements were added after the core requirements were met.
They do not affect the required deliverables or validation checks.

### Code Improvements

| Enhancement | Description |
|-------------|-------------|
| **Python type hints** | Function signatures annotated with parameter and return types (e.g., `dem: np.ndarray`, `-> tuple[...]`). |
| **Docstring examples** | `calculate_flood()` includes a worked NumPy example showing expected inputs and outputs. |
| **DEM reference lines** | `flood_curve.png` includes green and red dashed vertical lines for min and max DEM elevation, with labels in the legend. |
| **Flood volume calculation** | Optional `calculate_flood_volume()` function computes total flood volume from the depth array. Volumes at 40 m and 50 m are printed to the terminal, labelled as `[Optional]`. |

### Extra Output Files

| File | Description |
|------|-------------|
| `flood_comparison_40m_50m.png` | Side-by-side visual comparison of both flood levels in one image |
| `flood_percentages.csv` | Machine-readable data export for external analysis |
| `validation_report.txt` | Persistent record of validation results saved to disk |
| `generate_dem.py` | Standalone DEM generator; run with `python generate_dem.py` |
