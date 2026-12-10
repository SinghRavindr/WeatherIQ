import streamlit as st
import pandas as pd

from aqi import classify_aqi

from utils.charts import (
    create_aqi_gauge,
    get_aqi_color
)


# Return health recommendations based on AQI
def get_aqi_recommendations(aqi):

    if aqi <= 50:

        return (
            "0–50",
            "Air quality is satisfactory.",
            [
                "Outdoor activities are generally suitable.",
                "Continue monitoring local air quality."
            ]
        )

    elif aqi <= 100:

        return (
            "51–100",
            "Air quality is acceptable for most people.",
            [
                "Unusually sensitive people should consider reducing prolonged outdoor exertion.",
                "Monitor changes in air quality."
            ]
        )

    elif aqi <= 150:

        return (
            "101–150",
            "Sensitive groups may experience health effects.",
            [
                "Sensitive groups should reduce prolonged or heavy outdoor exertion.",
                "Take breaks during outdoor activities.",
                "Monitor respiratory symptoms."
            ]
        )

    elif aqi <= 200:

        return (
            "151–200",
            "Everyone may experience health effects.",
            [
                "Reduce prolonged or heavy outdoor exertion.",
                "Sensitive groups should avoid strenuous outdoor activities.",
                "Consider using indoor air filtration."
            ]
        )

    elif aqi <= 300:

        return (
            "201–300",
            "Health risks are increased for everyone.",
            [
                "Avoid strenuous outdoor activities.",
                "Sensitive groups should remain indoors when possible.",
                "Use effective indoor air filtration.",
                "Consider a well-fitting N95 for unavoidable particle pollution exposure."
            ]
        )

    else:

        return (
            "301 and above",
            "Air pollution poses serious health risks.",
            [
                "Avoid outdoor physical activities.",
                "Remain in cleaner indoor air when possible.",
                "Follow local public health guidance.",
                "Seek medical attention for severe breathing difficulties."
            ]
        )


# Format pollutant concentrations
def format_pollutant(value):

    if pd.isna(value):
        return "N/A"

    return f"{value:.1f}"


# Display air quality dashboard
def show_air_quality(location, aqi_data):

    st.header(
        f"{location['name']}, {location.get('country', '')}"
    )

    if aqi_data is None:

        st.warning("Air quality data is unavailable.")
        return

    aqi = aqi_data.get("us_aqi")

    # Validate AQI
    if pd.isna(aqi) or aqi < 0:

        aqi = None

    # AQI gauge and health information
    if aqi is not None:

        category = classify_aqi(aqi)

        color = get_aqi_color(aqi)

        aqi_range, description, recommendations = (
            get_aqi_recommendations(aqi)
        )

        gauge_col, info_col = st.columns([1.2, 1])

        with gauge_col:

            fig = create_aqi_gauge(aqi)

            st.plotly_chart(
                fig,
                use_container_width=True,
                theme=None
            )

        with info_col:

            # AQI classification card
            st.html(
                f"""
                <div class="glass-card" style="
                    border-color: {color}80;

                    background:
                        linear-gradient(
                            135deg,
                            {color}18,
                            rgba(160, 210, 255, 0.025)
                        );

                    padding: 24px;
                ">

                    <div class="muted-text">
                        Air Quality Status
                    </div>

                    <div style="
                        font-size: 34px;
                        margin-top: 10px;
                    ">
                        🌫️
                    </div>

                    <div style="
                        color: {color};
                        font-size: 26px;
                        font-weight: 700;
                        margin: 8px 0;
                    ">
                        {category}
                    </div>

                    <div style="
                        color: #DCEBF5;
                        font-size: 15px;
                    ">
                        {description}
                    </div>

                    <div class="muted-text"
                         style="margin-top: 14px;">
                        AQI Range: {aqi_range}
                    </div>

                </div>
                """
            )

            # Health recommendations card
            recommendations_html = "".join(
                f"""
                <li style="
                    margin-bottom: 9px;
                    color: #DCEBF5;
                ">
                    {recommendation}
                </li>
                """
                for recommendation in recommendations
            )

            st.html(
                f"""
                <div class="glass-card"
                     style="padding: 22px;">

                    <div style="
                        font-size: 18px;
                        font-weight: 600;
                        color: #F1F5F9;
                        margin-bottom: 12px;
                    ">
                        Health Recommendations
                    </div>

                    <ul style="
                        padding-left: 20px;
                        margin-bottom: 0;
                    ">
                        {recommendations_html}
                    </ul>

                </div>
                """
            )

    else:

        st.warning(
            "Current US AQI value is unavailable."
        )

    st.write("")

    # Pollutant concentrations
    st.subheader("Pollutant Concentrations")

    st.caption(
        "Current atmospheric pollutant concentrations"
    )

    pollutants = [
        (
            "PM2.5",
            "pm2_5",
            "Fine particulate matter",
            "🌫️"
        ),
        (
            "PM10",
            "pm10",
            "Coarse particulate matter",
            "💨"
        ),
        (
            "Carbon Monoxide",
            "carbon_monoxide",
            "CO",
            "CO"
        ),
        (
            "Nitrogen Dioxide",
            "nitrogen_dioxide",
            "NO₂",
            "NO₂"
        ),
        (
            "Sulphur Dioxide",
            "sulphur_dioxide",
            "SO₂",
            "SO₂"
        ),
        (
            "Ozone",
            "ozone",
            "O₃",
            "O₃"
        )
    ]

    # Display three cards per row
    for start in range(0, len(pollutants), 3):

        columns = st.columns(3)

        for column, pollutant in zip(
            columns,
            pollutants[start:start + 3]
        ):

            name, key, description, icon = pollutant

            value = format_pollutant(
                aqi_data.get(key)
            )

            with column:

                st.html(
                    f"""
                    <div class="glass-card" style="
                        padding: 24px;
                        min-height: 175px;
                    ">

                        <div style="
                            font-size: 27px;
                            color: #67E8F9;
                            font-weight: 600;
                        ">
                            {icon}
                        </div>

                        <div style="
                            color: #94AFC4;
                            font-size: 15px;
                            margin-top: 10px;
                        ">
                            {name}
                        </div>

                        <div style="
                            font-size: 34px;
                            font-weight: 700;
                            color: #F1F5F9;
                            margin-top: 5px;
                        ">
                            {value}

                            <span style="
                                font-size: 13px;
                                font-weight: 400;
                                color: #94AFC4;
                            ">
                                µg/m³
                            </span>
                        </div>

                        <div class="muted-text"
                             style="margin-top: 8px;">

                            {description}

                        </div>

                    </div>
                    """
                )

    st.caption(
        "AQI classification follows the US AQI scale. "
        "Pollutant concentrations are displayed in µg/m³. "
        "Health recommendations are general guidance."
    )