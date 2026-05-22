"""
Experiment 4: Flood Inundation Analysis (DEM-Based)
====================================================
A DEM-based flood inundation analysis system that identifies flooded areas
at different water levels, calculates inundation depth and flooded area
percentage, generates clear flood visualisations, and validates
hydrological/physical correctness.

Main Aim:
  To develop and validate a DEM-based flood inundation analysis system
  using Python and AI-assisted software engineering.

Author   : AI-Augmented Software Engineering
Date     : 2026-05-21
Libraries: numpy, matplotlib
"""

import csv
import numpy as np
import matplotlib.pyplot as plt


# ============================================================================
# 1. LOAD / GENERATE DEM
# ============================================================================

def load_dem() -> np.ndarray:
    """
    Generate a 100x100 synthetic DEM with realistic terrain features.

    A Digital Elevation Model (DEM) is a raster grid where each cell stores
    the elevation of the terrain at that location. This function creates a
    synthetic DEM by summing sinusoidal patterns (to simulate hills and
    valleys) and adding Gaussian noise (to simulate micro-terrain variation).
    The result is clipped to the range 30 m to 80 m.

    A fixed random seed (42) is used so that the same DEM is generated
    every time the script runs, ensuring reproducible results.

    Returns
    -------
    dem : np.ndarray, shape (100, 100)
        Digital Elevation Model with values between approximately 30 m and 80 m.
    """
    # Fixed seed ensures reproducible results across runs
    np.random.seed(42)

    x = np.linspace(0, 4 * np.pi, 100)
    y = np.linspace(0, 4 * np.pi, 100)
    xx, yy = np.meshgrid(x, y)

    # Combine sine/cosine patterns + small-scale noise for realistic terrain
    terrain = (
        55.0
        + 12.0 * np.sin(xx) * np.cos(yy * 0.8)
        + 8.0 * np.sin(xx * 1.7 + 1.2) * np.cos(yy * 1.3)
        - 5.0 * np.cos(xx * 0.5 + yy * 0.6)
    )
    noise = np.random.normal(0, 1.5, (100, 100))
    dem = terrain + noise

    # Clip to the required range (30 m to 80 m)
    dem = np.clip(dem, 30.0, 80.0)

    return dem


# ============================================================================
# 2. FLOOD CALCULATION
# ============================================================================

def calculate_flood(dem: np.ndarray, water_level: float) -> tuple[np.ndarray, np.ndarray, float]:
    """
    Determine flooded cells and inundation depth for a given water level.

    Core flood logic:
        A cell is flooded if its elevation < water_level.
        Inundation depth = water_level - elevation for flooded cells, 0 otherwise.

    Parameters
    ----------
    dem         : np.ndarray  - Digital Elevation Model (2D array).
    water_level : float       - Water surface elevation in metres.

    Returns
    -------
    flood_map   : np.ndarray (bool) - True where cell is flooded.
    depth_map   : np.ndarray (float) - Inundation depth for every cell.
    flooded_pct : float             - Percentage of flooded cells.

    Example
    -------
    >>> import numpy as np
    >>> dem = np.array([[50, 60], [70, 80]])
    >>> water_level = 65
    >>> flood_map, depth_map, flooded_pct = calculate_flood(dem, water_level)
    >>> flood_map
    array([[ True,  True],
           [False, False]])
    >>> depth_map
    array([[15.,  5.],
           [ 0.,  0.]])
    >>> flooded_pct
    50.0
    """
    flood_map = dem < water_level
    depth_map = np.where(flood_map, water_level - dem, 0.0)
    flooded_pct = 100.0 * np.sum(flood_map) / dem.size
    return flood_map, depth_map, flooded_pct


# ============================================================================
# 2b. FLOOD VOLUME (optional extension)
# ============================================================================

