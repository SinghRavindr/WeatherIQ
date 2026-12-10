import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from html import escape

from ml.prediction import train_models, predict_next_day
from ml.anomaly import detect_anomalies

from utils.charts import (
    create_bar_chart,
    apply_chart_theme
)

from utils.exports import download_csv


# Cache temperature prediction independently
@st.cache_data(show_spinner=False, max_entries=16)
def run_prediction_analysis(historical_data):

    models, metrics, predictions = train_models(
        historical_data
    )

    next_date, future_predictions = predict_next_day(
        historical_data, models
    )

    return (
        metrics,
        predictions,
        next_date,
        future_predictions
    )


# Cache anomaly detection independently
@st.cache_data(show_spinner=False, max_entries=32)
def run_anomaly_analysis(historical_data, contamination):

    return detect_anomalies(
        historical_data,
        contamination
    )


# Format numerical values safely
def format_value(value, unit="", decimals=2):

    if pd.isna(value):
        return "N/A"

    return f"{value:,.{decimals}f}{unit}"


# Reusable glass metric card
def show_metric_card(icon, label, value, color="#F1F5F9"):

    st.html(
        f"""
        <div class="glass-card" style="
            padding:22px;
            min-height:145px;
        ">

            <div style="
                font-size:28px;
                margin-bottom:10px;
            ">
                {icon}
            </div>

            <div class="muted-text">
                {escape(str(label))}
            </div>

            <div style="
                font-size:clamp(22px,2.2vw,32px);
                font-weight:700;
                color:{color};
                margin-top:8px;
                overflow-wrap:anywhere;
            ">
                {escape(str(value))}
            </div>

        </div>
        """
    )


