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

# 3. DASHBOARD & NAVIGATION CSS
st.markdown("""
<style>
.main {
    background-color: #f5f9fc;
}

div[data-testid="stMetric"] {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 14px 16px;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
}

.nav-links a {
    display: block;
    padding: 6px 10px;
    margin: 3px 0;
    border-radius: 8px;
    text-decoration: none;
    color: inherit;
    font-size: 0.9rem;
    font-weight: 500;
    border: 1px solid rgba(148, 163, 184, 0.25);
    transition: background-color 0.15s ease, border-color 0.15s ease;
}

.nav-links a:hover {
    background-color: rgba(56, 189, 248, 0.14);
    border-color: rgba(56, 189, 248, 0.55);
}

.sb-summary-card {
    background: rgba(15, 23, 42, 0.05);
    border: 1px solid rgba(148, 163, 184, 0.3);
    border-radius: 10px;
    padding: 10px 12px;
    font-size: 0.85rem;
    line-height: 1.5;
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

if "last_result" not in st.session_state:
    st.session_state.last_result = None

if "calc_error" not in st.session_state:
    st.session_state.calc_error = None

if "nav_view" not in st.session_state:
    st.session_state.nav_view = "🏠 Full Dashboard"


def sync_field(source_key: str, canonical_key: str) -> None:
    """Keep sidebar and main dashboard controls synchronized."""
    st.session_state[canonical_key] = st.session_state[source_key]


def run_calculation() -> None:
    """Validate current inputs, compute mixing volumes, and store history."""
    fw_ec = float(st.session_state["freshwater_ec"])
    sw_ec = float(st.session_state["saline_ec"])
    tgt_ec = float(st.session_state["target_ec"])
    tot_vol = float(st.session_state["total_volume"])
    sel_crop = st.session_state["crop"]
    crop_info = CROP_DATA[sel_crop]

    if sw_ec <= fw_ec:
        st.session_state.calc_error = "Saline-water EC must be higher than freshwater EC."
        st.session_state.last_result = None
        return

    if not (fw_ec <= tgt_ec <= sw_ec):
        st.session_state.calc_error = (
            "Target EC must be between freshwater EC and saline-water EC."
        )
        st.session_state.last_result = None
        return

    saline_fraction = (tgt_ec - fw_ec) / (sw_ec - fw_ec)
    saline_volume = tot_vol * saline_fraction
    fresh_volume = tot_vol - saline_volume

    st.session_state.calc_error = None
    st.session_state.last_result = {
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
    }

    st.session_state.history.append({
        "Time": datetime.now().strftime("%H:%M:%S"),
        "Crop": sel_crop,
        "Freshwater EC": fw_ec,
        "Saline EC": sw_ec,
        "Target EC": tgt_ec,
        "Freshwater (L)": round(fresh_volume, 2),
        "Saline water (L)": round(saline_volume, 2),
    })


# 6. INTERACTIVE SVG/HTML ANIMATION BUILDER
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
    """Build a self-contained animated SVG SCADA hydraulic mixing diagram."""
    fresh_pct = (1.0 - saline_frac) * 100.0
    saline_pct = saline_frac * 100.0

    fresh_open = fresh_vol > 0
    saline_open = saline_vol > 0

    fresh_fill_h = max(16.0, min(105.0, 20.0 + fresh_pct * 0.85)) if fresh_open else 10.0
    saline_fill_h = max(16.0, min(105.0, 20.0 + saline_pct * 0.85)) if saline_open else 10.0
    fresh_fill_y = 172.0 - fresh_fill_h
    saline_fill_y = 382.0 - saline_fill_h

    mix_r = int(14 + saline_frac * (217 - 14))
    mix_g = int(165 + saline_frac * (145 - 165))
    mix_b = int(233 + saline_frac * (45 - 233))
    mix_top_color = f"rgb({min(255, mix_r + 35)}, {min(255, mix_g + 35)}, {min(255, mix_b + 35)})"
    mix_bot_color = f"rgb({max(0, mix_r - 20)}, {max(0, mix_g - 30)}, {max(0, mix_b - 25)})"

    fresh_pipe_cls = "pipe-flow fresh-flow" if fresh_open else "pipe-closed"
    saline_pipe_cls = "pipe-flow saline-flow" if saline_open else "pipe-closed"
    fresh_valve_cls = "valve-spin-active" if fresh_open else "valve-spin-off"
    saline_valve_cls = "valve-spin-active" if saline_open else "valve-spin-off"

    fresh_status_txt = "OPEN" if fresh_open else "CLOSED"
    fresh_status_bg = "#10b981" if fresh_open else "#64748b"
    saline_status_txt = "OPEN" if saline_open else "CLOSED"
    saline_status_bg = "#f59e0b" if saline_open else "#64748b"

    fresh_dur = f"{max(0.45, 1.8 - (1.0 - saline_frac) * 1.15):.2f}s"
    saline_dur = f"{max(0.45, 1.8 - saline_frac * 1.15):.2f}s"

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
        background: linear-gradient(135deg, #0b1324 0%, #111c33 100%);
        border: 1px solid #243554;
        border-radius: 16px;
        padding: 16px 18px 12px 18px;
        color: #e2e8f0;
        box-shadow: 0 12px 28px rgba(2, 6, 23, 0.25);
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
        font-size: 14px;
        font-weight: 700;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        color: #93c5fd;
      }

      .live-dot {
        width: 10px;
        height: 10px;
        border-radius: 50%;
        background: #22c55e;
        box-shadow: 0 0 10px #22c55e;
        animation: livePulse 1.4s ease-in-out infinite;
      }

      .speed-controls {
        display: flex;
        align-items: center;
        gap: 6px;
      }

      .speed-btn {
        background: #1e293b;
        color: #cbd5e1;
        border: 1px solid #334155;
        border-radius: 8px;
        padding: 4px 10px;
        font-size: 12px;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.15s ease;
      }

      .speed-btn:hover { background: #27364f; color: #ffffff; }
      .speed-btn.active {
        background: #0284c7;
        border-color: #38bdf8;
        color: #ffffff;
      }

      svg.diagram {
        width: 100%;
        max-height: 440px;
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
      .outlet-flow { stroke: #2dd4bf; --pipe-dur: 0.9s; }

      .pipe-closed {
        fill: none;
        stroke: #475569;
        stroke-width: 5;
        stroke-dasharray: 4 6;
        opacity: 0.5;
      }

      .impeller {
        transform-origin: 505px 292px;
        animation: spin var(--imp-dur, 1.3s) linear infinite;
      }

      .valve-spin-active {
        transform-box: fill-box;
        transform-origin: center;
        animation: valvePulse 1.8s ease-in-out infinite;
      }

      .valve-spin-off { opacity: 0.45; }

      .wave-1 { animation: waveShift 3.2s linear infinite; }
      .wave-2 { animation: waveShiftReverse 4.4s linear infinite; }
      .tank-wave { animation: smallWave 2.8s linear infinite; }

      .bubble {
        animation: bubbleRise var(--b-dur, 2.6s) ease-in infinite;
        animation-delay: var(--b-delay, 0s);
      }

      .drip {
        animation: dripFall 1.35s ease-in infinite;
        animation-delay: var(--d-delay, 0s);
      }

      .plant-sway {
        transform-box: fill-box;
        transform-origin: bottom center;
        animation: sway 3.4s ease-in-out infinite;
      }

      .speed-slow .pipe-flow { animation-duration: 2.4s !important; }
      .speed-slow .impeller { animation-duration: 2.8s !important; }
      .speed-slow .wave-1, .speed-slow .wave-2 { animation-duration: 6s !important; }

      .speed-fast .pipe-flow { animation-duration: 0.42s !important; }
      .speed-fast .impeller { animation-duration: 0.55s !important; }
      .speed-fast .wave-1, .speed-fast .wave-2 { animation-duration: 1.5s !important; }
      .speed-fast .drip { animation-duration: 0.7s !important; }

      .paused * { animation-play-state: paused !important; }

      @keyframes dashMove {
        from { stroke-dashoffset: 52; }
        to { stroke-dashoffset: 0; }
      }

      @keyframes spin {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
      }

      @keyframes valvePulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.12); }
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
        20% { opacity: 0.85; }
        85% { opacity: 0.75; }
        100% { transform: translateY(-135px) scale(1.15); opacity: 0; }
      }

      @keyframes dripFall {
        0% { transform: translateY(0px); opacity: 0; }
        18% { opacity: 1; }
        85% { opacity: 0.95; }
        100% { transform: translateY(88px); opacity: 0; }
      }

      @keyframes sway {
        0%, 100% { transform: rotate(-2.5deg); }
        50% { transform: rotate(2.5deg); }
      }

      @keyframes livePulse {
        0%, 100% { opacity: 1; transform: scale(1); }
        50% { opacity: 0.45; transform: scale(0.85); }
      }
    </style>
    </head>
    <body>
      <div id="scadaRoot" class="scada-wrap">
        <div class="scada-header">
          <div class="scada-title">
            <span class="live-dot"></span>
            <span>Live Hydraulic Mixing &amp; Irrigation Twin</span>
          </div>
          <div class="speed-controls">
            <button class="speed-btn" onclick="setMode('speed-slow', this)">0.5x</button>
            <button class="speed-btn active" onclick="setMode('', this)">1x</button>
            <button class="speed-btn" onclick="setMode('speed-fast', this)">2x</button>
            <button class="speed-btn" onclick="setMode('paused', this)">Pause</button>
          </div>
        </div>

        <svg class="diagram" viewBox="0 0 960 420" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
              <path d="M 24 0 L 0 0 0 24" fill="none" stroke="#1e293b" stroke-width="0.8"/>
            </pattern>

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

          <rect x="0" y="0" width="960" height="420" rx="12" fill="url(#grid)" opacity="0.65"/>

          <!-- FRESHWATER SOURCE TANK -->
          <text x="110" y="34" text-anchor="middle" fill="#7dd3fc" font-size="12" font-weight="700">FRESHWATER TANK</text>
          <rect x="35" y="48" width="150" height="124" rx="10" fill="#0f172a" stroke="#38bdf8" stroke-width="2.5"/>
          <g clip-path="url(#freshTankClip)">
            <rect x="35" y="__FRESH_FILL_Y__" width="150" height="130" fill="url(#freshGrad)" opacity="0.88"/>
            <path class="tank-wave" d="M 35 __FRESH_FILL_Y__ Q 52.5 __FRESH_WAVE_HI__ 70 __FRESH_FILL_Y__ T 105 __FRESH_FILL_Y__ T 140 __FRESH_FILL_Y__ T 175 __FRESH_FILL_Y__ T 210 __FRESH_FILL_Y__ T 245 __FRESH_FILL_Y__ L 245 180 L 35 180 Z" fill="#7dd3fc" opacity="0.38"/>
          </g>
          <rect x="52" y="138" width="116" height="24" rx="6" fill="rgba(15,23,42,0.82)"/>
          <text x="110" y="154" text-anchor="middle" fill="#f8fafc" font-size="12" font-weight="700">__FRESH_VOL__ L (__FRESH_PCT__%)</text>
          <text x="110" y="190" text-anchor="middle" fill="#94a3b8" font-size="11">EC: __FRESH_EC__ dS/m</text>

          <!-- SALINE SOURCE TANK -->
          <text x="110" y="244" text-anchor="middle" fill="#fcd34d" font-size="12" font-weight="700">SALINE WATER TANK</text>
          <rect x="35" y="258" width="150" height="124" rx="10" fill="#0f172a" stroke="#f59e0b" stroke-width="2.5"/>
          <g clip-path="url(#salineTankClip)">
            <rect x="35" y="__SALINE_FILL_Y__" width="150" height="130" fill="url(#salineGrad)" opacity="0.86"/>
            <path class="tank-wave" d="M 35 __SALINE_FILL_Y__ Q 52.5 __SALINE_WAVE_HI__ 70 __SALINE_FILL_Y__ T 105 __SALINE_FILL_Y__ T 140 __SALINE_FILL_Y__ T 175 __SALINE_FILL_Y__ T 210 __SALINE_FILL_Y__ T 245 __SALINE_FILL_Y__ L 245 390 L 35 390 Z" fill="#fde68a" opacity="0.35"/>
          </g>
          <rect x="52" y="348" width="116" height="24" rx="6" fill="rgba(15,23,42,0.82)"/>
          <text x="110" y="364" text-anchor="middle" fill="#f8fafc" font-size="12" font-weight="700">__SALINE_VOL__ L (__SALINE_PCT__%)</text>
          <text x="110" y="400" text-anchor="middle" fill="#94a3b8" font-size="11">EC: __SALINE_EC__ dS/m</text>

          <!-- PIPELINES & VALVES -->
          <path d="M 185 110 L 315 110 L 315 178 L 395 178" fill="none" stroke="#1e293b" stroke-width="14" stroke-linejoin="round"/>
          <path d="M 185 110 L 315 110 L 315 178 L 395 178" class="__FRESH_PIPE_CLS__" stroke-linejoin="round"/>

          <path d="M 185 320 L 315 320 L 315 252 L 395 252" fill="none" stroke="#1e293b" stroke-width="14" stroke-linejoin="round"/>
          <path d="M 185 320 L 315 320 L 315 252 L 395 252" class="__SALINE_PIPE_CLS__" stroke-linejoin="round"/>

          <g class="__FRESH_VALVE_CLS__">
            <circle cx="255" cy="110" r="18" fill="#0f172a" stroke="__FRESH_STATUS_BG__" stroke-width="3.5"/>
            <line x1="244" y1="110" x2="266" y2="110" stroke="#e2e8f0" stroke-width="2.5"/>
            <line x1="255" y1="99" x2="255" y2="121" stroke="#e2e8f0" stroke-width="2.5"/>
          </g>
          <rect x="225" y="70" width="60" height="18" rx="9" fill="__FRESH_STATUS_BG__"/>
          <text x="255" y="83" text-anchor="middle" fill="#0f172a" font-size="10" font-weight="800">__FRESH_STATUS__</text>

          <g class="__SALINE_VALVE_CLS__">
            <circle cx="255" cy="320" r="18" fill="#0f172a" stroke="__SALINE_STATUS_BG__" stroke-width="3.5"/>
            <line x1="244" y1="320" x2="266" y2="320" stroke="#e2e8f0" stroke-width="2.5"/>
            <line x1="255" y1="309" x2="255" y2="331" stroke="#e2e8f0" stroke-width="2.5"/>
          </g>
          <rect x="225" y="280" width="60" height="18" rx="9" fill="__SALINE_STATUS_BG__"/>
          <text x="255" y="293" text-anchor="middle" fill="#0f172a" font-size="10" font-weight="800">__SALINE_STATUS__</text>

          <!-- CENTRAL MIXING CHAMBER -->
          <rect x="475" y="44" width="60" height="28" rx="6" fill="#334155" stroke="#64748b" stroke-width="2"/>
          <circle cx="523" cy="58" r="4" fill="#22c55e"/>
          <text x="505" y="34" text-anchor="middle" fill="#cbd5e1" font-size="12" font-weight="700">MIXING CHAMBER</text>

          <line x1="505" y1="72" x2="505" y2="292" stroke="#94a3b8" stroke-width="4"/>
          <rect x="395" y="92" width="220" height="248" rx="22" fill="#0f172a" stroke="#38bdf8" stroke-width="3"/>

          <g clip-path="url(#mixerClip)">
            <rect x="395" y="155" width="220" height="190" fill="url(#mixGrad)" opacity="0.9"/>
            <path class="wave-2" d="M 380 155 Q 407.5 142 435 155 T 490 155 T 545 155 T 600 155 T 655 155 T 710 155 T 765 155 L 765 345 L 380 345 Z" fill="rgba(255,255,255,0.22)"/>
            <path class="wave-1" d="M 380 158 Q 407.5 170 435 158 T 490 158 T 545 158 T 600 158 T 655 158 T 710 158 T 765 158 L 765 345 L 380 345 Z" fill="rgba(255,255,255,0.28)"/>

            <circle class="bubble" cx="435" cy="310" r="4" fill="rgba(255,255,255,0.65)" style="--b-dur:2.4s; --b-delay:0s;"/>
            <circle class="bubble" cx="470" cy="320" r="3" fill="rgba(255,255,255,0.55)" style="--b-dur:2.9s; --b-delay:0.6s;"/>
            <circle class="bubble" cx="540" cy="315" r="4.5" fill="rgba(255,255,255,0.6)" style="--b-dur:2.2s; --b-delay:1.1s;"/>
            <circle class="bubble" cx="575" cy="322" r="3.5" fill="rgba(255,255,255,0.55)" style="--b-dur:2.7s; --b-delay:0.3s;"/>
            <circle class="bubble" cx="505" cy="308" r="3" fill="rgba(255,255,255,0.7)" style="--b-dur:2.0s; --b-delay:1.5s;"/>

            <g class="impeller">
              <ellipse cx="477" cy="292" rx="26" ry="7" fill="#e2e8f0" opacity="0.92"/>
              <ellipse cx="533" cy="292" rx="26" ry="7" fill="#e2e8f0" opacity="0.92"/>
              <ellipse cx="505" cy="264" rx="7" ry="26" fill="#cbd5e1" opacity="0.88"/>
              <ellipse cx="505" cy="320" rx="7" ry="26" fill="#cbd5e1" opacity="0.88"/>
              <circle cx="505" cy="292" r="9" fill="#0f172a" stroke="#e2e8f0" stroke-width="2.5"/>
            </g>
          </g>

          <rect x="422" y="352" width="166" height="44" rx="10" fill="#1e293b" stroke="#334155" stroke-width="1.5"/>
          <text x="505" y="371" text-anchor="middle" fill="#38bdf8" font-size="12" font-weight="800">Target EC: __TARGET_EC__ dS/m</text>
          <text x="505" y="388" text-anchor="middle" fill="#cbd5e1" font-size="11">Total Batch: __TOTAL_VOL__ L</text>

          <!-- OUTLET & CROP IRRIGATION ZONE -->
          <path d="M 615 215 L 750 215 L 750 140 L 900 140" fill="none" stroke="#1e293b" stroke-width="14" stroke-linejoin="round"/>
          <path d="M 615 215 L 750 215 L 750 140 L 900 140" class="pipe-flow outlet-flow" stroke-linejoin="round"/>

          <g class="valve-spin-active">
            <circle cx="678" cy="215" r="17" fill="#0f172a" stroke="#2dd4bf" stroke-width="3.5"/>
            <line x1="668" y1="215" x2="688" y2="215" stroke="#e2e8f0" stroke-width="2.5"/>
            <line x1="678" y1="205" x2="678" y2="225" stroke="#e2e8f0" stroke-width="2.5"/>
          </g>
          <rect x="646" y="176" width="64" height="18" rx="9" fill="#2dd4bf"/>
          <text x="678" y="189" text-anchor="middle" fill="#0f172a" font-size="10" font-weight="800">IRRIGATE</text>

          <rect x="780" y="144" width="12" height="10" rx="2" fill="#94a3b8"/>
          <rect x="832" y="144" width="12" height="10" rx="2" fill="#94a3b8"/>
          <rect x="884" y="144" width="12" height="10" rx="2" fill="#94a3b8"/>

          <path class="drip" d="M 786 158 C 782 165 782 170 786 170 C 790 170 790 165 786 158 Z" fill="#38bdf8" style="--d-delay:0s;"/>
          <path class="drip" d="M 838 158 C 834 165 834 170 838 170 C 842 170 842 165 838 158 Z" fill="#38bdf8" style="--d-delay:0.45s;"/>
          <path class="drip" d="M 890 158 C 886 165 886 170 890 170 C 894 170 894 165 890 158 Z" fill="#38bdf8" style="--d-delay:0.9s;"/>

          <rect x="755" y="242" width="175" height="145" rx="14" fill="#0f291e" stroke="#22c55e" stroke-width="2"/>
          <path d="M 757 340 L 928 340 L 928 373 Q 928 385 916 385 L 769 385 Q 757 385 757 373 Z" fill="#451a03" opacity="0.85"/>

          <g class="plant-sway">
            <path d="M 792 340 Q 788 308 776 298" fill="none" stroke="#4ade80" stroke-width="3.5" stroke-linecap="round"/>
            <path d="M 792 340 Q 798 305 810 296" fill="none" stroke="#22c55e" stroke-width="3.5" stroke-linecap="round"/>
            <path d="M 842 340 Q 838 300 824 288" fill="none" stroke="#4ade80" stroke-width="4" stroke-linecap="round"/>
            <path d="M 842 340 Q 848 296 862 288" fill="none" stroke="#22c55e" stroke-width="4" stroke-linecap="round"/>
            <path d="M 892 340 Q 888 308 876 298" fill="none" stroke="#4ade80" stroke-width="3.5" stroke-linecap="round"/>
            <path d="M 892 340 Q 898 305 910 296" fill="none" stroke="#22c55e" stroke-width="3.5" stroke-linecap="round"/>
          </g>

          <text x="842" y="274" text-anchor="middle" fill="#bbf7d0" font-size="14" font-weight="800">__CROP_ICON__ __CROP_NAME__</text>
          <text x="842" y="368" text-anchor="middle" fill="#fde68a" font-size="11" font-weight="600">Irrigating @ __TARGET_EC__ dS/m</text>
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


# 7. LEFT-SIDE NAVIGATION & QUICK-ACCESS PANEL
with st.sidebar:
    st.title("🧭 Navigation Panel")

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
              <a href="#results-animation" target="_self">📊 Results &amp; Live Animation</a>
              <a href="#ratio-valves" target="_self">⚖️ Mixing Ratio &amp; Valves</a>
              <a href="#water-status" target="_self">⚠️ Water Quality Status</a>
              <a href="#history" target="_self">📜 Calculation History</a>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.divider()
    st.subheader("⚡ Quick Access Controls")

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
            <strong>Active Setup</strong><br/>
            Crop: {active_icon} {html.escape(active_crop)}<br/>
            Fresh / Saline EC: {st.session_state['freshwater_ec']:.1f} / {st.session_state['saline_ec']:.1f} dS/m<br/>
            Target EC: {st.session_state['target_ec']:.1f} dS/m<br/>
            Batch Volume: {st.session_state['total_volume']:.0f} L
        </div>
        """,
        unsafe_allow_html=True,
    )


