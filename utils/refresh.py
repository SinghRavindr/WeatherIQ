import streamlit as st

from datetime import datetime, timezone

from utils.cache import (
    cached_weather,
    cached_aqi,
    cached_hourly_forecast,
    cached_daily_forecast
)

from utils.session import reset_historical_data


# Retrieve and update weather information
def refresh_weather(location, force=False):

    lat = location["latitude"]
    lon = location["longitude"]

    # Bypass cached responses when manually refreshing
    if force:

        cached_weather.clear(lat, lon)
        cached_aqi.clear(lat, lon)
        cached_hourly_forecast.clear(lat, lon)
        cached_daily_forecast.clear(lat, lon)

    # Retrieve weather information
    weather_data = cached_weather(lat, lon)
    aqi_data = cached_aqi(lat, lon)

    hourly_data = cached_hourly_forecast(lat, lon)
    daily_data = cached_daily_forecast(lat, lon)

    # Check whether the selected location changed
    previous_location = st.session_state["location"]

    if previous_location is None or (
        previous_location["latitude"] != lat
        or previous_location["longitude"] != lon
    ):
        reset_historical_data()

    # Update session state only after successful retrieval
    st.session_state["location"] = location
    st.session_state["weather_data"] = weather_data
    st.session_state["aqi_data"] = aqi_data
    st.session_state["hourly_data"] = hourly_data
    st.session_state["daily_data"] = daily_data

    # Record refresh timestamp
    st.session_state["last_updated"] = datetime.now(
        timezone.utc
    )

    st.session_state["refresh_error"] = None