def calculate_flood_volume(depth_array: np.ndarray, cell_area: float = 1.0) -> float:
    """
    Calculate the total flood volume from an inundation depth array.

    Total flood volume is the sum of all inundation depth values multiplied
    by the area of each grid cell. By default, each cell is assumed to have
    an area of 1 square metre.

    Parameters
    ----------
    depth_array : np.ndarray - Inundation depth for every cell (metres).
    cell_area   : float      - Area of each DEM grid cell (square metres).
                               Default is 1.0.

    Returns
    -------
    volume : float - Total flood volume in cubic metres.
    """
    volume = float(np.sum(depth_array) * cell_area)
    return volume


# ============================================================================
# 3. VISUALISE FLOOD EXTENT
# ============================================================================

def visualize_flood(dem: np.ndarray, water_level: float, save_path: str) -> None:
    """
    Plot a side-by-side visualisation of the DEM and the flood extent.

    The left panel shows the terrain elevation with a dashed blue contour
    line marking the water level. The right panel shows inundation depth
    (blue colour ramp), with non-flooded areas overlaid in terrain colours
    for spatial context. The flooded percentage is displayed in the title.

    Parameters
    ----------
    dem         : np.ndarray - Digital Elevation Model (2D array).
    water_level : float      - Water surface elevation in metres.
    save_path   : str        - File path where the PNG image is saved.
    """
    flood_map, depth_map, flooded_pct = calculate_flood(dem, water_level)

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    # Left panel - DEM with contour line at water level
    ax0 = axes[0]
    im0 = ax0.imshow(dem, cmap="terrain", origin="lower")
    ax0.contour(dem, levels=[water_level], colors="blue", linewidths=1.5,
                linestyles="--")
    ax0.set_title(f"DEM with {water_level:.0f} m Contour", fontsize=12)
    ax0.set_xlabel("Column")
    ax0.set_ylabel("Row")
    fig.colorbar(im0, ax=ax0, label="Elevation (m)")

    # Right panel - Flood extent
    ax1 = axes[1]
    im1 = ax1.imshow(depth_map, cmap="Blues", origin="lower", vmin=0)
    # Overlay non-flooded areas in light brown
    masked_dem = np.ma.masked_where(flood_map, dem)
    ax1.imshow(masked_dem, cmap="terrain", origin="lower", alpha=0.7)
    ax1.set_title(
        f"Flood Extent at {water_level:.0f} m  [{flooded_pct:.1f}% flooded]",
        fontsize=12
    )
    ax1.set_xlabel("Column")
    ax1.set_ylabel("Row")
    fig.colorbar(im1, ax=ax1, label="Inundation Depth (m)")

    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()
    print(f"  -> Saved: {save_path}")


# ============================================================================
# 3b. COMPARISON PLOT (optional extension)
# ============================================================================

def create_comparison_plot(dem: np.ndarray, save_path: str = "flood_comparison_40m_50m.png") -> None:
    """
    Create a side-by-side comparison of flood extents at 40 m and 50 m.

    The left panel shows flood extent at 40 m water level; the right panel
    shows flood extent at 50 m. Both use a blue colour ramp for inundation
    depth with terrain-coloured non-flooded areas. Titles include the
    flooded percentage for each level.

    Parameters
    ----------
    dem       : np.ndarray - Digital Elevation Model (2D array).
    save_path : str        - File path for the saved PNG image.
                             Default is "flood_comparison_40m_50m.png".
    """
    water_levels = [40.0, 50.0]
    results = [calculate_flood(dem, wl) for wl in water_levels]

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    fig.suptitle("Flood Extent Comparison: 40 m vs 50 m", fontsize=14, y=1.02)

    for ax, wl, (fm, dm, fpct) in zip(axes, water_levels, results):
        im = ax.imshow(dm, cmap="Blues", origin="lower", vmin=0)
        masked_dem = np.ma.masked_where(fm, dem)
        ax.imshow(masked_dem, cmap="terrain", origin="lower", alpha=0.7)
        ax.set_title(f"{wl:.0f} m  [{fpct:.1f}% flooded]", fontsize=12)
        ax.set_xlabel("Column")
        ax.set_ylabel("Row")
        fig.colorbar(im, ax=ax, label="Inundation Depth (m)")

    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()
    print(f"  -> Saved: {save_path}")


