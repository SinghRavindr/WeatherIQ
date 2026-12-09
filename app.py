import streamlit as st
import requests

from geocoding import get_coordinates
from weather import get_weather
from aqi import get_aqi
from forecast import get_hourly_forecast, get_daily_forecast

from utils.session import initialize_session, reset_historical_data

from dashboard.current_weather import show_current_weather
from dashboard.air_quality import show_air_quality
from dashboard.hourly_forecast import show_hourly_forecast
from dashboard.daily_forecast import show_daily_forecast
from dashboard.historical_analytics import show_historical_analytics
from dashboard.city_comparison import show_city_comparison


# Page configuration
st.set_page_config(
    page_title="WeatherIQ",
    layout="wide"
)

st.title("WeatherIQ")
st.subheader("Weather Intelligence and Analytics System")


# Initialize session state
initialize_session()


# City search
city = st.text_input("Enter a city name")

if st.button("Search"):

    if not city.strip():
        st.error("City name cannot be empty.")

    else:
        try:
            with st.spinner("Fetching weather data..."):

                location = get_coordinates(city.strip())

                if location is None:
                    st.error("City not found.")

                else:
                    lat = location["latitude"]
                    lon = location["longitude"]

                    weather_data = get_weather(lat, lon)
                    aqi_data = get_aqi(lat, lon)
                    hourly_data = get_hourly_forecast(lat, lon)
                    daily_data = get_daily_forecast(lat, lon)

                    # Store retrieved data
                    st.session_state["location"] = location
                    st.session_state["weather_data"] = weather_data
                    st.session_state["aqi_data"] = aqi_data
                    st.session_state["hourly_data"] = hourly_data
                    st.session_state["daily_data"] = daily_data

                    # Clear previous historical data
                    reset_historical_data()

                    st.success("Data retrieved successfully.")

        except requests.exceptions.Timeout:
            st.error("Request timed out.")

        except requests.exceptions.ConnectionError:
            st.error("Network connection failed.")

        except requests.exceptions.RequestException as e:
            st.error(f"API Error: {e}")


# Create dashboard tabs
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Current Weather",
    "Air Quality",
    "Hourly Forecast",
    "7-Day Forecast",
    "Historical Analytics",
    "City Comparison"
])


# Display single-city dashboards
if st.session_state["location"] is not None:

    location = st.session_state["location"]
    weather_data = st.session_state["weather_data"]
    aqi_data = st.session_state["aqi_data"]
    hourly_data = st.session_state["hourly_data"]
    daily_data = st.session_state["daily_data"]

    with tab1:
        show_current_weather(location, weather_data)

    with tab2:
        show_air_quality(location, aqi_data)

    with tab3:
        show_hourly_forecast(location, hourly_data)

    with tab4:
        show_daily_forecast(location, daily_data)

    with tab5:
        show_historical_analytics(location)

else:

    for tab in [tab1, tab2, tab3, tab4, tab5]:

        with tab:
            st.info("Search for a city to view weather information.")


# Independent multi-city comparison dashboard
with tab6:
    show_city_comparison()