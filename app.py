# ==========================================
# SMART SALT-WATER CROP ANALYSIS SYSTEM
# ==========================================

# 1. IMPORT ALL REQUIRED MODULES
import html
from datetime import datetime
import streamlit as st

# 2. PAGE CONFIGURATION
st.set_page_config(
    page_title="Smart Crop Water Analysis",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 3. AESTHETIC DASHBOARD & SIDEBAR CSS
st.markdown("""
<style>
/* App Canvas */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(180deg, #f0f6fb 0%, #f8fafc 45%, #eef4f9 100%);
}

[data-testid="stHeader"] {
    background: rgba(240, 246, 251, 0.75);
    backdrop-filter: blur(8px);
}

/* Sidebar Styling */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0b1628 0%, #0f1e36 100%);
    border-right: 1px solid #1e3354;
}

[data-testid="stSidebar"] * {
    color: #e2e8f0;
}

[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stNumberInput label,
[data-testid="stSidebar"] .stRadio label {
    color: #cbd5e1 !important;
    font-weight: 600;
}

[data-testid="stSidebar"] input,
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background-color: #162640 !important;
    border-color: #2c4670 !important;
    color: #f8fafc !important;
}

/* Hero Banner */
.hero-banner {
    background: linear-gradient(135deg, #091526 0%, #0d2b45 55%, #0f4c5c 100%);
    border: 1px solid rgba(56, 189, 248, 0.28);
    border-radius: 18px;
    padding: 22px 26px;
    color: #f8fafc;
    box-shadow: 0 12px 30px rgba(9, 21, 38, 0.16);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 14px;
    margin-bottom: 18px;
}

.hero-title {
    font-size: 1.75rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    margin: 0 0 4px 0;
    color: #ffffff;
}

.hero-sub {
    font-size: 0.92rem;
    color: #bae6fd;
    margin: 0;
}

.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 7px 14px;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    background: rgba(16, 185, 129, 0.16);
    border: 1px solid rgba(52, 211, 153, 0.45);
    color: #6ee7b7;
}

.hero-badge-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #34d399;
    box-shadow: 0 0 8px #34d399;
}

/* Section Headers */
.sec-pill {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    background: #e0f2fe;
    color: #0369a1;
    margin-bottom: 4px;
}

/* Bordered Containers */
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #ffffff;
    border: 1px solid #dbe6f0 !important;
    border-radius: 16px !important;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
}

/* Custom KPI Cards */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 14px;
    margin: 8px 0 14px 0;
}

@media (max-width: 900px) {
    .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}

.kpi-card {
    background: #ffffff;
    border: 1px solid #dbe6f0;
    border-top: 4px solid var(--accent, #0ea5e9);
    border-radius: 14px;
    padding: 14px 16px;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
}

.kpi-label {
    font-size: 0.78rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: #64748b;
    margin-bottom: 4px;
}

.kpi-value {
    font-size: 1.55rem;
    font-weight: 800;
    color: #0f172a;
    line-height: 1.2;
}

.kpi-sub {
    font-size: 0.8rem;
    color: #475569;
    margin-top: 5px;
    font-weight: 500;
}

/* Live Validation Strip */
.blend-strip-ok {
    background: #ecfdf5;
    border: 1px solid #a7f3d0;
    color: #065f46;
    border-radius: 10px;
    padding: 9px 14px;
    font-size: 0.86rem;
    font-weight: 600;
    margin: 6px 0 10px 0;
}

.blend-strip-warn {
    background: #fef2f2;
    border: 1px solid #fecaca;
    color: #991b1b;
    border-radius: 10px;
    padding: 9px 14px;
    font-size: 0.86rem;
    font-weight: 600;
    margin: 6px 0 10px 0;
}

/* Sidebar Navigation Links */
.nav-links a {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 7px 11px;
    margin: 4px 0;
    border-radius: 9px;
    text-decoration: none;
    color: #e2e8f0 !important;
    font-size: 0.86rem;
    font-weight: 500;
    background: rgba(30, 41, 59, 0.55);
    border: 1px solid rgba(148, 163, 184, 0.2);
    transition: all 0.16s ease;
}

.nav-links a:hover {
    background: rgba(14, 165, 233, 0.22);
    border-color: #38bdf8;
    transform: translateX(2px);
}

.sb-summary-card {
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid rgba(56, 189, 248, 0.28);
    border-radius: 12px;
    padding: 12px 14px;
    font-size: 0.83rem;
    line-height: 1.65;
    color: #cbd5e1;
}

.sb-summary-card strong {
    color: #7dd3fc;
}

/* Precision Ratio Bar */
.ratio-track {
    width: 100%;
    height: 16px;
    border-radius: 999px;
    background: #e2e8f0;
    overflow: hidden;
    display: flex;
    box-shadow: inset 0 1px 3px rgba(15, 23, 42, 0.15);
    margin: 8px 0 10px 0;
}

.ratio-fresh {
    background: linear-gradient(90deg, #0284c7, #38bdf8);
    height: 100%;
    transition: width 0.35s ease;
}

.ratio-saline {
    background: linear-gradient(90deg, #f59e0b, #fbbf24);
    height: 100%;
    transition: width 0.35s ease;
}

/* Valve Cards */
.valve-card {
    border-radius: 12px;
    padding: 11px 14px;
    margin-bottom: 8px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.88rem;
    font-weight: 700;
}

.valve-open-fresh {
    background: #ecfdf5;
    border: 1px solid #6ee7b7;
    color: #065f46;
}

.valve-open-saline {
    background: #fffbeb;
    border: 1px solid #fcd34d;
    color: #92400e;
}

.valve-closed {
    background: #f1f5f9;
    border: 1px solid #cbd5e1;
    color: #475569;
}
</style>
""", unsafe_allow_html=True)


# 4. BUILT-IN CROP EC REFERENCE VALUES
# Values represent soil salinity threshold (ECe),
# NOT direct irrigation-water EC limits.
CROP_DATA = {
    "Rice": {"ece": 3.0, "icon": "🌾"},
    "Wheat": {"ece": 6.0, "icon": "🌾"},
    "Tomato": {"ece": 2.5, "icon": "🍅"},
    "Cotton": {"ece": 7.7, "icon": "☁️"},
    "Maize": {"ece": 1.7, "icon": "🌽"},
    "Coconut": {"ece": None, "icon": "🥥"},
    "Banana": {"ece": None, "icon": "🍌"},
}


# 5. SESSION STATE & SYNC HELPERS
SYNC_DEFAULTS = {
    "language": "English",
    "crop": "Rice",
    "freshwater_ec": 0.3,
    "saline_ec": 5.0,
    "total_volume": 100.0,
    "target_ec": 1.0,
}

for field, default_val in SYNC_DEFAULTS.items():
    if field not in st.session_state:
        st.session_state[field] = default_val
    st.session_state[f"sb_{field}"] = st.session_state[field]
    st.session_state[f"main_{field}"] = st.session_state[field]

if "history" not in st.session_state:
    st.session_state.history = []

if "calc_error" not in st.session_state:
    st.session_state.calc_error = None

if "nav_view" not in st.session_state:
    st.session_state.nav_view = "🏠 Full Dashboard"


def sync_field(source_key: str, canonical_key: str) -> None:
    """Keep sidebar and main dashboard controls synchronized."""
    st.session_state[canonical_key] = st.session_state[source_key]


def compute_blend_result(is_preview: bool = False) -> dict | None:
    """Validate inputs and compute precise mixing quantities."""
    fw_ec = float(st.session_state["freshwater_ec"])
    sw_ec = float(st.session_state["saline_ec"])
    tgt_ec = float(st.session_state["target_ec"])
    tot_vol = float(st.session_state["total_volume"])
    sel_crop = st.session_state["crop"]
    crop_info = CROP_DATA[sel_crop]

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
    saline_volume = tot_vol * saline_fraction
    fresh_volume = tot_vol - saline_volume
    est_tds_ppm = tgt_ec * 640.0

    return {
        "error": None,
        "is_preview": is_preview,
        "crop": sel_crop,
        "crop_icon": crop_info["icon"],
        "crop_limit": crop_info["ece"],
        "freshwater_ec": fw_ec,
        "saline_ec": sw_ec,
        "target_ec": tgt_ec,
        "total_volume": tot_vol,
        "saline_fraction": saline_fraction,
        "fresh_volume": fresh_volume,
        "saline_volume": saline_volume,
        "est_tds_ppm": est_tds_ppm,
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
        "Crop": outcome["crop"],
        "Freshwater EC": round(outcome["freshwater_ec"], 2),
        "Saline EC": round(outcome["saline_ec"], 2),
        "Target EC": round(outcome["target_ec"], 2),
        "Freshwater (L)": round(outcome["fresh_volume"], 2),
        "Saline water (L)": round(outcome["saline_volume"], 2),
    })