# ============================================================================
# 4. SIMULATE RISING WATER
# ============================================================================

def simulate_rising_water(dem: np.ndarray, levels: np.ndarray) -> list[dict]:
    """
    Simulate flooding at every water level in `levels` and return results.

    Iterates over an array of water levels (e.g., 40.0, 40.5, 41.0, ...)
    and runs calculate_flood() at each level. The results are collected
    into a list of dictionaries for later analysis and plotting.

    Parameters
    ----------
    dem    : np.ndarray - Digital Elevation Model (2D array).
    levels : np.ndarray - 1D array of water-level values in metres.

    Returns
    -------
    results : list of dict
        Each dictionary contains:
        - 'water_level' : float   - The water level used.
        - 'flooded_pct' : float   - Percentage of flooded cells.
        - 'flood_map'   : np.ndarray (bool) - Which cells are flooded.
        - 'depth_map'   : np.ndarray (float) - Inundation depth per cell.
    """
    results = []
    for wl in levels:
        fm, dm, fpct = calculate_flood(dem, wl)
        results.append({
            "water_level": wl,
            "flooded_pct": fpct,
            "flood_map": fm,
            "depth_map": dm,
        })
    return results


# ============================================================================
# 5. VALIDATE RESULTS
# ============================================================================

def validate_results(dem: np.ndarray, results: list[dict]) -> list[dict]:
    """
    Perform physical and hydrological validation checks.

    Eight checks are performed to confirm the flood model behaves correctly:
      1. Flooded percentage is always between 0% and 100%.
      2. Flooded area increases monotonically as water level rises.
      3. Inundation depth is never negative.
      4. Non-flooded cells have depth exactly zero.
      5. Water level below min DEM elevation gives 0% flooded.
      6. Water level above max DEM elevation gives 100% flooded.
      7. Maximum inundation depth is within physically possible bounds.
      8. Flood extent at 50 m is greater than at 40 m.

    Parameters
    ----------
    dem     : np.ndarray  - Digital Elevation Model (2D array).
    results : list of dict - Output from simulate_rising_water().

    Returns
    -------
    checks : list of dict
        Each entry has keys:
        - 'name'   : str   - Description of the check.
        - 'passed' : bool  - True if the check passed.
        - 'msg'    : str   - Human-readable result message.
    """
    checks = []
    dem_min = dem.min()
    dem_max = dem.max()
    n_levels = len(results)

    # Check 1: flooded percentage is always between 0% and 100%
    flag = all(0.0 <= r["flooded_pct"] <= 100.0 for r in results)
    checks.append({
        "name": "Flooded percentage 0%-100%",
        "passed": flag,
        "msg": f"PASS - All {n_levels} levels within [0, 100]"
        if flag else f"FAIL - Out-of-range percentage detected",
    })

    # Check 2: monotonic increase
    pcts = [r["flooded_pct"] for r in results]
    flag = all(pcts[i] <= pcts[i + 1] for i in range(n_levels - 1))
    checks.append({
        "name": "Monotonic increase in flooded area",
        "passed": flag,
        "msg": "PASS - Flooded area increases monotonically"
        if flag else "FAIL - Flooded area decreased at some level",
    })

    # Check 3: inundation depth never negative
    flag = all((r["depth_map"] >= -1e-12).all() for r in results)
    checks.append({
        "name": "Inundation depth non-negative",
        "passed": flag,
        "msg": "PASS - No negative depths"
        if flag else "FAIL - Negative depth found",
    })

    # Check 4: non-flooded cells have depth 0
    flag = all(
        np.allclose(r["depth_map"][~r["flood_map"]], 0.0)
        for r in results
    )
    checks.append({
        "name": "Non-flooded cells depth = 0",
        "passed": flag,
        "msg": "PASS - Depth is zero for all non-flooded cells"
        if flag else "FAIL - Non-flooded cell has non-zero depth",
    })

    # Check 5: water below min DEM -> 0% flooded
    below_min = dem_min - 5.0
    _, _, fpct_below = calculate_flood(dem, below_min)
    flag = fpct_below == 0.0
    checks.append({
        "name": "Water below min DEM -> 0% flooded",
        "passed": flag,
        "msg": f"PASS - At {below_min:.1f} m (< min DEM {dem_min:.1f} m): "
               f"{fpct_below:.2f}%"
        if flag else f"FAIL - Expected 0%, got {fpct_below:.2f}%",
    })

    # Check 6: water above max DEM -> 100% flooded
    above_max = dem_max + 5.0
    _, _, fpct_above = calculate_flood(dem, above_max)
    flag = fpct_above == 100.0
    checks.append({
        "name": "Water above max DEM -> 100% flooded",
        "passed": flag,
        "msg": f"PASS - At {above_max:.1f} m (> max DEM {dem_max:.1f} m): "
               f"{fpct_above:.2f}%"
        if flag else f"FAIL - Expected 100%, got {fpct_above:.2f}%",
    })

    # Check 7: max inundation depth is physically reasonable
    wl_max = results[-1]["water_level"]
    max_possible_depth = wl_max - dem_min
    actual_max_depth = max(r["depth_map"].max() for r in results)
    flag = actual_max_depth <= max_possible_depth + 1e-6
    checks.append({
        "name": "Max inundation depth is reasonable",
        "passed": flag,
        "msg": f"PASS - Max depth {actual_max_depth:.2f} m <= "
               f"theoretical max {max_possible_depth:.2f} m"
        if flag else f"FAIL - Max depth {actual_max_depth:.2f} m > "
                     f"theoretical max {max_possible_depth:.2f} m",
    })

    # Check 8: flood extent at 50 m > flood extent at 40 m
    # Look up results by water_level value (not index) for robustness
    levels_list = [r["water_level"] for r in results]
    if 40.0 in levels_list and 50.0 in levels_list:
        pct_40 = next(r["flooded_pct"] for r in results if r["water_level"] == 40.0)
        pct_50 = next(r["flooded_pct"] for r in results if r["water_level"] == 50.0)
        flag = pct_50 > pct_40
        checks.append({
            "name": "Flood extent 50 m > flood extent 40 m",
            "passed": flag,
            "msg": f"PASS - {pct_50:.2f}% > {pct_40:.2f}%"
            if flag else f"FAIL - 50 m extent ({pct_50:.2f}%) "
                         f"not greater than 40 m ({pct_40:.2f}%)",
        })
    else:
        checks.append({
            "name": "Flood extent 50 m > flood extent 40 m",
            "passed": False,
            "msg": "SKIP - Not enough levels in results",
        })

    return checks


