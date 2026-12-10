import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go

from aqi import classify_aqi
from utils.cache import cached_coordinates, cached_weather, cached_aqi
from utils.weather_icons import get_weather_condition
from utils.formatting import format_value, get_location_name

from utils.components import (
    city_card, scrollable_row, summary_item,
    summary_panel, empty_state, render
)

from utils.charts import (
    create_bar_chart, apply_chart_theme,
    get_aqi_color, get_aqi_text_color
)

from utils.exports import download_csv


# Retrieve weather data for multiple cities
def compare_cities(cities):
    results = []
    failed_cities = []
    seen_locations = set()

    for city in cities:
        try:
            location = cached_coordinates(city)

            if location is None:
                failed_cities.append(f"{city}: City not found.")
                continue

            lat = location["latitude"]
            lon = location["longitude"]
            coordinates = (lat, lon)

            # Prevent duplicate geographical locations
            if coordinates in seen_locations:
                continue

            weather = cached_weather(lat, lon)

            if weather is None:
                failed_cities.append(f"{city}: Weather unavailable.")
                continue

            # Retrieve AQI independently
            try:
                aqi_data = cached_aqi(lat, lon)
                aqi = aqi_data.get("us_aqi") if aqi_data else None

            except requests.exceptions.RequestException:
                aqi = None

            if pd.isna(aqi) or aqi < 0:
                aqi = None

            condition, emoji = get_weather_condition(
                weather.get("weather_code"),
                weather.get("is_day", 1)
            )

            results.append({
                "City": get_location_name(location),
                "City Name": location["name"],
                "Country": location.get("country", ""),
                "Condition": condition,
                "Emoji": emoji,
                "Temperature": weather.get("temperature_2m"),
                "Feels Like": weather.get("apparent_temperature"),
                "Humidity": weather.get("relative_humidity_2m"),
                "Wind Speed": weather.get("wind_speed_10m"),
                "AQI": aqi,
                "AQI Category": classify_aqi(aqi)
            })

            seen_locations.add(coordinates)

        except requests.exceptions.RequestException:
            failed_cities.append(f"{city}: API request failed.")

    return pd.DataFrame(results), failed_cities


# City input and comparison controls
def show_comparison_controls():

    with st.container(border=True):

        input_col, button_col = st.columns([4, 1.4])

        with input_col:
            cities_input = st.text_input(
                "Enter 2–5 cities separated by commas",
                value="Delhi, Mumbai, London, Tokyo",
                key="comparison_input"
            )

        with button_col:
            st.write("")
            st.write("")

            compare_clicked = st.button(
                "Compare Cities",
                icon=":material/compare_arrows:",
                use_container_width=True
            )

        if not compare_clicked:
            return

        cities = list(dict.fromkeys(
            city.strip().casefold()
            for city in cities_input.split(",")
            if city.strip()
        ))

        if not 2 <= len(cities) <= 5:
            st.session_state["comparison_data"] = None
            st.session_state["failed_cities"] = []

            st.error("Enter between two and five different cities.")
            return

        with st.spinner("Comparing weather conditions..."):
            data, failed = compare_cities(cities)

        st.session_state["comparison_data"] = data
        st.session_state["failed_cities"] = failed


# Display compact city cards
def show_city_cards(data):

    cards = [
        city_card(
            city=row["City Name"],
            country=row["Country"],
            emoji=row["Emoji"],
            condition=row["Condition"],
            temperature=format_value(row["Temperature"], "°C"),
            feels_like=format_value(row["Feels Like"], "°C"),
            humidity=format_value(row["Humidity"], "%", 0),
            wind_speed=format_value(row["Wind Speed"], " km/h"),
            aqi=format_value(row["AQI"], decimals=0),
            aqi_category=row["AQI Category"],
            aqi_color=get_aqi_text_color(row["AQI"])
        )
        for _, row in data.iterrows()
    ]

    render(f"""
        <div class="city-comparison-row">
            {scrollable_row(cards)}
        </div>
    """)


# Find comparison insights
def get_comparison_insight(data, field, icon,
                           label, unit, maximum=True, decimals=1):

    valid = data.dropna(subset=[field])

    if valid.empty:
        return summary_item(icon, label, "N/A")

    index = (
        valid[field].idxmax()
        if maximum else valid[field].idxmin()
    )

    row = valid.loc[index]

    return summary_item(
        icon,
        label,
        row["City Name"],
        format_value(row[field], unit, decimals)
    )


