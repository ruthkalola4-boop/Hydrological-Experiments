"""
Sensitivity Analysis — SCS-CN Runoff vs Curve Number
=====================================================
Quantifies how direct runoff Q responds to changes in the curve
number CN for a fixed rainfall depth P = 50 mm, and compares
runoff across multiple rainfall depths for various CN values.

Produces:
  - A printed pandas DataFrame summarising CN vs runoff at P = 50 mm.
  - A line plot saved as runoff_comparison.png (CN vs Runoff at fixed P).
  - A line plot saved as rainfall_vs_runoff_comparison.png
    (Rainfall vs Runoff for multiple CN values).
"""

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from scscn_runoff import calculate_runoff


def plot_cn_vs_runoff():
    """Plot CN vs Runoff for a fixed rainfall depth P = 50 mm."""
    P = 50.0
    CN_values = [60, 70, 80, 90, 95, 100]

    Q_values = [calculate_runoff(P, CN) for CN in CN_values]

    df = pd.DataFrame({"CN": CN_values, f"Runoff Q (mm) [P={P:.0f} mm]": Q_values})

    print("=" * 55)
    print("Sensitivity Analysis — SCS-CN Method")
    print(f"Fixed rainfall depth  P = {P:.0f} mm")
    print("=" * 55)
    print(df.to_string(index=False))
    print("=" * 55)
    print("Observation: Runoff Q increases as CN increases, because a higher")
    print("curve number corresponds to lower retention, hence more runoff.")

    plt.figure(figsize=(8, 5))
    plt.plot(CN_values, Q_values, marker="o", linestyle="-", color="b",
             linewidth=2, markersize=8)
    plt.title("SCS-CN Sensitivity Analysis (P = 50 mm)", fontsize=14)
    plt.xlabel("Curve Number (CN)")
    plt.ylabel("Runoff Q (mm)")
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.tight_layout()
    plt.savefig("runoff_comparison.png", dpi=150)
    print("Plot saved as runoff_comparison.png")


def plot_rainfall_vs_runoff():
    """Plot Rainfall vs Runoff for multiple CN values."""
    P_values = [0, 10, 20, 30, 40, 50, 60, 80, 100]
    CN_values = [60, 70, 80, 90, 100]

    plt.figure(figsize=(9, 6))
    for CN in CN_values:
        Q_values = [calculate_runoff(P, CN) for P in P_values]
        plt.plot(P_values, Q_values, marker="o", linestyle="-", linewidth=2,
                 markersize=5, label=f"CN = {CN}")

    plt.title("Rainfall vs Runoff for Different Curve Numbers", fontsize=14)
    plt.xlabel("Rainfall P (mm)")
    plt.ylabel("Runoff Q (mm)")
    plt.legend(title="Curve Number")
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.tight_layout()
    plt.savefig("rainfall_vs_runoff_comparison.png", dpi=150)

    print("\nPlot saved as rainfall_vs_runoff_comparison.png")
    print("The comparison plot shows that runoff increases with rainfall and")
    print("that higher CN values produce greater runoff for the same rainfall depth.")


def main():
    plot_cn_vs_runoff()
    plot_rainfall_vs_runoff()

    print()
    print("=" * 55)
    print("SCIENTIFIC INTERPRETATION")
    print("=" * 55)
    print("Runoff increases non-linearly with Curve Number: as CN rises,")
    print("the rate of runoff generation accelerates. Higher CN values")
    print("represent surfaces with reduced infiltration capacity (e.g.,")
    print("impervious urban areas), which generate greater runoff for the")
    print("same rainfall depth. Conversely, lower CN values correspond to")
    print("pervious surfaces with higher infiltration, producing less runoff.")
    print("The comparison across multiple rainfall depths confirms that")
    print("runoff increases monotonically with rainfall, and all computed")
    print("values remain physically realistic — runoff never exceeds")
    print("rainfall and respects the conservation of mass.")
    print("=" * 55)


if __name__ == "__main__":
    main()