if "last_result" not in st.session_state:
    initial_res = compute_blend_result(is_preview=True)
    st.session_state.last_result = (
        initial_res if initial_res and not initial_res["error"] else None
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
      * {{ box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
      body {{ margin: 0; padding: 0; background: transparent; }}
      .spec-card {{
        background: linear-gradient(135deg, #0b1628 0%, #12233f 100%);
        border: 1px solid #243b61;
        border-radius: 14px;
        padding: 12px 16px;
        color: #e2e8f0;
      }}
      .spec-head {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 12px;
        font-weight: 700;
        color: #93c5fd;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        margin-bottom: 6px;
      }}
      .spec-note {{
        font-size: 11px;
        font-weight: 500;
        color: #94a3b8;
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
          <rect x="24" y="34" width="{w_low:.1f}" height="14" rx="4" fill="#10b981" opacity="0.85"/>
          <rect x="{24 + w_low:.1f}" y="34" width="{w_mod:.1f}" height="14" fill="#f59e0b" opacity="0.85"/>
          <rect x="{24 + w_low + w_mod:.1f}" y="34" width="{w_high:.1f}" height="14" rx="4" fill="#ef4444" opacity="0.82"/>

          <!-- Active Blend Window -->
          <rect x="{fx:.1f}" y="32" width="{max(2.0, sx - fx):.1f}" height="18" rx="4" fill="none" stroke="#e2e8f0" stroke-width="1.5" stroke-dasharray="4 3"/>

          <!-- Fresh Marker -->
          <line x1="{fx:.1f}" y1="26" x2="{fx:.1f}" y2="54" stroke="#38bdf8" stroke-width="2.5"/>
          <circle cx="{fx:.1f}" cy="41" r="4.5" fill="#38bdf8"/>
          <text x="{fx:.1f}" y="19" text-anchor="middle" fill="#7dd3fc" font-size="10.5" font-weight="700">Fresh {fresh_ec:.2f}</text>

          <!-- Target Marker -->
          <line x1="{tx:.1f}" y1="22" x2="{tx:.1f}" y2="60" stroke="#2dd4bf" stroke-width="3"/>
          <polygon points="{tx - 5:.1f},24 {tx + 5:.1f},24 {tx:.1f},31" fill="#2dd4bf"/>
          <text x="{tx:.1f}" y="74" text-anchor="middle" fill="#5eead4" font-size="11.5" font-weight="800">Target {target_ec:.2f} dS/m</text>

          <!-- Saline Marker -->
          <line x1="{sx:.1f}" y1="26" x2="{sx:.1f}" y2="54" stroke="#fbbf24" stroke-width="2.5"/>
          <circle cx="{sx:.1f}" cy="41" r="4.5" fill="#fbbf24"/>
          <text x="{sx:.1f}" y="19" text-anchor="middle" fill="#fde68a" font-size="10.5" font-weight="700">Saline {saline_ec:.2f}</text>

          <!-- Zone Labels -->
          <text x="24" y="74" text-anchor="start" fill="#6ee7b7" font-size="9.5">Low (&lt;0.7)</text>
          <text x="{24 + w_low + w_mod / 2:.1f}" y="60" text-anchor="middle" fill="#fcd34d" font-size="9.5">Moderate (0.7–3.0)</text>
          <text x="736" y="74" text-anchor="end" fill="#fca5a5" font-size="9.5">High (&gt;3.0 dS/m)</text>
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
        background: radial-gradient(circle at 50% 0%, #15294a 0%, #0a1324 72%);
        border: 1px solid #264066;
        border-radius: 18px;
        padding: 16px 18px 14px 18px;
        color: #e2e8f0;
        box-shadow: 0 16px 36px rgba(2, 6, 23, 0.28);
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
        font-size: 13px;
        font-weight: 800;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: #7dd3fc;
      }

      .live-dot {
        width: 10px;
        height: 10px;
        border-radius: 50%;
        background: #22c55e;
        box-shadow: 0 0 12px #22c55e;
        animation: livePulse 1.4s ease-in-out infinite;
      }

      .speed-controls {
        display: flex;
        align-items: center;
        gap: 6px;
      }

      .speed-btn {
        background: rgba(30, 41, 59, 0.9);
        color: #cbd5e1;
        border: 1px solid #334155;
        border-radius: 8px;
        padding: 5px 11px;
        font-size: 12px;
        font-weight: 700;
        cursor: pointer;
        transition: all 0.15s ease;
      }

      .speed-btn:hover { background: #27364f; color: #ffffff; border-color: #64748b; }
      .speed-btn.active {
        background: linear-gradient(135deg, #0284c7, #0ea5e9);
        border-color: #7dd3fc;
        color: #ffffff;
        box-shadow: 0 0 12px rgba(14, 165, 233, 0.35);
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

      .fresh-flow { stroke: #38bdf8; --pipe-dur: __FRESH_DUR__; }
      .saline-flow { stroke: #fbbf24; --pipe-dur: __SALINE_DUR__; }
      .outlet-flow { stroke: #2dd4bf; --pipe-dur: 0.85s; }

      .pipe-closed {
        fill: none;
        stroke: #475569;
        stroke-width: 5;
        stroke-dasharray: 4 6;
        opacity: 0.45;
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
              <path d="M 24 0 L 0 0 0 24" fill="none" stroke="#1e293b" stroke-width="0.8"/>
            </pattern>

            <linearGradient id="glassSheen" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stop-color="rgba(255,255,255,0.16)"/>
              <stop offset="28%" stop-color="rgba(255,255,255,0.03)"/>
              <stop offset="85%" stop-color="rgba(255,255,255,0.0)"/>
              <stop offset="100%" stop-color="rgba(255,255,255,0.10)"/>
            </linearGradient>

            <linearGradient id="freshGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#38bdf8"/>
              <stop offset="100%" stop-color="#0284c7"/>
            </linearGradient>

            <linearGradient id="salineGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#fbbf24"/>
              <stop offset="100%" stop-color="#b45309"/>
            </linearGradient>

            <linearGradient id="mixGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="__MIX_TOP__"/>
              <stop offset="100%" stop-color="__MIX_BOT__"/>
            </linearGradient>

            <filter id="glowCyan" x="-30%" y="-30%" width="160%" height="160%">
              <feGaussianBlur stdDeviation="2.5" result="blur"/>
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

          <rect x="0" y="0" width="960" height="430" rx="12" fill="url(#grid)" opacity="0.6"/>

          <!-- FRESHWATER SOURCE TANK -->
          <text x="110" y="34" text-anchor="middle" fill="#7dd3fc" font-size="12" font-weight="800">FRESHWATER TANK</text>
          <rect x="35" y="48" width="150" height="124" rx="10" fill="#0b1426" stroke="#38bdf8" stroke-width="2.5"/>
          <g clip-path="url(#freshTankClip)">
            <rect x="35" y="__FRESH_FILL_Y__" width="150" height="130" fill="url(#freshGrad)" opacity="0.9"/>
            <path class="tank-wave" d="M 35 __FRESH_FILL_Y__ Q 52.5 __FRESH_WAVE_HI__ 70 __FRESH_FILL_Y__ T 105 __FRESH_FILL_Y__ T 140 __FRESH_FILL_Y__ T 175 __FRESH_FILL_Y__ T 210 __FRESH_FILL_Y__ T 245 __FRESH_FILL_Y__ L 245 180 L 35 180 Z" fill="#bae6fd" opacity="0.38"/>
            <rect x="35" y="48" width="150" height="124" fill="url(#glassSheen)"/>
          </g>
          <!-- Graduation ticks -->
          <line x1="40" y1="80" x2="50" y2="80" stroke="#7dd3fc" stroke-width="1" opacity="0.6"/>
          <line x1="40" y1="110" x2="54" y2="110" stroke="#7dd3fc" stroke-width="1" opacity="0.6"/>
          <line x1="40" y1="140" x2="50" y2="140" stroke="#7dd3fc" stroke-width="1" opacity="0.6"/>
          <rect x="50" y="138" width="120" height="24" rx="6" fill="rgba(11,20,38,0.86)" stroke="#1e3a5f" stroke-width="1"/>
          <text x="110" y="154" text-anchor="middle" fill="#f8fafc" font-size="11.5" font-weight="700">__FRESH_VOL__ L (__FRESH_PCT__%)</text>
          <text x="110" y="191" text-anchor="middle" fill="#7dd3fc" font-size="11" font-weight="600">EC: __FRESH_EC__ dS/m</text>

          <!-- SALINE SOURCE TANK -->
          <text x="110" y="244" text-anchor="middle" fill="#fcd34d" font-size="12" font-weight="800">SALINE WATER TANK</text>
          <rect x="35" y="258" width="150" height="124" rx="10" fill="#0b1426" stroke="#f59e0b" stroke-width="2.5"/>
          <g clip-path="url(#salineTankClip)">
            <rect x="35" y="__SALINE_FILL_Y__" width="150" height="130" fill="url(#salineGrad)" opacity="0.88"/>
            <path class="tank-wave" d="M 35 __SALINE_FILL_Y__ Q 52.5 __SALINE_WAVE_HI__ 70 __SALINE_FILL_Y__ T 105 __SALINE_FILL_Y__ T 140 __SALINE_FILL_Y__ T 175 __SALINE_FILL_Y__ T 210 __SALINE_FILL_Y__ T 245 __SALINE_FILL_Y__ L 245 390 L 35 390 Z" fill="#fef3c7" opacity="0.35"/>
            <rect x="35" y="258" width="150" height="124" fill="url(#glassSheen)"/>
          </g>
          <line x1="40" y1="290" x2="50" y2="290" stroke="#fcd34d" stroke-width="1" opacity="0.6"/>
          <line x1="40" y1="320" x2="54" y2="320" stroke="#fcd34d" stroke-width="1" opacity="0.6"/>
          <line x1="40" y1="350" x2="50" y2="350" stroke="#fcd34d" stroke-width="1" opacity="0.6"/>
          <rect x="50" y="348" width="120" height="24" rx="6" fill="rgba(11,20,38,0.86)" stroke="#78350f" stroke-width="1"/>
          <text x="110" y="364" text-anchor="middle" fill="#f8fafc" font-size="11.5" font-weight="700">__SALINE_VOL__ L (__SALINE_PCT__%)</text>
          <text x="110" y="401" text-anchor="middle" fill="#fcd34d" font-size="11" font-weight="600">EC: __SALINE_EC__ dS/m</text>

          <!-- PIPELINES & VALVES -->
          <path d="M 185 110 L 315 110 L 315 178 L 395 178" fill="none" stroke="#1e293b" stroke-width="15" stroke-linejoin="round"/>
          <path d="M 185 110 L 315 110 L 315 178 L 395 178" class="__FRESH_PIPE_CLS__" stroke-linejoin="round"/>

          <path d="M 185 320 L 315 320 L 315 252 L 395 252" fill="none" stroke="#1e293b" stroke-width="15" stroke-linejoin="round"/>
          <path d="M 185 320 L 315 320 L 315 252 L 395 252" class="__SALINE_PIPE_CLS__" stroke-linejoin="round"/>

          <!-- Moving Fluid Beads on Inlet Pipes -->
          <g style="__FRESH_BEAD_STYLE__" filter="url(#glowCyan)">
            <circle class="bead-fresh" r="4.5" fill="#e0f2fe" style="animation-delay:0s;"/>
            <circle class="bead-fresh" r="4" fill="#7dd3fc" style="animation-delay:-0.9s;"/>
            <circle class="bead-fresh" r="4.5" fill="#e0f2fe" style="animation-delay:-1.8s;"/>
          </g>
          <g style="__SALINE_BEAD_STYLE__" filter="url(#glowCyan)">
            <circle class="bead-saline" r="4.5" fill="#fef3c7" style="animation-delay:0s;"/>
            <circle class="bead-saline" r="4" fill="#fcd34d" style="animation-delay:-0.9s;"/>
            <circle class="bead-saline" r="4.5" fill="#fef3c7" style="animation-delay:-1.8s;"/>
          </g>

          <!-- Fresh Valve & Flowmeter Pill -->
          <g class="__FRESH_VALVE_CLS__">
            <circle cx="255" cy="110" r="18" fill="#0f172a" stroke="__FRESH_STATUS_BG__" stroke-width="3.5"/>
            <line x1="244" y1="110" x2="266" y2="110" stroke="#e2e8f0" stroke-width="2.5"/>
            <line x1="255" y1="99" x2="255" y2="121" stroke="#e2e8f0" stroke-width="2.5"/>
          </g>
          <rect x="225" y="70" width="60" height="18" rx="9" fill="__FRESH_STATUS_BG__"/>
          <text x="255" y="83" text-anchor="middle" fill="#0f172a" font-size="10" font-weight="800">__FRESH_STATUS__</text>
          <rect x="302" y="132" width="76" height="20" rx="6" fill="#0f172a" stroke="#38bdf8" stroke-width="1"/>
          <text x="340" y="146" text-anchor="middle" fill="#7dd3fc" font-size="10" font-weight="700">__FRESH_PCT__% Flow</text>

          <!-- Saline Valve & Flowmeter Pill -->
          <g class="__SALINE_VALVE_CLS__">
            <circle cx="255" cy="320" r="18" fill="#0f172a" stroke="__SALINE_STATUS_BG__" stroke-width="3.5"/>
            <line x1="244" y1="320" x2="266" y2="320" stroke="#e2e8f0" stroke-width="2.5"/>
            <line x1="255" y1="309" x2="255" y2="331" stroke="#e2e8f0" stroke-width="2.5"/>
          </g>
          <rect x="225" y="280" width="60" height="18" rx="9" fill="__SALINE_STATUS_BG__"/>
          <text x="255" y="293" text-anchor="middle" fill="#0f172a" font-size="10" font-weight="800">__SALINE_STATUS__</text>
          <rect x="302" y="276" width="76" height="20" rx="6" fill="#0f172a" stroke="#f59e0b" stroke-width="1"/>
          <text x="340" y="290" text-anchor="middle" fill="#fcd34d" font-size="10" font-weight="700">__SALINE_PCT__% Flow</text>

          <!-- CENTRAL MIXING CHAMBER -->
          <rect x="470" y="42" width="70" height="30" rx="7" fill="#1e293b" stroke="#64748b" stroke-width="2"/>
          <circle class="probe-led" cx="526" cy="57" r="4.5" fill="#22c55e"/>
          <text x="498" y="61" text-anchor="middle" fill="#cbd5e1" font-size="9.5" font-weight="800">MIXER</text>
          <text x="505" y="32" text-anchor="middle" fill="#e2e8f0" font-size="12" font-weight="800">MIXING CHAMBER</text>

          <!-- Submerged EC Sensor Probe -->
          <line x1="572" y1="74" x2="572" y2="232" stroke="#94a3b8" stroke-width="3"/>
          <rect x="554" y="66" width="36" height="16" rx="4" fill="#0f172a" stroke="#2dd4bf" stroke-width="1.5"/>
          <text x="572" y="77" text-anchor="middle" fill="#5eead4" font-size="8.5" font-weight="800">EC</text>

          <!-- Agitator Shaft -->
          <line x1="505" y1="72" x2="505" y2="292" stroke="#cbd5e1" stroke-width="4.5"/>
          <rect x="395" y="92" width="220" height="248" rx="22" fill="#0b1426" stroke="#38bdf8" stroke-width="3"/>

          <g clip-path="url(#mixerClip)">
            <rect x="395" y="155" width="220" height="190" fill="url(#mixGrad)" opacity="0.92"/>
            <path class="wave-2" d="M 380 155 Q 407.5 141 435 155 T 490 155 T 545 155 T 600 155 T 655 155 T 710 155 T 765 155 L 765 345 L 380 345 Z" fill="rgba(255,255,255,0.22)"/>
            <path class="wave-1" d="M 380 158 Q 407.5 171 435 158 T 490 158 T 545 158 T 600 158 T 655 158 T 710 158 T 765 158 L 765 345 L 380 345 Z" fill="rgba(255,255,255,0.28)"/>

            <!-- Inlet Cascade Streams -->
            <path style="__FRESH_JET_STYLE__" d="M 395 178 Q 420 182 428 212" fill="none" stroke="#bae6fd" stroke-width="5" stroke-linecap="round" opacity="0.72"/>
            <path style="__SALINE_JET_STYLE__" d="M 395 252 Q 422 256 432 280" fill="none" stroke="#fde68a" stroke-width="5" stroke-linecap="round" opacity="0.72"/>

            <!-- Sensor Probe Tip Glow -->
            <circle class="probe-led" cx="572" cy="232" r="5" fill="#2dd4bf"/>

            <!-- Rising Bubbles -->
            <circle class="bubble" cx="435" cy="312" r="4" fill="rgba(255,255,255,0.68)" style="--b-dur:2.4s; --b-delay:0s;"/>
            <circle class="bubble" cx="468" cy="322" r="3" fill="rgba(255,255,255,0.58)" style="--b-dur:2.9s; --b-delay:0.6s;"/>
            <circle class="bubble" cx="540" cy="315" r="4.5" fill="rgba(255,255,255,0.64)" style="--b-dur:2.2s; --b-delay:1.1s;"/>
            <circle class="bubble" cx="578" cy="322" r="3.5" fill="rgba(255,255,255,0.56)" style="--b-dur:2.7s; --b-delay:0.3s;"/>
            <circle class="bubble" cx="505" cy="308" r="3" fill="rgba(255,255,255,0.72)" style="--b-dur:2.0s; --b-delay:1.5s;"/>

            <!-- Vortex Halo + Spinning Impeller -->
            <circle class="impeller-halo" cx="505" cy="292" r="36" fill="none" stroke="rgba(255,255,255,0.28)" stroke-width="2" stroke-dasharray="10 8"/>
            <g class="impeller">
              <ellipse cx="477" cy="292" rx="26" ry="7" fill="#f1f5f9" opacity="0.94"/>
              <ellipse cx="533" cy="292" rx="26" ry="7" fill="#f1f5f9" opacity="0.94"/>
              <ellipse cx="505" cy="264" rx="7" ry="26" fill="#cbd5e1" opacity="0.9"/>
              <ellipse cx="505" cy="320" rx="7" ry="26" fill="#cbd5e1" opacity="0.9"/>
              <circle cx="505" cy="292" r="9.5" fill="#0f172a" stroke="#f8fafc" stroke-width="2.5"/>
            </g>

            <!-- Specular Glass Reflection -->
            <rect x="395" y="92" width="220" height="248" fill="url(#glassSheen)"/>
          </g>

          <!-- Mixing Chamber Readout Badge -->
          <rect x="415" y="352" width="180" height="48" rx="10" fill="#132238" stroke="#2c4870" stroke-width="1.5"/>
          <text x="505" y="372" text-anchor="middle" fill="#5eead4" font-size="12.5" font-weight="800">Target EC: __TARGET_EC__ dS/m</text>
          <text x="505" y="390" text-anchor="middle" fill="#cbd5e1" font-size="11">Total Batch: __TOTAL_VOL__ L</text>

          <!-- OUTLET & CROP IRRIGATION ZONE -->
          <path d="M 615 215 L 750 215 L 750 140 L 900 140" fill="none" stroke="#1e293b" stroke-width="15" stroke-linejoin="round"/>
          <path d="M 615 215 L 750 215 L 750 140 L 900 140" class="pipe-flow outlet-flow" stroke-linejoin="round"/>

          <g filter="url(#glowCyan)">
            <circle class="bead-outlet" r="4.5" fill="#ccfbf1" style="animation-delay:0s;"/>
            <circle class="bead-outlet" r="4" fill="#5eead4" style="animation-delay:-0.7s;"/>
            <circle class="bead-outlet" r="4.5" fill="#ccfbf1" style="animation-delay:-1.4s;"/>
          </g>

          <g class="valve-spin-active">
            <circle cx="678" cy="215" r="17" fill="#0f172a" stroke="#2dd4bf" stroke-width="3.5"/>
            <line x1="668" y1="215" x2="688" y2="215" stroke="#e2e8f0" stroke-width="2.5"/>
            <line x1="678" y1="205" x2="678" y2="225" stroke="#e2e8f0" stroke-width="2.5"/>
          </g>
          <rect x="644" y="176" width="68" height="18" rx="9" fill="#2dd4bf"/>
          <text x="678" y="189" text-anchor="middle" fill="#0f172a" font-size="10" font-weight="800">IRRIGATE</text>

          <!-- Drip Emitters -->
          <rect x="780" y="144" width="12" height="11" rx="2.5" fill="#94a3b8"/>
          <rect x="832" y="144" width="12" height="11" rx="2.5" fill="#94a3b8"/>
          <rect x="884" y="144" width="12" height="11" rx="2.5" fill="#94a3b8"/>

          <!-- Crop Field Card -->
          <rect x="752" y="232" width="180" height="160" rx="16" fill="#0c261b" stroke="#22c55e" stroke-width="2.2"/>
          <path d="M 754 338 L 930 338 L 930 375 Q 930 390 915 390 L 769 390 Q 754 390 754 375 Z" fill="#451a03" opacity="0.9"/>

          <!-- Expanding Soil Moisture Ripples -->
          <ellipse class="ripple" cx="786" cy="340" rx="11" ry="3.5" fill="none" stroke="#5eead4" stroke-width="1.6" style="--r-delay:0s;"/>
          <ellipse class="ripple" cx="838" cy="340" rx="11" ry="3.5" fill="none" stroke="#5eead4" stroke-width="1.6" style="--r-delay:0.43s;"/>
          <ellipse class="ripple" cx="890" cy="340" rx="11" ry="3.5" fill="none" stroke="#5eead4" stroke-width="1.6" style="--r-delay:0.86s;"/>

          <!-- Falling Water Drops -->
          <path class="drip" d="M 786 158 C 782 165 782 171 786 171 C 790 171 790 165 786 158 Z" fill="#5eead4" style="--d-delay:0s;"/>
          <path class="drip" d="M 838 158 C 834 165 834 171 838 171 C 842 171 842 165 838 158 Z" fill="#5eead4" style="--d-delay:0.43s;"/>
          <path class="drip" d="M 890 158 C 886 165 886 171 890 171 C 894 171 894 165 890 158 Z" fill="#5eead4" style="--d-delay:0.86s;"/>

          <!-- Swaying Crops -->
          <g class="plant-sway">
            <path d="M 792 338 Q 788 306 776 296" fill="none" stroke="#4ade80" stroke-width="3.5" stroke-linecap="round"/>
            <path d="M 792 338 Q 798 303 810 294" fill="none" stroke="#22c55e" stroke-width="3.5" stroke-linecap="round"/>
            <path d="M 842 338 Q 838 298 824 286" fill="none" stroke="#4ade80" stroke-width="4" stroke-linecap="round"/>
            <path d="M 842 338 Q 848 294 862 286" fill="none" stroke="#22c55e" stroke-width="4" stroke-linecap="round"/>
            <path d="M 892 338 Q 888 306 876 296" fill="none" stroke="#4ade80" stroke-width="3.5" stroke-linecap="round"/>
            <path d="M 892 338 Q 898 303 910 294" fill="none" stroke="#22c55e" stroke-width="3.5" stroke-linecap="round"/>
          </g>

          <text x="842" y="266" text-anchor="middle" fill="#bbf7d0" font-size="14" font-weight="800">__CROP_ICON__ __CROP_NAME__</text>
          <text x="842" y="369" text-anchor="middle" fill="#fde68a" font-size="11" font-weight="700">Irrigating @ __TARGET_EC__ dS/m</text>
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
    st.markdown("### 🧭 Control & Navigation")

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

    with st.expander("Adjust Water & Mixing Values", expanded=False):
        st.number_input(
            "Freshwater EC (dS/m)",
            min_value=0.0,
            max_value=20.0,
            step=0.1,
            key="sb_freshwater_ec",
            on_change=sync_field,
            args=("sb_freshwater_ec", "freshwater_ec"),
        )
        st.number_input(
            "Saline Water EC (dS/m)",
            min_value=0.0,
            max_value=50.0,
            step=0.1,
            key="sb_saline_ec",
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
            "Target EC (dS/m)",
            min_value=0.0,
            max_value=50.0,
            step=0.1,
            key="sb_target_ec",
            on_change=sync_field,
            args=("sb_target_ec", "target_ec"),
        )

    if st.button("⚡ Calculate Water Mixing", type="primary", width="stretch", key="sb_calc"):
        run_calculation()

    st.divider()
    active_crop = st.session_state["crop"]
    active_icon = CROP_DATA[active_crop]["icon"]
    st.markdown(
        f"""
        <div class="sb-summary-card">
            <strong>Active Telemetry</strong><br/>
            Crop: {active_icon} {html.escape(active_crop)}<br/>
            Fresh / Saline EC: {st.session_state['freshwater_ec']:.2f} / {st.session_state['saline_ec']:.2f} dS/m<br/>
            Target EC: {st.session_state['target_ec']:.2f} dS/m<br/>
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
        <div class="hero-title">🌱 Smart Salt-Water Crop Analysis</div>
        <p class="hero-sub">Precision Salinity Blending • Real-Time Hydraulic Digital Twin • Crop ECe Advisory</p>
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
            st.markdown('<span class="sec-pill">Step 1 • Crop Profile</span>', unsafe_allow_html=True)
            st.subheader("🌾 Crop Selection", anchor="crop-selection")
            c_sel, c_ref = st.columns([1.3, 1])
            with c_sel:
                crop = st.selectbox(
                    crop_label,
                    list(CROP_DATA.keys()),
                    key="main_crop",
                    on_change=sync_field,
                    args=("main_crop", "crop"),
                )
            with c_ref:
                crop_limit = CROP_DATA[crop]["ece"]
                if crop_limit is not None:
                    st.metric("Reference soil salinity threshold (ECe)", f"{crop_limit:.1f} dS/m")
                else:
                    st.info("No crop ECe threshold configured. Use a locally validated reference.")

            if crop_limit is not None:
                st.caption("This is a soil salinity reference, not an irrigation-water EC limit.")

    with st.container(border=True):
        w_col, m_col = st.columns(2)

        with w_col:
            st.markdown('<span class="sec-pill">Step 2 • Source Water</span>', unsafe_allow_html=True)
            st.subheader("💧 Water Quality Inputs", anchor="water-quality")
            st.number_input(
                "Freshwater EC (dS/m)",
                min_value=0.0,
                max_value=20.0,
                step=0.1,
                key="main_freshwater_ec",
                on_change=sync_field,
                args=("main_freshwater_ec", "freshwater_ec"),
            )
            st.number_input(
                "Saline Water EC (dS/m)",
                min_value=0.0,
                max_value=50.0,
                step=0.1,
                key="main_saline_ec",
                on_change=sync_field,
                args=("main_saline_ec", "saline_ec"),
            )

        with m_col:
            st.markdown('<span class="sec-pill">Step 3 • Blend Target</span>', unsafe_allow_html=True)
            st.subheader("⚙️ Water Mixing Configuration", anchor="mixing-config")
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
                "Target irrigation-water EC (dS/m)",
                min_value=0.0,
                max_value=50.0,
                step=0.1,
                key="main_target_ec",
                on_change=sync_field,
                args=("main_target_ec", "target_ec"),
            )

        st.caption(
            "The target EC must be independently selected using local irrigation, "
            "soil, crop and water-quality recommendations."
        )

        # Live precision blend feasibility strip
        preview = compute_blend_result(is_preview=True)
        if preview and preview["error"]:
            st.markdown(
                f'<div class="blend-strip-warn">⚠️ {html.escape(preview["error"])}</div>',
                unsafe_allow_html=True,
            )
        elif preview:
            p_sal = preview["saline_fraction"] * 100.0
            p_fresh = 100.0 - p_sal
            st.markdown(
                f'<div class="blend-strip-ok">✓ Valid Blend Window '
                f'({preview["freshwater_ec"]:.2f} – {preview["saline_ec"]:.2f} dS/m) • '
                f'Estimated Mix: {p_fresh:.1f}% Freshwater ({preview["fresh_volume"]:.2f} L) / '
                f'{p_sal:.1f}% Saline ({preview["saline_volume"]:.2f} L)</div>',
                unsafe_allow_html=True,
            )

        if st.button("Calculate Water Mixing", type="primary", width="stretch", key="main_calc"):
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

        fresh_pct = 100.0 * (1.0 - res["saline_fraction"])
        saline_pct = 100.0 * res["saline_fraction"]
        fresh_ml = res["fresh_volume"] * 1000.0
        saline_ml = res["saline_volume"] * 1000.0
        ece_note = f"Soil ECe ref: {res['crop_limit']:.1f} dS/m" if res["crop_limit"] is not None else "No ECe threshold set"

        st.markdown(
            f"""
            <div class="kpi-grid">
              <div class="kpi-card" style="--accent: #0ea5e9;">
                <div class="kpi-label">Freshwater Required</div>
                <div class="kpi-value">{res['fresh_volume']:.2f} L</div>
                <div class="kpi-sub">{fresh_ml:,.0f} mL • {fresh_pct:.2f}% share</div>
              </div>
              <div class="kpi-card" style="--accent: #f59e0b;">
                <div class="kpi-label">Saline Water Required</div>
                <div class="kpi-value">{res['saline_volume']:.2f} L</div>
                <div class="kpi-sub">{saline_ml:,.0f} mL • {saline_pct:.2f}% share</div>
              </div>
              <div class="kpi-card" style="--accent: #14b8a6;">
                <div class="kpi-label">Calculated Final EC</div>
                <div class="kpi-value">{res['target_ec']:.2f} dS/m</div>
                <div class="kpi-sub">Est. TDS ~{res['est_tds_ppm']:,.0f} ppm (EC × 640)</div>
              </div>
              <div class="kpi-card" style="--accent: #22c55e;">
                <div class="kpi-label">Selected Crop</div>
                <div class="kpi-value">{res['crop_icon']} {html.escape(res['crop'])}</div>
                <div class="kpi-sub">{ece_note}</div>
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
        st.iframe(animation_html, height=535)

        # Precision EC Spectrum Bar
        spectrum_html = render_ec_spectrum(
            fresh_ec=res["freshwater_ec"],
            target_ec=res["target_ec"],
            saline_ec=res["saline_ec"],
        )
        st.iframe(spectrum_html, height=145)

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
                    f"**Exact Blend Ratio:** `{ratio_str}` &nbsp;|&nbsp; "
                    f"**Freshwater:** `{fresh_pct:.2f}%` &nbsp;|&nbsp; **Saline:** `{saline_pct:.2f}%`"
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
                width="stretch"
            )

            if st.button("Clear History"):
                st.session_state.history = []
                st.rerun()
        else:
            st.info("No calculations performed yet. Click **Calculate Water Mixing** to log a run.")


# 15. FOOTER
st.divider()
st.caption("Smart Salt-Water Crop Analysis | Prototype Version 2.1")
st.caption(
    "Calculated mixing values are theoretical. "
    "They do not account for all soil, ion toxicity, "
    "drainage or crop-specific irrigation constraints."
)
