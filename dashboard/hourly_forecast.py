import streamlit as st

from utils.charts import create_line_chart, create_bar_chart
from utils.exports import download_csv


def show_hourly_forecast(location, hourly_data):

    st.header(
        f"{location['name']}, {location.get('country', '')}"
    )

    if hourly_data is None or hourly_data.empty:
        st.warning("Hourly forecast unavailable.")
        return

    st.subheader("24-Hour Weather Forecast")

    city_filename = location["name"].lower().replace(" ", "_")

    # First row of charts
    col1, col2 = st.columns(2)

    with col1:

        fig = create_line_chart(
            hourly_data,
            "time",
            "temperature_2m",
            "Hourly Temperature",
            "Temperature (°C)",
            "#ef4444"
        )

        st.plotly_chart(fig)

    with col2:

        fig = create_line_chart(
            hourly_data,
            "time",
            "relative_humidity_2m",
            "Hourly Humidity",
            "Humidity (%)",
            "#3b82f6"
        )

        fig.update_yaxes(range=[0, 100])
        st.plotly_chart(fig)

    # Second row of charts
    col3, col4 = st.columns(2)

    with col3:

        fig = create_bar_chart(
            hourly_data,
            "time",
            "precipitation_probability",
            "Precipitation Probability",
            "Probability (%)",
            "#06b6d4"
        )

        fig.update_yaxes(range=[0, 100])
        st.plotly_chart(fig)

    with col4:

        fig = create_line_chart(
            hourly_data,
            "time",
            "wind_speed_10m",
            "Hourly Wind Speed",
            "Wind Speed (km/h)",
            "#10b981"
        )

        st.plotly_chart(fig)

    # Raw forecast data
    with st.expander("View Hourly Forecast Data"):
        st.dataframe(hourly_data, hide_index=True)

    # CSV download
    download_csv(
        hourly_data,
        f"{city_filename}_hourly_forecast.csv",
        "Download Hourly Forecast CSV"
    )