# Display model performance section
def show_model_performance(metrics, predictions, city_filename):

    st.subheader("Model Performance Evaluation")

    best_model = metrics.iloc[0]

    best_model_name = escape(
        str(best_model["Model"])
    )

    baseline_mae = metrics.loc[
        metrics["Model"] == "Persistence Baseline",
        "MAE"
    ].iloc[0]

    # Compare performance against persistence baseline
    if best_model["Model"] == "Persistence Baseline":

        performance_message = (
            "Neither machine learning model achieved "
            "a lower test MAE than the persistence baseline."
        )

        performance_color = "#FBBF24"

    elif baseline_mae > 0:

        improvement = (
            (baseline_mae - best_model["MAE"])
            / baseline_mae
        ) * 100

        performance_message = (
            f"{improvement:.2f}% lower test MAE "
            "than the persistence baseline."
        )

        performance_color = "#34D399"

    else:

        performance_message = (
            "Baseline percentage improvement unavailable."
        )

        performance_color = "#94AFC4"

    # Best-performing model card
    st.html(
        f"""
        <div class="weather-hero" style="padding:26px;">

            <div class="muted-text">
                Lowest-MAE Model
            </div>

            <div style="
                font-size:clamp(25px,3vw,42px);
                font-weight:700;
                color:#67E8F9;
                margin:10px 0;
                overflow-wrap:anywhere;
            ">
                {best_model_name}
            </div>

            <div style="
                font-size:15px;
                color:{performance_color};
            ">
                {performance_message}
            </div>

        </div>
        """
    )

    # Evaluation metric cards
    col1, col2, col3 = st.columns(3)

    with col1:

        show_metric_card(
            "📏",
            "Mean Absolute Error",
            format_value(best_model["MAE"], "°C", 3),
            "#00D9FF"
        )

    with col2:

        show_metric_card(
            "📊",
            "Root Mean Squared Error",
            format_value(best_model["RMSE"], "°C", 3),
            "#8B7CFF"
        )

    with col3:

        show_metric_card(
            "🎯",
            "R² Score",
            format_value(best_model["R2"], decimals=4),
            "#34D399"
        )

    st.caption(
        "Lower MAE and RMSE indicate lower prediction "
        "errors. Higher R² indicates a better fit "
        "relative to the mean-value reference."
    )

    # Model comparison table
    st.subheader("Model Comparison")

    st.dataframe(
        metrics.round(4),
        hide_index=True
    )

    # Evaluation metric charts
    col1, col2 = st.columns(2)

    with col1:

        fig = create_bar_chart(
            metrics,
            "Model",
            "MAE",
            "Mean Absolute Error Comparison",
            "MAE (°C)",
            "#00D9FF"
        )

        fig.update_traces(
            text=metrics["MAE"],
            texttemplate="%{text:.3f}",
            textposition="outside",
            cliponaxis=False
        )

        fig.update_layout(height=350)

        st.plotly_chart(
            fig,
            theme=None
        )

    with col2:

        fig = create_bar_chart(
            metrics,
            "Model",
            "RMSE",
            "Root Mean Squared Error Comparison",
            "RMSE (°C)",
            "#8B7CFF"
        )

        fig.update_traces(
            text=metrics["RMSE"],
            texttemplate="%{text:.3f}",
            textposition="outside",
            cliponaxis=False
        )

        fig.update_layout(height=350)

        st.plotly_chart(
            fig,
            theme=None
        )

    # Actual versus predicted temperature graph
    st.subheader("Actual vs Predicted Temperature")

    fig = go.Figure()

    series = [
        ("Actual", "#00D9FF", "solid"),
        ("Persistence Baseline", "#F59E0B", "dot"),
        ("Linear Regression", "#8B7CFF", "dash"),
        ("Random Forest", "#34D399", "dash")
    ]

    for column, color, dash in series:

        fig.add_trace(
            go.Scatter(

                x=predictions["time"],

                y=predictions[column],

                mode="lines",

                name=column,

                line=dict(
                    color=color,
                    width=2,
                    dash=dash
                )
            )
        )

    fig = apply_chart_theme(fig)

    fig.update_layout(
        title="Historical Test Set Predictions",
        xaxis_title="Date",
        yaxis_title="Temperature (°C)",
        hovermode="x unified",
        height=430
    )

    fig.update_xaxes(
        rangeslider_visible=True
    )

    st.plotly_chart(
        fig,
        theme=None
    )

    st.caption(
        "Models are evaluated using a chronological "
        "80:20 train-test split and one-day-ahead predictions."
    )

    # Download model evaluation results
    st.subheader("Download Evaluation Results")

    col1, col2 = st.columns(2)

    with col1:

        download_csv(
            metrics,
            f"{city_filename}_model_performance.csv",
            "Download Model Performance"
        )

    with col2:

        download_csv(
            predictions,
            f"{city_filename}_test_predictions.csv",
            "Download Test Predictions"
        )


# Display next-day prediction section
def show_temperature_prediction(
    next_date,
    future_predictions,
    city_filename
):

    st.subheader("Next-Day Temperature Prediction")

    # Prediction date hero card
    st.html(
        f"""
        <div class="weather-hero" style="
            text-align:center;
            padding:30px;
        ">

            <div style="font-size:45px;">
                📅
            </div>

            <div class="muted-text">
                Prediction Date
            </div>

            <div style="
                font-size:clamp(26px,3vw,40px);
                font-weight:700;
                color:#F1F5F9;
                margin:12px 0;
            ">
                {next_date.strftime('%d %B %Y')}
            </div>

            <div class="muted-text">
                Day following the last historical observation
            </div>

        </div>
        """
    )

    model_colors = {
        "Persistence Baseline": "#F59E0B",
        "Linear Regression": "#00D9FF",
        "Random Forest": "#34D399"
    }

    columns = st.columns(len(future_predictions))

    for column, (_, row) in zip(
        columns,
        future_predictions.iterrows()
    ):

        with column:

            show_metric_card(
                "🌡️",
                row["Model"],
                format_value(
                    row["Predicted Temperature"],
                    "°C"
                ),
                model_colors.get(
                    row["Model"],
                    "#F1F5F9"
                )
            )

    # Prediction comparison chart
    fig = go.Figure()

    fig.add_trace(
        go.Bar(

            x=future_predictions["Model"],

            y=future_predictions[
                "Predicted Temperature"
            ],

            marker_color=[
                model_colors.get(
                    model,
                    "#00D9FF"
                )
                for model in future_predictions["Model"]
            ],

            text=future_predictions[
                "Predicted Temperature"
            ],

            texttemplate="%{text:.2f}°C",

            textposition="outside",

            cliponaxis=False
        )
    )

    fig = apply_chart_theme(fig)

    fig.update_layout(
        title="Next-Day Temperature Prediction Comparison",
        xaxis_title="Model",
        yaxis_title="Predicted Temperature (°C)",
        height=360
    )

    st.plotly_chart(
        fig,
        theme=None
    )

    st.info(
        "These predictions are for the day immediately "
        "following the final historical observation, "
        "not necessarily tomorrow."
    )

    download_csv(
        future_predictions.assign(time=next_date),
        f"{city_filename}_next_day_prediction.csv",
        "Download Next-Day Prediction"
    )


