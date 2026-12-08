import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import calendar

from datetime import date, timedelta

from geocoding import get_coordinates
from weather import get_weather
from aqi import get_aqi, classify_aqi
from forecast import get_hourly_forecast, get_daily_forecast
from historical import get_historical_data

from analytics import (
    clean_data,
    get_statistics,
    get_monthly_trends,
    get_yearly_trends
)


# Page configuration
st.set_page_config(
    page_title="WeatherIQ",
    layout="wide"
)

st.title("WeatherIQ")
st.subheader("Weather Intelligence and Analytics System")


# Create AQI gauge
def create_aqi_gauge(aqi):

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=aqi,
            title={"text": "US Air Quality Index"},

            gauge={
                "axis": {"range": [0, max(500, aqi)]},
                "bar": {"color": "#333333"},

                "steps": [
                    {"range": [0, 50], "color": "#00a650"},
                    {"range": [50, 100], "color": "#e5c300"},
                    {"range": [100, 150], "color": "#ee861b"},
                    {"range": [150, 200], "color": "#dc3030"},
                    {"range": [200, 300], "color": "#9247b0"},
                    {"range": [300, max(500, aqi)], "color": "#800026"}
                ]
            }
        )
    )

    fig.update_layout(
        height=350,
        margin=dict(l=30, r=30, t=60, b=30)
    )

    return fig


# Reusable line chart function
def create_line_chart(df, x, y, title, ylabel, color):

    fig = px.line(
        df,
        x=x,
        y=y,
        title=title,
        markers=True,
        labels={
            x: x.capitalize(),
            y: ylabel
        },
        color_discrete_sequence=[color]
    )

    return fig


# Reusable bar chart function
def create_bar_chart(df, x, y, title, ylabel, color):

    fig = px.bar(
        df,
        x=x,
        y=y,
        title=title,
        labels={
            x: x.capitalize(),
            y: ylabel
        },
        color_discrete_sequence=[color]
    )

    return fig


# Download DataFrame as CSV
def download_csv(df, filename, label):

    csv_data = df.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        label=label,
        data=csv_data,
        file_name=filename,
        mime="text/csv",
        key=filename,
        on_click="ignore"
    )


# Return color according to AQI category
def get_aqi_color(aqi):

    if pd.isna(aqi) or aqi < 0:
        return "#808080"

    elif aqi <= 50:
        return "#00a650"

    elif aqi <= 100:
        return "#e5c300"

    elif aqi <= 150:
        return "#ee861b"

    elif aqi <= 200:
        return "#dc3030"

    elif aqi <= 300:
        return "#9247b0"

    else:
        return "#800026"


# Compare multiple cities
def compare_cities(cities):

    results = []
    failed_cities = []

    for city in cities:

        try:
            location = get_coordinates(city)

            if location is None:
                failed_cities.append(f"{city}: City not found")
                continue

            lat = location["latitude"]
            lon = location["longitude"]

            weather_data = get_weather(lat, lon)

            try:
                aqi_data = get_aqi(lat, lon)

                if aqi_data is not None:
                    aqi = aqi_data.get("us_aqi")
                else:
                    aqi = None

            except requests.exceptions.RequestException:
                aqi = None

            if pd.isna(aqi) or aqi < 0:
                aqi = None

            results.append({
                "City": f"{location['name']}, {location.get('country', '')}",
                "Temperature": weather_data["temperature_2m"],
                "Feels Like": weather_data["apparent_temperature"],
                "Humidity": weather_data["relative_humidity_2m"],
                "Wind Speed": weather_data["wind_speed_10m"],
                "AQI": aqi,
                "AQI Category": classify_aqi(aqi)
            })

        except requests.exceptions.RequestException:
            failed_cities.append(f"{city}: API request failed")

    return pd.DataFrame(results), failed_cities


# Initialize session state
default_state = {
    "location": None,
    "weather_data": None,
    "aqi_data": None,
    "hourly_data": None,
    "daily_data": None,
    "historical_data": None,
    "historical_range": None,
    "comparison_data": None,
    "failed_cities": []
}

for key, value in default_state.items():

    if key not in st.session_state:
        st.session_state[key] = value


# City search
city = st.text_input("Enter a city name")

