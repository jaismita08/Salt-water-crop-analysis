CROP_DATABASE = {
    "Rice": {
        "target_ec": 2.0,
        "unit": "dS/m",
        "source": "UGA crop salinity table",
        "status": "Reference value - validate locally"
    },

    "Banana": {
        "target_ec": 1.0,
        "unit": "dS/m",
        "source": "Banana irrigation salinity study",
        "status": "Provisional reference"
    },

    "Tomato": {
        "target_ec": 1.7,
        "unit": "dS/m",
        "source": "Virginia Tech crop salinity table",
        "status": "Conservative reference"
    },

    "Coconut": {
        "target_ec": None,
        "unit": "dS/m",
        "source": "No universal target established",
        "status": "Enter a custom target"
    }
}


def get_crop_data(crop):
    return CROP_DATABASE.get(crop)