# ============================================================================
# 6. PLOT FLOOD CURVE
# ============================================================================

def plot_flood_curve(levels: np.ndarray, percentages: np.ndarray,
                     dem_min: float, dem_max: float, save_path: str) -> None:
    """
    Plot water level vs. flooded area percentage with DEM reference lines.

    Parameters
    ----------
    levels      : np.ndarray - Water-level values (metres).
    percentages : np.ndarray - Corresponding flooded area percentages.
    dem_min     : float      - Minimum elevation of the DEM (metres).
    dem_max     : float      - Maximum elevation of the DEM (metres).
    save_path   : str        - File path for the saved PNG image.
    """
    fig, ax = plt.subplots(figsize=(8, 5))

    ax.plot(levels, percentages, marker="o", linestyle="-", color="b",
            linewidth=2, markersize=5, label="Flooded area")
    ax.fill_between(levels, percentages, alpha=0.2, color="blue")

    # Vertical reference lines for DEM extremes
    ax.axvline(x=dem_min, color="green", linestyle="--", linewidth=1,
               label=f"Min DEM elevation ({dem_min:.1f} m)")
    ax.axvline(x=dem_max, color="red", linestyle="--", linewidth=1,
               label=f"Max DEM elevation ({dem_max:.1f} m)")

    ax.set_xlabel("Water Level (m)", fontsize=12)
    ax.set_ylabel("Flooded Area (%)", fontsize=12)
    ax.set_title("Flood Curve: Water Level vs. Flooded Area", fontsize=13)
    ax.set_xlim(38, 52)
    ax.set_ylim(0, 100)
    ax.grid(True, linestyle="--", alpha=0.6)
    ax.legend(fontsize=11)

    # Annotate the end points
    ax.annotate(f"{percentages[0]:.1f}%",
                (levels[0], percentages[0]),
                textcoords="offset points", xytext=(-15, 10), fontsize=9)
    ax.annotate(f"{percentages[-1]:.1f}%",
                (levels[-1], percentages[-1]),
                textcoords="offset points", xytext=(10, -15), fontsize=9)

    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()
    print(f"  -> Saved: {save_path}")


