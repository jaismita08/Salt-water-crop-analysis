
# ==========================================
# SMART SALT-WATER CROP ANALYSIS SYSTEM
# ==========================================

# 1. IMPORT ALL REQUIRED MODULES
import streamlit as st
import time
from datetime import datetime

# 2. PAGE CONFIGURATION
st.set_page_config(
    page_title="Smart Crop Water Analysis",
    page_icon="🌱",
    layout="wide"
)

# 3. ANIMATION CSS
st.markdown("""
<style>

.main {
    background-color: #f5f9fc;
}

.valve {
    width: 35px;
    height: 35px;
    border: 5px solid #2196F3;
    border-radius: 50%;
    margin: 12px auto;
    position: relative;
    animation: pulse 1.5s infinite;
}
/* PASTE THE NEW TANK CSS HERE */

/* WATER TANK ANIMATION */
.tank {
    width: 180px;
    height: 190px;
    border: 5px solid #2196F3;
    border-radius: 12px 12px 25px 25px;
    margin: 20px auto;
    position: relative;
    overflow: hidden;
    background: #eaf7ff;
}

.tank-water {
    position: absolute;
    bottom: 0;
    width: 100%;
    height: 65%;
    background: linear-gradient(180deg, #55d6ff, #0879d1);
    animation: waterRise 4s ease-in-out infinite alternate;
}

.wave {
    position: absolute;
    top: -12px;
    left: -50%;
    width: 200%;
    height: 25px;
    background: rgba(255,255,255,0.55);
    border-radius: 45%;
    animation: waveMove 3s linear infinite;
}

@keyframes waterRise {
    from { height: 35%; }
    to { height: 85%; }
}

@keyframes waveMove {
    from { transform: translateX(0) rotate(0deg); }
    to { transform: translateX(50%) rotate(360deg); }
}

.mixing {
    width: 90px;
    height: 90px;
    border: 7px dotted #2196F3;
    border-radius: 50%;
    margin: 15px auto;
    animation: spin 2s linear infinite;
}

@keyframes spin {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
}

/* YOUR EXISTING CSS CONTINUES HERE */


.valve-off {
    width: 35px;
    height: 35px;
    border: 5px solid #999999;
    border-radius: 50%;
    margin: 12px auto;
}

.water-flow {
    height: 14px;
    background: linear-gradient(
        90deg,
        #2196F3,
        #00BCD4,
        #2196F3
    );
    background-size: 200% 100%;
    animation: flow 2s linear infinite;
    border-radius: 10px;
}

.water-stopped {
    height: 14px;
    background: #999999;
    border-radius: 10px;
}

@keyframes pulse {
    0% { transform: scale(1); }
    50% { transform: scale(1.2); }
    100% { transform: scale(1); }
}

@keyframes flow {
    from { background-position: 100% 0; }
    to { background-position: -100% 0; }
}

</style>
""", unsafe_allow_html=True)


# 4. BUILT-IN CROP EC REFERENCE VALUES
# Values represent soil salinity threshold (ECe),
# NOT direct irrigation-water EC limits.

CROP_DATA = {
    "Rice": 3.0,
    "Wheat": 6.0,
    "Tomato": 2.5,
    "Cotton": 7.7,
    "Maize": 1.7,
    "Coconut": None,
    "Banana": None
}


# 5. WEBSITE HEADER
st.title("🌱 Smart Salt-Water Crop Analysis")
st.caption("Smart Irrigation | Crop-Based Salinity Management")

st.divider()


# 6. LANGUAGE SELECTION
language = st.selectbox(
    "Select Language / மொழியை தேர்ந்தெடுக்கவும்",
    ["English", "தமிழ்"]
)

if language == "தமிழ்":
    crop_label = "பயிரை தேர்ந்தெடுக்கவும்"
    water_label = "மொத்த நீரின் அளவு (லிட்டர்)"
else:
    crop_label = "Select your crop"
    water_label = "Total water volume (Litres)"


# 7. CROP SELECTION
st.subheader("🌾 Crop Selection")

crop = st.selectbox(
    crop_label,
    list(CROP_DATA.keys())
)

crop_limit = CROP_DATA[crop]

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


# 8. WATER INPUTS
st.subheader("💧 Water Quality Inputs")

col1, col2 = st.columns(2)

with col1:
    freshwater_ec = st.number_input(
        "Freshwater EC (dS/m)",
        min_value=0.0,
        max_value=20.0,
        value=0.3,
        step=0.1
    )

with col2:
    saline_ec = st.number_input(
        "Saline Water EC (dS/m)",
        min_value=0.0,
        max_value=50.0,
        value=5.0,
        step=0.1
    )


# 9. MIXING INPUTS
st.subheader("⚙️ Water Mixing Configuration")

col3, col4 = st.columns(2)

with col3:
    total_volume = st.number_input(
        water_label,
        min_value=1.0,
        max_value=100000.0,
        value=100.0,
        step=10.0
    )

