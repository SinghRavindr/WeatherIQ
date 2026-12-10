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


# Display hourly forecast dashboard
def show_hourly_forecast(location, hourly_data):

    st.header(
        f"{location['name']}, {location.get('country', '')}"
    )

    if hourly_data is None or hourly_data.empty:

        st.warning("Hourly forecast data is unavailable.")
        return

    city_filename = (
        location["name"].lower().replace(" ", "_")
    )

    # Hourly weather summary
    minimum_temperature = hourly_data[
        "temperature_2m"
    ].min()

    maximum_temperature = hourly_data[
        "temperature_2m"
    ].max()

    maximum_rain = hourly_data[
        "precipitation_probability"
    ].max()

    average_humidity = hourly_data[
        "relative_humidity_2m"
    ].mean()

    maximum_wind = hourly_data[
        "wind_speed_10m"
    ].max()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "🌡️ Temperature Range",
        (
            f"{minimum_temperature:.0f}° "
            f"– {maximum_temperature:.0f}°C"
        )
        if pd.notna(minimum_temperature)
        and pd.notna(maximum_temperature)
        else "N/A"
    )

    col2.metric(
        "🌧️ Maximum Rain Chance",
        format_value(maximum_rain, "%")
    )

    col3.metric(
        "💧 Average Humidity",
        format_value(average_humidity, "%")
    )

    col4.metric(
        "🌬️ Maximum Wind Speed",
        format_value(maximum_wind, " km/h", 1)
    )

    st.write("")

    # Hourly weather cards
    st.subheader("Upcoming 24 Hours")

    forecast_cards = []

    for i, (_, row) in enumerate(
        hourly_data.iterrows()
    ):

        time = row["time"].strftime("%I %p").lstrip("0")

        condition, emoji = get_weather_condition(
            row.get("weather_code"),
            row.get("is_day", 1)
        )

        temperature = format_value(
            row.get("temperature_2m"),
            "°C"
        )

        rain_probability = format_value(
            row.get("precipitation_probability"),
            "%"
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
                flex: 0 0 125px;
                min-height: 190px;
                padding: 16px 12px;
                {border_style}
            ">

                <div class="muted-text">
                    {time}
                </div>

                <div class="forecast-emoji">
                    {emoji}
                </div>

                <div class="forecast-temperature">
                    {temperature}
                </div>

                <div class="muted-text" style="
                    font-size: 11px;
                    min-height: 34px;
                    margin-top: 5px;
                ">
                    {condition}
                </div>

                <div style="
                    color: #67E8F9;
                    font-size: 13px;
                    margin-top: 8px;
                ">
                    💧 {rain_probability}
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

    st.caption(
        "Scroll horizontally to explore all 24 hours."
    )

    st.write("")

    # Temperature and apparent temperature chart
    st.subheader("Hourly Temperature Trends")

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=hourly_data["time"],
            y=hourly_data["temperature_2m"],
            mode="lines+markers",
            name="Temperature",

            line=dict(
                color="#00D9FF",
                width=3,
                shape="spline"
            ),

            marker=dict(size=5),

            fill="tozeroy",
            fillcolor="rgba(0,217,255,0.08)"
        )
    )

    if "apparent_temperature" in hourly_data.columns:

        fig.add_trace(
            go.Scatter(
                x=hourly_data["time"],
                y=hourly_data["apparent_temperature"],
                mode="lines",
                name="Feels Like",

                line=dict(
                    color="#8B7CFF",
                    width=2.5,
                    dash="dot",
                    shape="spline"
                )
            )
        )

    fig = apply_chart_theme(fig)

    fig.update_layout(
        title="Temperature and Feels-Like Temperature",
        xaxis_title="Time",
        yaxis_title="Temperature (°C)",
        hovermode="x unified",
        height=370
    )

    fig.update_xaxes(
        tickformat="%I %p"
    )

    st.plotly_chart(
        fig,
        theme=None
    )

    # Humidity and precipitation graphs
    col1, col2 = st.columns(2)

    with col1:

        fig = create_line_chart(
            hourly_data,
            "time",
            "relative_humidity_2m",
            "Hourly Humidity",
            "Humidity (%)",
            "#38BDF8"
        )

        fig.update_yaxes(range=[0, 100])

        fig.update_xaxes(
            tickformat="%I %p"
        )

        fig.update_layout(height=330)

        st.plotly_chart(
            fig,
            theme=None
        )

    with col2:

        fig = create_bar_chart(
            hourly_data,
            "time",
            "precipitation_probability",
            "Precipitation Probability",
            "Probability (%)",
            "#00D9FF"
        )

        fig.update_yaxes(range=[0, 100])

        fig.update_xaxes(
            tickformat="%I %p"
        )

        fig.update_layout(height=330)

        st.plotly_chart(
            fig,
            theme=None
        )

    # Wind speed chart
    fig = create_line_chart(
        hourly_data,
        "time",
        "wind_speed_10m",
        "Hourly Wind Speed",
        "Wind Speed (km/h)",
        "#34D399"
    )

    fig.update_xaxes(
        tickformat="%I %p"
    )

    fig.update_layout(height=320)

    st.plotly_chart(
        fig,
        theme=None
    )

    # Raw forecast data
    with st.expander("View Hourly Forecast Data"):

        st.dataframe(
            hourly_data,
            hide_index=True
        )

    # CSV export
    download_csv(
        hourly_data,
        f"{city_filename}_hourly_forecast.csv",
        "Download Hourly Forecast CSV"
    )