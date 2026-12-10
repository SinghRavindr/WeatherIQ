import streamlit as st
import requests

from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from utils.styles import apply_global_styles
from utils.cache import cached_coordinates
from utils.session import initialize_session, reset_historical_data
from utils.refresh import refresh_weather
from utils.components import empty_state, render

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
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_global_styles()
initialize_session()


# Additional session state
defaults = {
    "last_refresh_attempt": None,
    "active_page": "Overview",
    "search_error": None
}

for key, value in defaults.items():
    st.session_state.setdefault(key, value)


# Dashboard information
PAGE_DETAILS = {
    "Overview": (
        "Current weather conditions and essential insights",
        ":material/home:"
    ),
    "Air Quality": (
        "Air quality monitoring and pollutant analysis",
        ":material/air:"
    ),
    "Hourly Forecast": (
        "Detailed weather conditions for the next 24 hours",
        ":material/schedule:"
    ),
    "7-Day Forecast": (
        "Explore upcoming weather conditions and weekly trends",
        ":material/calendar_month:"
    ),
    "Historical Analytics": (
        "Explore historical weather patterns and climate trends",
        ":material/monitoring:"
    ),
    "City Comparison": (
        "Compare weather conditions across multiple cities",
        ":material/compare_arrows:"
    ),
    "ML Insights": (
        "Temperature prediction and weather anomaly detection",
        ":material/psychology:"
    )
}


# Dashboard functions and required session data
DASHBOARD_ROUTES = {
    "Overview": (show_current_weather, "weather_data"),
    "Air Quality": (show_air_quality, "aqi_data"),
    "Hourly Forecast": (show_hourly_forecast, "hourly_data"),
    "7-Day Forecast": (show_daily_forecast, "daily_data"),
    "Historical Analytics": (show_historical_analytics, None),
    "ML Insights": (show_ml_dashboard, None)
}


# Clear previously selected city data
def clear_city_data():
    keys = [
        "location", "weather_data", "aqi_data",
        "hourly_data", "daily_data", "last_updated",
        "refresh_error", "last_refresh_attempt"
    ]

    for key in keys:
        st.session_state[key] = None

    reset_historical_data()


# Handle persistent search errors
def set_search_error(message):
    clear_city_data()
    st.session_state["search_error"] = message


# Change active dashboard
def change_page(page_name):
    st.session_state["active_page"] = page_name


# Sidebar navigation
def show_sidebar():
    with st.sidebar:
        st.html("""
            <div class="brand">
                🌤️ Weather<span class="brand-accent">IQ</span>
            </div>

            <div class="brand-description">
                Weather Intelligence Platform
            </div>

            <div class="navigation-label">
                WORKSPACE
            </div>
        """)

        for page_name, details in PAGE_DETAILS.items():
            is_active = st.session_state["active_page"] == page_name

            st.button(
                page_name,
                icon=details[1],
                key=f"nav_{page_name}",
                type="primary" if is_active else "secondary",
                use_container_width=True,
                on_click=change_page,
                args=(page_name,)
            )


# Handle city search
def search_city(city):
    st.session_state["search_error"] = None
    city = city.strip()

    if not city:
        set_search_error("City name cannot be empty.")
        return

    try:
        with st.spinner("Fetching weather information..."):
            location = cached_coordinates(city.casefold())

            if location is None:
                set_search_error(f"City '{city}' not found.")
                return

            refresh_weather(location)

            st.session_state["last_refresh_attempt"] = (
                datetime.now(timezone.utc)
            )

    except requests.exceptions.Timeout:
        set_search_error("Request timed out. Please try again.")

    except requests.exceptions.ConnectionError:
        set_search_error("Network connection failed.")

    except requests.exceptions.RequestException as e:
        set_search_error(f"API Error: {e}")


# Manual weather refresh
def manual_refresh():
    location = st.session_state["location"]

    if location is None:
        return

    st.session_state["last_refresh_attempt"] = datetime.now(timezone.utc)

    try:
        with st.spinner("Refreshing weather information..."):
            refresh_weather(location, force=True)

    except requests.exceptions.RequestException as e:
        st.session_state["refresh_error"] = str(e)


