import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from utils.weather_icons import get_weather_condition

from utils.charts import (
    create_line_chart,
    create_bar_chart,
    apply_chart_theme
)

from utils.exports import download_csv


# Format numerical values safely
def format_value(value, unit="", decimals=0):

    if pd.isna(value):
        return "N/A"

    return f"{value:.{decimals}f}{unit}"


# Display seven-day weather forecast
def show_daily_forecast(location, daily_data):

    st.header(
        f"{location['name']}, {location.get('country', '')}"
    )

    if daily_data is None or daily_data.empty:

        st.warning("Daily forecast data is unavailable.")
        return

    city_filename = (
        location["name"].lower().replace(" ", "_")
    )

    # Seven-day weather cards
    st.subheader("Weekly Weather Outlook")

    forecast_cards = []

    for i, (_, row) in enumerate(
        daily_data.iterrows()
    ):

        day = row["time"].strftime("%A")
        date = row["time"].strftime("%d %b")

        condition, emoji = get_weather_condition(
            row.get("weather_code")
        )

        maximum_temperature = format_value(
            row.get("temperature_2m_max"),
            "°C"
        )

        minimum_temperature = format_value(
            row.get("temperature_2m_min"),
            "°C"
        )

        rain_probability = format_value(
            row.get("precipitation_probability_max"),
            "%"
        )

        uv_index = format_value(
            row.get("uv_index_max"),
            decimals=1
        )

        border_style = (
            "border-color: rgba(0,217,255,0.65);"
            "box-shadow: 0 0 16px rgba(0,217,255,0.12);"
            if i == 0
            else ""
        )

        forecast_cards.append(
            f"""
            <div class="forecast-card" style="
                flex: 1 1 140px;
                min-width: 140px;
                min-height: 245px;
                padding: 18px 12px;
                {border_style}
            ">

                <div style="
                    font-size: 15px;
                    font-weight: 600;
                ">
                    {day}
                </div>

                <div class="muted-text">
                    {date}
                </div>

                <div class="forecast-emoji">
                    {emoji}
                </div>

                <div class="muted-text" style="
                    min-height: 36px;
                    font-size: 12px;
                ">
                    {condition}
                </div>

                <div style="
                    font-size: 24px;
                    font-weight: 700;
                    color: #FB923C;
                    margin-top: 8px;
                ">
                    {maximum_temperature}
                </div>

                <div style="
                    font-size: 20px;
                    font-weight: 600;
                    color: #67E8F9;
                ">
                    {minimum_temperature}
                </div>

                <div style="
                    color: #67E8F9;
                    font-size: 13px;
                    margin-top: 12px;
                ">
                    💧 {rain_probability}
                </div>

                <div class="muted-text"
                     style="margin-top: 5px;">
                    UV: {uv_index}
                </div>

            </div>
            """
        )

    st.html(
        f"""
        <div style="
            display: flex;
            gap: 12px;
            overflow-x: auto;
            padding: 8px 4px 18px;
        ">
            {''.join(forecast_cards)}
        </div>
        """
    )

    st.write("")

    # Weekly weather insights
    st.subheader("Weekly Weather Summary")

    maximum_values = daily_data[
        "temperature_2m_max"
    ].dropna()

    minimum_values = daily_data[
        "temperature_2m_min"
    ].dropna()

    rain_values = daily_data[
        "precipitation_probability_max"
    ].dropna()

    col1, col2, col3 = st.columns(3)

    with col1:

        if not maximum_values.empty:

            hottest_day = daily_data.loc[
                maximum_values.idxmax()
            ]

            st.metric(
                "☀️ Warmest Day",
                format_value(
                    hottest_day["temperature_2m_max"],
                    "°C"
                )
            )

            st.caption(
                hottest_day["time"].strftime(
                    "%A, %d %b"
                )
            )

        else:

            st.metric("☀️ Warmest Day", "N/A")

    with col2:

        if not minimum_values.empty:

            coldest_day = daily_data.loc[
                minimum_values.idxmin()
            ]

            st.metric(
                "❄️ Coldest Day",
                format_value(
                    coldest_day["temperature_2m_min"],
                    "°C"
                )
            )

            st.caption(
                coldest_day["time"].strftime(
                    "%A, %d %b"
                )
            )

        else:

            st.metric("❄️ Coldest Day", "N/A")

    with col3:

        if not rain_values.empty:

            rainiest_day = daily_data.loc[
                rain_values.idxmax()
            ]

            st.metric(
                "🌧️ Maximum Rain Chance",
                format_value(
                    rainiest_day[
                        "precipitation_probability_max"
                    ],
                    "%"
                )
            )

            st.caption(
                rainiest_day["time"].strftime(
                    "%A, %d %b"
                )
            )

        else:

            st.metric("🌧️ Maximum Rain Chance", "N/A")

    # Weekly temperature chart
    st.subheader("Weekly Temperature Trends")

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=daily_data["time"],
            y=daily_data["temperature_2m_min"],
            mode="lines+markers",

            name="Minimum Temperature",

            line=dict(
                color="#00D9FF",
                width=2.5
            ),

            marker=dict(size=7)
        )
    )

    fig.add_trace(
        go.Scatter(
            x=daily_data["time"],
            y=daily_data["temperature_2m_max"],
            mode="lines+markers",

            name="Maximum Temperature",

            line=dict(
                color="#FB923C",
                width=2.5
            ),

            marker=dict(size=7),

            fill="tonexty",
            fillcolor="rgba(100,160,230,0.10)"
        )
    )

    fig = apply_chart_theme(fig)

    fig.update_layout(
        title="Daily Maximum and Minimum Temperature",
        xaxis_title="Date",
        yaxis_title="Temperature (°C)",
        hovermode="x unified",
        height=370
    )

    fig.update_xaxes(
        tickformat="%a, %d %b"
    )

    st.plotly_chart(
        fig,
        theme=None
    )

    # Rainfall and precipitation probability
    col1, col2 = st.columns(2)

    with col1:

        fig = create_bar_chart(
            daily_data,
            "time",
            "precipitation_sum",
            "Daily Precipitation",
            "Precipitation (mm)",
            "#38BDF8"
        )

        fig.update_xaxes(
            tickformat="%a, %d %b"
        )

        fig.update_layout(height=330)

        st.plotly_chart(
            fig,
            theme=None
        )

    with col2:

        fig = create_bar_chart(
            daily_data,
            "time",
            "precipitation_probability_max",
            "Maximum Precipitation Probability",
            "Probability (%)",
            "#00D9FF"
        )

        fig.update_yaxes(range=[0, 100])

        fig.update_xaxes(
            tickformat="%a, %d %b"
        )

        fig.update_layout(height=330)

        st.plotly_chart(
            fig,
            theme=None
        )

    # Wind speed chart
    fig = create_line_chart(
        daily_data,
        "time",
        "wind_speed_10m_max",
        "Daily Maximum Wind Speed",
        "Wind Speed (km/h)",
        "#34D399"
    )

    fig.update_xaxes(
        tickformat="%a, %d %b"
    )

    fig.update_layout(height=320)

    st.plotly_chart(
        fig,
        theme=None
    )

    # Sunrise and sunset information
    st.subheader("🌅 Sunrise and Sunset")

    sunlight_data = daily_data[
        ["time", "sunrise", "sunset"]
    ].copy()

    sunlight_data["time"] = (
        sunlight_data["time"].dt.strftime(
            "%A, %d %b %Y"
        )
    )

    sunlight_data["sunrise"] = (
        sunlight_data["sunrise"].dt.strftime(
            "%I:%M %p"
        )
    )

    sunlight_data["sunset"] = (
        sunlight_data["sunset"].dt.strftime(
            "%I:%M %p"
        )
    )

    sunlight_data.rename(
        columns={
            "time": "Date",
            "sunrise": "🌅 Sunrise",
            "sunset": "🌇 Sunset"
        },

        inplace=True
    )

    st.dataframe(
        sunlight_data,
        hide_index=True
    )

    # Raw daily forecast data
    with st.expander("View Daily Forecast Data"):

        st.dataframe(
            daily_data,
            hide_index=True
        )

    # CSV export
    download_csv(
        daily_data,
        f"{city_filename}_daily_forecast.csv",
        "Download Daily Forecast CSV"
    )