if st.button("Search"):

    if not city.strip():
        st.error("City name cannot be empty.")

    else:
        try:
            with st.spinner("Fetching weather data..."):

                location = get_coordinates(city.strip())

                if location is None:
                    st.error("City not found.")

                else:
                    lat = location["latitude"]
                    lon = location["longitude"]

                    weather_data = get_weather(lat, lon)
                    aqi_data = get_aqi(lat, lon)
                    hourly_data = get_hourly_forecast(lat, lon)
                    daily_data = get_daily_forecast(lat, lon)

                    st.session_state["location"] = location
                    st.session_state["weather_data"] = weather_data
                    st.session_state["aqi_data"] = aqi_data
                    st.session_state["hourly_data"] = hourly_data
                    st.session_state["daily_data"] = daily_data

                    # Reset historical data
                    st.session_state["historical_data"] = None
                    st.session_state["historical_range"] = None

                    st.success("Data retrieved successfully.")

        except requests.exceptions.Timeout:
            st.error("Request timed out.")

        except requests.exceptions.ConnectionError:
            st.error("Network connection failed.")

        except requests.exceptions.RequestException as e:
            st.error(f"API Error: {e}")


# Create dashboard tabs
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Current Weather",
    "Air Quality",
    "Hourly Forecast",
    "7-Day Forecast",
    "Historical Analytics",
    "City Comparison"
])


