import streamlit as st


# Initialize session state variables
def initialize_session():

    default_state = {
        "location": None,
        "weather_data": None,
        "aqi_data": None,
        "hourly_data": None,
        "daily_data": None,
        "historical_data": None,
        "historical_range": None,
        "comparison_data": None,
        "failed_cities": [],
        "last_updated": None,
        "refresh_error": None
    }

    for key, value in default_state.items():

        if key not in st.session_state:
            st.session_state[key] = value


# Reset historical weather data
def reset_historical_data():

    st.session_state["historical_data"] = None

    st.session_state["historical_range"] = None