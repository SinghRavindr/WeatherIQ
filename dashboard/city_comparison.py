import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go

from utils.cache import (
    cached_coordinates,
    cached_weather,
    cached_aqi
)

from aqi import classify_aqi

from utils.charts import create_bar_chart, get_aqi_color
from utils.exports import download_csv


# Retrieve weather data for multiple cities
def compare_cities(cities):

    results = []
    failed_cities = []

    for city in cities:

        try:
            location = cached_coordinates(city)

            if location is None:
                failed_cities.append(f"{city}: City not found")
                continue

            lat = location["latitude"]
            lon = location["longitude"]

            weather_data = cached_weather(lat, lon)

            # Retrieve AQI independently
            try:
                aqi_data = cached_aqi(lat, lon)

                if aqi_data is not None:
                    aqi = aqi_data.get("us_aqi")
                else:
                    aqi = None

            except requests.exceptions.RequestException:
                aqi = None

            if pd.isna(aqi) or aqi < 0:
                aqi = None

            results.append({
                "City": f"{location['name']}, {location.get('country', '')}",
                "Temperature": weather_data["temperature_2m"],
                "Feels Like": weather_data["apparent_temperature"],
                "Humidity": weather_data["relative_humidity_2m"],
                "Wind Speed": weather_data["wind_speed_10m"],
                "AQI": aqi,
                "AQI Category": classify_aqi(aqi)
            })

        except requests.exceptions.RequestException:
            failed_cities.append(f"{city}: API request failed")

    return pd.DataFrame(results), failed_cities


# Render multi-city comparison dashboard
def show_city_comparison():

    st.subheader("Multi-City Weather Comparison")

    cities_input = st.text_input(
        "Enter city names separated by commas",
        value="Delhi, Mumbai, London, Tokyo",
        key="comparison_input"
    )

    if st.button("Compare Cities"):

        # Clean city names
        cities = [
            name.strip()
            for name in cities_input.split(",")
            if name.strip()
        ]

        # Remove duplicate cities
        cities = list(
            dict.fromkeys(city.casefold() for city in cities)
        )

        if len(cities) < 2:
            st.error("Enter at least two different cities.")

        elif len(cities) > 5:
            st.error("You can compare a maximum of five cities.")

        else:
            with st.spinner("Comparing cities..."):

                comparison_data, failed_cities = compare_cities(cities)

                st.session_state["comparison_data"] = comparison_data
                st.session_state["failed_cities"] = failed_cities

    # Retrieve stored comparison results
    comparison_data = st.session_state["comparison_data"]
    failed_cities = st.session_state["failed_cities"]

    for message in failed_cities:
        st.warning(message)

    if comparison_data is None:
        return

    if comparison_data.empty:
        st.warning("No city data available.")
        return

    st.caption(
        "Comparison results from the last Compare Cities request."
    )

    if len(comparison_data) < 2:
        st.warning("Fewer than two cities were retrieved.")

    # Comparison table
    st.subheader("Weather Comparison Table")

    st.dataframe(
        comparison_data,
        hide_index=True,
        column_config={
            "Temperature": st.column_config.NumberColumn(
                "Temperature (°C)", format="%.1f"
            ),
            "Feels Like": st.column_config.NumberColumn(
                "Feels Like (°C)", format="%.1f"
            ),
            "Humidity": st.column_config.NumberColumn(
                "Humidity (%)"
            ),
            "Wind Speed": st.column_config.NumberColumn(
                "Wind Speed (km/h)", format="%.1f"
            ),
            "AQI": st.column_config.NumberColumn(
                "US AQI"
            )
        }
    )

    # Temperature and AQI comparison
    col1, col2 = st.columns(2)

    with col1:

        fig = create_bar_chart(
            comparison_data,
            "City",
            "Temperature",
            "Temperature Comparison",
            "Temperature (°C)",
            "#ef4444"
        )

        st.plotly_chart(fig)

    with col2:

        valid_aqi = comparison_data.dropna(
            subset=["AQI"]
        )

        if valid_aqi.empty:
            st.warning("No AQI values available.")

        else:

            fig = go.Figure(
                go.Bar(
                    x=valid_aqi["City"],
                    y=valid_aqi["AQI"],
                    marker_color=[
                        get_aqi_color(value)
                        for value in valid_aqi["AQI"]
                    ]
                )
            )

            fig.update_layout(
                title="AQI Comparison",
                xaxis_title="City",
                yaxis_title="US AQI"
            )

            st.plotly_chart(fig)

    # Humidity and wind speed comparison
    col3, col4 = st.columns(2)

    with col3:

        fig = create_bar_chart(
            comparison_data,
            "City",
            "Humidity",
            "Humidity Comparison",
            "Humidity (%)",
            "#3b82f6"
        )

        fig.update_yaxes(range=[0, 100])

        st.plotly_chart(fig)

    with col4:

        fig = create_bar_chart(
            comparison_data,
            "City",
            "Wind Speed",
            "Wind Speed Comparison",
            "Wind Speed (km/h)",
            "#10b981"
        )

        st.plotly_chart(fig)

    # Comparison insights
    st.subheader("Comparison Insights")

    valid_temp = comparison_data.dropna(
        subset=["Temperature"]
    )

    col1, col2, col3 = st.columns(3)

    if not valid_temp.empty:

        hottest_city = valid_temp.loc[
            valid_temp["Temperature"].idxmax()
        ]

        coldest_city = valid_temp.loc[
            valid_temp["Temperature"].idxmin()
        ]

        col1.metric(
            "Hottest City",
            hottest_city["City"]
        )

        col1.caption(
            f"{hottest_city['Temperature']} °C"
        )

        col2.metric(
            "Coldest City",
            coldest_city["City"]
        )

        col2.caption(
            f"{coldest_city['Temperature']} °C"
        )

    else:

        col1.metric("Hottest City", "Unavailable")
        col2.metric("Coldest City", "Unavailable")

    if not valid_aqi.empty:

        cleanest_city = valid_aqi.loc[
            valid_aqi["AQI"].idxmin()
        ]

        col3.metric(
            "Lowest AQI",
            cleanest_city["City"]
        )

        col3.caption(
            f"AQI: {cleanest_city['AQI']}"
        )

    else:
        col3.metric("Lowest AQI", "Unavailable")

    # CSV download
    download_csv(
        comparison_data,
        "city_comparison.csv",
        "Download City Comparison CSV"
    )