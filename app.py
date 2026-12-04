# ==========================================
# SMART SALT-WATER CROP ANALYSIS SYSTEM
# ==========================================

# 1. IMPORT ALL REQUIRED MODULES
import html
import random
from datetime import datetime
import streamlit as st
from wokwi_sim import (
    DEFAULT_WOKWI_TOPIC,
    FAO29_CROPS,
    TelemetryState,
    extract_sensor_ecs,
    fetch_latest_wokwi_cloud,
    render_wokwi_panel,
)

# 2. PAGE CONFIGURATION
st.set_page_config(
    page_title="Smart Crop Water Analysis",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 3. LIGHT LAVENDER & WHITE SCIENTIFIC DASHBOARD CSS
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    color: #F5F3FF;
}

/* Deep Black-Purple (More Purple) App Canvas */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(155deg, #0D071A 0%, #1C0D38 42%, #2E135C 78%, #1A0B33 100%);
}

[data-testid="stHeader"] {
    background: rgba(18, 9, 36, 0.82);
    backdrop-filter: blur(10px);
    border-bottom: 1px solid rgba(167, 139, 250, 0.22);
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2.5rem;
    max-width: 1280px;
}

/* Dark Purple-Black Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #120924 0%, #210F42 60%, #140A29 100%);
    border-right: 1px solid rgba(167, 139, 250, 0.2);
}

[data-testid="stSidebar"] * {
    color: #F3EFFE;
}

[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stNumberInput label,
[data-testid="stSidebar"] .stRadio label {
    color: #C4B5FD !important;
    font-weight: 600;
    font-size: 0.86rem;
}

[data-testid="stSidebar"] input,
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background-color: #1A0D33 !important;
    border-color: #4C2A85 !important;
    color: #FFFFFF !important;
    border-radius: 10px !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] > div:focus-within,
[data-testid="stSidebar"] input:focus {
    border-color: #A855F7 !important;
    box-shadow: 0 0 0 2px rgba(168, 85, 247, 0.25) !important;
}

/* Sidebar Brand Strip */
.sb-brand {
    background: linear-gradient(135deg, #3B0764 0%, #6D28D9 100%);
    border: 1px solid rgba(196, 181, 253, 0.28);
    border-radius: 14px;
    padding: 14px 16px;
    margin-bottom: 14px;
    box-shadow: 0 8px 22px rgba(10, 4, 22, 0.45);
}

.sb-brand-title {
    color: #FFFFFF !important;
    font-size: 0.96rem;
    font-weight: 800;
    letter-spacing: -0.01em;
    margin: 0;
}

.sb-brand-sub {
    color: #D1C4E9 !important;
    font-size: 0.74rem;
    font-weight: 500;
    margin-top: 2px;
}

/* Primary & Secondary Buttons */
button[kind="primary"],
button[kind="primary"] * {
    color: #FFFFFF !important;
}

button[kind="primary"] {
    background: linear-gradient(135deg, #5B21B6 0%, #7C3AED 100%) !important;
    border: 1px solid #A78BFA !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    border-radius: 11px !important;
    padding: 0.55rem 1.1rem !important;
    box-shadow: 0 6px 18px rgba(109, 40, 217, 0.35) !important;
    transition: transform 0.15s ease, box-shadow 0.15s ease !important;
}

button[kind="primary"]:hover {
    background: linear-gradient(135deg, #6D28D9 0%, #8B5CF6 100%) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 10px 24px rgba(139, 92, 246, 0.45) !important;
}

button[kind="secondary"] {
    background: #1D0E3A !important;
    border: 1px solid #4C2A85 !important;
    color: #E5E7EB !important;
    font-weight: 600 !important;
    border-radius: 10px !important;
}

button[kind="secondary"]:hover {
    background: #2A1454 !important;
    border-color: #A78BFA !important;
    color: #FFFFFF !important;
}

/* Dark Purple-Black Hero Header */
.hero-banner {
    background: linear-gradient(135deg, #160A2E 0%, #291154 55%, #3B1675 100%);
    border: 1px solid rgba(167, 139, 250, 0.28);
    border-left: 6px solid #A855F7;
    border-radius: 18px;
    padding: 24px 28px;
    color: #FFFFFF;
    box-shadow: 0 12px 30px rgba(8, 3, 18, 0.45);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 16px;
    margin-bottom: 20px;
}

.hero-eyebrow {
    font-size: 0.72rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    color: #D1D5DB;
    margin-bottom: 5px;
}

.hero-title {
    font-size: 1.8rem;
    font-weight: 800;
    letter-spacing: -0.025em;
    margin: 0 0 5px 0;
    color: #FFFFFF;
}

.hero-sub {
    font-size: 0.92rem;
    color: #CBD5E1;
    margin: 0;
    font-weight: 500;
}

.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px 16px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    background: rgba(15, 7, 31, 0.75);
    border: 1px solid rgba(196, 181, 253, 0.35);
    color: #F3F4F6;
    box-shadow: 0 4px 12px rgba(8, 3, 18, 0.35);
}

.hero-badge-dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: #10B981;
    box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.25);
}

/* Section Pills & Headings */
.sec-pill {
    display: inline-block;
    padding: 4px 11px;
    border-radius: 999px;
    font-size: 0.71rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    background: rgba(124, 58, 237, 0.25);
    border: 1px solid rgba(196, 181, 253, 0.25);
    color: #E5E7EB;
    margin-bottom: 6px;
}

h2, h3 {
    color: #FFFFFF !important;
    letter-spacing: -0.015em;
}

/* Dark Purple Card Containers */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(180deg, rgba(26, 12, 54, 0.92) 0%, rgba(18, 8, 38, 0.95) 100%);
    border: 1px solid rgba(167, 139, 250, 0.2) !important;
    border-radius: 18px !important;
    padding: 6px 8px;
    box-shadow: 0 10px 28px rgba(8, 3, 18, 0.35);
}

/* Main Inputs */
[data-testid="stAppViewContainer"] input,
[data-testid="stAppViewContainer"] [data-baseweb="select"] > div {
    background-color: #160A2E !important;
    border-color: #4C2A85 !important;
    border-radius: 10px !important;
    color: #FFFFFF !important;
}

[data-testid="stAppViewContainer"] input:focus,
[data-testid="stAppViewContainer"] [data-baseweb="select"] > div:focus-within {
    border-color: #A855F7 !important;
    box-shadow: 0 0 0 2px rgba(168, 85, 247, 0.22) !important;
}

