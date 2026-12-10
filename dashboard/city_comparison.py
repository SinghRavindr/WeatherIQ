import streamlit as st
import pandas as pd
import requests

import plotly.graph_objects as go

from html import escape

from utils.cache import (
    cached_coordinates,
    cached_weather,
    cached_aqi
)

from aqi import classify_aqi

from utils.weather_icons import get_weather_condition

from utils.charts import (
    create_bar_chart,
    get_aqi_color,
    apply_chart_theme
)

from utils.exports import download_csv


# Format numerical values safely
def format_value(value, unit="", decimals=1):

    if pd.isna(value):
        return "N/A"

    return f"{value:.{decimals}f}{unit}"


# Retrieve weather information for multiple cities
def compare_cities(cities):

    results = []
    failed_cities = []

    seen_locations = set()

    for city in cities:

        try:

            location = cached_coordinates(
                city.strip().casefold()
            )

            if location is None:

                failed_cities.append(
                    f"{city}: City not found."
                )

                continue

            lat = location["latitude"]
            lon = location["longitude"]

            # Avoid duplicate geographical locations
            coordinates = (lat, lon)

            if coordinates in seen_locations:
                continue

            weather_data = cached_weather(lat, lon)

            # Retrieve AQI independently
            try:

                aqi_data = cached_aqi(lat, lon)

                aqi = (
                    aqi_data.get("us_aqi")
                    if aqi_data is not None
                    else None
                )

            except requests.exceptions.RequestException:

                aqi = None

            if pd.isna(aqi) or aqi < 0:

                aqi = None

            # Retrieve actual weather condition
            condition, emoji = get_weather_condition(
                weather_data.get("weather_code"),
                weather_data.get("is_day", 1)
            )

            results.append({

                "City": (
                    f"{location['name']}, "
                    f"{location.get('country', '')}"
                ),

                "City Name": location["name"],

                "Country": location.get("country", ""),

                "Condition": condition,

                "Emoji": emoji,

                "Temperature": weather_data.get(
                    "temperature_2m"
                ),

                "Feels Like": weather_data.get(
                    "apparent_temperature"
                ),

                "Humidity": weather_data.get(
                    "relative_humidity_2m"
                ),

                "Wind Speed": weather_data.get(
                    "wind_speed_10m"
                ),

                "AQI": aqi,

                "AQI Category": classify_aqi(aqi)
            })

            seen_locations.add(coordinates)

        except requests.exceptions.RequestException:

            failed_cities.append(
                f"{city}: API request failed."
            )

    return pd.DataFrame(results), failed_cities


# Display an individual city weather card
def show_city_card(row):

    city = escape(str(row["City Name"]))

    country = escape(str(row["Country"]))

    condition = escape(str(row["Condition"]))

    emoji = escape(str(row["Emoji"]))

    temperature = format_value(
        row["Temperature"],
        "°C"
    )

    feels_like = format_value(
        row["Feels Like"],
        "°C"
    )

    humidity = format_value(
        row["Humidity"],
        "%",
        0
    )

    wind_speed = format_value(
        row["Wind Speed"],
        " km/h"
    )

    aqi = format_value(
        row["AQI"],
        decimals=0
    )

    aqi_category = escape(
        str(row["AQI Category"])
    )

    aqi_color = get_aqi_color(row["AQI"])

    st.html(
        f"""
        <div class="glass-card" style="
            padding:22px;
            min-height:350px;
        ">

            <div style="
                font-size:22px;
                font-weight:700;
                color:#F1F5F9;
            ">
                {city}
            </div>

            <div class="muted-text">
                {country}
            </div>

            <div style="
                text-align:center;
                margin:18px 0;
            ">

                <div style="font-size:65px;">
                    {emoji}
                </div>

                <div style="
                    font-size:clamp(28px,3vw,44px);
                    font-weight:700;
                    color:#F1F5F9;
                ">
                    {temperature}
                </div>

                <div style="
                    color:#DCEBF5;
                    font-size:15px;
                    min-height:30px;
                ">
                    {condition}
                </div>

                <div class="muted-text">
                    Feels like {feels_like}
                </div>

            </div>

            <div style="
                border-top:
                    1px solid rgba(160,220,255,0.15);
                padding-top:15px;
            ">

                <div style="
                    display:flex;
                    justify-content:space-between;
                    gap:10px;
                    margin-bottom:12px;
                ">
                    <span class="muted-text">
                        💧 Humidity
                    </span>

                    <span>{humidity}</span>
                </div>

                <div style="
                    display:flex;
                    justify-content:space-between;
                    gap:10px;
                    margin-bottom:12px;
                ">
                    <span class="muted-text">
                        🌬️ Wind
                    </span>

                    <span>{wind_speed}</span>
                </div>

            </div>

            <div style="
                background:{aqi_color}15;
                border:1px solid {aqi_color}55;
                border-radius:12px;
                padding:12px;
                text-align:center;
                margin-top:8px;
            ">

                <div style="
                    font-size:20px;
                    font-weight:700;
                    color:{aqi_color};
                ">
                    AQI {aqi}
                </div>

                <div style="
                    font-size:12px;
                    color:#DCEBF5;
                    margin-top:4px;
                ">
                    {aqi_category}
                </div>

            </div>

        </div>
        """
    )