# Display anomaly detection section
def show_anomaly_detection(historical_data, city_filename):

    st.subheader("Weather Anomaly Detection")

    # Anomaly threshold controls
    with st.container(border=True):

        st.markdown("**Isolation Forest Configuration**")

        contamination = st.slider(
            "Expected Anomaly Proportion (%)",
            min_value=1,
            max_value=10,
            value=2,
            key="ml_contamination"
        )

        st.caption(
            "Controls the expected proportion of "
            "observations classified as statistical outliers."
        )

    contamination = contamination / 100

    try:

        with st.spinner("Detecting weather anomalies..."):

            weather_data, anomalies = run_anomaly_analysis(
                historical_data,
                contamination
            )

    except ValueError as e:

        st.warning(str(e))

        return

    # Anomaly statistics
    total_observations = len(weather_data)

    anomaly_count = len(anomalies)

    normal_count = total_observations - anomaly_count

    anomaly_rate = (
        anomaly_count / total_observations
    ) * 100

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        show_metric_card(
            "📊",
            "Total Observations",
            f"{total_observations:,}",
            "#00D9FF"
        )

    with col2:

        show_metric_card(
            "✅",
            "Normal Observations",
            f"{normal_count:,}",
            "#34D399"
        )

    with col3:

        show_metric_card(
            "⚠️",
            "Detected Anomalies",
            f"{anomaly_count:,}",
            "#FB7185"
        )

    with col4:

        show_metric_card(
            "📈",
            "Anomaly Rate",
            f"{anomaly_rate:.2f}%",
            "#FBBF24"
        )

    # Temperature anomaly visualization
    fig = go.Figure()

    fig.add_trace(
        go.Scatter(

            x=weather_data["time"],

            y=weather_data["temperature_2m_mean"],

            mode="lines",

            name="Daily Mean Temperature",

            line=dict(
                color="#00D9FF",
                width=1.5
            )
        )
    )

    fig.add_trace(
        go.Scatter(

            x=anomalies["time"],

            y=anomalies["temperature_2m_mean"],

            mode="markers",

            name="Detected Anomalies",

            marker=dict(
                color="#FB7185",
                size=8,
                line=dict(
                    color="#FFE4E6",
                    width=1
                )
            ),

            customdata=anomalies[
                ["anomaly_score"]
            ].to_numpy(),

            hovertemplate=(
                "Date: %{x|%d %b %Y}<br>"
                "Temperature: %{y:.2f}°C<br>"
                "Anomaly Score: %{customdata[0]:.4f}"
                "<extra></extra>"
            )
        )
    )

    fig = apply_chart_theme(fig)

    fig.update_layout(
        title="Historical Weather Anomalies",
        xaxis_title="Date",
        yaxis_title="Temperature (°C)",
        hovermode="closest",
        height=420
    )

    fig.update_xaxes(
        rangeslider_visible=True
    )

    st.plotly_chart(
        fig,
        theme=None
    )

    st.caption(
        "Anomalies are detected using seven weather variables. "
        "An observation may have normal temperature but "
        "unusual rainfall, humidity, wind or pressure."
    )

    # Normal versus anomaly distribution
    fig = go.Figure(
        go.Pie(

            labels=[
                "Normal Observations",
                "Anomalies"
            ],

            values=[
                normal_count,
                anomaly_count
            ],

            hole=0.72,

            marker=dict(
                colors=[
                    "#00D9FF",
                    "#FB7185"
                ]
            ),

            textinfo="none"
        )
    )

    fig = apply_chart_theme(fig)

    fig.update_layout(
        title="Observation Distribution",
        height=320,

        annotations=[
            dict(
                text=f"{anomaly_rate:.2f}%",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(
                    size=28,
                    color="#F1F5F9"
                )
            )
        ]
    )

    st.plotly_chart(
        fig,
        theme=None
    )

    # Unusual weather observations
    st.subheader("Most Unusual Weather Observations")

    st.caption(
        "Lower anomaly scores indicate more unusual "
        "observations according to Isolation Forest."
    )

    st.dataframe(
        anomalies[
            [
                "time",
                "temperature_2m_max",
                "temperature_2m_min",
                "temperature_2m_mean",
                "precipitation_sum",
                "wind_speed_10m_max",
                "relative_humidity_2m_mean",
                "surface_pressure_mean",
                "anomaly_score"
            ]
        ],

        hide_index=True
    )

    download_csv(
        anomalies,
        f"{city_filename}_weather_anomalies.csv",
        "Download Detected Anomalies"
    )

    st.info(
        "Detected anomalies are statistical outliers, "
        "not verified extreme weather events."
    )