# 8. LOCALIZED LABELS FOR MAIN DASHBOARD
if st.session_state["language"] == "தமிழ்":
    crop_label = "பயிரை தேர்ந்தெடுக்கவும்"
    water_label = "மொத்த நீரின் அளவு (லிட்டர்)"
else:
    crop_label = "Select your crop"
    water_label = "Total water volume (Litres)"


# 9. MAIN DASHBOARD HEADER
st.title("🌱 Smart Salt-Water Crop Analysis")
st.caption("Smart Irrigation | Crop-Based Salinity Management")
st.divider()


# 10. DASHBOARD SECTION VISIBILITY FLAGS
show_setup = nav_view in ("🏠 Full Dashboard", "🌾 Crop & Water Setup")
show_results = nav_view in ("🏠 Full Dashboard", "💧 Mixing & Live Animation")
show_history = nav_view in ("🏠 Full Dashboard", "📜 Calculation History")


# 11. SETUP & INPUT SECTIONS (ON MAIN DASHBOARD)
if show_setup:
    # Language & Crop Selection
    st.selectbox(
        "Select Language / மொழியை தேர்ந்தெடுக்கவும்",
        ["English", "தமிழ்"],
        key="main_language",
        on_change=sync_field,
        args=("main_language", "language"),
    )

    st.subheader("🌾 Crop Selection", anchor="crop-selection")
    crop = st.selectbox(
        crop_label,
        list(CROP_DATA.keys()),
        key="main_crop",
        on_change=sync_field,
        args=("main_crop", "crop"),
    )

    crop_limit = CROP_DATA[crop]["ece"]
    if crop_limit is not None:
        st.metric(
            "Reference soil salinity threshold (ECe)",
            f"{crop_limit} dS/m"
        )
        st.caption(
            "This is a soil salinity reference, not an irrigation-water EC limit."
        )
    else:
        st.info(
            "No crop threshold configured. Use a locally validated reference "
            "before making irrigation decisions."
        )

    st.divider()

    # Water Quality Inputs
    st.subheader("💧 Water Quality Inputs", anchor="water-quality")
    col1, col2 = st.columns(2)

    with col1:
        st.number_input(
            "Freshwater EC (dS/m)",
            min_value=0.0,
            max_value=20.0,
            step=0.1,
            key="main_freshwater_ec",
            on_change=sync_field,
            args=("main_freshwater_ec", "freshwater_ec"),
        )

    with col2:
        st.number_input(
            "Saline Water EC (dS/m)",
            min_value=0.0,
            max_value=50.0,
            step=0.1,
            key="main_saline_ec",
            on_change=sync_field,
            args=("main_saline_ec", "saline_ec"),
        )

    # Water Mixing Configuration
    st.subheader("⚙️ Water Mixing Configuration", anchor="mixing-config")
    col3, col4 = st.columns(2)

    with col3:
        st.number_input(
            water_label,
            min_value=1.0,
            max_value=100000.0,
            step=10.0,
            key="main_total_volume",
            on_change=sync_field,
            args=("main_total_volume", "total_volume"),
        )

    with col4:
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

    if st.button("Calculate Water Mixing", type="primary", width="stretch", key="main_calc"):
        run_calculation()


