import streamlit as st
import plotly.graph_objects as go

from utils.charts import create_line_chart, create_bar_chart
from utils.exports import download_csv


def show_daily_forecast(location, daily_data):

    st.header(
        f"{location['name']}, {location.get('country', '')}"
    )

    if daily_data is None or daily_data.empty:
        st.warning("Daily forecast unavailable.")
        return

    st.subheader("7-Day Weather Forecast")

    city_filename = location["name"].lower().replace(" ", "_")

    # Daily temperature cards
    cols = st.columns(len(daily_data))

    for i, (_, row) in enumerate(daily_data.iterrows()):

        with cols[i]:

            st.write(
                row["time"].strftime("%a, %d %b")
            )

            st.metric(
                "Max",
                f"{row['temperature_2m_max']} °C"
            )

            st.metric(
                "Min",
                f"{row['temperature_2m_min']} °C"
            )

    # Maximum and minimum temperature graph
    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=daily_data["time"],
            y=daily_data["temperature_2m_max"],
            mode="lines+markers",
            name="Maximum Temperature",
            line=dict(color="#ef4444")
        )
    )

    fig.add_trace(
        go.Scatter(
            x=daily_data["time"],
            y=daily_data["temperature_2m_min"],
            mode="lines+markers",
            name="Minimum Temperature",
            line=dict(color="#3b82f6")
        )
    )

    fig.update_layout(
        title="Daily Temperature Forecast",
        xaxis_title="Date",
        yaxis_title="Temperature (°C)",
        hovermode="x unified"
    )

    st.plotly_chart(fig)

    # Precipitation charts
    col1, col2 = st.columns(2)

    with col1:

        fig = create_bar_chart(
            daily_data,
            "time",
            "precipitation_sum",
            "Daily Precipitation",
            "Precipitation (mm)",
            "#3b82f6"
        )

        st.plotly_chart(fig)

    with col2:

        fig = create_bar_chart(
            daily_data,
            "time",
            "precipitation_probability_max",
            "Maximum Precipitation Probability",
            "Probability (%)",
            "#06b6d4"
        )

        fig.update_yaxes(range=[0, 100])
        st.plotly_chart(fig)

    # Wind speed graph
    fig = create_line_chart(
        daily_data,
        "time",
        "wind_speed_10m_max",
        "Daily Maximum Wind Speed",
        "Wind Speed (km/h)",
        "#10b981"
    )

    st.plotly_chart(fig)

    # Sunrise and sunset
    st.subheader("Sunrise and Sunset")

    sunlight_data = daily_data[
        ["time", "sunrise", "sunset"]
    ].copy()

    sunlight_data["time"] = sunlight_data[
        "time"
    ].dt.strftime("%d %b %Y")

    sunlight_data["sunrise"] = sunlight_data[
        "sunrise"
    ].dt.strftime("%H:%M")

    sunlight_data["sunset"] = sunlight_data[
        "sunset"
    ].dt.strftime("%H:%M")

    sunlight_data.rename(
        columns={
            "time": "Date",
            "sunrise": "Sunrise",
            "sunset": "Sunset"
        },
        inplace=True
    )

    st.dataframe(sunlight_data, hide_index=True)

    # Raw forecast data
    with st.expander("View Daily Forecast Data"):
        st.dataframe(daily_data, hide_index=True)

    # CSV download
    download_csv(
        daily_data,
        f"{city_filename}_daily_forecast.csv",
        "Download 7-Day Forecast CSV"
    )