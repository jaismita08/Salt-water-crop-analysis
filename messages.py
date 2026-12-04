
MESSAGES = {
    "TARGET_UNACHIEVABLE": {
        "en": "Target water quality cannot be achieved.",
        "ta": "தேவையான நீர்த் தரத்தை அடைய முடியாது."
    },
    "LOW_FRESHWATER": {
        "en": "Insufficient freshwater available.",
        "ta": "போதுமான நன்னீர் இல்லை."
    },
    "LOW_SALINE_WATER": {
        "en": "Insufficient saline water available.",
        "ta": "போதுமான உப்புநீர் இல்லை."
    },
    "INVALID_EC": {
        "en": "Invalid EC reading detected.",
        "ta": "தவறான EC அளவீடு கண்டறியப்பட்டது."
    },
    "INVALID_VOLUME": {
        "en": "Water volume must be greater than zero.",
        "ta": "நீரின் அளவு பூஜ்ஜியத்தை விட அதிகமாக இருக்க வேண்டும்."
    },
    "INVALID_SOURCE_ORDER": {
        "en": "Freshwater EC must be lower than saline-water EC.",
        "ta": "நன்னீரின் EC அளவு உப்புநீரின் EC அளவை விட குறைவாக இருக்க வேண்டும்."
    }
}


def get_message(error_code, language="en"):
    return MESSAGES.get(error_code, {}).get(
        language, "Unknown safety error"
    )