# Display validation error if any
if st.session_state.calc_error:
    st.error(st.session_state.calc_error)


# 12. RESULTS & LIVE ANIMATION SECTIONS
if show_results:
    res = st.session_state.last_result

    if res is not None:
        st.divider()
        st.subheader("📊 Water Mixing Results & Live Animation", anchor="results-animation")

        r1, r2, r3, r4 = st.columns(4)
        r1.metric("Freshwater Required", f"{res['fresh_volume']:.2f} L")
        r2.metric("Saline Water Required", f"{res['saline_volume']:.2f} L")
        r3.metric("Calculated Final EC", f"{res['target_ec']:.2f} dS/m")
        r4.metric("Selected Crop", f"{res['crop_icon']} {res['crop']}")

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
        st.iframe(animation_html, height=530)

        # Mixing Ratio & Valve Status
        st.subheader("⚖️ Mixing Ratio & Valve Status", anchor="ratio-valves")
        col_ratio, col_valves = st.columns([2, 1])

        with col_ratio:
            fresh_pct = 100.0 * (1.0 - res["saline_fraction"])
            saline_pct = 100.0 * res["saline_fraction"]
            st.write(f"**Freshwater:** {fresh_pct:.1f}% ({res['fresh_volume']:.2f} L)")
            st.progress(1.0 - res["saline_fraction"])
            st.write(f"**Saline Water:** {saline_pct:.1f}% ({res['saline_volume']:.2f} L)")

        with col_valves:
            if res["fresh_volume"] > 0:
                st.success("Freshwater Valve: OPEN")
            else:
                st.info("Freshwater Valve: CLOSED")

            if res["saline_volume"] > 0:
                st.warning("Saline Water Valve: OPEN")
            else:
                st.info("Saline Water Valve: CLOSED")

        # Water Quality Status
        st.divider()
        st.subheader("⚠️ Water Quality Status", anchor="water-status")
        if res["target_ec"] == res["freshwater_ec"]:
            st.success("Freshwater-only mixture calculated.")
        else:
            st.info(
                "Mixing calculation completed. Verify the target "
                "irrigation-water EC against local agronomic guidance."
            )

        if res["crop_limit"] is not None:
            st.caption(
                f"{res['crop']} reference soil ECe: {res['crop_limit']} dS/m. "
                "This cannot be directly compared with irrigation-water EC."
            )
    else:
        st.divider()
        st.subheader("📊 Water Mixing Results & Live Animation", anchor="results-animation")
        st.info(
            "Configure your inputs on the dashboard (or via **Quick Access Controls** "
            "in the left panel) and click **Calculate Water Mixing** to start the live animation."
        )


# 13. HISTORY SECTION
if show_history:
    st.divider()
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
        st.info("No calculations performed yet.")


# 14. FOOTER
st.divider()
st.caption("Smart Salt-Water Crop Analysis | Prototype Version 2.0")
st.caption(
    "Calculated mixing values are theoretical. "
    "They do not account for all soil, ion toxicity, "
    "drainage or crop-specific irrigation constraints."
)
