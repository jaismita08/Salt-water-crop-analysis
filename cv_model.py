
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