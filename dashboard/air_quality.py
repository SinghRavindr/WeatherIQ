import streamlit as st
import pandas as pd

from aqi import classify_aqi
from utils.charts import create_aqi_gauge, get_aqi_text_color
from utils.formatting import format_value, get_location_name
from utils.components import metric_card, card_grid, empty_state, render, safe


# Category-specific health guidance
def get_aqi_recommendations(aqi):
    if aqi <= 50:
        return "0–50", [
            "Outdoor activities are generally suitable.",
            "Continue monitoring local air quality."
        ]

    if aqi <= 100:
        return "51–100", [
            "Sensitive individuals should monitor symptoms.",
            "Reduce prolonged exertion if symptoms occur."
        ]

    if aqi <= 150:
        return "101–150", [
            "Sensitive groups should reduce heavy outdoor exertion.",
            "Take breaks during outdoor activities."
        ]

    if aqi <= 200:
        return "151–200", [
            "Reduce prolonged or heavy outdoor exertion.",
            "Sensitive groups should avoid strenuous outdoor activity.",
            "Consider using effective indoor air filtration."
        ]

    if aqi <= 300:
        return "201–300", [
            "Avoid strenuous outdoor activities.",
            "Stay in cleaner indoor air when possible.",
            "Use effective indoor air filtration.",
            "Consider a well-fitting N95 for unavoidable particle exposure."
        ]

    return "301 and above", [
        "Avoid outdoor physical activities.",
        "Remain in cleaner indoor air when possible.",
        "Follow local public health guidance.",
        "Seek medical attention for severe breathing difficulties."
    ]


# Compact health recommendations panel
def show_health_recommendations(recommendations, color):
    items = "".join(
        f"<li>{safe(item)}</li>"
        for item in recommendations
    )

    render(f"""
        <div class="glass-card health-panel"
             style="--aqi-color:{color};">
            <div class="health-title">Health Recommendations</div>
            <ul class="health-grid">{items}</ul>
        </div>
    """)


# Main air quality dashboard
def show_air_quality(location, aqi_data):
    st.header(get_location_name(location))

    if aqi_data is None:
        render(empty_state(
            "🌫️",
            "Air Quality Unavailable",
            "Current air quality data is unavailable."
        ))
        return

    aqi = aqi_data.get("us_aqi")

    if pd.isna(aqi) or aqi < 0:
        aqi = None

    pollutants = [
        ("🌫️", "PM2.5", "pm2_5"),
        ("💨", "PM10", "pm10"),
        ("CO", "Carbon Monoxide", "carbon_monoxide"),
        ("NO₂", "Nitrogen Dioxide", "nitrogen_dioxide"),
        ("SO₂", "Sulphur Dioxide", "sulphur_dioxide"),
        ("O₃", "Ozone", "ozone")
    ]

    cards = [
        metric_card(
            icon,
            label,
            format_value(aqi_data.get(key)),
            "µg/m³"
        )
        for icon, label, key in pollutants
    ]

    # Left: AQI gauge | Right: pollutant cards
    left, right = st.columns([2, 3])

    with left:
        with st.container(border=True):
            if aqi is not None:
                category = classify_aqi(aqi)
                color = get_aqi_text_color(aqi)
                aqi_range, recommendations = get_aqi_recommendations(aqi)

                st.plotly_chart(
                    create_aqi_gauge(aqi),
                    theme=None,
                    config={"displayModeBar": False}
                )

                render(f"""
                    <div class="aqi-status" style="--aqi-color:{color};">
                        <div class="aqi-category">{safe(category)}</div>
                        <div class="muted-text">AQI Range: {aqi_range}</div>
                    </div>
                """)
            else:
                st.warning("Current US AQI is unavailable.")

    with right:
        render(f"""
            <div class="pollutant-grid">
                {card_grid(cards, columns=2)}
            </div>
        """)

    # Health recommendations beneath the split layout
    if aqi is not None:
        show_health_recommendations(recommendations, color)

    st.caption(
        "US AQI and pollutant concentrations are model-based estimates. "
        "Health recommendations provide general guidance."
    )