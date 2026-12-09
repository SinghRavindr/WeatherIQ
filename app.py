import streamlit as st
import requests

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from utils.cache import cached_coordinates
from utils.session import initialize_session
from utils.refresh import refresh_weather

from dashboard.current_weather import show_current_weather
from dashboard.air_quality import show_air_quality
from dashboard.hourly_forecast import show_hourly_forecast
from dashboard.daily_forecast import show_daily_forecast
from dashboard.historical_analytics import show_historical_analytics
from dashboard.city_comparison import show_city_comparison
from dashboard.ml_dashboard import show_ml_dashboard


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

                location = cached_coordinates(
                    city.strip().casefold()
                )

                if location is None:

                    st.error("City not found.")

                else:

                    refresh_weather(location)

                    st.success("Data retrieved successfully.")

        except requests.exceptions.Timeout:

            st.error("Request timed out.")

        except requests.exceptions.ConnectionError:

            st.error("Network connection failed.")

        except requests.exceptions.RequestException as e:

            st.error(f"API Error: {e}")


# Weather refresh controls
if st.session_state["location"] is not None:

    col1, col2 = st.columns(2)

    with col1:

        if st.button("Refresh Weather"):

            try:

                with st.spinner("Refreshing weather data..."):

                    refresh_weather(
                        st.session_state["location"],
                        force=True
                    )

                    st.success("Weather data refreshed.")

            except requests.exceptions.RequestException as e:

                st.session_state["refresh_error"] = str(e)

    with col2:

        auto_refresh = st.toggle(
            "Auto-refresh every 10 minutes",
            value=False
        )

    # Display last refresh timestamp
    last_updated = st.session_state["last_updated"]

    if last_updated is not None:

        city_timezone = ZoneInfo(
            st.session_state["location"].get(
                "timezone", "UTC"
            )
        )

        local_time = last_updated.astimezone(
            city_timezone
        )

        st.caption(
            f"Last refreshed: "
            f"{local_time.strftime('%d %b %Y, %I:%M:%S %p %Z')}"
        )

    if st.session_state["refresh_error"] is not None:

        st.warning(
            "Weather refresh failed. "
            "Displaying previously retrieved data. "
            f"{st.session_state['refresh_error']}"
        )

    # Automatically check whether weather needs refreshing
    @st.fragment(
        run_every=600 if auto_refresh else None
    )
    def automatic_refresh():

        if not auto_refresh:
            return

        last_updated = st.session_state["last_updated"]

        if last_updated is None:
            return

        elapsed = (
            datetime.now(timezone.utc) - last_updated
        ).total_seconds()

        if elapsed >= 600:

            try:

                refresh_weather(
                    st.session_state["location"],
                    force=True
                )

            except requests.exceptions.RequestException as e:

                st.session_state["refresh_error"] = str(e)

            st.rerun()

    automatic_refresh()


# Dashboard tabs
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "Current Weather",
    "Air Quality",
    "Hourly Forecast",
    "7-Day Forecast",
    "Historical Analytics",
    "City Comparison",
    "ML Insights"
])


# Single-city dashboards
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

    with tab7:

        show_ml_dashboard(location)

else:

    for tab in [tab1, tab2, tab3, tab4, tab5, tab7]:

        with tab:

            st.info(
                "Search for a city to view weather information."
            )


# Independent city comparison
with tab6:

    show_city_comparison()