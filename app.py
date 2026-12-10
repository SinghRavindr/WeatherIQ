import streamlit as st
import requests

from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from utils.styles import apply_global_styles
from utils.cache import cached_coordinates
from utils.session import initialize_session, reset_historical_data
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
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Apply global styling
apply_global_styles()


# Additional sidebar button styling
st.markdown(
    """
    <style>

    [data-testid="stSidebar"] .stButton > button {

        width: 100%;

        min-height: 56px;

        padding: 14px 18px;

        border-radius: 12px;

        background: linear-gradient(
            135deg,
            rgba(160, 210, 255, 0.07),
            rgba(80, 140, 190, 0.025)
        );

        border: 1px solid rgba(160, 220, 255, 0.12);

        backdrop-filter: blur(20px);

        -webkit-backdrop-filter: blur(20px);

        color: #DCEBF5;

        font-size: 16px;

        font-weight: 500;

        justify-content: flex-start;

        transition: all 0.25s ease;
    }


    [data-testid="stSidebar"] .stButton > button p {

        font-size: 16px;

        font-weight: 500;

        text-align: left;
    }


    [data-testid="stSidebar"] .stButton > button:hover {

        background: rgba(0, 217, 255, 0.10);

        border-color: rgba(0, 217, 255, 0.40);

        box-shadow: 0 0 15px rgba(0, 217, 255, 0.10);

        transform: translateX(3px);

        color: #FFFFFF;
    }


    /* Selected navigation button */

    [data-testid="stSidebar"]
    button[data-testid="stBaseButton-primary"],

    [data-testid="stSidebar"]
    button[kind="primary"] {

        background: linear-gradient(
            110deg,
            rgba(0, 217, 255, 0.24),
            rgba(37, 99, 235, 0.12)
        ) !important;

        border: 1px solid rgba(
            0, 217, 255, 0.65
        ) !important;

        box-shadow:
            0 0 18px rgba(0, 217, 255, 0.15),
            inset 0 1px 0 rgba(255, 255, 255, 0.10);

        color: #FFFFFF !important;
    }


    [data-testid="stSidebar"] {

        background: linear-gradient(
            160deg,
            rgba(20, 48, 66, 0.35),
            rgba(5, 12, 25, 0.55)
        );

        backdrop-filter: blur(28px);

        -webkit-backdrop-filter: blur(28px);
    }

    </style>
    """,
    unsafe_allow_html=True
)


# Initialize session state
initialize_session()


# Initialize additional state variables
if "last_refresh_attempt" not in st.session_state:

    st.session_state["last_refresh_attempt"] = None


if "active_page" not in st.session_state:

    st.session_state["active_page"] = "Overview"


if "search_error" not in st.session_state:

    st.session_state["search_error"] = None


# Clear previously selected city data
def clear_city_data():

    keys = [
        "location",
        "weather_data",
        "aqi_data",
        "hourly_data",
        "daily_data",
        "last_updated",
        "refresh_error",
        "last_refresh_attempt"
    ]

    for key in keys:

        st.session_state[key] = None

    reset_historical_data()


# Change active dashboard page
def change_page(page_name):

    st.session_state["active_page"] = page_name


# Page information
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


# Sidebar navigation
with st.sidebar:

    st.markdown(
        """
        <div class="brand">
            🌤️ Weather<span class="brand-accent">IQ</span>
        </div>

        <div class="brand-description">
            Weather Intelligence Platform
        </div>

        <div class="navigation-label">
            WORKSPACE
        </div>
        """,
        unsafe_allow_html=True
    )

    for page_name, details in PAGE_DETAILS.items():

        is_active = (
            st.session_state["active_page"] == page_name
        )

        st.button(
            page_name,
            icon=details[1],
            key=f"nav_{page_name}",
            type="primary" if is_active else "secondary",
            use_container_width=True,
            on_click=change_page,
            args=(page_name,)
        )


# Retrieve active page
page = st.session_state["active_page"]

page_description = PAGE_DETAILS[page][0]


# Page heading
st.markdown(
    f"""
    <div class="page-title">
        {page}
    </div>

    <div class="page-description">
        {page_description}
    </div>
    """,
    unsafe_allow_html=True
)


# City search and manual refresh
search_col, refresh_col = st.columns([5, 1])