# Display single-city data
if st.session_state["location"] is not None:

    location = st.session_state["location"]
    weather_data = st.session_state["weather_data"]
    aqi_data = st.session_state["aqi_data"]
    hourly_data = st.session_state["hourly_data"]
    daily_data = st.session_state["daily_data"]

    location_name = (
        f"{location['name']}, {location.get('country', '')}"
    )

    # Generate city name for downloaded files
    city_filename = location["name"].lower().replace(" ", "_")


    # TAB 1: Current Weather
    with tab1:

        st.header(location_name)

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Temperature",
            f"{weather_data['temperature_2m']} °C"
        )

        col2.metric(
            "Humidity",
            f"{weather_data['relative_humidity_2m']} %"
        )

        col3.metric(
            "Feels Like",
            f"{weather_data['apparent_temperature']} °C"
        )

        col4.metric(
            "Wind Speed",
            f"{weather_data['wind_speed_10m']} km/h"
        )


    # TAB 2: Air Quality
    with tab2:

        st.header(location_name)

        if aqi_data is None:
            st.warning("Air quality data unavailable.")

        else:
            aqi = aqi_data.get("us_aqi")
            category = classify_aqi(aqi)

            col1, col2 = st.columns(2)

            with col1:

                if aqi is not None and aqi >= 0:
                    fig = create_aqi_gauge(aqi)
                    st.plotly_chart(fig)
                else:
                    st.warning("AQI value unavailable.")

            with col2:
                st.metric("US AQI", aqi)
                st.write("Air Quality Category:", category)

            st.subheader("Pollutant Concentrations")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "PM2.5", f"{aqi_data.get('pm2_5')} µg/m³"
            )

            col2.metric(
                "PM10", f"{aqi_data.get('pm10')} µg/m³"
            )

            col3.metric(
                "CO", f"{aqi_data.get('carbon_monoxide')} µg/m³"
            )

            col4, col5, col6 = st.columns(3)

            col4.metric(
                "NO₂", f"{aqi_data.get('nitrogen_dioxide')} µg/m³"
            )

            col5.metric(
                "SO₂", f"{aqi_data.get('sulphur_dioxide')} µg/m³"
            )

            col6.metric(
                "Ozone", f"{aqi_data.get('ozone')} µg/m³"
            )


    # TAB 3: Hourly Forecast
    with tab3:

        st.header(location_name)

        if hourly_data is None or hourly_data.empty:
            st.warning("Hourly forecast unavailable.")

        else:
            st.subheader("24-Hour Weather Forecast")

            col1, col2 = st.columns(2)

            with col1:

                fig = create_line_chart(
                    hourly_data, "time", "temperature_2m",
                    "Hourly Temperature",
                    "Temperature (°C)", "#ef4444"
                )

                st.plotly_chart(fig)

            with col2:

                fig = create_line_chart(
                    hourly_data, "time", "relative_humidity_2m",
                    "Hourly Humidity",
                    "Humidity (%)", "#3b82f6"
                )

                fig.update_yaxes(range=[0, 100])
                st.plotly_chart(fig)

            col3, col4 = st.columns(2)

            with col3:

                fig = create_bar_chart(
                    hourly_data, "time", "precipitation_probability",
                    "Precipitation Probability",
                    "Probability (%)", "#06b6d4"
                )

                fig.update_yaxes(range=[0, 100])
                st.plotly_chart(fig)

            with col4:

                fig = create_line_chart(
                    hourly_data, "time", "wind_speed_10m",
                    "Hourly Wind Speed",
                    "Wind Speed (km/h)", "#10b981"
                )

                st.plotly_chart(fig)

            with st.expander("View Hourly Forecast Data"):
                st.dataframe(hourly_data, hide_index=True)

            # Download hourly forecast
            download_csv(
                hourly_data,
                f"{city_filename}_hourly_forecast.csv",
                "Download Hourly Forecast CSV"
            )


    # TAB 4: 7-Day Forecast
    with tab4:

        st.header(location_name)

        if daily_data is None or daily_data.empty:
            st.warning("Daily forecast unavailable.")

        else:
            st.subheader("7-Day Weather Forecast")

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

            # Maximum and minimum temperatures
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

            col1, col2 = st.columns(2)

            with col1:

                fig = create_bar_chart(
                    daily_data, "time", "precipitation_sum",
                    "Daily Precipitation",
                    "Precipitation (mm)", "#3b82f6"
                )

                st.plotly_chart(fig)

            with col2:

                fig = create_bar_chart(
                    daily_data, "time",
                    "precipitation_probability_max",
                    "Maximum Precipitation Probability",
                    "Probability (%)", "#06b6d4"
                )

                fig.update_yaxes(range=[0, 100])
                st.plotly_chart(fig)

            fig = create_line_chart(
                daily_data, "time", "wind_speed_10m_max",
                "Daily Maximum Wind Speed",
                "Wind Speed (km/h)", "#10b981"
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

            with st.expander("View Daily Forecast Data"):
                st.dataframe(daily_data, hide_index=True)

            # Download daily forecast
            download_csv(
                daily_data,
                f"{city_filename}_daily_forecast.csv",
                "Download 7-Day Forecast CSV"
            )


    # TAB 5: Historical Analytics
    with tab5:

        st.header(location_name)
        st.subheader("Historical Weather Analytics")

        latest_date = date.today() - timedelta(days=7)

        col1, col2 = st.columns(2)

        with col1:

            start_date = st.date_input(
                "Start Date",
                value=date(2020, 1, 1),
                min_value=date(1940, 1, 1),
                max_value=latest_date
            )

        with col2:

            end_date = st.date_input(
                "End Date",
                value=min(date(2025, 12, 31), latest_date),
                min_value=date(1940, 1, 1),
                max_value=latest_date
            )

        if st.button("Load Historical Data"):

            if start_date > end_date:
                st.error("Start date must not exceed end date.")

            else:
                try:
                    with st.spinner("Fetching historical weather data..."):

                        historical_data = get_historical_data(
                            location["latitude"],
                            location["longitude"],
                            start_date.isoformat(),
                            end_date.isoformat()
                        )

                        historical_data = clean_data(historical_data)

                        if historical_data.empty:
                            st.warning("No historical data available.")

                        else:
                            st.session_state["historical_data"] = historical_data

                            st.session_state["historical_range"] = (
                                start_date, end_date
                            )

                            st.success("Historical data loaded.")

                except requests.exceptions.RequestException as e:
                    st.error(f"Historical API Error: {e}")

        historical_data = st.session_state["historical_data"]

        if historical_data is not None and not historical_data.empty:

            loaded_start, loaded_end = st.session_state[
                "historical_range"
            ]

            st.caption(
                f"Loaded data: {loaded_start} to {loaded_end}"
            )

            if (start_date, end_date) != (loaded_start, loaded_end):
                st.info("Click Load Historical Data to apply the new dates.")

            stats = get_statistics(historical_data)
            monthly_data = get_monthly_trends(historical_data)
            yearly_data = get_yearly_trends(historical_data)

            st.subheader("Weather Statistics")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Average Temperature",
                f"{stats['average_temperature']:.2f} °C"
            )

            col2.metric(
                "Maximum Temperature",
                f"{stats['maximum_temperature']:.2f} °C"
            )

            col3.metric(
                "Minimum Temperature",
                f"{stats['minimum_temperature']:.2f} °C"
            )

            col4, col5, col6 = st.columns(3)

            col4.metric(
                "Average Humidity",
                f"{stats['average_humidity']:.2f} %"
            )

            col5.metric(
                "Total Precipitation",
                f"{stats['total_rainfall']:.2f} mm"
            )

            col6.metric(
                "Temperature Std. Dev.",
                f"{stats['temperature_std']:.2f} °C"
            )

            st.metric(
                "Average Daily Maximum Wind Speed",
                f"{historical_data['wind_speed_10m_max'].mean():.2f} km/h"
            )

            # Historical daily temperature
            st.subheader("Historical Daily Temperature")

            fig = px.line(
                historical_data,
                x="time",
                y="temperature_2m_mean",
                title="Daily Mean Temperature",
                labels={
                    "time": "Date",
                    "temperature_2m_mean": "Temperature (°C)"
                }
            )

            fig.update_xaxes(rangeslider_visible=True)
            st.plotly_chart(fig)

            # Monthly trends
            monthly_data["month_name"] = monthly_data[
                "month"
            ].apply(lambda x: calendar.month_abbr[int(x)])

            st.subheader("Monthly Weather Trends")

            fig = go.Figure()

            temperature_series = [
                ("maximum_temperature", "Maximum", "#ef4444"),
                ("average_temperature", "Average", "#10b981"),
                ("minimum_temperature", "Minimum", "#3b82f6")
            ]

            for column, name, color in temperature_series:

                fig.add_trace(
                    go.Scatter(
                        x=monthly_data["month_name"],
                        y=monthly_data[column],
                        mode="lines+markers",
                        name=name,
                        line=dict(color=color)
                    )
                )

            fig.update_layout(
                title="Monthly Temperature Trends",
                xaxis_title="Month",
                yaxis_title="Temperature (°C)",
                hovermode="x unified"
            )

            st.plotly_chart(fig)

            col1, col2 = st.columns(2)

            with col1:

                fig = create_line_chart(
                    monthly_data, "month_name", "average_humidity",
                    "Monthly Average Humidity",
                    "Humidity (%)", "#3b82f6"
                )

                fig.update_yaxes(range=[0, 100])
                st.plotly_chart(fig)

            with col2:

                fig = create_bar_chart(
                    monthly_data, "month_name", "average_daily_rainfall",
                    "Monthly Average Daily Precipitation",
                    "Precipitation (mm/day)", "#06b6d4"
                )

                st.plotly_chart(fig)

            # Yearly trends
            st.subheader("Yearly Weather Trends")

            st.caption(
                "Yearly totals cover only the selected date range."
            )

            col1, col2 = st.columns(2)

            with col1:

                fig = create_line_chart(
                    yearly_data, "year", "average_temperature",
                    "Yearly Average Temperature",
                    "Temperature (°C)", "#ef4444"
                )

                fig.update_xaxes(dtick=1)
                st.plotly_chart(fig)

            with col2:

                fig = create_bar_chart(
                    yearly_data, "year", "total_rainfall",
                    "Yearly Total Precipitation",
                    "Precipitation (mm)", "#3b82f6"
                )

                fig.update_xaxes(dtick=1)
                st.plotly_chart(fig)

            fig = create_line_chart(
                yearly_data, "year", "average_humidity",
                "Yearly Average Humidity",
                "Humidity (%)", "#10b981"
            )

            fig.update_xaxes(dtick=1)
            fig.update_yaxes(range=[0, 100])
            st.plotly_chart(fig)

            # Raw data tables
            with st.expander("View Historical Weather Data"):
                st.dataframe(historical_data, hide_index=True)

            with st.expander("View Monthly Trends"):
                st.dataframe(monthly_data, hide_index=True)

            with st.expander("View Yearly Trends"):
                st.dataframe(yearly_data, hide_index=True)

            # Download historical datasets
            st.subheader("Download Weather Datasets")

            col1, col2, col3 = st.columns(3)

            with col1:

                download_csv(
                    historical_data,
                    f"{city_filename}_historical_weather_{loaded_start}_{loaded_end}.csv",
                    "Download Historical Data"
                )

            with col2:

                download_csv(
                    monthly_data,
                    f"{city_filename}_monthly_trends_{loaded_start}_{loaded_end}.csv",
                    "Download Monthly Trends"
                )

            with col3:

                download_csv(
                    yearly_data,
                    f"{city_filename}_yearly_trends_{loaded_start}_{loaded_end}.csv",
                    "Download Yearly Trends"
                )


