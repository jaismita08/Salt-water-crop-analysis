import math


def validate_blend_inputs(fresh_ec, saline_ec, target_ec, total_liters):

    # Check for missing or invalid EC values
    values = [fresh_ec, saline_ec, target_ec]

    for value in values:
        if value is None or isinstance(value, bool):
            return "INVALID_EC"

        if not isinstance(value, (int, float)):
            return "INVALID_EC"

        if not math.isfinite(value) or value < 0:
            return "INVALID_EC"

    # Check required water volume
    if (
        isinstance(total_liters, bool)
        or not isinstance(total_liters, (int, float))
        or not math.isfinite(total_liters)
        or total_liters <= 0
    ):
        return "INVALID_VOLUME"

    # Freshwater must have lower EC
    if fresh_ec >= saline_ec:
        return "INVALID_SOURCE_ORDER"

    # Check whether the target can be achieved
    if target_ec < fresh_ec or target_ec > saline_ec:
        return "TARGET_UNACHIEVABLE"

    # All safety checks passed
    return None