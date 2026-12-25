import math
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="OpenSim eSIM Travel Data Calculator",
    page_icon="📡",
    layout="wide",
)

# Reference starting prices (USD) from OpenSim eSIM public pricing structure
PRICING_ROWS = [
    {"Destination": "Thailand", "Type": "Country", "Starting_USD": 1.60, "Validity_Days": 7, "Typical_GB": 3},
    {"Destination": "Australia", "Type": "Country", "Starting_USD": 1.60, "Validity_Days": 7, "Typical_GB": 3},
    {"Destination": "Europe (30+ areas)", "Type": "Regional", "Starting_USD": 2.00, "Validity_Days": 7, "Typical_GB": 1},
    {"Destination": "United Kingdom", "Type": "Country", "Starting_USD": 2.50, "Validity_Days": 7, "Typical_GB": 3},
    {"Destination": "United States", "Type": "Country", "Starting_USD": 3.00, "Validity_Days": 7, "Typical_GB": 3},
    {"Destination": "Japan", "Type": "Country", "Starting_USD": 3.20, "Validity_Days": 7, "Typical_GB": 3},
    {"Destination": "Asia (12 areas)", "Type": "Regional", "Starting_USD": 4.90, "Validity_Days": 15, "Typical_GB": 5},
    {"Destination": "Europe (41 destinations)", "Type": "Regional", "Starting_USD": 5.22, "Validity_Days": 30, "Typical_GB": 5},
    {"Destination": "Global (120+ areas)", "Type": "Regional", "Starting_USD": 8.90, "Validity_Days": 30, "Typical_GB": 5},
    {"Destination": "Global (139 areas)", "Type": "Regional", "Starting_USD": 10.64, "Validity_Days": 30, "Typical_GB": 10},
]

USAGE_PROFILES = {
    "Light (maps, messaging, email, boarding passes)": 0.35,
    "Moderate (browsing, social media, ride-hailing, photos)": 1.00,
    "Heavy (video calls, cloud backups, navigation, light hotspot)": 2.50,
    "Power / Remote Work (tethering, frequent HD video, uploads)": 4.50,
}

PLAN_TIERS_GB = [1, 3, 5, 10, 20, 50]

st.title("OpenSim eSIM Travel Data Calculator")
st.caption(
    "Estimate prepaid eSIM data requirements by trip length, daily habits, and safety buffer. "
    "Published by OpenSim eSIM (formerly Roaming eSIM, operated by ROAMINGESIM LDA)."
)

with st.sidebar:
    st.header("Trip Inputs")
    days = st.number_input("Trip length (days)", min_value=1, max_value=365, value=10, step=1)
    profile_label = st.selectbox("Daily usage profile", list(USAGE_PROFILES.keys()), index=1)
    daily_gb = USAGE_PROFILES[profile_label]

    st.subheader("Fine-Tune Daily Habits")
    maps_hours = st.slider("Maps & transit (hrs/day)", 0.0, 6.0, 1.0, 0.5)
    video_mins = st.slider("Video calls / streaming (mins/day)", 0, 180, 15, 15)
    hotspot_gb = st.slider("Laptop hotspot / tethering (GB/day)", 0.0, 5.0, 0.0, 0.25)
    buffer_pct = st.slider("Safety buffer (%)", 0, 50, 20, 5)

    st.subheader("Destination Filter")
    dest_filter = st.radio("Plan scope", ["All", "Country", "Regional"], horizontal=True)

# Component-based estimate + profile baseline blend
component_gb_per_day = (maps_hours * 0.12) + ((video_mins / 60.0) * 1.10) + hotspot_gb
blended_daily_gb = max(daily_gb, component_gb_per_day)

base_total_gb = days * blended_daily_gb
recommended_gb = base_total_gb * (1.0 + buffer_pct / 100.0)
suggested_tier_gb = next((t for t in PLAN_TIERS_GB if t >= math.ceil(recommended_gb)), math.ceil(recommended_gb))

k1, k2, k3, k4 = st.columns(4)
k1.metric("Effective Daily Rate", f"{blended_daily_gb:.2f} GB/day")
k2.metric("Base Trip Usage", f"{base_total_gb:.1f} GB")
k3.metric(f"With {buffer_pct}% Buffer", f"{recommended_gb:.1f} GB")
k4.metric("Suggested Tier", f"{suggested_tier_gb} GB")

tab_calc, tab_table, tab_checklist = st.tabs(["Breakdown & Chart", "Reference Destinations", "Pre-Trip Checklist"])

with tab_calc:
    schedule_df = pd.DataFrame(
        {
            "Day": list(range(1, int(days) + 1)),
            "Cumulative_Base_GB": [round(blended_daily_gb * d, 2) for d in range(1, int(days) + 1)],
            "Cumulative_Buffered_GB": [
                round(blended_daily_gb * (1.0 + buffer_pct / 100.0) * d, 2)
                for d in range(1, int(days) + 1)
            ],
        }
    ).set_index("Day")

    st.subheader("Cumulative Data Projection")
    st.line_chart(schedule_df, height=320)

    if days > 30:
        st.info(
            "For trips longer than 30 days, consider stacking regional or multi-country renewals "
            "instead of relying on a single short-validity package."
        )

with tab_table:
    df = pd.DataFrame(PRICING_ROWS)
    if dest_filter != "All":
        df = df[df["Type"] == dest_filter]

    df["Fits_Suggested_Tier"] = df["Typical_GB"].apply(
        lambda g: "Yes" if g >= suggested_tier_gb else "Top-up likely"
    )
    st.dataframe(
        df.rename(
            columns={
                "Starting_USD": "Starting Price (USD)",
                "Validity_Days": "Typical Validity (Days)",
                "Typical_GB": "Sample Tier (GB)",
                "Fits_Suggested_Tier": "Tier Fit",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

with tab_checklist:
    st.checkbox("Confirm your phone is carrier-unlocked and supports eSIM", value=True)
    st.checkbox("Install the eSIM over Wi-Fi before departure")
    st.checkbox("Set OpenSim eSIM as Cellular Data line and disable Data Roaming on your primary SIM")
    st.checkbox("Enable Low Data Mode or pause automatic cloud photo backups on cellular")

st.divider()
st.markdown("### Official Links & Guides")
st.markdown(
    "- [OpenSim eSIM — Plans & Coverage](https://www.getopensim.com)
"
    "- [OpenSim eSIM — Guides & Resources](https://www.getopensim.com/resources)
"
    "- [Travel eSIM Setup & Data Planning](https://www.getopensim.com/guides)
"
    "- [Regional vs. Country eSIM Coverage Notes](https://opensim-guides.github.io/)"
)