# Unified comparison summary
def show_comparison_summary(data):

    insights = [
        get_comparison_insight(
            data, "Temperature", "☀️",
            "Hottest City", "°C"
        ),
        get_comparison_insight(
            data, "Temperature", "❄️",
            "Coldest City", "°C", maximum=False
        ),
        get_comparison_insight(
            data, "AQI", "🌿",
            "Lowest AQI", "", maximum=False, decimals=0
        )
    ]

    render(summary_panel(insights))


# AQI comparison chart
def show_aqi_comparison(data):

    valid = data.dropna(subset=["AQI"])

    if valid.empty:
        st.warning("No AQI values are available.")
        return

    fig = go.Figure(go.Bar(
        x=valid["City"],
        y=valid["AQI"],
        marker_color=[
            get_aqi_color(value)
            for value in valid["AQI"]
        ],
        text=valid["AQI"],
        texttemplate="%{text:.0f}",
        textposition="outside",
        cliponaxis=False
    ))

    apply_chart_theme(fig)

    fig.update_layout(
        title="Air Quality Comparison",
        xaxis_title="City",
        yaxis_title="US AQI",
        height=340
    )

    fig.update_yaxes(rangemode="tozero")

    st.plotly_chart(fig, theme=None)


# Reusable weather comparison graph
def show_weather_chart(data, field, title, ylabel,
                       color, decimals=1, unit=""):

    fig = create_bar_chart(
        data, "City", field, title, ylabel, color
    )

    fig.update_traces(
        text=data[field],
        texttemplate=f"%{{text:.{decimals}f}}{unit}",
        textposition="outside",
        cliponaxis=False
    )

    if field == "Humidity":
        fig.update_yaxes(range=[0, 110])

    fig.update_layout(height=340)

    st.plotly_chart(fig, theme=None)


# Display all comparison charts
def show_comparison_charts(data):

    col1, col2 = st.columns(2)

    with col1:
        show_weather_chart(
            data, "Temperature", "Temperature Comparison",
            "Temperature (°C)", "#00D9FF", unit="°C"
        )

    with col2:
        show_aqi_comparison(data)

    col3, col4 = st.columns(2)

    with col3:
        show_weather_chart(
            data, "Humidity", "Humidity Comparison",
            "Humidity (%)", "#38BDF8",
            decimals=0, unit="%"
        )

    with col4:
        show_weather_chart(
            data, "Wind Speed", "Wind Speed Comparison",
            "Wind Speed (km/h)", "#34D399"
        )


# Detailed comparison data and CSV export
def show_comparison_data(data):

    display_data = data[[
        "City",
        "Condition",
        "Temperature",
        "Feels Like",
        "Humidity",
        "Wind Speed",
        "AQI",
        "AQI Category"
    ]].copy()

    st.dataframe(
        display_data,
        hide_index=True,
        column_config={
            "Temperature": st.column_config.NumberColumn(
                "Temperature (°C)", format="%.1f"
            ),
            "Feels Like": st.column_config.NumberColumn(
                "Feels Like (°C)", format="%.1f"
            ),
            "Humidity": st.column_config.NumberColumn(
                "Humidity (%)", format="%.0f"
            ),
            "Wind Speed": st.column_config.NumberColumn(
                "Wind Speed (km/h)", format="%.1f"
            ),
            "AQI": st.column_config.NumberColumn(
                "US AQI", format="%.0f"
            )
        }
    )

    download_csv(
        display_data,
        "city_comparison.csv",
        "Download City Comparison CSV"
    )


# Main city comparison dashboard
def show_city_comparison():

    show_comparison_controls()

    data = st.session_state.get("comparison_data")
    failed_cities = st.session_state.get("failed_cities", [])

    for message in failed_cities:
        st.warning(message)

    if data is None:
        render(empty_state(
            "🌍",
            "Compare Weather Across Cities",
            "Enter multiple cities to compare temperature, "
            "humidity, wind speed and air quality."
        ))
        return

    if data.empty:
        st.warning("No city data available.")
        return

    if len(data) < 2:
        st.warning("Fewer than two distinct cities were retrieved.")

    st.caption(
        f"Displaying {len(data)} cities from the last comparison request."
    )

    # Compact city cards
    st.subheader("City Weather Overview")
    show_city_cards(data)

    # Unified summary panel
    st.subheader("Comparison Insights")
    show_comparison_summary(data)

    # Charts and detailed data
    charts_tab, data_tab = st.tabs([
        "Comparison Charts",
        "Detailed Data & Export"
    ])

    with charts_tab:
        show_comparison_charts(data)

    with data_tab:
        show_comparison_data(data)