# Main machine learning dashboard
def show_ml_dashboard(location):

    st.header(
        f"{location['name']}, {location.get('country', '')}"
    )

    historical_data = st.session_state["historical_data"]

    # No historical dataset available
    if historical_data is None or historical_data.empty:

        st.html(
            """
            <div class="glass-card" style="
                text-align:center;
                padding:45px;
            ">

                <div style="font-size:65px;">
                    🧠
                </div>

                <h2>Machine Learning Insights</h2>

                <p class="muted-text">
                    Load historical weather data from the
                    Historical Analytics page to generate
                    temperature predictions and detect
                    unusual weather observations.
                </p>

            </div>
            """
        )

        return

    loaded_start, loaded_end = st.session_state[
        "historical_range"
    ]

    city_filename = (
        location["name"].lower().replace(" ", "_")
    )

    # Historical dataset information
    st.html(
        f"""
        <div class="glass-card" style="
            padding:22px;
            display:flex;
            justify-content:space-between;
            align-items:center;
            flex-wrap:wrap;
            gap:20px;
        ">

            <div>

                <div style="
                    font-size:19px;
                    font-weight:600;
                    color:#F1F5F9;
                ">
                    📂 Historical Dataset
                </div>

                <div class="muted-text"
                     style="margin-top:8px;">
                    {loaded_start} to {loaded_end}
                </div>

            </div>

            <div>

                <div style="
                    font-size:30px;
                    font-weight:700;
                    color:#67E8F9;
                ">
                    {len(historical_data):,}
                </div>

                <div class="muted-text">
                    Daily Observations
                </div>

            </div>

        </div>
        """
    )

    # Run temperature prediction analysis
    prediction_error = None

    try:

        with st.spinner("Training temperature prediction models..."):

            (
                metrics,
                predictions,
                next_date,
                future_predictions
            ) = run_prediction_analysis(historical_data)

    except ValueError as e:

        prediction_error = str(e)

    # Internal navigation tabs
    performance_tab, prediction_tab, anomaly_tab = st.tabs([
        "📊 Model Performance",
        "🌡️ Temperature Prediction",
        "⚠️ Anomaly Detection"
    ])

    # Model performance
    with performance_tab:

        if prediction_error is not None:

            st.warning(prediction_error)

        else:

            show_model_performance(
                metrics,
                predictions,
                city_filename
            )

    # Temperature prediction
    with prediction_tab:

        if prediction_error is not None:

            st.warning(prediction_error)

        else:

            show_temperature_prediction(
                next_date,
                future_predictions,
                city_filename
            )

    # Anomaly detection
    with anomaly_tab:

        show_anomaly_detection(
            historical_data,
            city_filename
        )