with col4:
    target_ec = st.number_input(
        "Target irrigation-water EC (dS/m)",
        min_value=0.0,
        max_value=50.0,
        value=1.0,
        step=0.1
    )

st.caption(
    "The target EC must be independently selected using local irrigation, "
    "soil, crop and water-quality recommendations."
)


# 10. CALCULATION BUTTON
calculate = st.button(
    "Calculate Water Mixing",
    type="primary",
    use_container_width=True
)


# 11. SESSION HISTORY
if "history" not in st.session_state:
    st.session_state.history = []


if calculate:

    # Validate input values
    if saline_ec <= freshwater_ec:
        st.error(
            "Saline-water EC must be higher than freshwater EC."
        )

    elif not (freshwater_ec <= target_ec <= saline_ec):
        st.error(
            "Target EC must be between freshwater EC and saline-water EC."
        )

    else:

        # Mixing formula
        saline_fraction = (
            (target_ec - freshwater_ec) /
            (saline_ec - freshwater_ec)
        )

        saline_volume = total_volume * saline_fraction

        fresh_volume = total_volume - saline_volume

        # 12. RESULT DISPLAY
        st.divider()
        st.subheader("📊 Water Mixing Results")

        result1, result2, result3 = st.columns(3)

        result1.metric(
            "Freshwater Required",
            f"{fresh_volume:.2f} L"
        )

        result2.metric(
            "Saline Water Required",
            f"{saline_volume:.2f} L"
        )

        result3.metric(
            "Calculated Final EC",
            f"{target_ec:.2f} dS/m"
        )

        # 13. VALVE STATUS
        st.divider()
        st.subheader("🚰 Live Irrigation System")

        valve1, valve2 = st.columns(2)

        with valve1:
            st.markdown("### Freshwater Valve")

            if fresh_volume > 0:
                st.markdown(
                    '<div class="valve"></div>',
                    unsafe_allow_html=True
                )
                st.success("OPEN")
            else:
                st.markdown(
                    '<div class="valve-off"></div>',
                    unsafe_allow_html=True
                )
                st.info("CLOSED")

        with valve2:
            st.markdown("### Saline Water Valve")

            if saline_volume > 0:
                st.markdown(
                    '<div class="valve"></div>',
                    unsafe_allow_html=True
                )
                st.warning("OPEN")
            else:
                st.markdown(
                    '<div class="valve-off"></div>',
                    unsafe_allow_html=True
                )
                st.info("CLOSED")

        # 14. WATER FLOW ANIMATION
        
        # 14. WATER FLOW AND TANK ANIMATION

        st.divider()
        st.subheader("💧 Live Water Irrigation Animation")

        # Water pipeline
        st.markdown("### Water Flow Pipeline")

        st.markdown(
            '<div class="water-flow"></div>',
            unsafe_allow_html=True
        )

        # Animated tank
        st.markdown("### 🛢️ Water Storage Tank")

        st.markdown("""
        <div class="tank">
            <div class="tank-water">
                <div class="wave"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Mixing animation
        st.markdown("### ⚙️ Water Mixing Process")

        st.markdown(
            '<div class="mixing"></div>',
            unsafe_allow_html=True
        )

        st.success("Water mixing animation is active!")


        # 15. MIXING RATIO
        st.subheader("Mixing Ratio")

        st.write(
            f"Freshwater: {100 * (1 - saline_fraction):.1f}%"
        )

        st.progress(1 - saline_fraction)

        st.write(
            f"Saline Water: {100 * saline_fraction:.1f}%"
        )

        # 16. WATER QUALITY WARNING
        st.divider()
        st.subheader("⚠️ Water Quality Status")

        if target_ec == freshwater_ec:
            st.success("Freshwater-only mixture calculated.")
        else:
            st.info(
                "Mixing calculation completed. Verify the target "
                "irrigation-water EC against local agronomic guidance."
            )

        if crop_limit is not None:
            st.caption(
                f"{crop} reference soil ECe: {crop_limit} dS/m. "
                "This cannot be directly compared with irrigation-water EC."
            )

        # 17. SAVE HISTORY
        st.session_state.history.append({
            "Time": datetime.now().strftime("%H:%M:%S"),
            "Crop": crop,
            "Freshwater EC": freshwater_ec,
            "Saline EC": saline_ec,
            "Target EC": target_ec,
            "Freshwater (L)": round(fresh_volume, 2),
            "Saline water (L)": round(saline_volume, 2)
        })


# 18. HISTORY DISPLAY
st.divider()
st.subheader("📜 Calculation History")

if st.session_state.history:

    st.dataframe(
        st.session_state.history,
        use_container_width=True
    )

    if st.button("Clear History"):
        st.session_state.history = []
        st.rerun()

else:
    st.info("No calculations performed yet.")


# 19. FOOTER
st.divider()

st.caption(
    "Smart Salt-Water Crop Analysis | Prototype Version 1.0"
)

st.caption(
    "Calculated mixing values are theoretical. "
    "They do not account for all soil, ion toxicity, "
    "drainage or crop-specific irrigation constraints."
)
