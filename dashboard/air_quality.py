import streamlit as st
import pandas as pd

from aqi import classify_aqi
from utils.charts import create_aqi_gauge


def show_air_quality(location, aqi_data):

    st.header(
        f"{location['name']}, {location.get('country', '')}"
    )

    if aqi_data is None:
        st.warning("Air quality data unavailable.")
        return

    aqi = aqi_data.get("us_aqi")

    if pd.isna(aqi) or aqi < 0:
        aqi = None

    category = classify_aqi(aqi)

    col1, col2 = st.columns(2)

    with col1:

        if aqi is not None:
            fig = create_aqi_gauge(aqi)
            st.plotly_chart(fig)

        else:
            st.warning("AQI value unavailable.")

    with col2:

        st.metric("US AQI", aqi)
        st.write("Air Quality Category:", category)

    st.subheader("Pollutant Concentrations")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "PM2.5",
        f"{aqi_data.get('pm2_5')} µg/m³"
    )

    col2.metric(
        "PM10",
        f"{aqi_data.get('pm10')} µg/m³"
    )

    col3.metric(
        "CO",
        f"{aqi_data.get('carbon_monoxide')} µg/m³"
    )

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "NO₂",
        f"{aqi_data.get('nitrogen_dioxide')} µg/m³"
    )

    col5.metric(
        "SO₂",
        f"{aqi_data.get('sulphur_dioxide')} µg/m³"
    )

    col6.metric(
        "Ozone",
        f"{aqi_data.get('ozone')} µg/m³"
    )