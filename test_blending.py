
from blending import calculate_blend


def run_tests():

    # Test 1: Normal blending calculation
    r = calculate_blend(0.5, 4.0, 1.5, 100)
    assert r["ok"] and r["verified"]
    assert r["fresh_liters"] == 71.43
    assert r["saline_liters"] == 28.57

    # Test 2: Impossible target EC
    r = calculate_blend(0.5, 4.0, 5.0, 100)
    assert not r["ok"]
    assert r["error"] == "TARGET_UNACHIEVABLE"

    # Test 3: Insufficient freshwater
    r = calculate_blend(
        0.5, 4.0, 1.5, 100,
        fresh_available=50
    )
    assert not r["ok"]
    assert r["error"] == "LOW_FRESHWATER"

    # Test 4: Insufficient saline water
    r = calculate_blend(
        0.5, 4.0, 1.5, 100,
        saline_available=20
    )
    assert not r["ok"]
    assert r["error"] == "LOW_SALINE_WATER"

    # Test 5: Invalid EC
    r = calculate_blend(-1, 4.0, 1.5, 100)
    assert not r["ok"]
    assert r["error"] == "INVALID_EC"

    # Test 6: Invalid water volume
    r = calculate_blend(0.5, 4.0, 1.5, 0)
    assert not r["ok"]
    assert r["error"] == "INVALID_VOLUME"

    print("ALL 6 AQUABLEND TESTS PASSED!")


if __name__ == "__main__":
    run_tests()
