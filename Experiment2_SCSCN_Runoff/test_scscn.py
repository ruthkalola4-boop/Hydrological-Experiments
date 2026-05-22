"""
Boundary-Condition Tests for SCS-CN Runoff Calculation
========================================================
Verifies the correctness of calculate_runoff() under physical
edge cases and known reference values.
"""

from scscn_runoff import calculate_runoff


def test_no_rainfall():
    """P = 0  ->  Q = 0 (no rainfall produces no runoff)"""
    Q = calculate_runoff(0.0, 80.0)
    assert Q == 0.0, f"FAIL: P=0 should give Q=0, got {Q}"
    print("[PASS] P = 0  ->  Q = 0")


def test_rainfall_below_initial_abstraction():
    """P < Ia  ->  Q = 0 (all rainfall captured by interception / storage)"""
    P = 5.0
    CN = 80.0
    Q = calculate_runoff(P, CN)
    Ia = 0.2 * ((25400.0 / CN) - 254.0)
    assert P < Ia, "Test precondition: P must be < Ia"
    assert Q == 0.0, f"FAIL: P < Ia should give Q=0, got {Q}"
    print(f"[PASS] P = {P} mm (< Ia = {Ia:.2f} mm)  ->  Q = 0")


def test_rainfall_equals_initial_abstraction():
    """P = Ia  ->  Q = 0 (threshold condition)"""
    CN = 80.0
    Ia = 0.2 * ((25400.0 / CN) - 254.0)
    P = Ia
    Q = calculate_runoff(P, CN)
    assert Q == 0.0, f"FAIL: P = Ia should give Q=0, got {Q}"
    print(f"[PASS] P = Ia = {Ia:.2f} mm  ->  Q = 0")


def test_known_reference():
    """P = 50 mm, CN = 80  ->  Q ~ 13.8 mm"""
    P = 50.0
    CN = 80.0
    Q = calculate_runoff(P, CN)
    expected = 13.8
    tol = 0.05
    assert abs(Q - expected) < tol, (
        f"FAIL: P=50, CN=80 expected Q~{expected}, got {Q:.4f}"
    )
    print(f"[PASS] P = 50 mm, CN = 80  ->  Q = {Q:.2f} mm (expected ~{expected})")


def test_high_cn():
    """CN = 100  ->  high runoff (no retention, S = 0)"""
    P = 50.0
    CN = 100.0
    Q = calculate_runoff(P, CN)
    assert Q > 0, f"FAIL: CN=100 should give positive runoff, got {Q}"
    print(f"[PASS] CN = 100  ->  Q = {Q:.2f} mm (high runoff)")


def test_runoff_never_exceeds_rainfall():
    """Q <= P for every combination tested"""
    for P in [0, 1, 10, 50, 100, 200]:
        for CN in [1, 30, 50, 70, 80, 90, 100]:
            Q = calculate_runoff(float(P), float(CN))
            assert Q <= P, f"FAIL: Q ({Q:.2f}) > P ({P}) for CN={CN}"
    print("[PASS] Q <= P for all (P, CN) combinations tested")


def test_higher_cn_gives_higher_runoff():
    """For a fixed P, runoff increases monotonically with CN"""
    P = 50.0
    CN_values = [60, 70, 80, 90, 95, 100]
    Qs = [calculate_runoff(P, CN) for CN in CN_values]
    for i in range(1, len(Qs)):
        assert Qs[i] >= Qs[i - 1], (
            f"FAIL: runoff decreased when CN increased "
            f"({CN_values[i-1]}: {Qs[i-1]:.2f} -> "
            f"{CN_values[i]}: {Qs[i]:.2f})"
        )
    print(f"[PASS] Higher CN produces higher (or equal) runoff for P = {P} mm")


if __name__ == "__main__":
    print("=" * 50)
    print("SCS-CN Boundary Condition Tests")
    print("=" * 50)
    test_no_rainfall()
    test_rainfall_below_initial_abstraction()
    test_rainfall_equals_initial_abstraction()
    test_known_reference()
    test_high_cn()
    test_runoff_never_exceeds_rainfall()
    test_higher_cn_gives_higher_runoff()
    print("=" * 50)
    print("All tests passed successfully.")
    print("=" * 50)
