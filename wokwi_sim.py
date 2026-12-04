"""Prettier Drop-in Wokwi Simulator + LoRa + Blending + Bilingual Voice Module."""

from __future__ import annotations

import html
import json
import re
from dataclasses import asdict, dataclass
from typing import Any

import requests
import streamlit as st

DEFAULT_WOKWI_TOPIC = "agroblend-ec-482443763290363905"

# FAO Irrigation & Drainage Paper No. 29 (Table 4) — Irrigation water ECw (dS/m)
FAO29_CROPS: dict[str, dict[str, Any]] = {
    "Rice":    {"stages": {"Seed": 1.5, "Veg": 2.0, "Flow": 1.8, "Mat": 2.2}, "max_ec": 2.6},
    "Wheat":   {"stages": {"Seed": 2.5, "Veg": 3.5, "Flow": 4.0, "Mat": 4.5}, "max_ec": 4.8},
    "Tomato":  {"stages": {"Seed": 1.2, "Veg": 1.7, "Flow": 1.9, "Mat": 2.1}, "max_ec": 2.3},
    "Cotton":  {"stages": {"Seed": 3.0, "Veg": 4.5, "Flow": 5.0, "Mat": 5.5}, "max_ec": 6.0},
    "Maize":   {"stages": {"Seed": 0.9, "Veg": 1.1, "Flow": 1.2, "Mat": 1.4}, "max_ec": 1.7},
    "Coconut": {"stages": {"Seed": 1.0, "Veg": 1.5, "Flow": 1.8, "Mat": 2.0}, "max_ec": 2.6},
    "Banana":  {"stages": {"Seed": 0.7, "Veg": 0.8, "Flow": 0.8, "Mat": 0.9}, "max_ec": 1.0},
    "Custom":  {"stages": {"Seed": 1.5, "Veg": 1.5, "Flow": 1.5, "Mat": 1.5}, "max_ec": 2.0},
}


def extract_sensor_ecs(state: TelemetryState) -> tuple[float, float] | None:
    """Return (freshwater_ec, saline_ec) from a Wokwi TelemetryState."""
    ec = state.ec_sources
    if not any(v > 0 for v in ec):
        return None
    source_map = {"Rain": ec[0], "Bore1": ec[1], "Bore2": ec[2]}
    fresh_val = source_map.get(state.src_low, ec[0])
    saline_val = source_map.get(state.src_high, max(ec[1], ec[2]))
    if saline_val <= fresh_val:
        fresh_val = min(ec)
        saline_val = max(ec)
    return (round(float(fresh_val), 2), round(float(saline_val), 2))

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