# Display comparison insight card
def show_insight_card(icon, label, city, value, color):

    st.html(
        f"""
        <div class="glass-card" style="
            padding:22px;
            min-height:160px;
        ">

            <div style="font-size:30px;">
                {icon}
            </div>

            <div class="muted-text"
                 style="margin-top:8px;">
                {label}
            </div>

            <div style="
                font-size:24px;
                font-weight:700;
                color:#F1F5F9;
                margin-top:8px;
                overflow-wrap:anywhere;
            ">
                {escape(str(city))}
            </div>

            <div style="
                color:{color};
                font-size:18px;
                font-weight:600;
                margin-top:5px;
            ">
                {value}
            </div>

        </div>
        """
    )


# Display city comparison dashboard
def show_city_comparison():

    # City input container
    with st.container(border=True):

        st.subheader("Select Cities")

        cities_input = st.text_input(
            "Enter city names separated by commas",
            value="Delhi, Mumbai, London, Tokyo",
            placeholder="Delhi, Mumbai, London, Tokyo",
            key="comparison_input"
        )

        st.caption(
            "Compare weather conditions for 2 to 5 cities."
        )

        compare_clicked = st.button(
            "Compare Cities",
            icon=":material/compare_arrows:",
            use_container_width=True
        )

        if compare_clicked:

            cities = [
                city.strip().casefold()
                for city in cities_input.split(",")
                if city.strip()
            ]

            # Remove duplicate city names
            cities = list(dict.fromkeys(cities))

            if len(cities) < 2:

                st.session_state["comparison_data"] = None

                st.session_state["failed_cities"] = []

                st.error(
                    "Enter at least two different cities."
                )

            elif len(cities) > 5:

                st.session_state["comparison_data"] = None

                st.session_state["failed_cities"] = []

                st.error(
                    "You can compare a maximum of five cities."
                )

            else:

                with st.spinner(
                    "Comparing weather conditions..."
                ):

                    comparison_data, failed_cities = (
                        compare_cities(cities)
                    )

                    st.session_state[
                        "comparison_data"
                    ] = comparison_data

                    st.session_state[
                        "failed_cities"
                    ] = failed_cities


    comparison_data = st.session_state[
        "comparison_data"
    ]

    failed_cities = st.session_state[
        "failed_cities"
    ]

    # Display failed city requests
    for message in failed_cities:

        st.warning(message)

    # No comparison performed
    if comparison_data is None:

        st.html(
            """
            <div class="glass-card"
                 style="text-align:center;padding:40px;">

                <div style="font-size:60px;">
                    🌍
                </div>

                <h3>Compare Weather Across Cities</h3>

                <p class="muted-text">
                    Enter multiple cities to compare temperature,
                    humidity, wind speed and air quality.
                </p>

            </div>
            """
        )

        return

    if comparison_data.empty:

        st.warning("No city data available.")

        return

    st.caption(
        "Displaying results from the last "
        "Compare Cities request."
    )

    if len(comparison_data) < 2:

        st.warning(
            "Fewer than two distinct cities were retrieved."
        )

    # Individual weather cards
    st.subheader("City Weather Overview")

    cities_per_row = 3

    for start in range(
        0,
        len(comparison_data),
        cities_per_row
    ):

        rows = comparison_data.iloc[
            start:start + cities_per_row
        ]

        columns = st.columns(len(rows))

        for column, (_, row) in zip(
            columns,
            rows.iterrows()
        ):

            with column:

                show_city_card(row)

    st.write("")

    # Comparison insights
    st.subheader("Comparison Insights")

    valid_temperature = comparison_data.dropna(
        subset=["Temperature"]
    )

    valid_aqi = comparison_data.dropna(
        subset=["AQI"]
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        if not valid_temperature.empty:

            hottest_city = valid_temperature.loc[
                valid_temperature["Temperature"].idxmax()
            ]

            show_insight_card(
                "☀️",
                "Hottest City",
                hottest_city["City Name"],
                format_value(
                    hottest_city["Temperature"],
                    "°C"
                ),
                "#FB923C"
            )

        else:

            show_insight_card(
                "☀️",
                "Hottest City",
                "Unavailable",
                "N/A",
                "#FB923C"
            )

    with col2:

        if not valid_temperature.empty:

            coldest_city = valid_temperature.loc[
                valid_temperature["Temperature"].idxmin()
            ]

            show_insight_card(
                "❄️",
                "Coldest City",
                coldest_city["City Name"],
                format_value(
                    coldest_city["Temperature"],
                    "°C"
                ),
                "#67E8F9"
            )

        else:

            show_insight_card(
                "❄️",
                "Coldest City",
                "Unavailable",
                "N/A",
                "#67E8F9"
            )

    with col3:

        if not valid_aqi.empty:

            cleanest_city = valid_aqi.loc[
                valid_aqi["AQI"].idxmin()
            ]

            show_insight_card(
                "🌿",
                "Lowest AQI",
                cleanest_city["City Name"],
                "AQI " + format_value(
                    cleanest_city["AQI"],
                    decimals=0
                ),
                get_aqi_color(
                    cleanest_city["AQI"]
                )
            )

        else:

            show_insight_card(
                "🌿",
                "Lowest AQI",
                "Unavailable",
                "N/A",
                "#34D399"
            )

    st.write("")

    # Organize charts and datasets into separate tabs
    charts_tab, data_tab = st.tabs([
        "Comparison Charts",
        "Detailed Data & Export"
    ])


    # COMPARISON CHARTS
    with charts_tab:

        col1, col2 = st.columns(2)

        with col1:

            fig = create_bar_chart(
                comparison_data,
                "City",
                "Temperature",
                "Temperature Comparison",
                "Temperature (°C)",
                "#00D9FF"
            )

            fig.update_traces(
                texttemplate="%{y:.1f}°C",
                textposition="outside",
                cliponaxis=False
            )

            fig.update_layout(height=360)

            st.plotly_chart(
                fig,
                theme=None
            )

        with col2:

            if valid_aqi.empty:

                st.warning(
                    "No AQI values are available."
                )

            else:

                fig = go.Figure()

                fig.add_trace(
                    go.Bar(

                        x=valid_aqi["City"],

                        y=valid_aqi["AQI"],

                        marker_color=[
                            get_aqi_color(value)
                            for value in valid_aqi["AQI"]
                        ],

                        texttemplate="%{y:.0f}",

                        textposition="outside",

                        cliponaxis=False
                    )
                )

                fig = apply_chart_theme(fig)

                fig.update_layout(
                    title="Air Quality Comparison",
                    xaxis_title="City",
                    yaxis_title="US AQI",
                    height=360
                )

                fig.update_yaxes(
                    rangemode="tozero"
                )

                st.plotly_chart(
                    fig,
                    theme=None
                )


        col3, col4 = st.columns(2)

        with col3:

            fig = create_bar_chart(
                comparison_data,
                "City",
                "Humidity",
                "Humidity Comparison",
                "Humidity (%)",
                "#38BDF8"
            )

            fig.update_traces(
                texttemplate="%{y:.0f}%",
                textposition="outside",
                cliponaxis=False
            )

            fig.update_yaxes(
                range=[0, 110]
            )

            fig.update_layout(height=350)

            st.plotly_chart(
                fig,
                theme=None
            )

        with col4:

            fig = create_bar_chart(
                comparison_data,
                "City",
                "Wind Speed",
                "Wind Speed Comparison",
                "Wind Speed (km/h)",
                "#34D399"
            )

            fig.update_traces(
                texttemplate="%{y:.1f}",
                textposition="outside",
                cliponaxis=False
            )

            fig.update_layout(height=350)

            st.plotly_chart(
                fig,
                theme=None
            )


    # DETAILED DATA AND CSV EXPORT
    with data_tab:

        st.subheader("Weather Comparison Table")

        display_data = comparison_data[
            [
                "City",
                "Condition",
                "Temperature",
                "Feels Like",
                "Humidity",
                "Wind Speed",
                "AQI",
                "AQI Category"
            ]
        ].copy()

        st.dataframe(

            display_data,

            hide_index=True,

            column_config={

                "Temperature": st.column_config.NumberColumn(
                    "Temperature (°C)",
                    format="%.1f"
                ),

                "Feels Like": st.column_config.NumberColumn(
                    "Feels Like (°C)",
                    format="%.1f"
                ),

                "Humidity": st.column_config.NumberColumn(
                    "Humidity (%)",
                    format="%.0f"
                ),

                "Wind Speed": st.column_config.NumberColumn(
                    "Wind Speed (km/h)",
                    format="%.1f"
                ),

                "AQI": st.column_config.NumberColumn(
                    "US AQI",
                    format="%.0f"
                )
            }
        )

        download_csv(
            display_data,
            "city_comparison.csv",
            "Download City Comparison CSV"
        )