else:

    for tab in [tab1, tab2, tab3, tab4, tab5]:

        with tab:
            st.info("Search for a city to view weather information.")


# TAB 6: Multi-City Comparison
with tab6:

    st.subheader("Multi-City Weather Comparison")

    cities_input = st.text_input(
        "Enter city names separated by commas",
        value="Delhi, Mumbai, London, Tokyo",
        key="comparison_input"
    )

    if st.button("Compare Cities"):

        cities = [
            name.strip()
            for name in cities_input.split(",")
            if name.strip()
        ]

        cities = list(
            dict.fromkeys(city.casefold() for city in cities)
        )

        if len(cities) < 2:
            st.error("Enter at least two different cities.")

        elif len(cities) > 5:
            st.error("You can compare a maximum of five cities.")

        else:
            with st.spinner("Comparing cities..."):

                comparison_data, failed_cities = compare_cities(cities)

                st.session_state["comparison_data"] = comparison_data
                st.session_state["failed_cities"] = failed_cities

    comparison_data = st.session_state["comparison_data"]
    failed_cities = st.session_state["failed_cities"]

    for message in failed_cities:
        st.warning(message)

    if comparison_data is not None:

        if comparison_data.empty:
            st.warning("No city data available.")

        else:
            st.caption(
                "Comparison results from the last Compare Cities request."
            )

            if len(comparison_data) < 2:
                st.warning("Fewer than two cities were retrieved.")

            st.subheader("Weather Comparison Table")

            st.dataframe(
                comparison_data,
                hide_index=True,
                column_config={
                    "Temperature": st.column_config.NumberColumn(
                        "Temperature (°C)", format="%.1f"
                    ),
                    "Feels Like": st.column_config.NumberColumn(
                        "Feels Like (°C)", format="%.1f"
                    ),
                    "Humidity": st.column_config.NumberColumn(
                        "Humidity (%)"
                    ),
                    "Wind Speed": st.column_config.NumberColumn(
                        "Wind Speed (km/h)", format="%.1f"
                    ),
                    "AQI": st.column_config.NumberColumn(
                        "US AQI"
                    )
                }
            )

            col1, col2 = st.columns(2)

            with col1:

                fig = create_bar_chart(
                    comparison_data,
                    "City",
                    "Temperature",
                    "Temperature Comparison",
                    "Temperature (°C)",
                    "#ef4444"
                )

                st.plotly_chart(fig)

            with col2:

                valid_aqi = comparison_data.dropna(
                    subset=["AQI"]
                )

                if valid_aqi.empty:
                    st.warning("No AQI values available.")

                else:
                    fig = go.Figure(
                        go.Bar(
                            x=valid_aqi["City"],
                            y=valid_aqi["AQI"],
                            marker_color=[
                                get_aqi_color(value)
                                for value in valid_aqi["AQI"]
                            ]
                        )
                    )

                    fig.update_layout(
                        title="AQI Comparison",
                        xaxis_title="City",
                        yaxis_title="US AQI"
                    )

                    st.plotly_chart(fig)

            col3, col4 = st.columns(2)

            with col3:

                fig = create_bar_chart(
                    comparison_data,
                    "City",
                    "Humidity",
                    "Humidity Comparison",
                    "Humidity (%)",
                    "#3b82f6"
                )

                fig.update_yaxes(range=[0, 100])
                st.plotly_chart(fig)

            with col4:

                fig = create_bar_chart(
                    comparison_data,
                    "City",
                    "Wind Speed",
                    "Wind Speed Comparison",
                    "Wind Speed (km/h)",
                    "#10b981"
                )

                st.plotly_chart(fig)

            # Comparison insights
            st.subheader("Comparison Insights")

            valid_temp = comparison_data.dropna(
                subset=["Temperature"]
            )

            col1, col2, col3 = st.columns(3)

            if not valid_temp.empty:

                hottest_city = valid_temp.loc[
                    valid_temp["Temperature"].idxmax()
                ]

                coldest_city = valid_temp.loc[
                    valid_temp["Temperature"].idxmin()
                ]

                col1.metric(
                    "Hottest City",
                    hottest_city["City"]
                )

                col1.caption(
                    f"{hottest_city['Temperature']} °C"
                )

                col2.metric(
                    "Coldest City",
                    coldest_city["City"]
                )

                col2.caption(
                    f"{coldest_city['Temperature']} °C"
                )

            else:
                col1.metric("Hottest City", "Unavailable")
                col2.metric("Coldest City", "Unavailable")

            valid_aqi = comparison_data.dropna(
                subset=["AQI"]
            )

            if not valid_aqi.empty:

                cleanest_city = valid_aqi.loc[
                    valid_aqi["AQI"].idxmin()
                ]

                col3.metric(
                    "Lowest AQI",
                    cleanest_city["City"]
                )

                col3.caption(
                    f"AQI: {cleanest_city['AQI']}"
                )

            else:
                col3.metric("Lowest AQI", "Unavailable")

            # Download comparison data
            download_csv(
                comparison_data,
                "city_comparison.csv",
                "Download City Comparison CSV"
            )