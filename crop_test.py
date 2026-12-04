
from crop_database import get_crop_data
from blending import calculate_blend

crop = "Rice"

data = get_crop_data(crop)

print("Selected crop:", crop)
print("Reference EC:", data["target_ec"], data["unit"])
print("Reference status:", data["status"])

result = calculate_blend(
    fresh_ec=0.5,
    saline_ec=4.0,
    target_ec=data["target_ec"],
    total_liters=100
)

print("Blending result:", result)
