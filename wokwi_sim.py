"""Drop-in Wokwi Simulator + LoRa + Blending + Tamil Voice Streamlit Module."""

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


def _render_schematic(state: TelemetryState) -> str:
    col = "#ef4444" if state.locked else "#10b981"
    pump_txt = "LOCKED" if state.locked else "PUMP ON"
    fill_h = max(6, min(64, int((state.rain_l / 100.0) * 64)))
    tank_y = 24 + (64 - fill_h)
    ec_r, ec_b1, ec_b2 = state.ec_sources
    return f"""
    <svg viewBox="0 0 800 220" width="100%" style="background:#0b1720;border:1px solid #1e3a3a;border-radius:14px;">
      <rect x="20" y="20" width="120" height="72" rx="10" fill="#0f172a" stroke="#38bdf8" stroke-width="2"/>
      <rect x="24" y="{tank_y}" width="112" height="{fill_h}" rx="6" fill="rgba(56,189,248,0.45)"/>
      <text x="80" y="48" text-anchor="middle" fill="#f8fafc" font-size="12" font-weight="700">Rainwater</text>
      <text x="80" y="66" text-anchor="middle" fill="#bae6fd" font-size="11">{ec_r:.2f} dS/m | {state.rain_l:.0f}L</text>

      <rect x="20" y="108" width="120" height="44" rx="10" fill="#0f172a" stroke="#f59e0b" stroke-width="2"/>
      <text x="80" y="127" text-anchor="middle" fill="#f8fafc" font-size="12" font-weight="700">Borewell 1</text>
      <text x="80" y="143" text-anchor="middle" fill="#fde68a" font-size="11">{ec_b1:.2f} dS/m</text>

      <rect x="20" y="162" width="120" height="44" rx="10" fill="#0f172a" stroke="#a78bfa" stroke-width="2"/>
      <text x="80" y="181" text-anchor="middle" fill="#f8fafc" font-size="12" font-weight="700">Borewell 2</text>
      <text x="80" y="197" text-anchor="middle" fill="#ddd6fe" font-size="11">{ec_b2:.2f} dS/m</text>

      <line x1="140" y1="56" x2="250" y2="70" stroke="{col}" stroke-width="4" stroke-dasharray="6 4"/>
      <line x1="140" y1="150" x2="250" y2="150" stroke="{col}" stroke-width="4" stroke-dasharray="6 4"/>

      <rect x="250" y="42" width="150" height="56" rx="12" fill="#0e222a" stroke="#38bdf8" stroke-width="2"/>
      <text x="325" y="65" text-anchor="middle" fill="#7dd3fc" font-size="11" font-weight="700">Low Valve ({state.src_low})</text>
      <text x="325" y="84" text-anchor="middle" fill="#f8fafc" font-size="13" font-weight="700">{state.v_low:.1f} L | {state.deg_low}°</text>

      <rect x="250" y="122" width="150" height="56" rx="12" fill="#0e222a" stroke="#34d399" stroke-width="2"/>
      <text x="325" y="145" text-anchor="middle" fill="#6ee7b7" font-size="11" font-weight="700">High Valve ({state.src_high})</text>
      <text x="325" y="164" text-anchor="middle" fill="#f8fafc" font-size="13" font-weight="700">{state.v_high:.1f} L | {state.deg_high}°</text>

      <line x1="400" y1="70" x2="470" y2="105" stroke="{col}" stroke-width="4"/>
      <line x1="400" y1="150" x2="470" y2="115" stroke="{col}" stroke-width="4"/>

      <rect x="470" y="52" width="155" height="116" rx="14" fill="#071a18" stroke="{col}" stroke-width="2.5"/>
      <text x="547" y="78" text-anchor="middle" fill="#94a3b8" font-size="11" font-weight="700">MIXING CHAMBER</text>
      <text x="547" y="110" text-anchor="middle" fill="#f8fafc" font-size="21" font-weight="800">{state.final_ec:.2f} dS/m</text>
      <text x="547" y="132" text-anchor="middle" fill="#6ee7b7" font-size="11">Target: {state.target_ec:.2f} dS/m</text>
      <text x="547" y="152" text-anchor="middle" fill="{col}" font-size="11" font-weight="700">{"POST-MIX OK" if not state.locked else "LOCKED"}</text>

      <line x1="625" y1="110" x2="675" y2="110" stroke="{col}" stroke-width="5"/>
      <circle cx="732" cy="110" r="44" fill="#0f172a" stroke="{col}" stroke-width="3.5"/>
      <text x="732" y="108" text-anchor="middle" fill="{col}" font-size="13" font-weight="800">{pump_txt}</text>
      <text x="732" y="126" text-anchor="middle" fill="#cbd5e1" font-size="11">{state.crop} [{state.stage}]</text>
    </svg>
    """


def render_wokwi_panel(lang: str = "en") -> TelemetryState:
    """Render the complete Wokwi Live Bridge + Mixing Visualizer + Tamil Voice widget."""
    tab_sim, tab_paste = st.tabs(["🎛️ Wokwi Twin Controls", "📋 Paste Live Wokwi Serial"])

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

    reason_msg = LOCK_MESSAGES.get(state.reason, LOCK_MESSAGES["UNSAFE_OR_EXTREME_EC"]).get(lang, "")
    if state.locked:
        st.error(f"🛑 **SAFETY LOCK ({state.mode})** — {reason_msg}")
    else:
        st.success(f"✅ **VERIFIED SAFE ({state.mode})** — {reason_msg}")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Target ECw", f"{state.target_ec:.2f} dS/m", f"Max {state.max_ec:.2f}")
    k2.metric("Post-Mix ECw", f"{state.final_ec:.2f} dS/m", f"{state.src_low}+{state.src_high}")
    k3.metric("Freshwater Saved", f"{state.fresh_saved_pct:.1f}%", f"Rain {state.rain_l:.0f} L")
    k4.metric("Pump / Valves", "ON" if state.pump_on else "LOCKED", f"{state.deg_low}° / {state.deg_high}°")

    st.markdown(_render_schematic(state), unsafe_allow_html=True)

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
    voice_payload = json.dumps({"text": voice_text, "lang": speech_lang}, ensure_ascii=False)

    components.html(
        f"""
        <div style="background:#0e222a;border:1px solid #10b981;border-radius:12px;padding:12px;color:#ecfdf5;font-family:sans-serif;display:flex;justify-content:space-between;align-items:center;gap:10px;">
          <div style="font-size:13px;"><b>🎙️ Voice Assistant:</b> {voice_text}</div>
          <button id="wkSpeakBtn"
            style="background:#10b981;color:#fff;border:none;border-radius:999px;padding:8px 14px;font-weight:700;cursor:pointer;white-space:nowrap;">
            🔊 Speak
          </button>
        </div>
        <script>
          const WK_VOICE = {voice_payload};
          document.getElementById("wkSpeakBtn").addEventListener("click", () => {{
            const u = new SpeechSynthesisUtterance(WK_VOICE.text);
            u.lang = WK_VOICE.lang;
            speechSynthesis.cancel();
            speechSynthesis.speak(u);
          }});
        </script>
        """,
        height=76,
    )
    with st.expander("📡 Raw Wokwi / LoRa Frame"):
        st.code(state.raw_frame)

    return state