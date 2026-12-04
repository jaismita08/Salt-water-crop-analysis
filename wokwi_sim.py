"""Prettier Drop-in Wokwi Simulator + LoRa + Blending + Tamil Voice Module."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from typing import Any

import streamlit as st
import streamlit.components.v1 as components

# FAO Irrigation & Drainage Paper No. 29 (Table 4) — Irrigation water ECw (dS/m)
FAO29_CROPS: dict[str, dict[str, Any]] = {
    "Rice":    {"stages": {"Seed": 1.5, "Veg": 2.0, "Flow": 1.8, "Mat": 2.2}, "max_ec": 2.6},
    "Coconut": {"stages": {"Seed": 1.0, "Veg": 1.5, "Flow": 1.8, "Mat": 2.0}, "max_ec": 2.6},
    "Banana":  {"stages": {"Seed": 0.7, "Veg": 0.8, "Flow": 0.8, "Mat": 0.9}, "max_ec": 1.0},
    "Tomato":  {"stages": {"Seed": 1.2, "Veg": 1.7, "Flow": 1.9, "Mat": 2.1}, "max_ec": 2.3},
    "Custom":  {"stages": {"Seed": 1.5, "Veg": 1.5, "Flow": 1.5, "Mat": 1.5}, "max_ec": 2.0},
}

LOCK_MESSAGES: dict[str, dict[str, str]] = {
    "NONE": {
        "en": "All safety checks passed. Automatic blending & irrigation active.",
        "ta": "அனைத்து பாதுகாப்பு சோதனைகளும் வெற்றி. தானியங்கி கலவை இயங்குகிறது.",
    },
    "MANUAL_ESTOP": {
        "en": "Emergency Stop is ON. Valves closed & pump locked.",
        "ta": "அவசர நிறுத்த பொத்தான் இயக்கத்தில் உள்ளது. பம்ப் நிறுத்தப்பட்டது.",
    },
    "INSUFFICIENT_FRESHWATER": {
        "en": "Freshwater quantity is insufficient. Safe blending cannot be achieved.",
        "ta": "நன்னீர் அளவு போதாது. பாதுகாப்பான கலவை சாத்தியமில்லை.",
    },
    "ALL_SOURCES_EXCEED_MAX": {
        "en": "All water sources exceed crop max safe ECw. Irrigation blocked.",
        "ta": "அனைத்து நீர் ஆதாரங்களும் பயிரின் பாதுகாப்பான உப்பு வரம்பை தாண்டிவிட்டன.",
    },
    "UNSAFE_OR_EXTREME_EC": {
        "en": "Salinity gap or level is unsafe for blending. System locked.",
        "ta": "உப்பு அளவு கலவைக்கு பாதுகாப்பற்றதாக உள்ளது. பாதுகாப்பு பூட்டு.",
    },
    "POST_MIX_OUT_OF_TOLERANCE": {
        "en": "Post-mix sensor detected EC outside tolerance. Valves shut.",
        "ta": "கலவைக்குப் பிறகு உப்பு அளவு இலக்கை விட மாறுபட்டுள்ளது. வால்வுகள் மூடப்பட்டன.",
    },
}

THEME_CSS = """
<style>
.stApp {
    background: radial-gradient(circle at 85% 10%, #0d332a 0%, #07161b 45%, #040b0f 100%);
    color: #e2e8f0;
}
.wk-hero {
    background: linear-gradient(125deg, rgba(16, 185, 129, 0.16), rgba(14, 165, 233, 0.12));
    border: 1px solid rgba(52, 211, 153, 0.32);
    border-radius: 18px;
    padding: 16px 22px;
    margin-bottom: 14px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.30);
}
.wk-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 14px;
    border-radius: 999px;
    font-size: 12.5px;
    font-weight: 700;
    letter-spacing: 0.02em;
}
.wk-pill-safe { background: rgba(16,185,129,0.20); color: #6ee7b7; border: 1px solid #10b981; }
.wk-pill-lock { background: rgba(239,68,68,0.20); color: #fca5a5; border: 1px solid #ef4444; }
.wk-pill-wifi { background: rgba(56,189,248,0.18); color: #7dd3fc; border: 1px solid rgba(56,189,248,0.5); }
.wk-pill-lora { background: rgba(245,158,11,0.20); color: #fcd34d; border: 1px solid #f59e0b; }
.wk-kpi {
    background: linear-gradient(180deg, rgba(15, 23, 42, 0.85), rgba(9, 17, 28, 0.90));
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-top: 3px solid var(--accent, #10b981);
    border-radius: 14px;
    padding: 14px 16px;
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.25);
}
.wk-kpi-label { font-size: 11px; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.06em; font-weight: 700; }
.wk-kpi-val   { font-size: 25px; font-weight: 800; color: #f8fafc; margin-top: 4px; }
.wk-kpi-sub   { font-size: 12px; color: #a7f3d0; margin-top: 2px; }
.wk-iframe-wrap {
    border: 1px solid rgba(56, 189, 248, 0.35);
    border-radius: 16px;
    overflow: hidden;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35);
}
div[data-baseweb="tab-list"] {
    gap: 8px;
    background: rgba(15, 23, 42, 0.65);
    padding: 6px;
    border-radius: 12px;
    border: 1px solid rgba(148, 163, 184, 0.16);
}
button[data-baseweb="tab"] {
    border-radius: 9px !important;
    font-weight: 600 !important;
}
</style>
"""


@dataclass
class TelemetryState:
    mode: str = "WIFI"
    crop: str = "Tomato"
    stage: str = "Veg"
    target_ec: float = 1.70
    max_ec: float = 2.30
    temp_c: float = 25.0
    rain_l: float = 80.0
    ec_sources: tuple[float, float, float] = (0.35, 5.20, 2.45)
    src_low: str = "Rain"
    src_high: str = "Bore2"
    v_low: float = 3.57
    v_high: float = 6.43
    deg_low: int = 64
    deg_high: int = 116
    final_ec: float = 1.70
    fresh_saved_pct: float = 64.3
    pump_on: bool = True
    locked: bool = False
    reason: str = "NONE"
    lora_seq: int = 0
    lora_rssi: int = -84
    raw_frame: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def parse_wokwi_line(raw_line: str) -> TelemetryState:
    """Parse Wokwi Serial output (Wi-Fi JSON or Offline LORA_TX frame)."""
    line = raw_line.strip()
    if not line:
        raise ValueError("Empty Wokwi telemetry line.")

    if line.startswith("{"):
        d = json.loads(line)
        ec = d.get("ec", [0.0, 0.0, 0.0])
        return TelemetryState(
            mode=str(d.get("mode", "WIFI")),
            crop=str(d.get("crop", "Tomato")),
            stage=str(d.get("stage", "Veg")),
            target_ec=float(d.get("targetEC", 1.7)),
            max_ec=float(d.get("maxEC", 2.3)),
            temp_c=float(d.get("tempC", 25.0)),
            rain_l=float(d.get("rainL", 80.0)),
            ec_sources=(float(ec[0]), float(ec[1]), float(ec[2])),
            src_low=str(d.get("srcL", "Rain")),
            src_high=str(d.get("srcH", "Bore1")),
            v_low=float(d.get("vLow", 0.0)),
            v_high=float(d.get("vHigh", 0.0)),
            deg_low=int(d.get("degLow", 0)),
            deg_high=int(d.get("degHigh", 0)),
            final_ec=float(d.get("finalEC", 0.0)),
            fresh_saved_pct=float(d.get("freshSaved", 0.0)),
            pump_on=bool(d.get("pump", False)),
            locked=bool(d.get("locked", True)),
            reason=str(d.get("reason", "NONE")),
            raw_frame=line,
        )

    if line.startswith("LORA_TX|"):
        kv = {}
        for part in line.split("|")[1:]:
            if ":" in part:
                k, v = part.split(":", 1)
                kv[k.strip().upper()] = v.strip()
        crop = kv.get("CROP", "Tomato")
        save_pct = float(re.sub(r"[^0-9.]", "", kv.get("SAVE", "0")) or "0")
        pump_on = kv.get("PUMP", "0") == "1"
        v_high = round((save_pct / 100.0) * 10.0, 2)
        v_low = round(10.0 - v_high, 2)
        return TelemetryState(
            mode="LORA",
            crop=crop,
            stage=kv.get("STG", "Veg"),
            target_ec=float(kv.get("TGT", 1.7)),
            max_ec=FAO29_CROPS.get(crop, FAO29_CROPS["Tomato"])["max_ec"],
            final_ec=float(kv.get("FIN", 0.0)),
            fresh_saved_pct=save_pct,
            v_low=v_low,
            v_high=v_high,
            deg_low=0 if not pump_on else round((v_low / 10.0) * 180),
            deg_high=0 if not pump_on else round((v_high / 10.0) * 180),
            pump_on=pump_on,
            locked=not pump_on,
            reason=kv.get("LOCK", "NONE"),
            lora_seq=int(kv.get("SEQ", 1)),
            lora_rssi=int(kv.get("RSSI", -84)),
            raw_frame=line,
        )

    raise ValueError("Paste a Wokwi JSON line ({...}) or LoRa frame (LORA_TX|...).")


def compute_optimal_blend(
    crop: str,
    stage: str,
    ec_rain_raw: float,
    ec_bore1_raw: float,
    ec_bore2_raw: float,
    rain_tank_l: float,
    temp_c: float = 25.0,
    mix_drift: float = 0.0,
    estop: bool = False,
    lora_mode: bool = False,
    total_volume: float = 10.0,
) -> TelemetryState:
    """3-source FAO-29 blending optimizer + 25C EC compensation + Safety Lock."""
    prof = FAO29_CROPS.get(crop, FAO29_CROPS["Tomato"])
    target_ec = prof["stages"].get(stage, 1.7)
    max_ec = prof["max_ec"]

    factor = max(0.2, 1.0 + 0.02 * (temp_c - 25.0))
    ec = tuple(round(max(0.0, min(10.0, v / factor)), 2) for v in (ec_rain_raw, ec_bore1_raw, ec_bore2_raw))
    names = ("Rain", "Bore1", "Bore2")
    avail = (rain_tank_l, 100.0, 100.0)

    found, best_l, best_h, frac_h, min_rain, best_salt = False, 0, 1, 0.0, 9999.0, 9999.0
    if not estop:
        for i in range(3):
            if ec[i] <= target_ec and ec[i] <= max_ec and avail[i] >= total_volume:
                rain_used = total_volume if i == 0 else 0.0
                if not found or rain_used < min_rain:
                    found, best_l, best_h, frac_h, min_rain, best_salt = True, i, i, 0.0, rain_used, ec[i]
        for i in range(3):
            for j in range(3):
                if i != j and ec[i] <= target_ec < ec[j] and (ec[j] - ec[i]) >= 0.10 and ec[j] <= 8.5:
                    xh = max(0.0, min(1.0, (target_ec - ec[i]) / (ec[j] - ec[i])))
                    vh, vl = xh * total_volume, (1.0 - xh) * total_volume
                    if avail[i] >= vl and avail[j] >= vh:
                        rain_used = vl if i == 0 else (vh if j == 0 else 0.0)
                        if not found or rain_used < min_rain - 0.01 or (abs(rain_used - min_rain) <= 0.01 and ec[j] < best_salt):
                            found, best_l, best_h, frac_h, min_rain, best_salt = True, i, j, xh, rain_used, ec[j]

    locked, reason = False, "NONE"
    v_low = v_high = final_ec = fresh_saved = 0.0
    if estop:
        locked, reason = True, "MANUAL_ESTOP"
    elif not found:
        locked = True
        if rain_tank_l < 1.0 and ec[1] > target_ec and ec[2] > target_ec:
            reason = "INSUFFICIENT_FRESHWATER"
        elif all(v > max_ec for v in ec):
            reason = "ALL_SOURCES_EXCEED_MAX"
        else:
            reason = "UNSAFE_OR_EXTREME_EC"
    else:
        v_high = round(frac_h * total_volume, 2)
        v_low = round((1.0 - frac_h) * total_volume, 2)
        fresh_saved = round((1.0 - (min_rain / total_volume)) * 100.0, 1)
        final_ec = round(((ec[best_l] * v_low + ec[best_h] * v_high) / total_volume) + mix_drift, 2)
        if abs(final_ec - target_ec) > 0.15 or final_ec > max_ec:
            locked, reason = True, "POST_MIX_OUT_OF_TOLERANCE"

    deg_low = 0 if locked else (180 if best_l == best_h else round((1.0 - frac_h) * 180))
    deg_high = 0 if locked else (0 if best_l == best_h else round(frac_h * 180))
    pump_on = not locked
    raw_frame = (
        f"LORA_TX|SEQ:1|SF7|RSSI:-84|CROP:{crop}|STG:{stage}|TGT:{target_ec:.2f}"
        f"|FIN:{final_ec:.2f}|SAVE:{fresh_saved:.0f}%|PUMP:{1 if pump_on else 0}|LOCK:{reason}"
        if lora_mode
        else json.dumps({
            "mode": "WIFI", "crop": crop, "stage": stage, "targetEC": target_ec, "maxEC": max_ec,
            "tempC": temp_c, "rainL": rain_tank_l, "ec": list(ec), "srcL": names[best_l],
            "srcH": names[best_h], "vLow": v_low, "vHigh": v_high, "degLow": deg_low,
            "degHigh": deg_high, "finalEC": final_ec, "freshSaved": fresh_saved,
            "pump": pump_on, "locked": locked, "reason": reason,
        })
    )

    return TelemetryState(
        mode="LORA" if lora_mode else "WIFI", crop=crop, stage=stage, target_ec=target_ec,
        max_ec=max_ec, temp_c=temp_c, rain_l=rain_tank_l, ec_sources=ec,
        src_low=names[best_l], src_high=names[best_h], v_low=v_low, v_high=v_high,
        deg_low=deg_low, deg_high=deg_high, final_ec=final_ec, fresh_saved_pct=fresh_saved,
        pump_on=pump_on, locked=locked, reason=reason, lora_seq=1 if lora_mode else 0,
        raw_frame=raw_frame,
    )


def _kpi_card(label: str, val: str, sub: str, accent: str) -> None:
    st.markdown(
        f"""
        <div class="wk-kpi" style="--accent:{accent};">
          <div class="wk-kpi-label">{label}</div>
          <div class="wk-kpi-val">{val}</div>
          <div class="wk-kpi-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_schematic(state: TelemetryState) -> str:
    col = "#ef4444" if state.locked else "#10b981"
    glow = "rgba(239,68,68,0.35)" if state.locked else "rgba(16,185,129,0.35)"
    pump_txt = "LOCKED" if state.locked else "PUMP ON"
    fill_h = max(6, min(64, int((state.rain_l / 100.0) * 64)))
    tank_y = 26 + (64 - fill_h)
    ec_r, ec_b1, ec_b2 = state.ec_sources
    flow_anim = "" if state.locked else '<animate attributeName="stroke-dashoffset" from="20" to="0" dur="0.9s" repeatCount="indefinite"/>'
    low_bar = max(4, int((state.deg_low / 180.0) * 124))
    high_bar = max(4, int((state.deg_high / 180.0) * 124))

    return f"""
    <svg viewBox="0 0 820 236" width="100%" style="background:linear-gradient(180deg,#08151d,#061016);border:1px solid rgba(52,211,153,0.28);border-radius:16px;box-shadow:0 10px 28px rgba(0,0,0,0.35);">
      <defs>
        <linearGradient id="rainGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.75"/>
          <stop offset="100%" stop-color="#0284c7" stop-opacity="0.45"/>
        </linearGradient>
        <linearGradient id="mixGrad" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#082420"/>
          <stop offset="100%" stop-color="#091622"/>
        </linearGradient>
      </defs>

      <!-- Rainwater Tank -->
      <rect x="20" y="22" width="132" height="72" rx="12" fill="#0b1624" stroke="#38bdf8" stroke-width="2"/>
      <rect x="24" y="{tank_y}" width="124" height="{fill_h}" rx="7" fill="url(#rainGrad)"/>
      <text x="86" y="48" text-anchor="middle" fill="#f8fafc" font-size="12.5" font-weight="700">💧 Rainwater</text>
      <text x="86" y="68" text-anchor="middle" fill="#e0f2fe" font-size="11.5">{ec_r:.2f} dS/m · {state.rain_l:.0f}L</text>

      <!-- Borewell 1 & 2 -->
      <rect x="20" y="108" width="132" height="46" rx="11" fill="#0b1624" stroke="#f59e0b" stroke-width="1.8"/>
      <text x="86" y="128" text-anchor="middle" fill="#f8fafc" font-size="12" font-weight="700">🪨 Borewell 1</text>
      <text x="86" y="145" text-anchor="middle" fill="#fde68a" font-size="11.5">{ec_b1:.2f} dS/m</text>

      <rect x="20" y="166" width="132" height="46" rx="11" fill="#0b1624" stroke="#a78bfa" stroke-width="1.8"/>
      <text x="86" y="186" text-anchor="middle" fill="#f8fafc" font-size="12" font-weight="700">🌊 Borewell 2</text>
      <text x="86" y="203" text-anchor="middle" fill="#ddd6fe" font-size="11.5">{ec_b2:.2f} dS/m</text>

      <!-- Animated Pipes -->
      <line x1="152" y1="58" x2="255" y2="70" stroke="{col}" stroke-width="4" stroke-dasharray="10 6">{flow_anim}</line>
      <line x1="152" y1="155" x2="255" y2="155" stroke="{col}" stroke-width="4" stroke-dasharray="10 6">{flow_anim}</line>

      <!-- Servo Valves with Opening Bars -->
      <rect x="255" y="38" width="160" height="66" rx="13" fill="#0d212b" stroke="#38bdf8" stroke-width="1.8"/>
      <text x="335" y="59" text-anchor="middle" fill="#7dd3fc" font-size="11.5" font-weight="700">LOW VALVE ({state.src_low})</text>
      <text x="335" y="77" text-anchor="middle" fill="#f8fafc" font-size="13" font-weight="800">{state.v_low:.1f} L · {state.deg_low}°</text>
      <rect x="273" y="88" width="124" height="6" rx="3" fill="#1e293b"/>
      <rect x="273" y="88" width="{low_bar}" height="6" rx="3" fill="#38bdf8"/>

      <rect x="255" y="122" width="160" height="66" rx="13" fill="#0d212b" stroke="#34d399" stroke-width="1.8"/>
      <text x="335" y="143" text-anchor="middle" fill="#6ee7b7" font-size="11.5" font-weight="700">HIGH VALVE ({state.src_high})</text>
      <text x="335" y="161" text-anchor="middle" fill="#f8fafc" font-size="13" font-weight="800">{state.v_high:.1f} L · {state.deg_high}°</text>
      <rect x="273" y="172" width="124" height="6" rx="3" fill="#1e293b"/>
      <rect x="273" y="172" width="{high_bar}" height="6" rx="3" fill="#34d399"/>

      <!-- Pipes to Mixing Chamber -->
      <line x1="415" y1="71" x2="482" y2="108" stroke="{col}" stroke-width="4" stroke-dasharray="10 6">{flow_anim}</line>
      <line x1="415" y1="155" x2="482" y2="122" stroke="{col}" stroke-width="4" stroke-dasharray="10 6">{flow_anim}</line>

      <!-- Mixing Chamber -->
      <rect x="482" y="52" width="164" height="124" rx="16" fill="url(#mixGrad)" stroke="{col}" stroke-width="2.5"/>
      <text x="564" y="78" text-anchor="middle" fill="#94a3b8" font-size="11" font-weight="700">MIXING CHAMBER</text>
      <text x="564" y="112" text-anchor="middle" fill="#f8fafc" font-size="23" font-weight="800">{state.final_ec:.2f} dS/m</text>
      <text x="564" y="135" text-anchor="middle" fill="#6ee7b7" font-size="12">Target: {state.target_ec:.2f} dS/m</text>
      <rect x="506" y="146" width="116" height="20" rx="10" fill="{glow}"/>
      <text x="564" y="160" text-anchor="middle" fill="#f8fafc" font-size="10.5" font-weight="700">{"VERIFIED SAFE" if not state.locked else "FLOW BLOCKED"}</text>

      <!-- Pump Outlet -->
      <line x1="646" y1="114" x2="692" y2="114" stroke="{col}" stroke-width="5" stroke-dasharray="10 6">{flow_anim}</line>
      <circle cx="748" cy="114" r="46" fill="#0b1624" stroke="{col}" stroke-width="3.5"/>
      <circle cx="748" cy="114" r="52" fill="none" stroke="{glow}" stroke-width="3"/>
      <text x="748" y="112" text-anchor="middle" fill="{col}" font-size="13.5" font-weight="800">{pump_txt}</text>
      <text x="748" y="130" text-anchor="middle" fill="#cbd5e1" font-size="11">{state.crop} · {state.stage}</text>
    </svg>
    """


def render_wokwi_panel(lang: str = "en") -> TelemetryState:
    """Render the sleek Wokwi Live Embed + Twin Controls + Schematic + Tamil Voice."""
    st.markdown(THEME_CSS, unsafe_allow_html=True)

    tab_wokwi, tab_sim, tab_paste = st.tabs([
        "🔌 Live Wokwi Simulator",
        "🎛️ Wokwi Twin Controls",
        "📋 Paste Live Wokwi Serial",
    ])

    with tab_wokwi:
        wokwi_url = st.text_input(
            "Wokwi Project Embed URL",
            value="https://wokwi.com/projects/482443763290363905?embed=1",
            key="wk_embed_url",
        )
        st.markdown('<div class="wk-iframe-wrap">', unsafe_allow_html=True)
        components.iframe(wokwi_url, height=560, scrolling=True)
        st.markdown("</div>", unsafe_allow_html=True)
        st.caption(
            "Start your ESP32 simulation above. Copy any JSON or LORA_TX line from Wokwi's Serial Monitor "
            "into 'Paste Live Wokwi Serial' to sync the schematic & Tamil voice assistant."
        )

    with tab_paste:
        sample = '{"mode":"WIFI","crop":"Tomato","stage":"Veg","targetEC":1.70,"maxEC":2.30,"tempC":26.0,"rainL":78.0,"ec":[0.35,5.10,2.40],"srcL":"Rain","srcH":"Bore2","vLow":3.41,"vHigh":6.59,"degLow":61,"degHigh":119,"finalEC":1.71,"freshSaved":65.9,"pump":true,"locked":false,"reason":"NONE"}'
        raw = st.text_area("Paste Wokwi JSON or LORA_TX line:", value=sample, height=85, key="wk_paste")
        if st.button("Load Wokwi Frame", type="primary", key="wk_load"):
            try:
                st.session_state["wk_parsed"] = parse_wokwi_line(raw)
                st.success("Loaded live Wokwi reading!")
            except Exception as exc:
                st.error(f"Parse error: {exc}")

    with tab_sim:
        c1, c2, c3, c4 = st.columns(4)
        crop = c1.selectbox("Crop (FAO-29)", list(FAO29_CROPS.keys()), index=3, key="wk_crop")
        stage = c2.selectbox("Stage", ["Seed", "Veg", "Flow", "Mat"], index=1, key="wk_stage")
        rain_l = c3.slider("Rain Tank (L)", 0.0, 100.0, 78.0, 1.0, key="wk_tank")
        temp_c = c4.slider("Temp (°C)", 10.0, 45.0, 26.0, 0.5, key="wk_temp")

        s1, s2, s3, s4 = st.columns(4)
        ec_r = s1.slider("Rain EC", 0.0, 4.0, 0.35, 0.05, key="wk_ecr")
        ec_b1 = s2.slider("Bore1 EC", 0.0, 10.0, 5.10, 0.1, key="wk_ecb1")
        ec_b2 = s3.slider("Bore2 EC", 0.0, 10.0, 2.40, 0.1, key="wk_ecb2")
        drift = s4.slider("Post-Mix Fault", 0.0, 0.8, 0.0, 0.02, key="wk_drift")

        t1, t2 = st.columns(2)
        estop = t1.toggle("E-STOP Lock", value=False, key="wk_estop")
        lora_mode = t2.toggle("Offline LoRa Failover", value=False, key="wk_lora")

        sim_state = compute_optimal_blend(crop, stage, ec_r, ec_b1, ec_b2, rain_l, temp_c, drift, estop, lora_mode)

    state = sim_state
    if "wk_parsed" in st.session_state and st.checkbox("Use Pasted Wokwi Frame", value=True, key="wk_use_pasted"):
        state = st.session_state["wk_parsed"]

    net_pill = (
        f'<span class="wk-pill wk-pill-lora">📡 Offline LoRa · {state.lora_rssi} dBm</span>'
        if state.mode == "LORA"
        else '<span class="wk-pill wk-pill-wifi">📶 Wi-Fi Telemetry Online</span>'
    )
    lock_pill = (
        '<span class="wk-pill wk-pill-lock">🛑 SAFETY LOCK ACTIVE</span>'
        if state.locked
        else '<span class="wk-pill wk-pill-safe">✅ TARGET ACHIEVED</span>'
    )
    reason_msg = LOCK_MESSAGES.get(state.reason, LOCK_MESSAGES["UNSAFE_OR_EXTREME_EC"]).get(lang, "")

    st.markdown(
        f"""
        <div class="wk-hero">
          <div>
            <div style="font-size:20px;font-weight:800;color:#f8fafc;">🌱 AgroBlend AI · Live Hardware Twin</div>
            <div style="font-size:13px;color:#cbd5e1;margin-top:3px;">{reason_msg}</div>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">{net_pill}{lock_pill}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        _kpi_card("Target ECw", f"{state.target_ec:.2f} dS/m", f"{state.crop} [{state.stage}] · Max {state.max_ec:.2f}", "#38bdf8")
    with k2:
        _kpi_card("Post-Mix ECw", f"{state.final_ec:.2f} dS/m", f"Blend: {state.src_low} + {state.src_high}", "#ef4444" if state.locked else "#10b981")
    with k3:
        _kpi_card("Freshwater Saved", f"{state.fresh_saved_pct:.1f}%", f"Rain Tank: {state.rain_l:.0f} L · {state.temp_c:.1f}°C", "#34d399")
    with k4:
        _kpi_card("Pump & Valves", "RUNNING" if state.pump_on else "LOCKED", f"Servos: {state.deg_low}° / {state.deg_high}°", "#f59e0b" if state.locked else "#22d3ee")

    st.write("")
    st.markdown(_render_schematic(state), unsafe_allow_html=True)
    st.write("")

    ta_reply = (
        f"எச்சரிக்கை! {state.crop} பயிருக்கு இந்த நீர் பாதுகாப்பற்றது. {LOCK_MESSAGES.get(state.reason, LOCK_MESSAGES['UNSAFE_OR_EXTREME_EC'])['ta']}"
        if state.locked
        else f"ஆம், இந்த கலப்பு நீர் {state.crop} பயிருக்கு பாதுகாப்பானது. இறுதி EC {state.final_ec:.2f}. {state.fresh_saved_pct:.0f} சதவீதம் நன்னீர் சேமிக்கப்படுகிறது."
    )
    en_reply = (
        f"Warning! Unsafe for {state.crop}. {LOCK_MESSAGES.get(state.reason, LOCK_MESSAGES['UNSAFE_OR_EXTREME_EC'])['en']}"
        if state.locked
        else f"Yes, safe for {state.crop}. Final ECw is {state.final_ec:.2f} dS/m, saving {state.fresh_saved_pct:.0f}% freshwater."
    )
    voice_text = ta_reply if lang == "ta" else en_reply
    speech_lang = "ta-IN" if lang == "ta" else "en-IN"
    voice_payload = json.dumps({"text": voice_text, "lang": speech_lang, "isTa": lang == "ta"}, ensure_ascii=False)

    components.html(
        f"""
        <div style="background:linear-gradient(135deg,rgba(14,34,42,0.95),rgba(9,24,20,0.95));
                    border:1px solid rgba(52,211,153,0.40);border-radius:14px;padding:14px 16px;
                    color:#ecfdf5;font-family:'Segoe UI',sans-serif;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;">
          <div style="flex:1;min-width:240px;">
            <div style="font-size:12px;color:#6ee7b7;font-weight:700;letter-spacing:0.04em;">
              {"🎙️ தமிழ் குரல் உதவியாளர் (Voice Input + Output)" if lang == "ta" else "🎙️ Bilingual Farmer Voice Assistant (Speech Input + Output)"}
            </div>
            <div id="wkVoiceMsg" style="font-size:13.5px;margin-top:4px;color:#f8fafc;">{voice_text}</div>
          </div>
          <div style="display:flex;gap:8px;">
            <button id="wkMicBtn" style="background:rgba(56,189,248,0.22);color:#bae6fd;border:1px solid #38bdf8;border-radius:999px;padding:8px 14px;font-weight:700;cursor:pointer;">
              🎤 Ask
            </button>
            <button id="wkSpeakBtn" style="background:linear-gradient(90deg,#10b981,#059669);color:#fff;border:none;border-radius:999px;padding:8px 16px;font-weight:700;cursor:pointer;">
              🔊 Speak
            </button>
          </div>
        </div>
        <script>
          const WK_VOICE = {voice_payload};
          function speakNow() {{
            if (!('speechSynthesis' in window)) return;
            const u = new SpeechSynthesisUtterance(WK_VOICE.text);
            u.lang = WK_VOICE.lang;
            speechSynthesis.cancel();
            speechSynthesis.speak(u);
          }}
          document.getElementById("wkSpeakBtn").addEventListener("click", speakNow);
          document.getElementById("wkMicBtn").addEventListener("click", () => {{
            const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
            if (!SR) {{ speakNow(); return; }}
            const rec = new SR();
            rec.lang = WK_VOICE.lang;
            document.getElementById("wkMicBtn").innerText = "🔴 Listening";
            rec.onresult = (e) => {{
              document.getElementById("wkVoiceMsg").innerText = '"' + e.results[0][0].transcript + '" → ' + WK_VOICE.text;
              speakNow();
            }};
            rec.onend = () => {{ document.getElementById("wkMicBtn").innerText = "🎤 Ask"; }};
            rec.start();
          }});
        </script>
        """,
        height=92,
    )

    with st.expander("📡 Raw Wokwi / LoRa Frame"):
        st.code(state.raw_frame, language="json" if state.mode == "WIFI" else "text")

    return state


if __name__ == "__main__":
    st.set_page_config(page_title="AgroBlend AI — Wokwi Twin", page_icon="🌱", layout="wide")
    top_l, top_r = st.columns([4, 1])
    top_l.markdown("## 🌱 AgroBlend AI — Smart Saline Water Controller")
    lang_pick = top_r.radio("Language / மொழி", ["English", "தமிழ்"], horizontal=True)
    render_wokwi_panel(lang="ta" if lang_pick == "தமிழ்" else "en")