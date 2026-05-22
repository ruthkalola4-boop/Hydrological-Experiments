"""
SCS-CN Runoff Estimation Module
=================================
Implements the Soil Conservation Service Curve Number (SCS-CN) method
to estimate direct runoff from rainfall depth.

Formula:
    S  = (25400 / CN) - 254
    Ia = 0.2 * S
    If P <= Ia  ->  Q = 0
    Otherwise   ->  Q = (P - Ia)^2 / (P - Ia + S)

where:
    P  = rainfall depth (mm)
    CN = curve number (1-100, unitless)
    S  = potential maximum retention (mm)
    Ia = initial abstraction (mm)
    Q  = direct runoff (mm)
"""


def calculate_runoff(P: float, CN: float) -> float:
    """Estimate direct runoff Q using the SCS-CN method.

    Parameters
    ----------
    P  : float
        Rainfall depth in millimetres (mm). Must be non-negative.
    CN : float
        Curve number in the range [1, 100]. Values ≤ 0 return zero runoff.

    Returns
    -------
    float
        Direct runoff depth Q in millimetres (mm).  Clipped so that Q never
        exceeds P.
    """
    if CN <= 0:
        return 0.0

    S = (25400.0 / CN) - 254.0
    Ia = 0.2 * S

    if P <= Ia:
        return 0.0

    Q = ((P - Ia) ** 2) / (P - Ia + S)
    return min(Q, P)


if __name__ == "__main__":
    P = 50.0
    CN = 80.0
    Q = calculate_runoff(P, CN)
    print(f"P = {P} mm, CN = {CN:.0f}  ->  Q = {Q:.2f} mm")