PAGE_THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif;
}
.stApp {
    background: radial-gradient(circle at 82% 8%, #0f3d33 0%, #071921 48%, #040b10 100%);
    color: #e2e8f0;
}
.block-container {
    padding-top: 1.8rem;
    padding-bottom: 2.5rem;
    max-width: 1380px;
}
</style>
"""

THEME_CSS = """
<style>
.wk-hero {
    background: linear-gradient(130deg, rgba(16, 185, 129, 0.18), rgba(14, 165, 233, 0.14) 60%, rgba(15, 23, 42, 0.65));
    border: 1px solid rgba(52, 211, 153, 0.36);
    border-radius: 20px;
    padding: 22px 26px;
    margin-bottom: 18px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 16px;
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.34);
    backdrop-filter: blur(12px);
}
.wk-hero-lock {
    background: linear-gradient(130deg, rgba(239, 68, 68, 0.22), rgba(245, 158, 11, 0.14) 60%, rgba(15, 23, 42, 0.72));
    border: 1px solid rgba(248, 113, 113, 0.55);
}
.wk-pill {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 8px 16px;
    border-radius: 999px;
    font-size: 13.5px;
    font-weight: 800;
    letter-spacing: 0.03em;
}
.wk-pill-safe { background: rgba(16,185,129,0.22); color: #6ee7b7; border: 1px solid #10b981; }
.wk-pill-lock { background: rgba(239,68,68,0.24); color: #fecaca; border: 1px solid #ef4444; box-shadow: 0 0 16px rgba(239,68,68,0.28); }
.wk-pill-wifi { background: rgba(56,189,248,0.20); color: #bae6fd; border: 1px solid rgba(56,189,248,0.55); }
.wk-pill-lora { background: rgba(245,158,11,0.22); color: #fde68a; border: 1px solid #f59e0b; }
.wk-kpi {
    background: linear-gradient(180deg, rgba(15, 27, 46, 0.90), rgba(8, 16, 28, 0.94));
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-top: 4px solid var(--accent, #10b981);
    border-radius: 16px;
    padding: 18px 20px;
    box-shadow: 0 12px 26px rgba(0, 0, 0, 0.28);
    transition: transform 0.16s ease, box-shadow 0.16s ease;
}
.wk-kpi:hover {
    transform: translateY(-2px);
    box-shadow: 0 16px 32px rgba(0, 0, 0, 0.38);
}
.wk-kpi-label {
    font-size: 12.5px;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    font-weight: 700;
}
.wk-kpi-val {
    font-size: 30px;
    font-weight: 800;
    color: #f8fafc;
    margin-top: 6px;
    line-height: 1.15;
    font-variant-numeric: tabular-nums;
}
.wk-kpi-sub {
    font-size: 13.5px;
    color: #a7f3d0;
    margin-top: 6px;
    font-family: 'JetBrains Mono', monospace;
}
.wk-iframe-wrap {
    border: 1px solid rgba(56, 189, 248, 0.40);
    border-radius: 18px;
    overflow: hidden;
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.38);
}
div[data-baseweb="tab-list"] {
    gap: 10px;
    background: rgba(15, 23, 42, 0.72);
    padding: 8px;
    border-radius: 14px;
    border: 1px solid rgba(148, 163, 184, 0.2);
}
button[data-baseweb="tab"] {
    border-radius: 10px !important;
    font-weight: 700 !important;
    font-size: 15px !important;
    padding: 10px 18px !important;
    color: #E2E8F0 !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: #6EE7B7 !important;
    background: rgba(16, 185, 129, 0.18) !important;
}
[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(11, 22, 34, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.22) !important;
    border-radius: 16px !important;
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


def fetch_latest_wokwi_cloud(topic: str = DEFAULT_WOKWI_TOPIC) -> tuple[TelemetryState, str] | None:
    """Poll ntfy.sh for the newest telemetry JSON pushed by Wokwi ESP32."""
    clean_topic = topic.strip()
    if not clean_topic:
        return None
    try:
        resp = requests.get(
            f"https://ntfy.sh/{clean_topic}/json?poll=1",
            timeout=3,
        )
        if resp.status_code != 200 or not resp.text.strip():
            return None
        lines = [ln for ln in resp.text.strip().splitlines() if ln.strip()]
        for raw_line in reversed(lines):
            envelope = json.loads(raw_line)
            if envelope.get("event") != "message":
                continue
            payload = envelope.get("message", "")
            msg_id = str(envelope.get("id", ""))
            try:
                parsed = parse_wokwi_line(payload)
                return (parsed, msg_id)
            except Exception:
                continue
    except Exception:
        return None
    return None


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
    glow = "rgba(239,68,68,0.38)" if state.locked else "rgba(16,185,129,0.35)"
    pump_txt = "LOCKED" if state.locked else "PUMP ON"
    fill_h = max(8, min(72, int((state.rain_l / 100.0) * 72)))
    tank_y = 26 + (72 - fill_h)
    ec_r, ec_b1, ec_b2 = state.ec_sources
    flow_anim = "" if state.locked else '<animate attributeName="stroke-dashoffset" from="24" to="0" dur="0.85s" repeatCount="indefinite"/>'
    pump_spin = "" if state.locked else '<animateTransform attributeName="transform" type="rotate" from="0 820 132" to="360 820 132" dur="2.2s" repeatCount="indefinite"/>'
    low_bar = max(5, int((state.deg_low / 180.0) * 144))
    high_bar = max(5, int((state.deg_high / 180.0) * 144))

    return f"""
    <svg viewBox="0 0 900 264" width="100%" style="background:linear-gradient(180deg,#081720,#051017);border:1px solid rgba(52,211,153,0.34);border-radius:18px;box-shadow:0 14px 36px rgba(0,0,0,0.40);">
      <defs>
        <pattern id="wkGrid" width="24" height="24" patternUnits="userSpaceOnUse">
          <path d="M 24 0 L 0 0 0 24" fill="none" stroke="rgba(148,163,184,0.07)" stroke-width="0.9"/>
        </pattern>
        <linearGradient id="rainGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.85"/>
          <stop offset="100%" stop-color="#0284c7" stop-opacity="0.52"/>
        </linearGradient>
        <linearGradient id="mixGrad" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#092924"/>
          <stop offset="100%" stop-color="#0a1826"/>
        </linearGradient>
      </defs>

      <rect x="0" y="0" width="900" height="264" rx="18" fill="url(#wkGrid)"/>

      <!-- Rainwater Tank -->
      <rect x="22" y="20" width="150" height="82" rx="14" fill="#0b1726" stroke="#38bdf8" stroke-width="2.2"/>
      <rect x="26" y="{tank_y}" width="142" height="{fill_h}" rx="8" fill="url(#rainGrad)"/>
      <text x="97" y="50" text-anchor="middle" fill="#f8fafc" font-size="14" font-weight="800">💧 Rainwater</text>
      <text x="97" y="74" text-anchor="middle" fill="#e0f2fe" font-size="12.5" font-weight="600">{ec_r:.2f} dS/m · {state.rain_l:.0f} L</text>

      <!-- Borewell 1 & 2 -->
      <rect x="22" y="116" width="150" height="56" rx="12" fill="#0b1726" stroke="#f59e0b" stroke-width="2"/>
      <text x="97" y="139" text-anchor="middle" fill="#f8fafc" font-size="13.5" font-weight="800">🪨 Borewell 1</text>
      <text x="97" y="159" text-anchor="middle" fill="#fde68a" font-size="12.5" font-weight="600">{ec_b1:.2f} dS/m</text>

      <rect x="22" y="186" width="150" height="56" rx="12" fill="#0b1726" stroke="#a78bfa" stroke-width="2"/>
      <text x="97" y="209" text-anchor="middle" fill="#f8fafc" font-size="13.5" font-weight="800">🌊 Borewell 2</text>
      <text x="97" y="229" text-anchor="middle" fill="#ddd6fe" font-size="12.5" font-weight="600">{ec_b2:.2f} dS/m</text>

      <!-- Animated Pipes -->
      <line x1="172" y1="62" x2="276" y2="78" stroke="{col}" stroke-width="4.5" stroke-dasharray="10 6">{flow_anim}</line>
      <line x1="172" y1="176" x2="276" y2="176" stroke="{col}" stroke-width="4.5" stroke-dasharray="10 6">{flow_anim}</line>

      <!-- Servo Valves with Opening Bars -->
      <rect x="276" y="40" width="184" height="76" rx="14" fill="#0d222e" stroke="#38bdf8" stroke-width="2"/>
      <text x="368" y="63" text-anchor="middle" fill="#7dd3fc" font-size="12.5" font-weight="800">LOW VALVE ({state.src_low})</text>
      <text x="368" y="85" text-anchor="middle" fill="#f8fafc" font-size="15" font-weight="800">{state.v_low:.1f} L · {state.deg_low}°</text>
      <rect x="296" y="98" width="144" height="7" rx="3.5" fill="#1e293b"/>
      <rect x="296" y="98" width="{low_bar}" height="7" rx="3.5" fill="#38bdf8"/>

      <rect x="276" y="138" width="184" height="76" rx="14" fill="#0d222e" stroke="#34d399" stroke-width="2"/>
      <text x="368" y="161" text-anchor="middle" fill="#6ee7b7" font-size="12.5" font-weight="800">HIGH VALVE ({state.src_high})</text>
      <text x="368" y="183" text-anchor="middle" fill="#f8fafc" font-size="15" font-weight="800">{state.v_high:.1f} L · {state.deg_high}°</text>
      <rect x="296" y="196" width="144" height="7" rx="3.5" fill="#1e293b"/>
      <rect x="296" y="196" width="{high_bar}" height="7" rx="3.5" fill="#34d399"/>

      <!-- Pipes to Mixing Chamber -->
      <line x1="460" y1="78" x2="528" y2="118" stroke="{col}" stroke-width="4.5" stroke-dasharray="10 6">{flow_anim}</line>
      <line x1="460" y1="176" x2="528" y2="144" stroke="{col}" stroke-width="4.5" stroke-dasharray="10 6">{flow_anim}</line>

      <!-- Mixing Chamber -->
      <rect x="528" y="56" width="190" height="150" rx="18" fill="url(#mixGrad)" stroke="{col}" stroke-width="2.8"/>
      <text x="623" y="84" text-anchor="middle" fill="#94a3b8" font-size="12" font-weight="800" letter-spacing="0.8">MIXING CHAMBER</text>
      <text x="623" y="124" text-anchor="middle" fill="#f8fafc" font-size="27" font-weight="800">{state.final_ec:.2f} dS/m</text>
      <text x="623" y="152" text-anchor="middle" fill="#6ee7b7" font-size="13.5" font-weight="700">Target: {state.target_ec:.2f} dS/m</text>
      <rect x="556" y="168" width="134" height="24" rx="12" fill="{glow}"/>
      <text x="623" y="184" text-anchor="middle" fill="#f8fafc" font-size="11.5" font-weight="800">{"VERIFIED SAFE" if not state.locked else "FLOW BLOCKED"}</text>

      <!-- Pump Outlet -->
      <line x1="718" y1="132" x2="764" y2="132" stroke="{col}" stroke-width="5.5" stroke-dasharray="10 6">{flow_anim}</line>
      <circle cx="820" cy="132" r="52" fill="#0b1726" stroke="{col}" stroke-width="3.8"/>
      <circle cx="820" cy="132" r="59" fill="none" stroke="{glow}" stroke-width="3.5"/>
      <g opacity="0.22">
        <line x1="820" y1="92" x2="820" y2="172" stroke="{col}" stroke-width="4" stroke-linecap="round"/>
        <line x1="780" y1="132" x2="860" y2="132" stroke="{col}" stroke-width="4" stroke-linecap="round"/>
        {pump_spin}
      </g>
      <text x="820" y="129" text-anchor="middle" fill="{col}" font-size="15.5" font-weight="800">{pump_txt}</text>
      <text x="820" y="150" text-anchor="middle" fill="#cbd5e1" font-size="12.5" font-weight="600">{state.crop} · {state.stage}</text>
    </svg>
    """


def render_wokwi_panel(lang: str = "en", apply_page_theme: bool = False) -> TelemetryState:
    """Render the enlarged, beautified Wokwi Live Embed + Twin Controls + Schematic + Bilingual Voice."""
    if apply_page_theme:
        st.markdown(PAGE_THEME_CSS, unsafe_allow_html=True)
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
        st.iframe(
            wokwi_url,
            height=640,
            alt="Wokwi ESP32 salinity sensor and irrigation valve simulator",
        )
        st.markdown("</div>", unsafe_allow_html=True)
        st.caption(
            "Start your ESP32 simulation above. Copy any JSON or LORA_TX line from Wokwi's Serial Monitor "
            "into 'Paste Live Wokwi Serial' to sync the schematic & bilingual EN + தமிழ் voice assistant."
        )

    with tab_paste:
        sample = '{"mode":"WIFI","crop":"Tomato","stage":"Veg","targetEC":1.70,"maxEC":2.30,"tempC":26.0,"rainL":78.0,"ec":[0.35,5.10,2.40],"srcL":"Rain","srcH":"Bore2","vLow":3.41,"vHigh":6.59,"degLow":61,"degHigh":119,"finalEC":1.71,"freshSaved":65.9,"pump":true,"locked":false,"reason":"NONE"}'
        raw = st.text_area("Paste Wokwi JSON or LORA_TX line:", value=sample, height=105, key="wk_paste")
        if st.button("Load Wokwi Frame", type="primary", key="wk_load"):
            try:
                parsed_state = parse_wokwi_line(raw)
                st.session_state["wk_parsed"] = parsed_state
                st.session_state["wk_latest_state"] = parsed_state.to_dict()
                st.session_state["wk_sync_requested"] = True
                st.success("Loaded live Wokwi reading! Syncing to dashboard...")
                st.rerun()
            except Exception as exc:
                st.error(f"Parse error: {exc}")

    with tab_sim:
        with st.container(border=True):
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
    st.session_state["wk_latest_state"] = state.to_dict()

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
    reason_en = LOCK_MESSAGES.get(state.reason, LOCK_MESSAGES["UNSAFE_OR_EXTREME_EC"])["en"]
    reason_ta = LOCK_MESSAGES.get(state.reason, LOCK_MESSAGES["UNSAFE_OR_EXTREME_EC"])["ta"]
    reason_msg = f"{reason_en} &nbsp;|&nbsp; {reason_ta}" if lang == "en" else f"{reason_ta} &nbsp;|&nbsp; {reason_en}"
    hero_cls = "wk-hero wk-hero-lock" if state.locked else "wk-hero"

    st.markdown(
        f"""
        <div class="{hero_cls}">
          <div>
            <div style="font-size:24px;font-weight:800;color:#f8fafc;letter-spacing:-0.01em;">🌱 AgroBlend AI · Live Hardware Twin</div>
            <div style="font-size:14.5px;color:#dbeafe;margin-top:5px;line-height:1.5;">{reason_msg}</div>
          </div>
          <div style="display:flex;gap:10px;flex-wrap:wrap;">{net_pill}{lock_pill}</div>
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
        f"எச்சரிக்கை! {state.crop} பயிருக்கு இந்த நீர் பாதுகாப்பற்றது. {reason_ta}"
        if state.locked
        else f"ஆம், இந்த கலப்பு நீர் {state.crop} பயிருக்கு பாதுகாப்பானது. இறுதி EC {state.final_ec:.2f}. {state.fresh_saved_pct:.0f} சதவீதம் நன்னீர் சேமிக்கப்படுகிறது."
    )
    en_reply = (
        f"Alert! Unsafe for {state.crop}. {reason_en}"
        if state.locked
        else f"Safe for {state.crop}. Final ECw is {state.final_ec:.2f} dS/m, saving {state.fresh_saved_pct:.0f}% freshwater."
    )

    safe_en_html = html.escape(en_reply)
    safe_ta_html = html.escape(ta_reply)
    voice_payload = json.dumps(
        {
            "enText": en_reply,
            "taText": ta_reply,
            "isLocked": state.locked,
            "primaryLang": "ta-IN" if lang == "ta" else "en-IN",
        },
        ensure_ascii=False,
    )

    voice_border = "rgba(248, 113, 113, 0.60)" if state.locked else "rgba(52, 211, 153, 0.48)"
    voice_bg = (
        "linear-gradient(135deg, rgba(58, 18, 26, 0.94), rgba(24, 14, 24, 0.96))"
        if state.locked
        else "linear-gradient(135deg, rgba(14, 38, 46, 0.96), rgba(9, 26, 24, 0.96))"
    )
    voice_badge = "🚨 BILINGUAL SAFETY ALERT (EN + தமிழ்)" if state.locked else "🎙️ BILINGUAL VOICE ASSISTANT (EN + தமிழ்)"
    voice_badge_col = "#fca5a5" if state.locked else "#6ee7b7"

    st.iframe(
        f"""
        <!DOCTYPE html>
        <html>
        <head>
        <meta charset="utf-8" />
        <style>
          * {{ box-sizing: border-box; font-family: 'Segoe UI', system-ui, sans-serif; }}
          body {{ margin: 0; padding: 0; background: transparent; }}
          .voice-card {{
            background: {voice_bg};
            border: 1.5px solid {voice_border};
            border-radius: 18px;
            padding: 18px 20px;
            color: #f8fafc;
            box-shadow: 0 12px 30px rgba(0, 0, 0, 0.32);
          }}
          .voice-top {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 12px;
            margin-bottom: 12px;
          }}
          .voice-title {{
            font-size: 13.5px;
            color: {voice_badge_col};
            font-weight: 800;
            letter-spacing: 0.05em;
          }}
          .voice-controls {{
            display: flex;
            align-items: center;
            gap: 8px;
            flex-wrap: wrap;
          }}
          .v-select {{
            background: rgba(15, 23, 42, 0.85);
            color: #e2e8f0;
            border: 1px solid rgba(148, 163, 184, 0.35);
            border-radius: 999px;
            padding: 7px 12px;
            font-size: 13px;
            font-weight: 600;
            outline: none;
          }}
          .v-btn {{
            border-radius: 999px;
            padding: 9px 17px;
            font-size: 13.5px;
            font-weight: 700;
            cursor: pointer;
            transition: transform 0.12s ease, opacity 0.12s ease;
          }}
          .v-btn:hover {{ transform: translateY(-1px); }}
          .v-btn-ask {{
            background: rgba(56, 189, 248, 0.22);
            color: #bae6fd;
            border: 1px solid #38bdf8;
          }}
          .v-btn-speak {{
            background: linear-gradient(90deg, #10b981, #059669);
            color: #ffffff;
            border: none;
            box-shadow: 0 4px 14px rgba(16, 185, 129, 0.35);
          }}
          .v-btn-stop {{
            background: rgba(239, 68, 68, 0.2);
            color: #fecaca;
            border: 1px solid rgba(248, 113, 113, 0.55);
          }}
          .voice-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 12px;
          }}
          @media (max-width: 720px) {{
            .voice-grid {{ grid-template-columns: 1fr; }}
          }}
          .lang-box {{
            background: rgba(15, 23, 42, 0.52);
            border: 1px solid rgba(148, 163, 184, 0.22);
            border-radius: 12px;
            padding: 11px 14px;
          }}
          .lang-tag {{
            font-size: 11px;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #93c5fd;
            margin-bottom: 4px;
          }}
          .lang-text {{
            font-size: 14.5px;
            line-height: 1.48;
            color: #f8fafc;
          }}
          .heard-line {{
            font-size: 12.5px;
            color: #cbd5e1;
            margin-top: 8px;
            display: none;
          }}
        </style>
        </head>
        <body>
          <div class="voice-card">
            <div class="voice-top">
              <div class="voice-title">{voice_badge}</div>
              <div class="voice-controls">
                <select id="wkVoiceMode" class="v-select" title="Voice Output Mode">
                  <option value="both" selected>🔊 Both (EN + தமிழ்)</option>
                  <option value="en">English Only</option>
                  <option value="ta">தமிழ் Only</option>
                </select>
                <select id="wkVoiceTone" class="v-select" title="Voice Style">
                  <option value="clear" selected>🎙️ Clear Natural</option>
                  <option value="slow">🐢 Calm &amp; Slow</option>
                  <option value="brisk">⚡ Crisp Alert</option>
                </select>
                <button id="wkMicBtn" class="v-btn v-btn-ask">🎤 Ask</button>
                <button id="wkSpeakBtn" class="v-btn v-btn-speak">🔊 Speak Alert</button>
                <button id="wkStopBtn" class="v-btn v-btn-stop">⏹ Stop</button>
              </div>
            </div>
            <div class="voice-grid">
              <div class="lang-box">
                <div class="lang-tag">English Alert</div>
                <div class="lang-text">{safe_en_html}</div>
              </div>
              <div class="lang-box">
                <div class="lang-tag" style="color:#a7f3d0;">தமிழ் எச்சரிக்கை (Tamil)</div>
                <div class="lang-text">{safe_ta_html}</div>
              </div>
            </div>
            <div id="wkHeardMsg" class="heard-line"></div>
          </div>

          <script>
            const WK_VOICE = {voice_payload};
            let cachedVoices = [];

            function refreshVoices() {{
              if (!('speechSynthesis' in window)) return;
              cachedVoices = speechSynthesis.getVoices() || [];
            }}
            if ('speechSynthesis' in window) {{
              refreshVoices();
              speechSynthesis.onvoiceschanged = refreshVoices;
            }}

            function pickBestVoice(langPrefix) {{
              const matches = cachedVoices.filter(v => (v.lang || '').toLowerCase().startsWith(langPrefix.toLowerCase()));
              if (matches.length) {{
                const natural = matches.find(v => /natural|neural|google|microsoft|raveena|heera|valluvar|pallavi/i.test(v.name));
                return natural || matches[0];
              }}
              const base = langPrefix.split('-')[0].toLowerCase();
              return cachedVoices.find(v => (v.lang || '').toLowerCase().startsWith(base)) || null;
            }}

            function playAlertTone() {{
              if (!WK_VOICE.isLocked) return;
              try {{
                const ctx = new (window.AudioContext || window.webkitAudioContext)();
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.type = 'triangle';
                osc.frequency.setValueAtTime(740, ctx.currentTime);
                osc.frequency.exponentialRampToValueAtTime(520, ctx.currentTime + 0.18);
                gain.gain.setValueAtTime(0.08, ctx.currentTime);
                gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.22);
                osc.connect(gain);
                gain.connect(ctx.destination);
                osc.start();
                osc.stop(ctx.currentTime + 0.23);
              }} catch (e) {{}}
            }}

            function buildUtterance(text, langCode, tone) {{
              const u = new SpeechSynthesisUtterance(text);
              u.lang = langCode;
              const best = pickBestVoice(langCode);
              if (best) u.voice = best;
              if (tone === 'slow') {{
                u.rate = 0.84;
                u.pitch = 1.0;
              }} else if (tone === 'brisk') {{
                u.rate = 1.08;
                u.pitch = 1.06;
              }} else {{
                u.rate = 0.95;
                u.pitch = 1.02;
              }}
              return u;
            }}

            function speakNow() {{
              if (!('speechSynthesis' in window)) return;
              refreshVoices();
              speechSynthesis.cancel();
              playAlertTone();

              const mode = document.getElementById("wkVoiceMode").value;
              const tone = document.getElementById("wkVoiceTone").value;

              if (mode === 'en') {{
                speechSynthesis.speak(buildUtterance(WK_VOICE.enText, 'en-IN', tone));
              }} else if (mode === 'ta') {{
                speechSynthesis.speak(buildUtterance(WK_VOICE.taText, 'ta-IN', tone));
              }} else {{
                const uEn = buildUtterance(WK_VOICE.enText, 'en-IN', tone);
                const uTa = buildUtterance(WK_VOICE.taText, 'ta-IN', tone);
                uEn.onend = () => speechSynthesis.speak(uTa);
                speechSynthesis.speak(uEn);
              }}
            }}

            document.getElementById("wkSpeakBtn").addEventListener("click", speakNow);
            document.getElementById("wkStopBtn").addEventListener("click", () => {{
              if ('speechSynthesis' in window) speechSynthesis.cancel();
            }});

            document.getElementById("wkMicBtn").addEventListener("click", () => {{
              const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
              if (!SR) {{ speakNow(); return; }}
              const rec = new SR();
              rec.lang = WK_VOICE.primaryLang;
              const micBtn = document.getElementById("wkMicBtn");
              const heardEl = document.getElementById("wkHeardMsg");
              micBtn.innerText = "🔴 Listening...";
              rec.onresult = (e) => {{
                heardEl.style.display = "block";
                heardEl.innerText = 'Heard: "' + e.results[0][0].transcript + '"';
                speakNow();
              }};
              rec.onend = () => {{ micBtn.innerText = "🎤 Ask"; }};
              rec.start();
            }});
          </script>
        </body>
        </html>
        """,
        height=205,
        alt="Bilingual farmer voice assistant panel",
    )

    with st.expander("📡 Raw Wokwi / LoRa Frame"):
        st.code(state.raw_frame, language="json" if state.mode == "WIFI" else "text")

    return state


if __name__ == "__main__":
    st.set_page_config(page_title="AgroBlend AI — Wokwi Twin", page_icon="🌱", layout="wide")
    top_l, top_r = st.columns([4, 1])
    top_l.markdown("## 🌱 AgroBlend AI — Smart Saline Water Controller")
    lang_pick = top_r.radio("Language / மொழி", ["English", "தமிழ்"], horizontal=True)
    render_wokwi_panel(lang="ta" if lang_pick == "தமிழ்" else "en", apply_page_theme=True)