# City search and refresh controls
def show_search_controls():
    search_col, refresh_col = st.columns([5, 1])

    with search_col:
        with st.form("city_search_form", border=False):
            input_col, button_col = st.columns([5, 1])

            with input_col:
                city = st.text_input(
                    "Search city",
                    placeholder="Search city (e.g. Delhi, London, Tokyo)",
                    label_visibility="collapsed",
                    key="city_search_input"
                )

            with button_col:
                search_clicked = st.form_submit_button(
                    "Search",
                    use_container_width=True
                )

    with refresh_col:
        refresh_clicked = st.button(
            "Refresh",
            icon=":material/refresh:",
            use_container_width=True,
            disabled=st.session_state["location"] is None
        )

    if search_clicked:
        search_city(city)

    if st.session_state["search_error"] is not None:
        st.error(st.session_state["search_error"])

    if refresh_clicked:
        manual_refresh()


# Display refresh timestamp in the city's timezone
def show_last_updated():
    last_updated = st.session_state["last_updated"]

    if last_updated is None:
        return

    timezone_name = (
        st.session_state["location"].get("timezone") or "UTC"
    )

    try:
        city_timezone = ZoneInfo(timezone_name)

    except (ZoneInfoNotFoundError, ValueError):
        city_timezone = timezone.utc

    local_time = last_updated.astimezone(city_timezone)

    st.caption(
        "Last refreshed: "
        f"{local_time.strftime('%d %b %Y, %I:%M:%S %p %Z')}"
    )


# Automatic weather refresh
def show_refresh_status():
    if st.session_state["location"] is None:
        return

    status_col, toggle_col = st.columns([3, 1])

    with status_col:
        show_last_updated()

    with toggle_col:
        auto_refresh = st.toggle(
            "Auto-refresh",
            value=False,
            key="auto_refresh_enabled",
            help="Automatically refresh weather every 10 minutes."
        )

    if st.session_state["refresh_error"] is not None:
        st.warning(
            "Weather refresh failed. "
            "Displaying previously retrieved data."
        )

    @st.fragment(run_every=600 if auto_refresh else None)
    def automatic_refresh():
        if not auto_refresh:
            return

        now = datetime.now(timezone.utc)
        last_updated = st.session_state["last_updated"]
        last_attempt = st.session_state["last_refresh_attempt"]

        if last_updated is None:
            return

        reference_time = (
            max(last_updated, last_attempt)
            if last_attempt is not None
            else last_updated
        )

        if (now - reference_time).total_seconds() < 600:
            return

        st.session_state["last_refresh_attempt"] = now

        try:
            refresh_weather(
                st.session_state["location"],
                force=True
            )

        except requests.exceptions.RequestException as e:
            st.session_state["refresh_error"] = str(e)

            st.warning(
                "Automatic refresh failed. "
                "Displaying previous weather data."
            )
            return

        st.rerun()

    automatic_refresh()


# Render only the selected dashboard
def show_dashboard(page):
    location = st.session_state["location"]

    # City comparison does not require a selected city
    if page == "City Comparison":
        show_city_comparison()
        return

    # Welcome screen
    if location is None:
        render(empty_state(
            "🌤️",
            "Explore the Weather",
            "Search for a valid city to explore current weather, "
            "forecasts, air quality and predictive analytics."
        ))
        return

    dashboard_function, data_key = DASHBOARD_ROUTES[page]

    if data_key is None:
        dashboard_function(location)

    else:
        dashboard_function(
            location,
            st.session_state[data_key]
        )


# Main application
def main():
    show_sidebar()

    page = st.session_state["active_page"]
    page_description = PAGE_DETAILS[page][0]

    st.html(f"""
        <div class="page-title">{page}</div>
        <div class="page-description">{page_description}</div>
    """)

    show_search_controls()
    show_refresh_status()
    show_dashboard(page)


if __name__ == "__main__":
    main()