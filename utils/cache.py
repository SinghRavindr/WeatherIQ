import streamlit as st

from geocoding import get_coordinates
from weather import get_weather
from aqi import get_aqi

from forecast import (
    get_hourly_forecast,
    get_daily_forecast
)

from historical import get_historical_data


# Cache city coordinates for 24 hours
@st.cache_data(ttl=86400, show_spinner=False, max_entries=256)
def cached_coordinates(city):

    return get_coordinates(city)


# Cache current weather for 10 minutes
@st.cache_data(ttl=600, show_spinner=False, max_entries=128)
def cached_weather(latitude, longitude):

    return get_weather(latitude, longitude)


# Cache AQI for 10 minutes
@st.cache_data(ttl=600, show_spinner=False, max_entries=128)
def cached_aqi(latitude, longitude):

    return get_aqi(latitude, longitude)


# Cache hourly forecast for 30 minutes
@st.cache_data(ttl=1800, show_spinner=False, max_entries=128)
def cached_hourly_forecast(latitude, longitude):

    return get_hourly_forecast(latitude, longitude)


# Cache daily forecast for 1 hour
@st.cache_data(ttl=3600, show_spinner=False, max_entries=128)
def cached_daily_forecast(latitude, longitude):

    return get_daily_forecast(latitude, longitude)


# Cache historical data for 24 hours
@st.cache_data(ttl=86400, show_spinner=False, max_entries=32)
def cached_historical_data(
    latitude, longitude, start_date, end_date
):

    return get_historical_data(
        latitude,
        longitude,
        start_date,
        end_date
    )