# ============================================================================
# 6b. CSV EXPORT (optional extension)
# ============================================================================

def save_percentages_to_csv(levels: np.ndarray, percentages: list,
                             save_path: str = "flood_percentages.csv") -> None:
    """
    Export water levels and flooded area percentages to a CSV file.

    Produces a two-column CSV with headers "Water Level (m)" and
    "Flooded Area (%)". Values are formatted to two decimal places.

    Parameters
    ----------
    levels      : np.ndarray - Water-level values (metres).
    percentages : list       - Corresponding flooded area percentages.
    save_path   : str        - File path for the CSV file.
                               Default is "flood_percentages.csv".
    """
    with open(save_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Water Level (m)", "Flooded Area (%)"])
        for lvl, pct in zip(levels, percentages):
            writer.writerow([f"{lvl:.2f}", f"{pct:.2f}"])
    print(f"  -> Saved: {save_path}")


# ============================================================================
# 7. PRINT VALIDATION REPORT
# ============================================================================

def print_validation_report(checks: list[dict], dem: np.ndarray, results: list[dict],
                            save_path: str | None = "validation_report.txt") -> None:
    """
    Print a nicely formatted validation report to the terminal and
    optionally save it to a text file.

    Parameters
    ----------
    checks    : list[dict] - Validation check results.
    dem       : np.ndarray - Digital Elevation Model.
    results   : list[dict] - Output from simulate_rising_water().
    save_path : str | None - File path to save the report, or None to
                             skip file output. Default is "validation_report.txt".
    """
    dem_min = dem.min()
    dem_max = dem.max()
    pct_40 = next(r["flooded_pct"] for r in results if r["water_level"] == 40.0)
    pct_50 = next(r["flooded_pct"] for r in results if r["water_level"] == 50.0)

    lines = []
    lines.append("")
    lines.append("=" * 65)
    lines.append("  Experiment 4: Flood Inundation Analysis (DEM-Based)")
    lines.append("  VALIDATION REPORT")
    lines.append("=" * 65)
    lines.append(f"  DEM shape        : {dem.shape[0]} x {dem.shape[1]}")
    lines.append(f"  Min DEM elevation: {dem_min:.2f} m")
    lines.append(f"  Max DEM elevation: {dem_max:.2f} m")
    lines.append(f"  Flooded at 40 m  : {pct_40:.2f}%")
    lines.append(f"  Flooded at 50 m  : {pct_50:.2f}%")
    lines.append(f"  Water-level range: {results[0]['water_level']:.1f} m - "
                 f"{results[-1]['water_level']:.1f} m")
    lines.append(f"  Number of levels : {len(results)}")
    lines.append("-" * 65)

    all_passed = True
    for c in checks:
        status = "[PASS]" if c["passed"] else "[FAIL]"
        lines.append(f"  {status}  {c['name']}")
        lines.append(f"         {c['msg']}")
        if not c["passed"]:
            all_passed = False

    lines.append("-" * 65)
    if all_passed:
        lines.append("  ALL CHECKS PASSED")
    else:
        lines.append("  SOME CHECKS FAILED - review the messages above")
    lines.append("=" * 65)
    lines.append("")

    # Print to terminal
    for line in lines:
        print(line)

    # Save to file
    if save_path is not None:
        with open(save_path, "w") as f:
            f.write("\n".join(lines))
        print(f"  -> Saved: {save_path}")
    print()


# ============================================================================
# 8. MAIN
# ============================================================================

def main() -> None:
    """
    Main orchestration routine that runs the full experiment workflow.

    Steps performed in order:
      1. Generate a 100x100 synthetic DEM via load_dem().
      2. Save the DEM to disk as dem_data.npy.
      3. Visualise and save flood extent maps at 40 m and 50 m.
      4. Simulate rising water from 40 m to 50 m (0.5 m increments).
      5. Plot and save the flood curve (water level vs. flooded %).
      6. Run all physical/hydrological validation checks.
      7. Print the validation report to the terminal.

    All output files are saved in the current working directory.
    """
    print()
    print("=" * 65)
    print("  Experiment 4: Flood Inundation Analysis (DEM-Based)")
    print("=" * 65)

    # Step 1 - Load DEM
    print("\n[1/6] Generating synthetic DEM ...")
    dem = load_dem()
    print(f"       DEM shape   : {dem.shape}")
    print(f"       Elevation   : {dem.min():.2f} m - {dem.max():.2f} m")

    # Step 2 - Save DEM
    print("\n[2/6] Saving DEM as dem_data.npy ...")
    np.save("dem_data.npy", dem)
    print("       -> Saved: dem_data.npy")

    # Step 3 - Visualise flood extents
    print("\n[3/6] Generating flood extent maps ...")
    visualize_flood(dem, water_level=40.0, save_path="flood_extent_40m.png")
    visualize_flood(dem, water_level=50.0, save_path="flood_extent_50m.png")
    create_comparison_plot(dem)

    # Step 4 - Simulate rising water
    print("\n[4/6] Simulating rising water (40 m to 50 m) ...")
    levels = np.linspace(40.0, 50.0, 21)  # 0.5 m increments
    results = simulate_rising_water(dem, levels)

    # Step 5 - Flood curve
    print("\n[5/6] Plotting flood curve ...")
    percentages = [r["flooded_pct"] for r in results]
    plot_flood_curve(levels, percentages, dem_min=dem.min(), dem_max=dem.max(),
                     save_path="flood_curve.png")

    # Optional extension - CSV export
    save_percentages_to_csv(levels, percentages)

    # Optional extension - flood volume
    depth_40 = next(r["depth_map"] for r in results if r["water_level"] == 40.0)
    depth_50 = next(r["depth_map"] for r in results if r["water_level"] == 50.0)
    vol_40 = calculate_flood_volume(depth_40)
    vol_50 = calculate_flood_volume(depth_50)
    print(f"\n  [Optional] Flood volume at 40 m: {vol_40:.1f} m^3")
    print(f"  [Optional] Flood volume at 50 m: {vol_50:.1f} m^3")
    print(f"  [Optional] Volume increase:     {vol_50 - vol_40:.1f} m^3")

    # Step 6 - Validation
    print("\n[6/6] Running validation checks ...")
    checks = validate_results(dem, results)
    print_validation_report(checks, dem, results)

    print("All tasks completed successfully.")
    print()


# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    main()
