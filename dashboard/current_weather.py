import streamlit as st


def show_current_weather(location, weather_data):

    st.header(
        f"{location['name']}, {location.get('country', '')}"
    )

    if weather_data is None:
        st.warning("Current weather data unavailable.")
        return

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Temperature",
        f"{weather_data['temperature_2m']} °C"
    )

    col2.metric(
        "Humidity",
        f"{weather_data['relative_humidity_2m']} %"
    )

    col3.metric(
        "Feels Like",
        f"{weather_data['apparent_temperature']} °C"
    )

    col4.metric(
        "Wind Speed",
        f"{weather_data['wind_speed_10m']} km/h"
    )