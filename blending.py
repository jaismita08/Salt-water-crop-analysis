from safety import validate_blend_inputs
import math


def calculate_blend(
    fresh_ec,
    saline_ec,
    target_ec,
    total_liters,
    fresh_available=None,
    saline_available=None
):
    # Run safety checks first
    error = validate_blend_inputs(
        fresh_ec,
        saline_ec,
        target_ec,
        total_liters
    )

    if error:
        return {"ok": False, "error": error}

    # Validate available water quantities
    for available in [fresh_available, saline_available]:
        if available is not None:
            if (
                isinstance(available, bool)
                or not isinstance(available, (int, float))
                or not math.isfinite(available)
                or available < 0
            ):
                return {"ok": False, "error": "INVALID_VOLUME"}

    # Calculate the saline-water fraction
    saline_fraction = (
        (target_ec - fresh_ec) / (saline_ec - fresh_ec)
    )

    saline_liters = saline_fraction * total_liters
    fresh_liters = total_liters - saline_liters

    # Check water availability
    if fresh_available is not None and fresh_liters > fresh_available:
        return {"ok": False, "error": "LOW_FRESHWATER"}

    if saline_available is not None and saline_liters > saline_available:
        return {"ok": False, "error": "LOW_SALINE_WATER"}

    # Verify the final mixed EC
    final_ec = (
        fresh_ec * fresh_liters +
        saline_ec * saline_liters
    ) / total_liters

    return {
        "ok": True,
        "fresh_liters": round(fresh_liters, 2),
        "saline_liters": round(saline_liters, 2),
        "fresh_percentage": round(fresh_liters / total_liters * 100, 2),
        "saline_percentage": round(saline_liters / total_liters * 100, 2),
        "target_ec": target_ec,
        "final_ec": round(final_ec, 3),
        "freshwater_saved": round(saline_liters, 2),
        "verified": abs(final_ec - target_ec) < 0.01
    }