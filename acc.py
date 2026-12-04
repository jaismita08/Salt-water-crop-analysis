
import streamlit as st
import pandas as pd

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="AgroWater Calculator",
    page_icon="💧",
    layout="wide"
)

# ---------------- CROP DATABASE ----------------
# Approximate baseline crop water demand in mm/day
crop_water = {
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

# Crop growth stage adjustment
growth_stages = {
    "Seed / Initial": 0.70,
    "Vegetative": 1.00,
    "Flowering": 1.20,
    "Fruiting": 1.15,
    "Maturity": 0.80
}

# Seasonal adjustment
season_factors = {
    "Summer": 1.10,
    "Winter": 0.90,
    "Monsoon": 0.95,
    "Spring": 1.00
}

# Irrigation efficiency
irrigation_methods = {
    "Drip Irrigation": 0.90,
    "Sprinkler": 0.80,
    "Flood Irrigation": 0.60,
    "Furrow Irrigation": 0.70
}

# ---------------- TEMPERATURE FACTOR ----------------
def temperature_factor(temp):
    if temp < 15:
        return 0.80
    elif temp < 20:
        return 0.90
    elif temp <= 30:
        return 1.00
    elif temp <= 35:
        return 1.10
    else:
        return 1.20


# ---------------- CUSTOM STYLING ----------------
st.markdown("""
<style>
    .stApp {
        background-color: #f3f8f2;
    }

    .main-title {
        font-size: 34px;
        font-weight: 800;
        color: #205c37;
        margin-bottom: 0;
    }

    .subtitle {
        color: #607768;
        font-size: 15px;
        margin-bottom: 25px;
    }

    .result-card {
        background: white;
        padding: 20px;
        border-radius: 14px;
        border-left: 5px solid #39965c;
        margin-bottom: 12px;
    }

    .result-label {
        color: #637568;
        font-size: 14px;
    }

    .result-value {
        color: #205c37;
        font-size: 26px;
        font-weight: bold;
    }

    div.stButton > button {
        background-color: #287a46;
        color: white;
        border-radius: 8px;
        border: none;
        font-weight: bold;
        width: 100%;
        height: 45px;
    }

    div.stButton > button:hover {
        background-color: #195d34;
        color: white;
    }
</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------
st.markdown(
    '<div class="main-title">💧 AgroWater Calculator</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Smart irrigation requirement and cost estimation for farmers</div>',
    unsafe_allow_html=True
)

st.divider()


# ---------------- INPUT SECTION ----------------
st.subheader("🌾 Enter Farm Details")

left, right = st.columns(2)

with left:
    area = st.number_input(
        "Land Area (acres)",
        min_value=0.01,
        max_value=10000.0,
        value=1.0,
        step=0.5
    )

    crop = st.selectbox(
        "Select Crop",
        list(crop_water.keys())
    )

    stage = st.selectbox(
        "Crop Growth Stage",
        list(growth_stages.keys())
    )

    season = st.selectbox(
        "Current Season",
        list(season_factors.keys())
    )

with right:
    temperature = st.number_input(
        "Temperature (°C)",
        min_value=-5.0,
        max_value=60.0,
        value=28.0,
        step=1.0
    )

    rainfall = st.number_input(
        "Expected Effective Rainfall (mm/day)",
        min_value=0.0,
        max_value=100.0,
        value=0.0,
        help="Enter the estimated rainfall that actually reaches the crop root zone."
    )

    irrigation = st.selectbox(
        "Irrigation Method",
        list(irrigation_methods.keys())
    )

    duration = st.number_input(
        "Calculation Period (days)",
        min_value=1,
        max_value=365,
        value=30
    )

st.divider()

st.subheader("💰 Water Cost Details")

cost_per_1000 = st.number_input(
    "Water Cost per 1,000 Litres (₹)",
    min_value=0.0,
    value=0.0,
    step=1.0,
    help="Enter the local water or pumping cost. Enter zero if water is free."
)

calculate = st.button("Calculate Water Requirement")


# ---------------- CALCULATION ----------------
if calculate:

    base_water = crop_water[crop]

    stage_factor = growth_stages[stage]
    season_factor = season_factors[season]
    temp_factor = temperature_factor(temperature)
    efficiency = irrigation_methods[irrigation]

    # Estimated crop water demand
    crop_demand = (
        base_water *
        stage_factor *
        season_factor *
        temp_factor
    )

    # Account for effective rainfall
    net_water = max(0, crop_demand - rainfall)

    # Account for irrigation losses
    gross_water = net_water / efficiency

    # Convert mm/day to litres/day
    daily_water = gross_water * area * 4046.86

    total_water = daily_water * duration

    # Cost calculation
    daily_cost = (daily_water / 1000) * cost_per_1000
    total_cost = (total_water / 1000) * cost_per_1000

    st.divider()
    st.subheader("📊 Water Requirement Analysis")

    # Main metrics
    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric(
            "Daily Water Requirement",
            f"{daily_water:,.0f} L"
        )

    with c2:
        st.metric(
            f"Water for {duration} Days",
            f"{total_water:,.0f} L"
        )

    with c3:
        st.metric(
            "Estimated Total Cost",
            f"₹{total_cost:,.2f}"
        )

    # Additional details
    st.divider()
    st.subheader("🌱 Calculation Breakdown")

    a, b = st.columns(2)

    with a:
        st.markdown(f"""
        <div class="result-card">
            <div class="result-label">Crop Selected</div>
            <div class="result-value">{crop}</div>
            <div class="result-label">Growth Stage: {stage}</div>
        </div>

        <div class="result-card">
            <div class="result-label">Adjusted Crop Water Demand</div>
            <div class="result-value">{crop_demand:.2f} mm/day</div>
        </div>

        <div class="result-card">
            <div class="result-label">Water After Rainfall Adjustment</div>
            <div class="result-value">{net_water:.2f} mm/day</div>
        </div>
        """, unsafe_allow_html=True)

    with b:
        st.markdown(f"""
        <div class="result-card">
            <div class="result-label">Irrigation Efficiency</div>
            <div class="result-value">{efficiency * 100:.0f}%</div>
        </div>

        <div class="result-card">
            <div class="result-label">Daily Estimated Cost</div>
            <div class="result-value">₹{daily_cost:,.2f}</div>
        </div>

        <div class="result-card">
            <div class="result-label">Water Requirement in m³</div>
            <div class="result-value">{total_water / 1000:,.2f} m³</div>
        </div>
        """, unsafe_allow_html=True)

    # Water usage chart
    st.divider()
    st.subheader("📈 Estimated Water Usage")

    chart_data = pd.DataFrame({
        "Period": ["Daily", "7 Days", "15 Days", "30 Days"],
        "Water (Litres)": [
            daily_water,
            daily_water * 7,
            daily_water * 15,
            daily_water * 30
        ]
    })

    st.bar_chart(
        chart_data.set_index("Period"),
        y="Water (Litres)"
    )

    # Cost summary
    st.subheader("💵 Cost Summary")

    cost_data = pd.DataFrame({
        "Period": ["Daily", "Weekly", "15 Days", "Monthly"],
        "Estimated Cost (₹)": [
            daily_cost,
            daily_cost * 7,
            daily_cost * 15,
            daily_cost * 30
        ]
    })

    st.dataframe(cost_data, use_container_width=True, hide_index=True)

    # Download report
    report = pd.DataFrame({
        "Parameter": [
            "Land Area (acres)",
            "Crop",
            "Growth Stage",
            "Season",
            "Temperature (°C)",
            "Effective Rainfall (mm/day)",
            "Irrigation Method",
            "Daily Water (L)",
            "Total Water (L)",
            "Daily Cost (₹)",
            "Total Cost (₹)"
        ],
        "Value": [
            area, crop, stage, season, temperature,
            rainfall, irrigation, round(daily_water, 2),
            round(total_water, 2), round(daily_cost, 2),
            round(total_cost, 2)
        ]
    })

    st.download_button(
        "⬇️ Download Farm Water Report",
        report.to_csv(index=False).encode("utf-8"),
        file_name="agrowater_report.csv",
        mime="text/csv"
    )

    st.info(
        "This is a planning estimate based on simplified crop-water "
        "coefficients. Actual irrigation needs depend on soil type, "
        "local climate, crop variety, rooting depth and field conditions. "
        "Use locally calibrated agricultural data for operational decisions."
    )

</>