/* Native st.metric Cards */
div[data-testid="stMetric"] {
    background: linear-gradient(180deg, #221045 0%, #15092B 100%);
    border: 1px solid rgba(167, 139, 250, 0.22);
    border-left: 4px solid #A855F7;
    border-radius: 14px;
    padding: 12px 16px;
    box-shadow: 0 6px 16px rgba(8, 3, 18, 0.3);
}

div[data-testid="stMetric"] label,
div[data-testid="stMetricLabel"] {
    color: #C4B5FD !important;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"],
div[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
}

[data-testid="stAppViewContainer"] label {
    color: #E9D5FF !important;
}

[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {
    color: #CBD5E1 !important;
}

/* Custom KPI Cards */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 16px;
    margin: 10px 0 18px 0;
}

@media (max-width: 900px) {
    .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}

.kpi-card {
    background: linear-gradient(180deg, #24114A 0%, #160A2E 100%);
    border: 1px solid rgba(167, 139, 250, 0.22);
    border-top: 4px solid var(--accent, #A855F7);
    border-radius: 16px;
    padding: 16px 18px;
    box-shadow: 0 8px 22px rgba(8, 3, 18, 0.35);
    transition: transform 0.16s ease, box-shadow 0.16s ease;
}

.kpi-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 26px rgba(109, 40, 217, 0.25);
}

.kpi-label {
    font-size: 0.74rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #9CA3AF;
    margin-bottom: 6px;
}

.kpi-value {
    font-size: 1.58rem;
    font-weight: 800;
    color: #FFFFFF;
    line-height: 1.2;
    font-variant-numeric: tabular-nums;
}

.kpi-sub {
    font-size: 0.8rem;
    color: #D1D5DB;
    margin-top: 6px;
    font-weight: 500;
    font-family: 'JetBrains Mono', monospace;
}

.sensor-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 14px;
    margin: 8px 0 14px 0;
}

@media (max-width: 900px) {
    .sensor-grid { grid-template-columns: 1fr; }
}

.sensor-card {
    background: linear-gradient(180deg, #24114A 0%, #160A2E 100%);
    border: 1px solid rgba(167, 139, 250, 0.28);
    border-left: 5px solid var(--accent, #38BDF8);
    border-radius: 14px;
    padding: 13px 16px;
    box-shadow: 0 8px 22px rgba(8, 3, 18, 0.35);
}

/* Live Validation Strip */
.blend-strip-ok {
    background: rgba(39, 17, 82, 0.85);
    border: 1px solid rgba(167, 139, 250, 0.28);
    border-left: 4px solid #10B981;
    color: #F3F4F6;
    border-radius: 11px;
    padding: 10px 15px;
    font-size: 0.86rem;
    font-weight: 600;
    margin: 8px 0 12px 0;
}

.blend-strip-warn {
    background: rgba(69, 10, 24, 0.85);
    border: 1px solid rgba(251, 113, 133, 0.35);
    border-left: 4px solid #F43F5E;
    color: #F9FAFB;
    border-radius: 11px;
    padding: 10px 15px;
    font-size: 0.86rem;
    font-weight: 600;
    margin: 8px 0 12px 0;
}

/* Sidebar Navigation Links */
.nav-links a {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 12px;
    margin: 5px 0;
    border-radius: 10px;
    text-decoration: none;
    color: #E5E7EB !important;
    font-size: 0.85rem;
    font-weight: 600;
    background: #1B0D36;
    border: 1px solid rgba(167, 139, 250, 0.18);
    box-shadow: 0 2px 6px rgba(8, 3, 18, 0.25);
    transition: all 0.16s ease;
}

.nav-links a:hover {
    background: #2D1659;
    border-color: #A855F7;
    color: #FFFFFF !important;
    transform: translateX(3px);
}

.sb-summary-card {
    background: linear-gradient(180deg, #1E0E3D 0%, #140929 100%);
    border: 1px solid rgba(167, 139, 250, 0.22);
    border-top: 3px solid #A855F7;
    border-radius: 14px;
    padding: 13px 15px;
    font-size: 0.82rem;
    line-height: 1.7;
    color: #D1D5DB;
    box-shadow: 0 4px 14px rgba(8, 3, 18, 0.3);
}

.sb-summary-card strong {
    color: #FFFFFF;
    font-size: 0.85rem;
}

/* Precision Ratio Bar */
.ratio-track {
    width: 100%;
    height: 16px;
    border-radius: 999px;
    background: #160A2E;
    border: 1px solid rgba(167, 139, 250, 0.25);
    overflow: hidden;
    display: flex;
    box-shadow: inset 0 1px 3px rgba(0, 0, 0, 0.45);
    margin: 8px 0 10px 0;
}

.ratio-fresh {
    background: linear-gradient(90deg, #0284C7, #38BDF8);
    height: 100%;
    transition: width 0.35s ease;
}

.ratio-saline {
    background: linear-gradient(90deg, #7C3AED, #C084FC);
    height: 100%;
    transition: width 0.35s ease;
}

/* Valve Cards */
.valve-card {
    border-radius: 12px;
    padding: 12px 15px;
    margin-bottom: 9px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.86rem;
    font-weight: 700;
}

.valve-open-fresh {
    background: rgba(15, 46, 48, 0.85);
    border: 1px solid rgba(45, 212, 191, 0.35);
    color: #E5E7EB;
}

.valve-open-saline {
    background: rgba(46, 20, 92, 0.85);
    border: 1px solid rgba(192, 132, 252, 0.35);
    color: #FFFFFF;
}

.valve-closed {
    background: rgba(24, 16, 41, 0.8);
    border: 1px solid rgba(156, 163, 175, 0.2);
    color: #9CA3AF;
}
</style>
""", unsafe_allow_html=True)


# 4. BUILT-IN CROP EC REFERENCE VALUES & FAO-29 IRRIGATION ECw TARGETS
# `ece` values represent soil salinity threshold (ECe);
# `stages` / `max_ec` represent FAO-29 irrigation-water ECw targets (dS/m).
GROWTH_STAGES = ["Seed", "Veg", "Flow", "Mat"]
SENSOR_MODES = ["Simulated EC Sensors", "Wokwi Simulator Sync", "Manual Override"]

CROP_DATA = {
    "Rice": {"ece": 3.0, "icon": "🌾", **FAO29_CROPS["Rice"]},
    "Wheat": {"ece": 6.0, "icon": "🌾", **FAO29_CROPS["Wheat"]},
    "Tomato": {"ece": 2.5, "icon": "🍅", **FAO29_CROPS["Tomato"]},
    "Cotton": {"ece": 7.7, "icon": "☁️", **FAO29_CROPS["Cotton"]},
    "Maize": {"ece": 1.7, "icon": "🌽", **FAO29_CROPS["Maize"]},
    "Coconut": {"ece": None, "icon": "🥥", **FAO29_CROPS["Coconut"]},
    "Banana": {"ece": None, "icon": "🍌", **FAO29_CROPS["Banana"]},
}


# 5. SESSION STATE, SENSOR RETRIEVAL & TARGET EC HELPERS
SYNC_DEFAULTS = {
    "language": "English",
    "crop": "Rice",
    "growth_stage": "Veg",
    "sensor_mode": "Simulated EC Sensors",
    "freshwater_ec": 0.35,
    "saline_ec": 5.10,
    "total_volume": 100.0,
    "target_ec": 2.00,
    "manual_target_override": False,
}

for field, default_val in SYNC_DEFAULTS.items():
    if field not in st.session_state:
        st.session_state[field] = default_val
    st.session_state.setdefault(f"sb_{field}", st.session_state[field])
    st.session_state.setdefault(f"main_{field}", st.session_state[field])

st.session_state.setdefault("history", [])
st.session_state.setdefault("calc_error", None)
st.session_state.setdefault("nav_view", "🏠 Full Dashboard")
st.session_state.setdefault("sensor_read_time", datetime.now().strftime("%H:%M:%S"))
st.session_state.setdefault("sensor_source_note", "Simulated EC Probes (Fresh + Saline)")
st.session_state.setdefault("wokwi_topic", DEFAULT_WOKWI_TOPIC)
st.session_state.setdefault("wokwi_auto_poll", True)
st.session_state.setdefault("wk_last_cloud_id", None)
st.session_state.setdefault("wk_last_cloud_crop", None)
st.session_state.setdefault("wk_last_cloud_stage", None)


def set_synced_field(canonical_key: str, value: object) -> None:
    """Update canonical, main, and sidebar state before widgets instantiate."""
    st.session_state[canonical_key] = value
    st.session_state[f"main_{canonical_key}"] = value
    st.session_state[f"sb_{canonical_key}"] = value


def sync_field(source_key: str, canonical_key: str) -> None:
    """Keep sidebar and main dashboard controls synchronized."""
    set_synced_field(canonical_key, st.session_state[source_key])


def apply_sensor_readings(fresh_val: float, saline_val: float, source_note: str) -> None:
    """Store detected sensor EC readings in session state."""
    set_synced_field("freshwater_ec", round(float(fresh_val), 2))
    set_synced_field("saline_ec", round(float(saline_val), 2))
    st.session_state["sensor_read_time"] = datetime.now().strftime("%H:%M:%S")
    st.session_state["sensor_source_note"] = source_note


def detect_simulated_sensors() -> None:
    """Simulate EC probe detection for freshwater and saline water tanks."""
    fresh_val = round(random.uniform(0.20, 0.65), 2)
    saline_val = round(random.uniform(3.20, 7.20), 2)
    apply_sensor_readings(fresh_val, saline_val, "Simulated EC Probes (Live Read)")


def sync_from_wokwi_state(fetch_cloud: bool = False) -> bool:
    """Retrieve Freshwater and Saline EC from Wokwi Wi-Fi stream or Twin state."""
    wk_state = None
    source_prefix = "Wokwi Simulator"

    if fetch_cloud:
        cloud_res = fetch_latest_wokwi_cloud(st.session_state.get("wokwi_topic", DEFAULT_WOKWI_TOPIC))
        if cloud_res is not None:
            cloud_state, msg_id = cloud_res
            st.session_state["wk_last_cloud_id"] = msg_id
            st.session_state["wk_parsed"] = cloud_state
            st.session_state["wk_latest_state"] = cloud_state.to_dict()
            if cloud_state.crop != st.session_state.get("wk_last_cloud_crop"):
                st.session_state["wk_sync_crop"] = True
                st.session_state["wk_last_cloud_crop"] = cloud_state.crop
            if cloud_state.stage != st.session_state.get("wk_last_cloud_stage"):
                st.session_state["wk_sync_stage"] = True
                st.session_state["wk_last_cloud_stage"] = cloud_state.stage
            wk_state = cloud_state
            source_prefix = "Wokwi Live Wi-Fi"

    if wk_state is None:
        if st.session_state.get("wk_use_pasted", True) and isinstance(
            st.session_state.get("wk_parsed"), TelemetryState
        ):
            wk_state = st.session_state["wk_parsed"]
            if st.session_state.get("wk_last_cloud_id"):
                source_prefix = "Wokwi Live Wi-Fi"
        elif isinstance(st.session_state.get("wk_latest_state"), dict):
            wk_state = TelemetryState(**st.session_state["wk_latest_state"])

    if wk_state is None:
        return False

    ecs = extract_sensor_ecs(wk_state)
    if ecs is None:
        return False

    fw_ec, sw_ec = ecs
    apply_sensor_readings(
        fw_ec,
        sw_ec,
        f"{source_prefix} ({wk_state.src_low} & {wk_state.src_high})",
    )
    if wk_state.crop in CROP_DATA and st.session_state.pop("wk_sync_crop", False):
        set_synced_field("crop", wk_state.crop)
    if wk_state.stage in GROWTH_STAGES and st.session_state.pop("wk_sync_stage", False):
        set_synced_field("growth_stage", wk_state.stage)
    return True


@st.fragment(run_every=3)
def poll_wokwi_cloud_fragment() -> None:
    """Poll Wokwi ESP32 cloud relay every 3s and refresh dashboard on new readings."""
    topic = st.session_state.get("wokwi_topic", DEFAULT_WOKWI_TOPIC)
    cloud_res = fetch_latest_wokwi_cloud(topic)
    if cloud_res is None:
        st.caption(f"Listening for Wokwi Wi-Fi packets on topic `{topic}`...")
        return

    cloud_state, msg_id = cloud_res
    if msg_id and msg_id != st.session_state.get("wk_last_cloud_id"):
        st.session_state["wk_last_cloud_id"] = msg_id
        st.session_state["wk_parsed"] = cloud_state
        st.session_state["wk_latest_state"] = cloud_state.to_dict()
        if cloud_state.crop != st.session_state.get("wk_last_cloud_crop"):
            st.session_state["wk_sync_crop"] = True
            st.session_state["wk_last_cloud_crop"] = cloud_state.crop
        if cloud_state.stage != st.session_state.get("wk_last_cloud_stage"):
            st.session_state["wk_sync_stage"] = True
            st.session_state["wk_last_cloud_stage"] = cloud_state.stage
        st.session_state["wk_sync_requested"] = True
        st.rerun()
    st.caption(
        f"Connected to Wokwi Wi-Fi stream (`{topic}`) • Latest frame `{msg_id}`"
    )


def compute_target_ec_info(
    crop_name: str, stage: str, fw_ec: float, sw_ec: float
) -> dict:
    """Calculate crop-safe Targeted ECw (clamped within detected source EC range)."""
    crop_info = CROP_DATA[crop_name]
    ideal_ec = float(crop_info["stages"].get(stage, 1.7))
    max_ec = float(crop_info["max_ec"])

    if sw_ec <= fw_ec:
        return {
            "ideal_ec": ideal_ec,
            "max_ec": max_ec,
            "effective_ec": round(fw_ec, 2),
            "status": "invalid_sources",
        }
    if ideal_ec < fw_ec:
        return {
            "ideal_ec": ideal_ec,
            "max_ec": max_ec,
            "effective_ec": round(fw_ec, 2),
            "status": "clamped_low",
        }
    if ideal_ec > sw_ec:
        return {
            "ideal_ec": ideal_ec,
            "max_ec": max_ec,
            "effective_ec": round(sw_ec, 2),
            "status": "clamped_high",
        }
    return {
        "ideal_ec": ideal_ec,
        "max_ec": max_ec,
        "effective_ec": round(ideal_ec, 2),
        "status": "optimal",
    }


# Handle pending Wokwi frame load before any widgets instantiate
if st.session_state.pop("wk_sync_requested", False):
    set_synced_field("sensor_mode", "Wokwi Simulator Sync")
    st.session_state["wk_sync_crop"] = True
    st.session_state["wk_sync_stage"] = True
    sync_from_wokwi_state()
elif st.session_state["sensor_mode"] == "Wokwi Simulator Sync":
    sync_from_wokwi_state()

# Auto-calculate Targeted EC before widgets instantiate unless manual override is enabled
_target_info = compute_target_ec_info(
    st.session_state["crop"],
    st.session_state["growth_stage"],
    float(st.session_state["freshwater_ec"]),
    float(st.session_state["saline_ec"]),
)
if not st.session_state["manual_target_override"]:
    set_synced_field("target_ec", _target_info["effective_ec"])


def compute_blend_result(is_preview: bool = False) -> dict | None:
    """Validate inputs and compute saline % and remaining freshwater %."""
    fw_ec = float(st.session_state["freshwater_ec"])
    sw_ec = float(st.session_state["saline_ec"])
    tgt_ec = float(st.session_state["target_ec"])
    tot_vol = float(st.session_state["total_volume"])
    sel_crop = st.session_state["crop"]
    sel_stage = st.session_state["growth_stage"]
    crop_info = CROP_DATA[sel_crop]
    target_meta = compute_target_ec_info(sel_crop, sel_stage, fw_ec, sw_ec)

    if sw_ec <= fw_ec:
        return {"error": "Saline-water EC must be higher than freshwater EC."}

    if not (fw_ec <= tgt_ec <= sw_ec):
        return {
            "error": (
                f"Target EC ({tgt_ec:.2f} dS/m) must be between freshwater EC "
                f"({fw_ec:.2f} dS/m) and saline-water EC ({sw_ec:.2f} dS/m)."
            )
        }

    saline_fraction = (tgt_ec - fw_ec) / (sw_ec - fw_ec)
    saline_pct = round(saline_fraction * 100.0, 2)
    fresh_pct = round(100.0 - saline_pct, 2)
    saline_volume = tot_vol * saline_fraction
    fresh_volume = tot_vol - saline_volume
    est_tds_ppm = tgt_ec * 640.0

    return {
        "error": None,
        "is_preview": is_preview,
        "crop": sel_crop,
        "growth_stage": sel_stage,
        "crop_icon": crop_info["icon"],
        "crop_limit": crop_info["ece"],
        "ideal_ecw": target_meta["ideal_ec"],
        "max_ecw": target_meta["max_ec"],
        "target_status": target_meta["status"],
        "freshwater_ec": fw_ec,
        "saline_ec": sw_ec,
        "target_ec": tgt_ec,
        "total_volume": tot_vol,
        "saline_fraction": saline_fraction,
        "saline_pct": saline_pct,
        "fresh_pct": fresh_pct,
        "fresh_volume": fresh_volume,
        "saline_volume": saline_volume,
        "est_tds_ppm": est_tds_ppm,
        "sensor_source": st.session_state["sensor_source_note"],
        "sensor_time": st.session_state["sensor_read_time"],
    }


def run_calculation() -> None:
    """Run calculation from button click, update state, and append history."""
    outcome = compute_blend_result(is_preview=False)
    if outcome is None or outcome["error"]:
        st.session_state.calc_error = outcome["error"] if outcome else "Invalid input."
        return

    st.session_state.calc_error = None
    st.session_state.last_result = outcome
    st.session_state.history.append({
        "Time": datetime.now().strftime("%H:%M:%S"),
        "Crop": f"{outcome['crop']} ({outcome['growth_stage']})",
        "Fresh EC": round(outcome["freshwater_ec"], 2),
        "Saline EC": round(outcome["saline_ec"], 2),
        "Target EC": round(outcome["target_ec"], 2),
        "Saline (%)": round(outcome["saline_pct"], 2),
        "Freshwater (%)": round(outcome["fresh_pct"], 2),
        "Saline (L)": round(outcome["saline_volume"], 2),
        "Freshwater (L)": round(outcome["fresh_volume"], 2),
    })


live_res = compute_blend_result(is_preview=True)
st.session_state.last_result = (
    live_res if live_res and not live_res["error"] else None
)


# 6. PRECISION EC SPECTRUM & SALINITY BAR
def render_ec_spectrum(fresh_ec: float, target_ec: float, saline_ec: float) -> str:
    """Render an inline SVG salinity spectrum bar (0 to 10+ dS/m) with exact markers."""
    scale_max = max(10.0, saline_ec * 1.15)

    def to_x(val: float) -> float:
        clamped = max(0.0, min(scale_max, val))
        return 24.0 + (clamped / scale_max) * 712.0

    fx = to_x(fresh_ec)
    tx = to_x(target_ec)
    sx = to_x(saline_ec)
    w_low = to_x(0.7) - 24.0
    w_mod = to_x(3.0) - to_x(0.7)
    w_high = 736.0 - to_x(3.0)

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8" />
    <style>
      * {{ box-sizing: border-box; font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
      body {{ margin: 0; padding: 0; background: transparent; }}
      .spec-card {{
        background: #FFFFFF;
        border: 1px solid #E4DCF5;
        border-radius: 16px;
        padding: 14px 18px;
        color: #1E1B4B;
        box-shadow: 0 8px 24px rgba(76, 29, 149, 0.05);
      }}
      .spec-head {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 12px;
        font-weight: 800;
        color: #4C1D95;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        margin-bottom: 6px;
        flex-wrap: wrap;
        gap: 6px;
      }}
      .spec-note {{
        font-size: 11px;
        font-weight: 500;
        color: #6E6594;
        text-transform: none;
        letter-spacing: 0;
      }}
      svg {{ width: 100%; height: auto; display: block; }}
    </style>
    </head>
    <body>
      <div class="spec-card">
        <div class="spec-head">
          <span>Precision EC Blend Spectrum (0 – {scale_max:.1f} dS/m)</span>
          <span class="spec-note">General FAO irrigation-water salinity zones (distinct from soil ECe)</span>
        </div>
        <svg viewBox="0 0 760 88" xmlns="http://www.w3.org/2000/svg">
          <!-- Zones -->
          <rect x="24" y="34" width="{w_low:.1f}" height="14" rx="5" fill="#10B981" opacity="0.82"/>
          <rect x="{24 + w_low:.1f}" y="34" width="{w_mod:.1f}" height="14" fill="#F59E0B" opacity="0.82"/>
          <rect x="{24 + w_low + w_mod:.1f}" y="34" width="{w_high:.1f}" height="14" rx="5" fill="#E11D48" opacity="0.78"/>

          <!-- Active Blend Window -->
          <rect x="{fx:.1f}" y="31" width="{max(2.0, sx - fx):.1f}" height="20" rx="5" fill="rgba(109,40,217,0.08)" stroke="#4C1D95" stroke-width="1.6" stroke-dasharray="4 3"/>

          <!-- Fresh Marker -->
          <line x1="{fx:.1f}" y1="25" x2="{fx:.1f}" y2="55" stroke="#0284C7" stroke-width="2.5"/>
          <circle cx="{fx:.1f}" cy="41" r="4.5" fill="#0284C7" stroke="#FFFFFF" stroke-width="1.5"/>
          <text x="{fx:.1f}" y="18" text-anchor="middle" fill="#0369A1" font-size="10.5" font-weight="700">Fresh {fresh_ec:.2f}</text>

          <!-- Target Marker -->
          <line x1="{tx:.1f}" y1="21" x2="{tx:.1f}" y2="61" stroke="#5B21B6" stroke-width="3"/>
          <polygon points="{tx - 5:.1f},23 {tx + 5:.1f},23 {tx:.1f},30" fill="#5B21B6"/>
          <text x="{tx:.1f}" y="76" text-anchor="middle" fill="#4C1D95" font-size="11.5" font-weight="800">Target {target_ec:.2f} dS/m</text>

          <!-- Saline Marker -->
          <line x1="{sx:.1f}" y1="25" x2="{sx:.1f}" y2="55" stroke="#D97706" stroke-width="2.5"/>
          <circle cx="{sx:.1f}" cy="41" r="4.5" fill="#D97706" stroke="#FFFFFF" stroke-width="1.5"/>
          <text x="{sx:.1f}" y="18" text-anchor="middle" fill="#B45309" font-size="10.5" font-weight="700">Saline {saline_ec:.2f}</text>

          <!-- Zone Labels -->
          <text x="24" y="76" text-anchor="start" fill="#047857" font-size="9.5" font-weight="600">Low (&lt;0.7)</text>
          <text x="{24 + w_low + w_mod / 2:.1f}" y="61" text-anchor="middle" fill="#B45309" font-size="9.5" font-weight="600">Moderate (0.7–3.0)</text>
          <text x="736" y="76" text-anchor="end" fill="#BE123C" font-size="9.5" font-weight="600">High (&gt;3.0 dS/m)</text>
        </svg>
      </div>
    </body>
    </html>
    """


# 7. UPGRADED SCADA DIGITAL TWIN ANIMATION
def render_irrigation_animation(
    crop_name: str,
    crop_emoji: str,
    fresh_vol: float,
    saline_vol: float,
    total_vol: float,
    fresh_ec: float,
    saline_ec_val: float,
    target_ec_val: float,
    saline_frac: float,
) -> str:
    """Build a high-detail animated SVG SCADA hydraulic mixing & irrigation twin."""
    fresh_pct = (1.0 - saline_frac) * 100.0
    saline_pct = saline_frac * 100.0

    fresh_open = fresh_vol > 0
    saline_open = saline_vol > 0

    fresh_fill_h = max(18.0, min(108.0, 18.0 + fresh_pct * 0.90)) if fresh_open else 10.0
    saline_fill_h = max(18.0, min(108.0, 18.0 + saline_pct * 0.90)) if saline_open else 10.0
    fresh_fill_y = 172.0 - fresh_fill_h
    saline_fill_y = 382.0 - saline_fill_h

    # Smooth water color blend based on salinity fraction
    mix_r = int(14 + saline_frac * (217 - 14))
    mix_g = int(165 + saline_frac * (145 - 165))
    mix_b = int(233 + saline_frac * (45 - 233))
    mix_top_color = f"rgb({min(255, mix_r + 35)}, {min(255, mix_g + 35)}, {min(255, mix_b + 35)})"
    mix_bot_color = f"rgb({max(0, mix_r - 20)}, {max(0, mix_g - 30)}, {max(0, mix_b - 25)})"

    fresh_pipe_cls = "pipe-flow fresh-flow" if fresh_open else "pipe-closed"
    saline_pipe_cls = "pipe-flow saline-flow" if saline_open else "pipe-closed"
    fresh_valve_cls = "valve-spin-active" if fresh_open else "valve-spin-off"
    saline_valve_cls = "valve-spin-active" if saline_open else "valve-spin-off"
    fresh_bead_style = "" if fresh_open else "display:none;"
    saline_bead_style = "" if saline_open else "display:none;"
    fresh_jet_style = "" if fresh_open else "display:none;"
    saline_jet_style = "" if saline_open else "display:none;"

    fresh_status_txt = "OPEN" if fresh_open else "CLOSED"
    fresh_status_bg = "#10b981" if fresh_open else "#64748b"
    saline_status_txt = "OPEN" if saline_open else "CLOSED"
    saline_status_bg = "#f59e0b" if saline_open else "#64748b"

    fresh_dur = f"{max(0.45, 1.8 - (1.0 - saline_frac) * 1.15):.2f}s"
    saline_dur = f"{max(0.45, 1.8 - saline_frac * 1.15):.2f}s"
    fresh_bead_dur = f"{max(1.1, 3.0 - (1.0 - saline_frac) * 1.4):.2f}s"
    saline_bead_dur = f"{max(1.1, 3.0 - saline_frac * 1.4):.2f}s"

    safe_crop = html.escape(crop_name)

    template = """
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8" />
    <style>
      * { box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
      body { margin: 0; padding: 0; background: transparent; }

      .scada-wrap {
        background: linear-gradient(180deg, #FFFFFF 0%, #F9F6FF 100%);
        border: 1px solid #DFD5F5;
        border-radius: 18px;
        padding: 16px 18px 14px 18px;
        color: #1E1B4B;
        box-shadow: 0 10px 28px rgba(76, 29, 149, 0.06);
      }

      .scada-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 10px;
        flex-wrap: wrap;
        gap: 10px;
      }

      .scada-title {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 12.5px;
        font-weight: 800;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: #4C1D95;
      }

      .live-dot {
        width: 10px;
        height: 10px;
        border-radius: 50%;
        background: #10B981;
        box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.2);
        animation: livePulse 1.4s ease-in-out infinite;
      }

      .speed-controls {
        display: flex;
        align-items: center;
        gap: 6px;
      }

      .speed-btn {
        background: #F5F2FC;
        color: #4C1D95;
        border: 1px solid #D8CCF2;
        border-radius: 8px;
        padding: 5px 11px;
        font-size: 12px;
        font-weight: 700;
        cursor: pointer;
        transition: all 0.15s ease;
      }

      .speed-btn:hover { background: #EDE9FE; color: #2E1065; border-color: #8B5CF6; }
      .speed-btn.active {
        background: linear-gradient(135deg, #4C1D95, #6D28D9);
        border-color: #5B21B6;
        color: #FFFFFF;
        box-shadow: 0 4px 12px rgba(91, 33, 182, 0.22);
      }

      svg.diagram {
        width: 100%;
        max-height: 455px;
        height: auto;
        display: block;
      }

      .pipe-flow {
        fill: none;
        stroke-width: 7;
        stroke-linecap: round;
        stroke-dasharray: 12 14;
        animation: dashMove var(--pipe-dur, 1s) linear infinite;
      }

      .fresh-flow { stroke: #0EA5E9; --pipe-dur: __FRESH_DUR__; }
      .saline-flow { stroke: #F59E0B; --pipe-dur: __SALINE_DUR__; }
      .outlet-flow { stroke: #6D28D9; --pipe-dur: 0.85s; }

      .pipe-closed {
        fill: none;
        stroke: #CBD5E1;
        stroke-width: 5;
        stroke-dasharray: 4 6;
        opacity: 0.7;
      }

      /* Motion Path Fluid Beads */
      .bead-fresh {
        offset-path: path("M 185 110 L 315 110 L 315 178 L 395 178");
        animation: travelPath __FRESH_BEAD_DUR__ linear infinite;
      }

      .bead-saline {
        offset-path: path("M 185 320 L 315 320 L 315 252 L 395 252");
        animation: travelPath __SALINE_BEAD_DUR__ linear infinite;
      }

      .bead-outlet {
        offset-path: path("M 615 215 L 750 215 L 750 140 L 900 140");
        animation: travelPath 2.1s linear infinite;
      }

      .impeller {
        transform-origin: 505px 292px;
        animation: spin 1.15s linear infinite;
      }

      .impeller-halo {
        transform-origin: 505px 292px;
        animation: spinReverse 2.4s linear infinite;
      }

      .valve-spin-active {
        transform-box: fill-box;
        transform-origin: center;
        animation: valvePulse 1.8s ease-in-out infinite;
      }

      .valve-spin-off { opacity: 0.42; }

      .wave-1 { animation: waveShift 3.0s linear infinite; }
      .wave-2 { animation: waveShiftReverse 4.2s linear infinite; }
      .tank-wave { animation: smallWave 2.7s linear infinite; }

      .bubble {
        animation: bubbleRise var(--b-dur, 2.5s) ease-in infinite;
        animation-delay: var(--b-delay, 0s);
      }

      .drip {
        animation: dripFall 1.3s ease-in infinite;
        animation-delay: var(--d-delay, 0s);
      }

      .ripple {
        transform-box: fill-box;
        transform-origin: center;
        animation: rippleExpand 1.3s ease-out infinite;
        animation-delay: var(--r-delay, 0s);
      }

      .plant-sway {
        transform-box: fill-box;
        transform-origin: bottom center;
        animation: sway 3.4s ease-in-out infinite;
      }

      .probe-led {
        animation: livePulse 1.1s ease-in-out infinite;
      }

      /* Speed Controls */
      .speed-slow .pipe-flow { animation-duration: 2.4s !important; }
      .speed-slow .bead-fresh, .speed-slow .bead-saline, .speed-slow .bead-outlet { animation-duration: 4.5s !important; }
      .speed-slow .impeller { animation-duration: 2.6s !important; }
      .speed-slow .wave-1, .speed-slow .wave-2 { animation-duration: 6s !important; }
      .speed-slow .drip, .speed-slow .ripple { animation-duration: 2.4s !important; }

      .speed-fast .pipe-flow { animation-duration: 0.4s !important; }
      .speed-fast .bead-fresh, .speed-fast .bead-saline, .speed-fast .bead-outlet { animation-duration: 0.9s !important; }
      .speed-fast .impeller { animation-duration: 0.5s !important; }
      .speed-fast .wave-1, .speed-fast .wave-2 { animation-duration: 1.4s !important; }
      .speed-fast .drip, .speed-fast .ripple { animation-duration: 0.68s !important; }

      .paused * { animation-play-state: paused !important; }

      @keyframes dashMove {
        from { stroke-dashoffset: 52; }
        to { stroke-dashoffset: 0; }
      }

      @keyframes travelPath {
        0% { offset-distance: 0%; opacity: 0; }
        10% { opacity: 1; }
        90% { opacity: 1; }
        100% { offset-distance: 100%; opacity: 0; }
      }

      @keyframes spin {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
      }

      @keyframes spinReverse {
        from { transform: rotate(360deg); }
        to { transform: rotate(0deg); }
      }

      @keyframes valvePulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.11); }
      }

      @keyframes waveShift {
        from { transform: translateX(0px); }
        to { transform: translateX(-110px); }
      }

      @keyframes waveShiftReverse {
        from { transform: translateX(-110px); }
        to { transform: translateX(0px); }
      }

      @keyframes smallWave {
        from { transform: translateX(0px); }
        to { transform: translateX(-70px); }
      }

      @keyframes bubbleRise {
        0% { transform: translateY(0px) scale(0.7); opacity: 0; }
        20% { opacity: 0.9; }
        85% { opacity: 0.75; }
        100% { transform: translateY(-140px) scale(1.18); opacity: 0; }
      }

      @keyframes dripFall {
        0% { transform: translateY(0px); opacity: 0; }
        15% { opacity: 1; }
        85% { opacity: 0.95; }
        100% { transform: translateY(152px); opacity: 0; }
      }

      @keyframes rippleExpand {
        0% { transform: scale(0.3); opacity: 0; }
        70% { opacity: 0; }
        75% { transform: scale(0.4); opacity: 0.85; }
        100% { transform: scale(1.9); opacity: 0; }
      }

      @keyframes sway {
        0%, 100% { transform: rotate(-2.5deg); }
        50% { transform: rotate(2.5deg); }
      }

      @keyframes livePulse {
        0%, 100% { opacity: 1; transform: scale(1); }
        50% { opacity: 0.45; transform: scale(0.84); }
      }
    </style>
    </head>
    <body>
      <div id="scadaRoot" class="scada-wrap">
        <div class="scada-header">
          <div class="scada-title">
            <span class="live-dot"></span>
            <span>Live Hydraulic Mixing &amp; Irrigation Digital Twin</span>
          </div>
          <div class="speed-controls">
            <button class="speed-btn" onclick="setMode('speed-slow', this)">0.5x</button>
            <button class="speed-btn active" onclick="setMode('', this)">1x</button>
            <button class="speed-btn" onclick="setMode('speed-fast', this)">2x</button>
            <button class="speed-btn" onclick="setMode('paused', this)">Pause</button>
          </div>
        </div>

        <svg class="diagram" viewBox="0 0 960 430" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
              <path d="M 24 0 L 0 0 0 24" fill="none" stroke="#E9E2FA" stroke-width="0.9"/>
            </pattern>

            <linearGradient id="glassSheen" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stop-color="rgba(255,255,255,0.42)"/>
              <stop offset="28%" stop-color="rgba(255,255,255,0.08)"/>
              <stop offset="85%" stop-color="rgba(255,255,255,0.0)"/>
              <stop offset="100%" stop-color="rgba(255,255,255,0.22)"/>
            </linearGradient>

            <linearGradient id="freshGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#38BDF8"/>
              <stop offset="100%" stop-color="#0284C7"/>
            </linearGradient>

            <linearGradient id="salineGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#FBBF24"/>
              <stop offset="100%" stop-color="#D97706"/>
            </linearGradient>

            <linearGradient id="mixGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="__MIX_TOP__"/>
              <stop offset="100%" stop-color="__MIX_BOT__"/>
            </linearGradient>

            <filter id="glowCyan" x="-30%" y="-30%" width="160%" height="160%">
              <feGaussianBlur stdDeviation="2" result="blur"/>
              <feMerge>
                <feMergeNode in="blur"/>
                <feMergeNode in="SourceGraphic"/>
              </feMerge>
            </filter>

            <clipPath id="freshTankClip">
              <rect x="35" y="48" width="150" height="124" rx="10"/>
            </clipPath>

            <clipPath id="salineTankClip">
              <rect x="35" y="258" width="150" height="124" rx="10"/>
            </clipPath>

            <clipPath id="mixerClip">
              <rect x="395" y="92" width="220" height="248" rx="22"/>
            </clipPath>
          </defs>

          <rect x="0" y="0" width="960" height="430" rx="12" fill="#FAF8FF"/>
          <rect x="0" y="0" width="960" height="430" rx="12" fill="url(#grid)" opacity="0.85"/>

          <!-- FRESHWATER SOURCE TANK -->
          <text x="110" y="34" text-anchor="middle" fill="#0369A1" font-size="12" font-weight="800">FRESHWATER TANK</text>
          <rect x="35" y="48" width="150" height="124" rx="10" fill="#F2EEFB" stroke="#0284C7" stroke-width="2.5"/>
          <g clip-path="url(#freshTankClip)">
            <rect x="35" y="__FRESH_FILL_Y__" width="150" height="130" fill="url(#freshGrad)" opacity="0.9"/>
            <path class="tank-wave" d="M 35 __FRESH_FILL_Y__ Q 52.5 __FRESH_WAVE_HI__ 70 __FRESH_FILL_Y__ T 105 __FRESH_FILL_Y__ T 140 __FRESH_FILL_Y__ T 175 __FRESH_FILL_Y__ T 210 __FRESH_FILL_Y__ T 245 __FRESH_FILL_Y__ L 245 180 L 35 180 Z" fill="#E0F2FE" opacity="0.52"/>
            <rect x="35" y="48" width="150" height="124" fill="url(#glassSheen)"/>
          </g>
          <line x1="40" y1="80" x2="50" y2="80" stroke="#0369A1" stroke-width="1.2" opacity="0.55"/>
          <line x1="40" y1="110" x2="54" y2="110" stroke="#0369A1" stroke-width="1.2" opacity="0.55"/>
          <line x1="40" y1="140" x2="50" y2="140" stroke="#0369A1" stroke-width="1.2" opacity="0.55"/>
          <rect x="48" y="138" width="124" height="24" rx="6" fill="rgba(30, 27, 75, 0.88)"/>
          <text x="110" y="154" text-anchor="middle" fill="#FFFFFF" font-size="11.5" font-weight="700">__FRESH_VOL__ L (__FRESH_PCT__%)</text>
          <text x="110" y="191" text-anchor="middle" fill="#0369A1" font-size="11" font-weight="700">EC: __FRESH_EC__ dS/m</text>

          <!-- SALINE SOURCE TANK -->
          <text x="110" y="244" text-anchor="middle" fill="#B45309" font-size="12" font-weight="800">SALINE WATER TANK</text>
          <rect x="35" y="258" width="150" height="124" rx="10" fill="#F2EEFB" stroke="#D97706" stroke-width="2.5"/>
          <g clip-path="url(#salineTankClip)">
            <rect x="35" y="__SALINE_FILL_Y__" width="150" height="130" fill="url(#salineGrad)" opacity="0.88"/>
            <path class="tank-wave" d="M 35 __SALINE_FILL_Y__ Q 52.5 __SALINE_WAVE_HI__ 70 __SALINE_FILL_Y__ T 105 __SALINE_FILL_Y__ T 140 __SALINE_FILL_Y__ T 175 __SALINE_FILL_Y__ T 210 __SALINE_FILL_Y__ T 245 __SALINE_FILL_Y__ L 245 390 L 35 390 Z" fill="#FEF3C7" opacity="0.5"/>
            <rect x="35" y="258" width="150" height="124" fill="url(#glassSheen)"/>
          </g>
          <line x1="40" y1="290" x2="50" y2="290" stroke="#B45309" stroke-width="1.2" opacity="0.55"/>
          <line x1="40" y1="320" x2="54" y2="320" stroke="#B45309" stroke-width="1.2" opacity="0.55"/>
          <line x1="40" y1="350" x2="50" y2="350" stroke="#B45309" stroke-width="1.2" opacity="0.55"/>
          <rect x="48" y="348" width="124" height="24" rx="6" fill="rgba(30, 27, 75, 0.88)"/>
          <text x="110" y="364" text-anchor="middle" fill="#FFFFFF" font-size="11.5" font-weight="700">__SALINE_VOL__ L (__SALINE_PCT__%)</text>
          <text x="110" y="401" text-anchor="middle" fill="#B45309" font-size="11" font-weight="700">EC: __SALINE_EC__ dS/m</text>

          <!-- PIPELINES & VALVES -->
          <path d="M 185 110 L 315 110 L 315 178 L 395 178" fill="none" stroke="#DDD4F4" stroke-width="15" stroke-linejoin="round"/>
          <path d="M 185 110 L 315 110 L 315 178 L 395 178" class="__FRESH_PIPE_CLS__" stroke-linejoin="round"/>

          <path d="M 185 320 L 315 320 L 315 252 L 395 252" fill="none" stroke="#DDD4F4" stroke-width="15" stroke-linejoin="round"/>
          <path d="M 185 320 L 315 320 L 315 252 L 395 252" class="__SALINE_PIPE_CLS__" stroke-linejoin="round"/>

          <!-- Moving Fluid Beads on Inlet Pipes -->
          <g style="__FRESH_BEAD_STYLE__" filter="url(#glowCyan)">
            <circle class="bead-fresh" r="4.5" fill="#FFFFFF" stroke="#0284C7" stroke-width="1.5" style="animation-delay:0s;"/>
            <circle class="bead-fresh" r="4" fill="#E0F2FE" stroke="#0284C7" stroke-width="1.2" style="animation-delay:-0.9s;"/>
            <circle class="bead-fresh" r="4.5" fill="#FFFFFF" stroke="#0284C7" stroke-width="1.5" style="animation-delay:-1.8s;"/>
          </g>
          <g style="__SALINE_BEAD_STYLE__" filter="url(#glowCyan)">
            <circle class="bead-saline" r="4.5" fill="#FFFFFF" stroke="#D97706" stroke-width="1.5" style="animation-delay:0s;"/>
            <circle class="bead-saline" r="4" fill="#FEF3C7" stroke="#D97706" stroke-width="1.2" style="animation-delay:-0.9s;"/>
            <circle class="bead-saline" r="4.5" fill="#FFFFFF" stroke="#D97706" stroke-width="1.5" style="animation-delay:-1.8s;"/>
          </g>

          <!-- Fresh Valve & Flowmeter Pill -->
          <g class="__FRESH_VALVE_CLS__">
            <circle cx="255" cy="110" r="18" fill="#FFFFFF" stroke="__FRESH_STATUS_BG__" stroke-width="3.5"/>
            <line x1="244" y1="110" x2="266" y2="110" stroke="#2E1065" stroke-width="2.5"/>
            <line x1="255" y1="99" x2="255" y2="121" stroke="#2E1065" stroke-width="2.5"/>
          </g>
          <rect x="225" y="70" width="60" height="18" rx="9" fill="__FRESH_STATUS_BG__"/>
          <text x="255" y="83" text-anchor="middle" fill="#FFFFFF" font-size="10" font-weight="800">__FRESH_STATUS__</text>
          <rect x="302" y="132" width="76" height="20" rx="6" fill="#FFFFFF" stroke="#0284C7" stroke-width="1.2"/>
          <text x="340" y="146" text-anchor="middle" fill="#0369A1" font-size="10" font-weight="700">__FRESH_PCT__% Flow</text>

          <!-- Saline Valve & Flowmeter Pill -->
          <g class="__SALINE_VALVE_CLS__">
            <circle cx="255" cy="320" r="18" fill="#FFFFFF" stroke="__SALINE_STATUS_BG__" stroke-width="3.5"/>
            <line x1="244" y1="320" x2="266" y2="320" stroke="#2E1065" stroke-width="2.5"/>
            <line x1="255" y1="309" x2="255" y2="331" stroke="#2E1065" stroke-width="2.5"/>
          </g>
          <rect x="225" y="280" width="60" height="18" rx="9" fill="__SALINE_STATUS_BG__"/>
          <text x="255" y="293" text-anchor="middle" fill="#FFFFFF" font-size="10" font-weight="800">__SALINE_STATUS__</text>
          <rect x="302" y="276" width="76" height="20" rx="6" fill="#FFFFFF" stroke="#D97706" stroke-width="1.2"/>
          <text x="340" y="290" text-anchor="middle" fill="#B45309" font-size="10" font-weight="700">__SALINE_PCT__% Flow</text>

          <!-- CENTRAL MIXING CHAMBER -->
          <rect x="470" y="42" width="70" height="30" rx="8" fill="#4C1D95" stroke="#6D28D9" stroke-width="1.5"/>
          <circle class="probe-led" cx="526" cy="57" r="4.5" fill="#34D399"/>
          <text x="498" y="61" text-anchor="middle" fill="#FFFFFF" font-size="9.5" font-weight="800">MIXER</text>
          <text x="505" y="32" text-anchor="middle" fill="#4C1D95" font-size="12" font-weight="800">MIXING CHAMBER</text>

          <!-- Submerged EC Sensor Probe -->
          <line x1="572" y1="74" x2="572" y2="232" stroke="#6E6594" stroke-width="3"/>
          <rect x="554" y="66" width="36" height="16" rx="4" fill="#FFFFFF" stroke="#6D28D9" stroke-width="1.5"/>
          <text x="572" y="77" text-anchor="middle" fill="#4C1D95" font-size="8.5" font-weight="800">EC</text>

          <!-- Agitator Shaft -->
          <line x1="505" y1="72" x2="505" y2="292" stroke="#6E6594" stroke-width="4.5"/>
          <rect x="395" y="92" width="220" height="248" rx="22" fill="#F2EEFB" stroke="#5B21B6" stroke-width="3"/>

          <g clip-path="url(#mixerClip)">
            <rect x="395" y="155" width="220" height="190" fill="url(#mixGrad)" opacity="0.9"/>
            <path class="wave-2" d="M 380 155 Q 407.5 141 435 155 T 490 155 T 545 155 T 600 155 T 655 155 T 710 155 T 765 155 L 765 345 L 380 345 Z" fill="rgba(255,255,255,0.28)"/>
            <path class="wave-1" d="M 380 158 Q 407.5 171 435 158 T 490 158 T 545 158 T 600 158 T 655 158 T 710 158 T 765 158 L 765 345 L 380 345 Z" fill="rgba(255,255,255,0.34)"/>

            <!-- Inlet Cascade Streams -->
            <path style="__FRESH_JET_STYLE__" d="M 395 178 Q 420 182 428 212" fill="none" stroke="#E0F2FE" stroke-width="5" stroke-linecap="round" opacity="0.85"/>
            <path style="__SALINE_JET_STYLE__" d="M 395 252 Q 422 256 432 280" fill="none" stroke="#FEF3C7" stroke-width="5" stroke-linecap="round" opacity="0.85"/>

            <!-- Sensor Probe Tip Glow -->
            <circle class="probe-led" cx="572" cy="232" r="5" fill="#10B981" stroke="#FFFFFF" stroke-width="1.5"/>

            <!-- Rising Bubbles -->
            <circle class="bubble" cx="435" cy="312" r="4" fill="rgba(255,255,255,0.75)" style="--b-dur:2.4s; --b-delay:0s;"/>
            <circle class="bubble" cx="468" cy="322" r="3" fill="rgba(255,255,255,0.65)" style="--b-dur:2.9s; --b-delay:0.6s;"/>
            <circle class="bubble" cx="540" cy="315" r="4.5" fill="rgba(255,255,255,0.7)" style="--b-dur:2.2s; --b-delay:1.1s;"/>
            <circle class="bubble" cx="578" cy="322" r="3.5" fill="rgba(255,255,255,0.62)" style="--b-dur:2.7s; --b-delay:0.3s;"/>
            <circle class="bubble" cx="505" cy="308" r="3" fill="rgba(255,255,255,0.78)" style="--b-dur:2.0s; --b-delay:1.5s;"/>

            <!-- Vortex Halo + Spinning Impeller -->
            <circle class="impeller-halo" cx="505" cy="292" r="36" fill="none" stroke="rgba(255,255,255,0.4)" stroke-width="2" stroke-dasharray="10 8"/>
            <g class="impeller">
              <ellipse cx="477" cy="292" rx="26" ry="7" fill="#FFFFFF" opacity="0.95"/>
              <ellipse cx="533" cy="292" rx="26" ry="7" fill="#FFFFFF" opacity="0.95"/>
              <ellipse cx="505" cy="264" rx="7" ry="26" fill="#EDE9FE" opacity="0.92"/>
              <ellipse cx="505" cy="320" rx="7" ry="26" fill="#EDE9FE" opacity="0.92"/>
              <circle cx="505" cy="292" r="9.5" fill="#4C1D95" stroke="#FFFFFF" stroke-width="2.5"/>
            </g>

            <!-- Specular Glass Reflection -->
            <rect x="395" y="92" width="220" height="248" fill="url(#glassSheen)"/>
          </g>

          <!-- Mixing Chamber Readout Badge -->
          <rect x="412" y="352" width="186" height="48" rx="11" fill="#FFFFFF" stroke="#C4B5FD" stroke-width="1.6"/>
          <text x="505" y="372" text-anchor="middle" fill="#4C1D95" font-size="12.5" font-weight="800">Target EC: __TARGET_EC__ dS/m</text>
          <text x="505" y="390" text-anchor="middle" fill="#52487A" font-size="11" font-weight="600">Total Batch: __TOTAL_VOL__ L</text>

          <!-- OUTLET & CROP IRRIGATION ZONE -->
          <path d="M 615 215 L 750 215 L 750 140 L 900 140" fill="none" stroke="#DDD4F4" stroke-width="15" stroke-linejoin="round"/>
          <path d="M 615 215 L 750 215 L 750 140 L 900 140" class="pipe-flow outlet-flow" stroke-linejoin="round"/>

          <g filter="url(#glowCyan)">
            <circle class="bead-outlet" r="4.5" fill="#FFFFFF" stroke="#6D28D9" stroke-width="1.5" style="animation-delay:0s;"/>
            <circle class="bead-outlet" r="4" fill="#EDE9FE" stroke="#6D28D9" stroke-width="1.2" style="animation-delay:-0.7s;"/>
            <circle class="bead-outlet" r="4.5" fill="#FFFFFF" stroke="#6D28D9" stroke-width="1.5" style="animation-delay:-1.4s;"/>
          </g>

          <g class="valve-spin-active">
            <circle cx="678" cy="215" r="17" fill="#FFFFFF" stroke="#6D28D9" stroke-width="3.5"/>
            <line x1="668" y1="215" x2="688" y2="215" stroke="#2E1065" stroke-width="2.5"/>
            <line x1="678" y1="205" x2="678" y2="225" stroke="#2E1065" stroke-width="2.5"/>
          </g>
          <rect x="644" y="176" width="68" height="18" rx="9" fill="#5B21B6"/>
          <text x="678" y="189" text-anchor="middle" fill="#FFFFFF" font-size="10" font-weight="800">IRRIGATE</text>

          <!-- Drip Emitters -->
          <rect x="780" y="144" width="12" height="11" rx="2.5" fill="#6E6594"/>
          <rect x="832" y="144" width="12" height="11" rx="2.5" fill="#6E6594"/>
          <rect x="884" y="144" width="12" height="11" rx="2.5" fill="#6E6594"/>

          <!-- Crop Field Card -->
          <rect x="752" y="232" width="180" height="160" rx="16" fill="#F0FDF4" stroke="#16A34A" stroke-width="2"/>
          <path d="M 754 338 L 930 338 L 930 375 Q 930 390 915 390 L 769 390 Q 754 390 754 375 Z" fill="#5C2D0C" opacity="0.9"/>

          <!-- Expanding Soil Moisture Ripples -->
          <ellipse class="ripple" cx="786" cy="340" rx="11" ry="3.5" fill="none" stroke="#0EA5E9" stroke-width="1.6" style="--r-delay:0s;"/>
          <ellipse class="ripple" cx="838" cy="340" rx="11" ry="3.5" fill="none" stroke="#0EA5E9" stroke-width="1.6" style="--r-delay:0.43s;"/>
          <ellipse class="ripple" cx="890" cy="340" rx="11" ry="3.5" fill="none" stroke="#0EA5E9" stroke-width="1.6" style="--r-delay:0.86s;"/>

          <!-- Falling Water Drops -->
          <path class="drip" d="M 786 158 C 782 165 782 171 786 171 C 790 171 790 165 786 158 Z" fill="#0EA5E9" style="--d-delay:0s;"/>
          <path class="drip" d="M 838 158 C 834 165 834 171 838 171 C 842 171 842 165 838 158 Z" fill="#0EA5E9" style="--d-delay:0.43s;"/>
          <path class="drip" d="M 890 158 C 886 165 886 171 890 171 C 894 171 894 165 890 158 Z" fill="#0EA5E9" style="--d-delay:0.86s;"/>

          <!-- Swaying Crops -->
          <g class="plant-sway">
            <path d="M 792 338 Q 788 306 776 296" fill="none" stroke="#16A34A" stroke-width="3.5" stroke-linecap="round"/>
            <path d="M 792 338 Q 798 303 810 294" fill="none" stroke="#22C55E" stroke-width="3.5" stroke-linecap="round"/>
            <path d="M 842 338 Q 838 298 824 286" fill="none" stroke="#16A34A" stroke-width="4" stroke-linecap="round"/>
            <path d="M 842 338 Q 848 294 862 286" fill="none" stroke="#22C55E" stroke-width="4" stroke-linecap="round"/>
            <path d="M 892 338 Q 888 306 876 296" fill="none" stroke="#16A34A" stroke-width="3.5" stroke-linecap="round"/>
            <path d="M 892 338 Q 898 303 910 294" fill="none" stroke="#22C55E" stroke-width="3.5" stroke-linecap="round"/>
          </g>

          <text x="842" y="266" text-anchor="middle" fill="#14532D" font-size="14" font-weight="800">__CROP_ICON__ __CROP_NAME__</text>
          <text x="842" y="369" text-anchor="middle" fill="#FEF3C7" font-size="11" font-weight="700">Irrigating @ __TARGET_EC__ dS/m</text>
        </svg>
      </div>

      <script>
        function setMode(cls, btn) {
          const root = document.getElementById("scadaRoot");
          root.className = "scada-wrap" + (cls ? " " + cls : "");
          document.querySelectorAll(".speed-btn").forEach(b => b.classList.remove("active"));
          btn.classList.add("active");
        }
      </script>
    </body>
    </html>
    """

    replacements = {
        "__FRESH_DUR__": fresh_dur,
        "__SALINE_DUR__": saline_dur,
        "__FRESH_BEAD_DUR__": fresh_bead_dur,
        "__SALINE_BEAD_DUR__": saline_bead_dur,
        "__FRESH_BEAD_STYLE__": fresh_bead_style,
        "__SALINE_BEAD_STYLE__": saline_bead_style,
        "__FRESH_JET_STYLE__": fresh_jet_style,
        "__SALINE_JET_STYLE__": saline_jet_style,
        "__MIX_TOP__": mix_top_color,
        "__MIX_BOT__": mix_bot_color,
        "__FRESH_FILL_Y__": f"{fresh_fill_y:.1f}",
        "__FRESH_WAVE_HI__": f"{fresh_fill_y - 7.0:.1f}",
        "__SALINE_FILL_Y__": f"{saline_fill_y:.1f}",
        "__SALINE_WAVE_HI__": f"{saline_fill_y - 7.0:.1f}",
        "__FRESH_VOL__": f"{fresh_vol:.1f}",
        "__FRESH_PCT__": f"{fresh_pct:.0f}",
        "__FRESH_EC__": f"{fresh_ec:.1f}",
        "__SALINE_VOL__": f"{saline_vol:.1f}",
        "__SALINE_PCT__": f"{saline_pct:.0f}",
        "__SALINE_EC__": f"{saline_ec_val:.1f}",
        "__FRESH_PIPE_CLS__": fresh_pipe_cls,
        "__SALINE_PIPE_CLS__": saline_pipe_cls,
        "__FRESH_VALVE_CLS__": fresh_valve_cls,
        "__SALINE_VALVE_CLS__": saline_valve_cls,
        "__FRESH_STATUS_BG__": fresh_status_bg,
        "__FRESH_STATUS__": fresh_status_txt,
        "__SALINE_STATUS_BG__": saline_status_bg,
        "__SALINE_STATUS__": saline_status_txt,
        "__TARGET_EC__": f"{target_ec_val:.2f}",
        "__TOTAL_VOL__": f"{total_vol:.1f}",
        "__CROP_ICON__": crop_emoji,
        "__CROP_NAME__": safe_crop,
    }
    for key, val in replacements.items():
        template = template.replace(key, val)
    return template


# 8. LEFT-SIDE NAVIGATION & QUICK-ACCESS PANEL
with st.sidebar:
    st.markdown(
        """
        <div class="sb-brand">
          <div class="sb-brand-title">🌱 AgroSalinity Monitor</div>
          <div class="sb-brand-sub">Scientific Irrigation Control Console</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("#### 🧭 Control & Navigation")

    nav_view = st.radio(
        "Dashboard View",
        [
            "🏠 Full Dashboard",
            "🌾 Crop & Water Setup",
            "💧 Mixing & Live Animation",
            "📜 Calculation History",
        ],
        key="nav_view"
    )

    if nav_view == "🏠 Full Dashboard":
        st.caption("Jump to dashboard section:")
        st.markdown(
            """
            <div class="nav-links">
              <a href="#crop-selection" target="_self">🌾 Crop Selection</a>
              <a href="#water-quality" target="_self">💧 Water Quality Inputs</a>
              <a href="#mixing-config" target="_self">⚙️ Water Mixing Config</a>
              <a href="#results-animation" target="_self">📊 Results &amp; Live Twin</a>
              <a href="#ratio-valves" target="_self">⚖️ Ratio &amp; Valve Telemetry</a>
              <a href="#water-status" target="_self">⚠️ Water Quality Status</a>
              <a href="#history" target="_self">📜 Calculation History</a>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.divider()
    st.markdown("### ⚡ Quick Access")

    st.selectbox(
        "Language / மொழி",
        ["English", "தமிழ்"],
        key="sb_language",
        on_change=sync_field,
        args=("sb_language", "language"),
    )

    st.selectbox(
        "Crop",
        list(CROP_DATA.keys()),
        key="sb_crop",
        on_change=sync_field,
        args=("sb_crop", "crop"),
    )

    st.selectbox(
        "Growth Stage",
        GROWTH_STAGES,
        key="sb_growth_stage",
        on_change=sync_field,
        args=("sb_growth_stage", "growth_stage"),
    )

    if st.session_state["sensor_mode"] == "Simulated EC Sensors":
        st.button(
            "📡 Detect Sensor EC",
            key="sb_detect_btn",
            width="stretch",
            on_click=detect_simulated_sensors,
        )
    elif st.session_state["sensor_mode"] == "Wokwi Simulator Sync":
        st.button(
            "🔄 Sync Wokwi Sensors",
            key="sb_wokwi_btn",
            width="stretch",
            on_click=sync_from_wokwi_state,
            kwargs={"fetch_cloud": True},
        )

    manual_ec_mode = st.session_state["sensor_mode"] == "Manual Override"
    manual_target_mode = st.session_state["manual_target_override"]

    with st.expander("Adjust Water & Mixing Values", expanded=False):
        st.number_input(
            "Freshwater EC (dS/m)",
            min_value=0.0,
            max_value=20.0,
            step=0.1,
            key="sb_freshwater_ec",
            disabled=not manual_ec_mode,
            on_change=sync_field,
            args=("sb_freshwater_ec", "freshwater_ec"),
        )
        st.number_input(
            "Saline Water EC (dS/m)",
            min_value=0.0,
            max_value=50.0,
            step=0.1,
            key="sb_saline_ec",
            disabled=not manual_ec_mode,
            on_change=sync_field,
            args=("sb_saline_ec", "saline_ec"),
        )
        st.number_input(
            "Total Volume (L)",
            min_value=1.0,
            max_value=100000.0,
            step=10.0,
            key="sb_total_volume",
            on_change=sync_field,
            args=("sb_total_volume", "total_volume"),
        )
        st.number_input(
            "Targeted EC (dS/m)",
            min_value=0.0,
            max_value=50.0,
            step=0.1,
            key="sb_target_ec",
            disabled=not manual_target_mode,
            on_change=sync_field,
            args=("sb_target_ec", "target_ec"),
        )

    if st.button("⚡ Calculate & Save Run", type="primary", width="stretch", key="sb_calc"):
        run_calculation()

    st.divider()
    active_crop = st.session_state["crop"]
    active_stage = st.session_state["growth_stage"]
    active_icon = CROP_DATA[active_crop]["icon"]
    sb_res = st.session_state.last_result
    if sb_res is not None:
        sb_split = f"Saline: {sb_res['saline_pct']:.1f}% | Fresh: {sb_res['fresh_pct']:.1f}%"
    else:
        sb_split = "Check source EC range"
    st.markdown(
        f"""
        <div class="sb-summary-card">
            <strong>Active Telemetry</strong><br/>
            Crop: {active_icon} {html.escape(active_crop)} ({html.escape(active_stage)})<br/>
            Fresh / Saline Sensor: {st.session_state['freshwater_ec']:.2f} / {st.session_state['saline_ec']:.2f} dS/m<br/>
            Targeted EC: {st.session_state['target_ec']:.2f} dS/m<br/>
            Blend Split: {sb_split}<br/>
            Batch Volume: {st.session_state['total_volume']:.1f} L
        </div>
        """,
        unsafe_allow_html=True,
    )


# 9. LOCALIZED LABELS FOR MAIN DASHBOARD
if st.session_state["language"] == "தமிழ்":
    crop_label = "பயிரை தேர்ந்தெடுக்கவும்"
    water_label = "மொத்த நீரின் அளவு (லிட்டர்)"
else:
    crop_label = "Select your crop"
    water_label = "Total water volume (Litres)"


# 10. HERO HEADER BANNER
active_res = st.session_state.last_result
badge_text = "Live Simulation Active" if active_res is not None else "Standby Mode"
st.markdown(
    f"""
    <div class="hero-banner">
      <div>
        <div class="hero-eyebrow">Precision Hydro-Agronomy &amp; Salinity Telemetry</div>
        <div class="hero-title">🌱 Smart Salt-Water Crop Analysis</div>
        <p class="hero-sub">Real-Time Hydraulic Digital Twin • Precision EC Blending • Crop ECe Advisory</p>
      </div>
      <div class="hero-badge">
        <span class="hero-badge-dot"></span>
        <span>{badge_text}</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# 11. DASHBOARD SECTION VISIBILITY FLAGS
show_setup = nav_view in ("🏠 Full Dashboard", "🌾 Crop & Water Setup")
show_results = nav_view in ("🏠 Full Dashboard", "💧 Mixing & Live Animation")
show_history = nav_view in ("🏠 Full Dashboard", "📜 Calculation History")


# 12. SETUP & INPUT SECTIONS (ON MAIN DASHBOARD)
if show_setup:
    with st.container(border=True):
        top_left, top_right = st.columns([1, 2])
        with top_left:
            st.markdown('<span class="sec-pill">Localization</span>', unsafe_allow_html=True)
            st.selectbox(
                "Select Language / மொழியை தேர்ந்தெடுக்கவும்",
                ["English", "தமிழ்"],
                key="main_language",
                on_change=sync_field,
                args=("main_language", "language"),
            )

        with top_right:
            st.markdown('<span class="sec-pill">Step 1 • Crop &amp; Growth Stage</span>', unsafe_allow_html=True)
            st.subheader("🌾 Crop Selection", anchor="crop-selection")
            c_sel, c_stg, c_ref = st.columns([1.2, 1.3, 1.0])
            with c_sel:
                crop = st.selectbox(
                    crop_label,
                    list(CROP_DATA.keys()),
                    key="main_crop",
                    on_change=sync_field,
                    args=("main_crop", "crop"),
                )
            with c_stg:
                stage = st.segmented_control(
                    "Growth stage (FAO-29)",
                    GROWTH_STAGES,
                    required=True,
                    key="main_growth_stage",
                    on_change=sync_field,
                    args=("main_growth_stage", "growth_stage"),
                )
                if stage is None:
                    stage = st.session_state["growth_stage"]
            with c_ref:
                ideal_ecw = CROP_DATA[crop]["stages"][stage]
                st.metric(f"Ideal Crop ECw ({stage})", f"{ideal_ecw:.2f} dS/m")

            crop_limit = CROP_DATA[crop]["ece"]
            if crop_limit is not None:
                st.caption(
                    f"Soil salinity reference (ECe): {crop_limit:.1f} dS/m • "
                    f"FAO-29 safe irrigation Target ECw ({stage}): {ideal_ecw:.2f} dS/m "
                    f"(Max: {CROP_DATA[crop]['max_ec']:.2f} dS/m)."
                )
            else:
                st.caption(
                    f"FAO-29 irrigation Target ECw ({stage}): {ideal_ecw:.2f} dS/m "
                    f"(Max: {CROP_DATA[crop]['max_ec']:.2f} dS/m). "
                    "Validate soil ECe against local guidance."
                )

    with st.container(border=True):
        st.markdown('<span class="sec-pill">Step 2 • Live Sensor EC Detection</span>', unsafe_allow_html=True)
        st.subheader("📡 EC Sensor Retrieval & Targeted Blend Setup", anchor="water-quality")

        src_col, btn_col = st.columns([2.2, 1.2], vertical_alignment="bottom")
        with src_col:
            sensor_mode = st.segmented_control(
                "Sensor data source",
                SENSOR_MODES,
                required=True,
                key="main_sensor_mode",
                on_change=sync_field,
                args=("main_sensor_mode", "sensor_mode"),
            )
            if sensor_mode is None:
                sensor_mode = st.session_state["sensor_mode"]
        with btn_col:
            if sensor_mode == "Simulated EC Sensors":
                st.button(
                    "📡 Detect Sensor EC Readings",
                    key="main_detect_btn",
                    type="primary",
                    width="stretch",
                    on_click=detect_simulated_sensors,
                )
            elif sensor_mode == "Wokwi Simulator Sync":
                st.button(
                    "🔄 Sync Wokwi Sensor Readings",
                    key="main_wokwi_btn",
                    type="primary",
                    width="stretch",
                    on_click=sync_from_wokwi_state,
                    kwargs={"fetch_cloud": True},
                )
            else:
                st.caption("Manual sensor input mode active.")

        if sensor_mode == "Wokwi Simulator Sync":
            wk_c1, wk_c2 = st.columns([1.4, 1.6], vertical_alignment="bottom")
            with wk_c1:
                st.toggle(
                    "Auto-sync live Wokwi Wi-Fi stream (every 3s)",
                    key="wokwi_auto_poll",
                    persist_state="session",
                )
            with wk_c2:
                st.text_input(
                    "Wokwi Stream Topic (ntfy.sh)",
                    key="wokwi_topic",
                    persist_state="session",
                )
            if st.session_state["wokwi_auto_poll"]:
                poll_wokwi_cloud_fragment()

        st.caption(
            f"Active Sensor Source: **{st.session_state['sensor_source_note']}** • "
            f"Last Retrieved: `{st.session_state['sensor_read_time']}`"
        )

        manual_ec = sensor_mode == "Manual Override"
        w_col, m_col = st.columns(2)

        with w_col:
            st.number_input(
                "Detected Freshwater Sensor EC (dS/m)",
                min_value=0.0,
                max_value=20.0,
                step=0.05,
                key="main_freshwater_ec",
                disabled=not manual_ec,
                on_change=sync_field,
                args=("main_freshwater_ec", "freshwater_ec"),
            )
            st.number_input(
                "Detected Saline Water Sensor EC (dS/m)",
                min_value=0.0,
                max_value=50.0,
                step=0.05,
                key="main_saline_ec",
                disabled=not manual_ec,
                on_change=sync_field,
                args=("main_saline_ec", "saline_ec"),
            )

        with m_col:
            st.subheader("⚙️ Calculated Target EC & Volume", anchor="mixing-config")
            st.number_input(
                water_label,
                min_value=1.0,
                max_value=100000.0,
                step=10.0,
                key="main_total_volume",
                on_change=sync_field,
                args=("main_total_volume", "total_volume"),
            )
            st.number_input(
                "Calculated Targeted EC (dS/m)",
                min_value=0.0,
                max_value=50.0,
                step=0.05,
                key="main_target_ec",
                disabled=not st.session_state["manual_target_override"],
                on_change=sync_field,
                args=("main_target_ec", "target_ec"),
            )
            st.toggle(
                "Manual Target EC override",
                key="manual_target_override",
            )

        # Explain how Target EC was calculated
        t_status = _target_info["status"]
        if t_status == "optimal":
            st.caption(
                f"Targeted EC auto-calculated as **{st.session_state['target_ec']:.2f} dS/m** "
                f"from {crop} ({stage}) FAO-29 irrigation tolerance."
            )
        elif t_status == "clamped_low":
            st.warning(
                f"Detected Freshwater EC ({st.session_state['freshwater_ec']:.2f} dS/m) exceeds "
                f"{crop} ({stage}) ideal ECw ({_target_info['ideal_ec']:.2f} dS/m). "
                f"Targeted EC set to Freshwater EC ({st.session_state['target_ec']:.2f} dS/m) — 0% saline water."
            )
        elif t_status == "clamped_high":
            st.info(
                f"Detected Saline EC ({st.session_state['saline_ec']:.2f} dS/m) is already below "
                f"{crop} ({stage}) ideal ECw ({_target_info['ideal_ec']:.2f} dS/m). "
                f"Targeted EC set to Saline EC ({st.session_state['target_ec']:.2f} dS/m) — 100% saline water."
            )

        # Live precision blend feasibility strip
        preview = compute_blend_result(is_preview=True)
        if preview and preview["error"]:
            st.markdown(
                f'<div class="blend-strip-warn">⚠️ {html.escape(preview["error"])}</div>',
                unsafe_allow_html=True,
            )
        elif preview:
            st.markdown(
                f'<div class="blend-strip-ok">✓ Sensors Retrieved '
                f'(Fresh: {preview["freshwater_ec"]:.2f} dS/m | Saline: {preview["saline_ec"]:.2f} dS/m) '
                f'→ Targeted EC: {preview["target_ec"]:.2f} dS/m '
                f'→ <b>Saline Water: {preview["saline_pct"]:.2f}% ({preview["saline_volume"]:.2f} L)</b> '
                f'| <b>Remaining Freshwater: {preview["fresh_pct"]:.2f}% ({preview["fresh_volume"]:.2f} L)</b></div>',
                unsafe_allow_html=True,
            )

        if st.button("Calculate & Save Water Mixing Run", type="primary", width="stretch", key="main_calc"):
            run_calculation()


# Display validation error if any
if st.session_state.calc_error:
    st.error(st.session_state.calc_error)


# 13. RESULTS & LIVE ANIMATION SECTIONS
if show_results:
    res = st.session_state.last_result

    if res is not None:
        st.markdown('<span class="sec-pill">Telemetry &amp; Digital Twin</span>', unsafe_allow_html=True)
        st.subheader("📊 Water Mixing Results & Live Animation", anchor="results-animation")

        if res.get("is_preview"):
            st.caption("Showing live baseline simulation. Click **Calculate Water Mixing** to commit this run to History.")

        fresh_pct = res["fresh_pct"]
        saline_pct = res["saline_pct"]
        fresh_ml = res["fresh_volume"] * 1000.0
        saline_ml = res["saline_volume"] * 1000.0
        ece_note = f"Soil ECe ref: {res['crop_limit']:.1f} dS/m" if res["crop_limit"] is not None else "No ECe threshold set"

        # Retrieved Sensor Readings -> Calculated Target EC Pipeline
        st.markdown(
            f"""
            <div class="sensor-grid">
              <div class="sensor-card" style="--accent: #0284C7;">
                <div class="kpi-label">Detected Freshwater EC (Sensor)</div>
                <div class="kpi-value">{res['freshwater_ec']:.2f} dS/m</div>
                <div class="kpi-sub">Source: {html.escape(res['sensor_source'])}</div>
              </div>
              <div class="sensor-card" style="--accent: #D97706;">
                <div class="kpi-label">Detected Saline Water EC (Sensor)</div>
                <div class="kpi-value">{res['saline_ec']:.2f} dS/m</div>
                <div class="kpi-sub">Read at {html.escape(res['sensor_time'])}</div>
              </div>
              <div class="sensor-card" style="--accent: #5B21B6;">
                <div class="kpi-label">Calculated Targeted EC</div>
                <div class="kpi-value">{res['target_ec']:.2f} dS/m</div>
                <div class="kpi-sub">{html.escape(res['crop'])} ({html.escape(res['growth_stage'])}) • Est. TDS ~{res['est_tds_ppm']:,.0f} ppm</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Calculated Blend Percentages & Volumes KPI Grid
        st.markdown(
            f"""
            <div class="kpi-grid">
              <div class="kpi-card" style="--accent: #7C3AED;">
                <div class="kpi-label">Saline Water Percentage</div>
                <div class="kpi-value">{saline_pct:.2f}%</div>
                <div class="kpi-sub">{res['saline_volume']:.2f} L ({saline_ml:,.0f} mL)</div>
              </div>
              <div class="kpi-card" style="--accent: #0284C7;">
                <div class="kpi-label">Remaining Freshwater %</div>
                <div class="kpi-value">{fresh_pct:.2f}%</div>
                <div class="kpi-sub">{res['fresh_volume']:.2f} L ({fresh_ml:,.0f} mL) • 100% − {saline_pct:.2f}%</div>
              </div>
              <div class="kpi-card" style="--accent: #4C1D95;">
                <div class="kpi-label">Total Irrigation Batch</div>
                <div class="kpi-value">{res['total_volume']:.1f} L</div>
                <div class="kpi-sub">Blended to {res['target_ec']:.2f} dS/m</div>
              </div>
              <div class="kpi-card" style="--accent: #10B981;">
                <div class="kpi-label">Selected Crop &amp; Stage</div>
                <div class="kpi-value">{res['crop_icon']} {html.escape(res['crop'])}</div>
                <div class="kpi-sub">{html.escape(res['growth_stage'])} stage • {ece_note}</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Animated Hydraulic Digital Twin
        animation_html = render_irrigation_animation(
            crop_name=res["crop"],
            crop_emoji=res["crop_icon"],
            fresh_vol=res["fresh_volume"],
            saline_vol=res["saline_volume"],
            total_vol=res["total_volume"],
            fresh_ec=res["freshwater_ec"],
            saline_ec_val=res["saline_ec"],
            target_ec_val=res["target_ec"],
            saline_frac=res["saline_fraction"],
        )
        st.iframe(
            animation_html,
            height=535,
            alt="Live hydraulic mixing and crop irrigation digital twin",
        )

        # Precision EC Spectrum Bar
        spectrum_html = render_ec_spectrum(
            fresh_ec=res["freshwater_ec"],
            target_ec=res["target_ec"],
            saline_ec=res["saline_ec"],
        )
        st.iframe(
            spectrum_html,
            height=145,
            alt="Precision salinity EC blend spectrum bar",
        )

        # Mixing Ratio & Valve Status
        with st.container(border=True):
            st.subheader("⚖️ Mixing Ratio & Valve Status", anchor="ratio-valves")
            col_ratio, col_valves = st.columns([2, 1])

            with col_ratio:
                if res["saline_volume"] > 0 and res["fresh_volume"] > 0:
                    ratio_str = f"{res['fresh_volume'] / res['saline_volume']:.2f} : 1 (Fresh : Saline)"
                elif res["saline_volume"] == 0:
                    ratio_str = "100% Freshwater (1 : 0)"
                else:
                    ratio_str = "100% Saline Water (0 : 1)"

                st.write(
                    f"**Saline Water:** `{saline_pct:.2f}%` &nbsp;|&nbsp; "
                    f"**Freshwater (Remaining):** `{fresh_pct:.2f}%` (`100% - {saline_pct:.2f}%`) &nbsp;|&nbsp; "
                    f"**Ratio:** `{ratio_str}`"
                )
                st.markdown(
                    f"""
                    <div class="ratio-track">
                      <div class="ratio-fresh" style="width: {fresh_pct:.2f}%;"></div>
                      <div class="ratio-saline" style="width: {saline_pct:.2f}%;"></div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.caption(
                    f"Batch Total: {res['total_volume']:.2f} L "
                    f"({res['fresh_volume']:.2f} L fresh + {res['saline_volume']:.2f} L saline)"
                )

            with col_valves:
                if res["fresh_volume"] > 0:
                    st.markdown(
                        '<div class="valve-card valve-open-fresh"><span>💧 Freshwater Valve</span><span>● OPEN</span></div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        '<div class="valve-card valve-closed"><span>💧 Freshwater Valve</span><span>○ CLOSED</span></div>',
                        unsafe_allow_html=True,
                    )

                if res["saline_volume"] > 0:
                    st.markdown(
                        '<div class="valve-card valve-open-saline"><span>🧂 Saline Water Valve</span><span>● OPEN</span></div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        '<div class="valve-card valve-closed"><span>🧂 Saline Water Valve</span><span>○ CLOSED</span></div>',
                        unsafe_allow_html=True,
                    )

        # Water Quality Status
        with st.container(border=True):
            st.subheader("⚠️ Water Quality Status", anchor="water-status")
            tgt = res["target_ec"]
            if tgt < 0.7:
                salinity_class = "Low Irrigation Salinity (< 0.7 dS/m)"
            elif tgt <= 3.0:
                salinity_class = "Slight to Moderate Irrigation Salinity (0.7 – 3.0 dS/m)"
            else:
                salinity_class = "Severe Irrigation Salinity (> 3.0 dS/m)"

            if res["target_ec"] == res["freshwater_ec"]:
                st.success(f"Freshwater-only mixture calculated • {salinity_class}.")
            else:
                st.info(
                    f"Mixing calculation completed • {salinity_class}. "
                    "Verify the target irrigation-water EC against local agronomic guidance."
                )

            if res["crop_limit"] is not None:
                st.caption(
                    f"{res['crop']} reference soil ECe: {res['crop_limit']} dS/m. "
                    "This cannot be directly compared with irrigation-water EC."
                )
    else:
        st.info(
            "Adjust your inputs on the dashboard (or via **Quick Access** in the left panel) "
            "to resolve the EC range issue and activate the live simulation."
        )


# 14. HISTORY SECTION
if show_history:
    with st.container(border=True):
        st.subheader("📜 Calculation History", anchor="history")

        if st.session_state.history:
            st.dataframe(
                st.session_state.history,
                width="stretch",
                alt="Water mixing calculation history",
            )

            if st.button("Clear History"):
                st.session_state.history = []
                st.rerun()
        else:
            st.info("No calculations performed yet. Click **Calculate & Save Water Mixing Run** to log a run.")


# 15. FOOTER
st.divider()
st.caption("Smart Salt-Water Crop Analysis | Prototype Version 2.1")
st.caption(
    "Calculated mixing values are theoretical. "
    "They do not account for all soil, ion toxicity, "
    "drainage or crop-specific irrigation constraints."
)
ui_lang = "ta" if st.session_state["language"] == "தமிழ்" else "en"
state = render_wokwi_panel(lang=ui_lang)
def run_cv_model():
    st.title("Computer Vision Model")
    
import html
from pathlib import Path
from datetime import datetime
from PIL import Image
import streamlit as st
import timm
import torch
import torch.nn.functional as F
from torchvision import transforms

# ---------------------------------------------------------
# 1. PAGE CONFIG & BLACK-PURPLE THEME CSS
# ---------------------------------------------------------
st.set_page_config(
    page_title="Smart Salt-Water Crop Analysis & CV",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    color: #F5F3FF;
}

[data-testid="stAppViewContainer"] {
    background: linear-gradient(155deg, #0D071A 0%, #1C0D38 42%, #2E135C 78%, #1A0B33 100%);
}

[data-testid="stHeader"] {
    background: rgba(18, 9, 36, 0.82);
    backdrop-filter: blur(10px);
    border-bottom: 1px solid rgba(167, 139, 250, 0.22);
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2.5rem;
    max-width: 1280px;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #120924 0%, #210F42 60%, #140A29 100%);
    border-right: 1px solid rgba(167, 139, 250, 0.2);
}

[data-testid="stSidebar"] * {
    color: #F3EFFE;
}

.hero-banner {
    background: linear-gradient(135deg, #160A2E 0%, #291154 55%, #3B1675 100%);
    border: 1px solid rgba(167, 139, 250, 0.28);
    border-left: 6px solid #A855F7;
    border-radius: 18px;
    padding: 22px 26px;
    color: #FFFFFF;
    box-shadow: 0 12px 30px rgba(8, 3, 18, 0.45);
    margin-bottom: 18px;
}

.hero-title {
    font-size: 1.7rem;
    font-weight: 800;
    margin: 0 0 4px 0;
    color: #FFFFFF;
}

.hero-sub {
    font-size: 0.9rem;
    color: #CBD5E1;
    margin: 0;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(180deg, rgba(26, 12, 54, 0.92) 0%, rgba(18, 8, 38, 0.95) 100%);
    border: 1px solid rgba(167, 139, 250, 0.2) !important;
    border-radius: 18px !important;
    padding: 8px 12px;
}

div[data-testid="stMetric"] {
    background: linear-gradient(180deg, #221045 0%, #15092B 100%);
    border: 1px solid rgba(167, 139, 250, 0.22);
    border-left: 4px solid #A855F7;
    border-radius: 14px;
    padding: 12px 16px;
}

div[data-testid="stMetric"] label {
    color: #9CA3AF !important;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #FFFFFF !important;
}
</style>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# 2. CROP & SALINITY REFERENCE DATA
# ---------------------------------------------------------
CROP_DATA = {
    "Rice": {
        "ece": 3.0,
        "max_safe_ecw": 1.2,
        "icon": "🌾",
        "band": "Sensitive to Moderately Sensitive",
        "note": "Sensitive during seedling establishment and flowering.",
    },
    "Wheat": {
        "ece": 6.0,
        "max_safe_ecw": 4.0,
        "icon": "🌾",
        "band": "Moderately Tolerant",
        "note": "More tolerant after emergence; monitor root-zone salt buildup.",
    },
    "Tomato": {
        "ece": 2.5,
        "max_safe_ecw": 1.7,
        "icon": "🍅",
        "band": "Moderately Sensitive",
        "note": "High salinity can reduce fruit size and increase blossom-end rot risk.",
    },
    "Cotton": {
        "ece": 7.7,
        "max_safe_ecw": 5.1,
        "icon": "☁️",
        "band": "Tolerant",
        "note": "High salinity tolerance once established; protect germinating seeds.",
    },
    "Maize": {
        "ece": 1.7,
        "max_safe_ecw": 1.1,
        "icon": "🌽",
        "band": "Moderately Sensitive",
        "note": "Relatively sensitive to salinity; yield declines above threshold.",
    },
    "Soybean": {
        "ece": 5.0,
        "max_safe_ecw": 3.3,
        "icon": "🫘",
        "band": "Moderately Tolerant",
        "note": "Salt stress can reduce nodulation and nitrogen fixation.",
    },
    "Potato": {
        "ece": 1.7,
        "max_safe_ecw": 1.1,
        "icon": "🥔",
        "band": "Moderately Sensitive",
        "note": "Sensitive to root-zone salinity and chloride/sodium accumulation.",
    },
}

CLASS_NAMES = list(CROP_DATA.keys())
MODEL_NAME = "convnext_tiny"
CHECKPOINT_PATH = Path("models/crop_classifier.pth")


# ---------------------------------------------------------
# 3. CV MODEL HELPERS
# ---------------------------------------------------------
@st.cache_resource
def load_crop_model(model_name: str, num_classes: int, ckpt_path: Path):
    model = timm.create_model(model_name, pretrained=True, num_classes=num_classes)
    has_custom = False
    if ckpt_path.exists():
        state = torch.load(ckpt_path, map_location="cpu")
        if isinstance(state, dict) and "state_dict" in state:
            state = state["state_dict"]
        model.load_state_dict(state, strict=False)
        has_custom = True
    model.eval()
    cfg = timm.data.resolve_model_data_config(model)
    transform = timm.data.create_transform(**cfg, is_training=False)
    return model, transform, has_custom


@torch.inference_mode()
def predict_crop(image: Image.Image, model, transform, demo_mode: bool):
    rgb = image.convert("RGB")
    tensor = transform(rgb).unsqueeze(0)
    if demo_mode:
        arr = tensor.numpy()
        seed_val = float(abs(arr.mean()) * 1000.0 + abs(arr.std()) * 100.0)
        logits = torch.tensor(
            [((seed_val * (i + 1) * 1.37) % 5.0) - 2.0 for i in range(len(CLASS_NAMES))]
        )
        probs = F.softmax(logits, dim=0)
    else:
        probs = F.softmax(model(tensor).squeeze(0), dim=0)
    return sorted(
        [(CLASS_NAMES[i], float(probs[i].item())) for i in range(len(CLASS_NAMES))],
        key=lambda x: x[1],
        reverse=True,
    )


# ---------------------------------------------------------
# 4. SESSION STATE & BLENDING CALCULATOR
# ---------------------------------------------------------
st.session_state.setdefault("crop", "Rice")
st.session_state.setdefault("freshwater_ec", 0.3)
st.session_state.setdefault("saline_ec", 5.0)
st.session_state.setdefault("total_volume", 100.0)
st.session_state.setdefault("target_ec", 1.0)
st.session_state.setdefault("history", [])


def compute_blend(fw_ec: float, sw_ec: float, tgt_ec: float, tot_vol: float):
    if sw_ec <= fw_ec:
        return {"error": "Saline-water EC must be greater than freshwater EC."}
    if not (fw_ec <= tgt_ec <= sw_ec):
        return {
            "error": (
                f"Target EC ({tgt_ec:.2f} dS/m) must be between freshwater EC "
                f"({fw_ec:.2f} dS/m) and saline-water EC ({sw_ec:.2f} dS/m)."
            )
        }
    saline_frac = (tgt_ec - fw_ec) / (sw_ec - fw_ec)
    saline_vol = tot_vol * saline_frac
    fresh_vol = tot_vol - saline_vol
    return {
        "error": None,
        "saline_frac": saline_frac,
        "fresh_vol": fresh_vol,
        "saline_vol": saline_vol,
        "tds_ppm": tgt_ec * 640.0,
    }


# ---------------------------------------------------------
# 5. HEADER & SIDEBAR
# ---------------------------------------------------------
st.markdown(
    """
<div class="hero-banner">
  <div>
    <div class="hero-title">🌱 Smart Salt-Water Crop Analysis &amp; CV System</div>
    <div class="hero-sub">Upload a crop photo to identify species &amp; salinity tolerance, then calculate freshwater/saline blending.</div>
  </div>
</div>
""",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Water & Leaching Controls")
    leaching_fraction = st.slider("Leaching Fraction (LF)", 0.05, 0.35, 0.15, 0.05)
    allow_demo = st.checkbox("Demo fallback if checkpoint missing", value=True)
    st.divider()
    st.selectbox("Selected Crop", CLASS_NAMES, key="crop")
    st.number_input("Freshwater EC (dS/m)", min_value=0.0, max_value=10.0, step=0.1, key="freshwater_ec")
    st.number_input("Saline Water EC (dS/m)", min_value=0.1, max_value=30.0, step=0.2, key="saline_ec")
    st.number_input("Total Blend Volume (L)", min_value=1.0, max_value=100000.0, step=10.0, key="total_volume")
    st.number_input("Target Irrigation EC (dS/m)", min_value=0.0, max_value=20.0, step=0.1, key="target_ec")

model, transform, has_custom = load_crop_model(MODEL_NAME, len(CLASS_NAMES), CHECKPOINT_PATH)
if not has_custom and not allow_demo:
    st.error(f"Checkpoint not found at `{CHECKPOINT_PATH}`.")
    st.stop()

if not has_custom:
    st.caption(
        f"Demo mode active: place fine-tuned weights at `{CHECKPOINT_PATH}` for real crop classification."
    )

# ---------------------------------------------------------
# 6. TABS: CROP CV IDENTIFIER & WATER BLENDER
# ---------------------------------------------------------
tab_cv, tab_blend = st.tabs(["📷 Crop Image ID & Salinity", "💧 Salt-Water Blending Calculator"])

with tab_cv:
    with st.container(border=True):
        uploaded = st.file_uploader("Upload a crop image", type=["jpg", "jpeg", "png", "webp"])
        if uploaded is not None:
            img = Image.open(uploaded)
            c_left, c_right = st.columns([1, 1.35], gap="large")

            with c_left:
                st.image(img, caption="Uploaded Crop Image", use_container_width=True)

            with c_right:
                preds = predict_crop(img, model, transform, demo_mode=not has_custom)
                pred_crop, pred_conf = preds[0]
                info = CROP_DATA[pred_crop]
                est_ecw = round(info["max_safe_ecw"] * (leaching_fraction / 0.15), 2)
                est_tds = int(round(est_ecw * 640))

                st.subheader(f"{info['icon']} Identified Crop: {pred_crop}")
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Confidence", f"{pred_conf * 100:.1f}%")
                m2.metric("Soil Threshold (ECe)", f"{info['ece']:.1f} dS/m")
                m3.metric("Est. Safe ECw", f"~{est_ecw:.2f} dS/m")
                m4.metric("Est. Safe TDS", f"~{est_tds} ppm")

                st.write(f"**Tolerance Band:** {info['band']}")
                st.write(info["note"])

                if st.button("Use Predicted Crop in Blender", type="primary"):
                    st.session_state.crop = pred_crop
                    st.toast(f"Set active crop to {pred_crop}")

                st.markdown("**Top 3 Predictions**")
                for label, p in preds[:3]:
                    st.progress(min(max(p, 0.0), 1.0), text=f"{label}: {p * 100:.1f}%")

with tab_blend:
    with st.container(border=True):
        active_crop = st.session_state.crop
        crop_meta = CROP_DATA[active_crop]
        res = compute_blend(
            float(st.session_state.freshwater_ec),
            float(st.session_state.saline_ec),
            float(st.session_state.target_ec),
            float(st.session_state.total_volume),
        )

        st.subheader(f"{crop_meta['icon']} {active_crop} Blend Calculation")
        st.caption(
            f"Reference soil threshold (ECe): {crop_meta['ece']:.1f} dS/m | "
            f"Baseline safe irrigation ECw: ~{crop_meta['max_safe_ecw']:.2f} dS/m"
        )

        if res["error"]:
            st.error(res["error"])
        else:
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Freshwater Needed", f"{res['fresh_vol']:.2f} L")
            k2.metric("Saline Water Needed", f"{res['saline_vol']:.2f} L")
            k3.metric("Saline Share", f"{res['saline_frac'] * 100:.1f}%")
            k4.metric("Est. Blended TDS", f"{res['tds_ppm']:.0f} ppm")

            if st.button("Log Blend to Session History", type="primary"):
                st.session_state.history.append(
                    {
                        "Time": datetime.now().strftime("%H:%M:%S"),
                        "Crop": active_crop,
                        "Target EC (dS/m)": round(float(st.session_state.target_ec), 2),
                        "Freshwater (L)": round(res["fresh_vol"], 2),
                        "Saline Water (L)": round(res["saline_vol"], 2),
                    }
                )

            if st.session_state.history:
                st.dataframe(st.session_state.history, use_container_width=True)

# ==========================================================
# 💧 AGROWATER CALCULATOR
# Paste this entire section at the END of app.py
# ==========================================================

import pandas as pd

st.markdown("---")

st.markdown("""
<h2 style="color:#23834b;">💧 Smart Agricultural Water Calculator</h2>
<p style="color:gray;">
Estimate crop water requirements and irrigation costs
based on your farm conditions.
</p>
""", unsafe_allow_html=True)

# Crop water requirement (approximate mm/day)
crop_database = {
    "Rice": 6.0,
    "Wheat": 4.0,
    "Maize": 5.0,
    "Tomato": 5.0,
    "Cotton": 5.5,
    "Sugarcane": 6.0,
    "Groundnut": 4.5,
    "Pulses": 3.5,
    "Vegetables": 4.5,
    "Millets": 3.5
}

growth_database = {
    "Seed / Initial": 0.70,
    "Vegetative": 1.00,
    "Flowering": 1.20,
    "Fruiting": 1.15,
    "Maturity": 0.80
}

season_database = {
    "Summer": 1.10,
    "Winter": 0.90,
    "Monsoon": 0.95,
    "Spring": 1.00
}

irrigation_database = {
    "Drip Irrigation": 0.90,
    "Sprinkler Irrigation": 0.80,
    "Flood Irrigation": 0.60,
    "Furrow Irrigation": 0.70
}

# Input section
st.markdown("### 🌾 Farm Details")

water_col1, water_col2 = st.columns(2)

with water_col1:

    farm_area = st.number_input(
        "Land Area (Acres)",
        min_value=0.01,
        value=1.0,
        step=0.5,
        key="water_farm_area"
    )

    selected_crop = st.selectbox(
        "Select Crop",
        list(crop_database.keys()),
        key="water_selected_crop"
    )

    selected_stage = st.selectbox(
        "Crop Growth Stage",
        list(growth_database.keys()),
        key="water_selected_stage"
    )

    selected_season = st.selectbox(
        "Crop Season",
        list(season_database.keys()),
        key="water_selected_season"
    )

with water_col2:

    farm_temperature = st.number_input(
        "Temperature (°C)",
        min_value=-5.0,
        max_value=60.0,
        value=28.0,
        key="water_temperature"
    )

    effective_rainfall = st.number_input(
        "Effective Rainfall (mm/day)",
        min_value=0.0,
        value=0.0,
        key="water_rainfall"
    )

    irrigation_type = st.selectbox(
        "Irrigation Method",
        list(irrigation_database.keys()),
        key="water_irrigation_type"
    )

    calculation_days = st.number_input(
        "Calculation Period (Days)",
        min_value=1,
        max_value=365,
        value=30,
        key="water_calculation_days"
    )

st.markdown("### 💰 Water Cost")

water_price = st.number_input(
    "Cost per 1,000 Litres (₹)",
    min_value=0.0,
    value=10.0,
    step=1.0,
    key="water_price"
)

# Calculation button
if st.button("💧 Calculate Water Requirement", key="calculate_water_btn"):

    # Temperature adjustment
    if farm_temperature < 15:
        temp_factor = 0.80
    elif farm_temperature < 20:
        temp_factor = 0.90
    elif farm_temperature <= 30:
        temp_factor = 1.00
    elif farm_temperature <= 35:
        temp_factor = 1.10
    else:
        temp_factor = 1.20

    # Get adjustment factors
    base_demand = crop_database[selected_crop]
    stage_factor = growth_database[selected_stage]
    season_factor = season_database[selected_season]
    efficiency = irrigation_database[irrigation_type]

    # Calculate crop water demand
    crop_demand = (
        base_demand *
        stage_factor *
        season_factor *
        temp_factor
    )

    # Rainfall adjustment
    net_demand = max(
        0,
        crop_demand - effective_rainfall
    )

    # Irrigation water after efficiency losses
    gross_demand = net_demand / efficiency

    # Convert mm into litres
    daily_water = gross_demand * farm_area * 4046.86

    total_water = daily_water * calculation_days

    daily_cost = (daily_water / 1000) * water_price

    total_cost = (total_water / 1000) * water_price

    # Save results in session state
    st.session_state["water_results"] = {
        "daily_water": daily_water,
        "total_water": total_water,
        "daily_cost": daily_cost,
        "total_cost": total_cost,
        "gross_demand": gross_demand,
        "crop_demand": crop_demand,
        "efficiency": efficiency
    }

# Display results
if "water_results" in st.session_state:

    results = st.session_state["water_results"]

    st.markdown("---")
    st.markdown("### 📊 Water Requirement Results")

    metric1, metric2, metric3 = st.columns(3)

    metric1.metric(
        "Daily Water",
        f"{results['daily_water']:,.0f} L"
    )

    metric2.metric(
        f"Water for {calculation_days} Days",
        f"{results['total_water']:,.0f} L"
    )

    metric3.metric(
        "Estimated Total Cost",
        f"₹{results['total_cost']:,.2f}"
    )

    st.markdown("### 🌱 Calculation Breakdown")

    detail1, detail2 = st.columns(2)

    with detail1:
        st.info(f"""
        **Selected Crop:** {selected_crop}

        **Growth Stage:** {selected_stage}

        **Season:** {selected_season}

        **Temperature:** {farm_temperature} °C

        **Land Area:** {farm_area} acres
        """)

    with detail2:
        st.success(f"""
        **Crop Water Demand:** {results['crop_demand']:.2f} mm/day

        **Gross Irrigation Demand:** {results['gross_demand']:.2f} mm/day

        **Irrigation Efficiency:** {results['efficiency'] * 100:.0f}%

        **Daily Cost:** ₹{results['daily_cost']:,.2f}

        **Total Cost:** ₹{results['total_cost']:,.2f}
        """)

    # Water usage chart
    st.markdown("### 📈 Water Usage Forecast")

    water_chart = pd.DataFrame({
        "Period": ["Daily", "Weekly", "15 Days", "Monthly"],
        "Water (Litres)": [
            results["daily_water"],
            results["daily_water"] * 7,
            results["daily_water"] * 15,
            results["daily_water"] * 30
        ]
    })

    st.bar_chart(
        water_chart.set_index("Period")
    )

    # Cost chart
    st.markdown("### 💰 Irrigation Cost Forecast")

    cost_chart = pd.DataFrame({
        "Period": ["Daily", "Weekly", "15 Days", "Monthly"],
        "Cost (₹)": [
            results["daily_cost"],
            results["daily_cost"] * 7,
            results["daily_cost"] * 15,
            results["daily_cost"] * 30
        ]
    })

    st.bar_chart(
        cost_chart.set_index("Period")
    )

    # Download report
    report = pd.DataFrame({
        "Parameter": [
            "Crop",
            "Land Area (Acres)",
            "Growth Stage",
            "Season",
            "Temperature",
            "Irrigation Method",
            "Daily Water (Litres)",
            "Total Water (Litres)",
            "Daily Cost (INR)",
            "Total Cost (INR)"
        ],
        "Value": [
            selected_crop,
            farm_area,
            selected_stage,
            selected_season,
            farm_temperature,
            irrigation_type,
            round(results["daily_water"], 2),
            round(results["total_water"], 2),
            round(results["daily_cost"], 2),
            round(results["total_cost"], 2)
        ]
    })

    st.download_button(
        "⬇️ Download Water Requirement Report",
        data=report.to_csv(index=False).encode("utf-8"),
        file_name="agrowater_report.csv",
        mime="text/csv",
        key="download_water_report"
    )

    st.caption(
        "Note: These are approximate planning estimates. "
        "Actual requirements depend on soil, local weather, "
        "crop variety and field conditions. The simplified "
        "temperature and seasonal factors should be calibrated "
        "with local agricultural data before real-world use."
    )

    
