"""
Optional helper script: Generate the synthetic DEM independently.

This script replicates the DEM generation logic from flood_inundation.py
so the user can generate or regenerate dem_data.npy without running the
full flood simulation.

Run with:
    python generate_dem.py
"""

import numpy as np


def generate_dem() -> np.ndarray:
    """
    Generate a 100x100 synthetic DEM with realistic terrain features.

    Uses a fixed random seed (42) for reproducible results. The terrain
    is created by summing sinusoidal patterns and Gaussian noise, then
    clipped to the range 30 m to 80 m.

    Returns
    -------
    dem : np.ndarray, shape (100, 100)
        Digital Elevation Model with values between approximately 30 m and 80 m.
    """
    np.random.seed(42)

    x = np.linspace(0, 4 * np.pi, 100)
    y = np.linspace(0, 4 * np.pi, 100)
    xx, yy = np.meshgrid(x, y)

    terrain = (
        55.0
        + 12.0 * np.sin(xx) * np.cos(yy * 0.8)
        + 8.0 * np.sin(xx * 1.7 + 1.2) * np.cos(yy * 1.3)
        - 5.0 * np.cos(xx * 0.5 + yy * 0.6)
    )
    noise = np.random.normal(0, 1.5, (100, 100))
    dem = terrain + noise
    dem = np.clip(dem, 30.0, 80.0)

    return dem


if __name__ == "__main__":
    dem = generate_dem()
    np.save("dem_data.npy", dem)
    print(f"  DEM saved to dem_data.npy")
    print(f"  DEM shape        : {dem.shape}")
    print(f"  Minimum elevation: {dem.min():.2f} m")
    print(f"  Maximum elevation: {dem.max():.2f} m")