with search_col:

    with st.form(
        "city_search_form",
        border=False
    ):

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


# Handle city search
if search_clicked:

    st.session_state["search_error"] = None

    if not city.strip():

        clear_city_data()

        st.session_state["search_error"] = (
            "City name cannot be empty."
        )

    else:

        try:

            with st.spinner("Fetching weather information..."):

                location = cached_coordinates(
                    city.strip().casefold()
                )

                if location is None:

                    clear_city_data()

                    st.session_state["search_error"] = (
                        f"City '{city.strip()}' not found."
                    )

                else:

                    refresh_weather(location)

                    st.session_state[
                        "last_refresh_attempt"
                    ] = datetime.now(timezone.utc)

        except requests.exceptions.Timeout:

            clear_city_data()

            st.session_state["search_error"] = (
                "Request timed out. Please try again."
            )

        except requests.exceptions.ConnectionError:

            clear_city_data()

            st.session_state["search_error"] = (
                "Network connection failed."
            )

        except requests.exceptions.RequestException as e:

            clear_city_data()

            st.session_state["search_error"] = (
                f"API Error: {e}"
            )


# Display persistent search error
if st.session_state["search_error"] is not None:

    st.error(
        st.session_state["search_error"]
    )


# Handle manual refresh
if (
    refresh_clicked
    and st.session_state["location"] is not None
):

    st.session_state[
        "last_refresh_attempt"
    ] = datetime.now(timezone.utc)

    try:

        with st.spinner("Refreshing weather information..."):

            refresh_weather(
                st.session_state["location"],
                force=True
            )

    except requests.exceptions.RequestException as e:

        st.session_state["refresh_error"] = str(e)


# Weather refresh information
if st.session_state["location"] is not None:

    status_col, toggle_col = st.columns([3, 1])

    with status_col:

        last_updated = st.session_state["last_updated"]

        if last_updated is not None:

            timezone_name = (
                st.session_state["location"].get("timezone")
                or "UTC"
            )

            try:

                city_timezone = ZoneInfo(timezone_name)

            except (ZoneInfoNotFoundError, ValueError):

                city_timezone = timezone.utc

            local_time = last_updated.astimezone(
                city_timezone
            )

            st.caption(
                "Last refreshed: "
                f"{local_time.strftime('%d %b %Y, %I:%M:%S %p %Z')}"
            )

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


    # Automatic weather refresh
    @st.fragment(
        run_every=600 if auto_refresh else None
    )
    def automatic_refresh():

        if not auto_refresh:

            return

        now = datetime.now(timezone.utc)

        last_updated = st.session_state["last_updated"]

        last_attempt = st.session_state[
            "last_refresh_attempt"
        ]

        if last_updated is None:

            return

        reference_time = last_updated

        if last_attempt is not None:

            reference_time = max(
                last_updated,
                last_attempt
            )

        elapsed = (
            now - reference_time
        ).total_seconds()

        if elapsed < 600:

            return

        st.session_state[
            "last_refresh_attempt"
        ] = now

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


# Retrieve selected location
location = st.session_state["location"]


# Independent city comparison page
if page == "City Comparison":

    show_city_comparison()


# No city selected
elif location is None:

    st.html(
        """
        <div class="glass-card"
             style="text-align: center; padding: 55px 25px;">

            <div style="font-size: 76px;">
                🌤️
            </div>

            <h2>Explore the Weather</h2>

            <p class="muted-text">
                Search for a valid city to explore current weather,
                forecasts, air quality and predictive analytics.
            </p>

        </div>
        """
    )


# Render only the selected dashboard
else:

    weather_data = st.session_state["weather_data"]

    aqi_data = st.session_state["aqi_data"]

    hourly_data = st.session_state["hourly_data"]

    daily_data = st.session_state["daily_data"]


    if page == "Overview":

        show_current_weather(
            location,
            weather_data
        )


    elif page == "Air Quality":

        show_air_quality(
            location,
            aqi_data
        )


    elif page == "Hourly Forecast":

        show_hourly_forecast(
            location,
            hourly_data
        )


    elif page == "7-Day Forecast":

        show_daily_forecast(
            location,
            daily_data
        )


    elif page == "Historical Analytics":

        show_historical_analytics(location)


    elif page == "ML Insights":

        show_ml_dashboard(location)