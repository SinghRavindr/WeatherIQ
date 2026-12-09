import streamlit as st
import plotly.graph_objects as go

from ml.prediction import train_models, predict_next_day
from ml.anomaly import detect_anomalies

from utils.charts import create_bar_chart
from utils.exports import download_csv


# Cache temperature prediction results independently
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


# Cache anomaly detection results independently
@st.cache_data(show_spinner=False, max_entries=32)
def run_anomaly_analysis(historical_data, contamination):

    weather_data, anomalies = detect_anomalies(
        historical_data, contamination
    )

    return weather_data, anomalies


# Display machine learning dashboard
def show_ml_dashboard(location):

    st.header(
        f"{location['name']}, {location.get('country', '')}"
    )

    st.subheader("Machine Learning and Predictive Analytics")

    historical_data = st.session_state["historical_data"]

    if historical_data is None or historical_data.empty:

        st.info(
            "Load historical weather data from the "
            "Historical Analytics tab first."
        )

        return

    loaded_start, loaded_end = st.session_state[
        "historical_range"
    ]

    city_filename = location["name"].lower().replace(" ", "_")

    st.caption(
        f"Historical dataset: {loaded_start} to {loaded_end}"
    )

    st.caption(
        f"Available observations: {len(historical_data)}"
    )

    # Temperature prediction analysis
    try:

        with st.spinner("Training temperature prediction models..."):

            (
                metrics,
                predictions,
                next_date,
                future_predictions
            ) = run_prediction_analysis(historical_data)

    except ValueError as e:

        st.warning(str(e))
        return

    # Model performance
    st.subheader("Model Performance Evaluation")

    best_model = metrics.iloc[0]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Lowest-MAE Model",
        best_model["Model"]
    )

    col2.metric(
        "MAE",
        f"{best_model['MAE']:.3f} °C"
    )

    col3.metric(
        "RMSE",
        f"{best_model['RMSE']:.3f} °C"
    )

    col4.metric(
        "R² Score",
        f"{best_model['R2']:.4f}"
    )

    st.dataframe(
        metrics.round(4),
        hide_index=True
    )

    # Compare against persistence baseline
    baseline_mae = metrics.loc[
        metrics["Model"] == "Persistence Baseline",
        "MAE"
    ].iloc[0]

    if best_model["Model"] == "Persistence Baseline":

        st.info(
            "Neither machine learning model achieved "
            "a lower test MAE than the persistence baseline."
        )

    elif baseline_mae > 0:

        improvement = (
            (baseline_mae - best_model["MAE"])
            / baseline_mae
        ) * 100

        st.success(
            f"{best_model['Model']} achieved "
            f"{improvement:.2f}% lower test MAE "
            "than the persistence baseline."
        )

    # Evaluation charts
    col1, col2 = st.columns(2)

    with col1:

        fig = create_bar_chart(
            metrics,
            "Model",
            "MAE",
            "Mean Absolute Error Comparison",
            "MAE (°C)",
            "#3b82f6"
        )

        st.plotly_chart(fig)

    with col2:

        fig = create_bar_chart(
            metrics,
            "Model",
            "RMSE",
            "Root Mean Squared Error Comparison",
            "RMSE (°C)",
            "#10b981"
        )

        st.plotly_chart(fig)

    # Actual versus predicted temperature
    st.subheader("Actual vs Predicted Temperature")

    fig = go.Figure()

    series = [
        ("Actual", "#94a3b8"),
        ("Persistence Baseline", "#f59e0b"),
        ("Linear Regression", "#3b82f6"),
        ("Random Forest", "#10b981")
    ]

    for column, color in series:

        fig.add_trace(
            go.Scatter(
                x=predictions["time"],
                y=predictions[column],
                mode="lines",
                name=column,
                line=dict(color=color)
            )
        )

    fig.update_layout(
        title="Historical Test Set Predictions",
        xaxis_title="Date",
        yaxis_title="Temperature (°C)",
        hovermode="x unified"
    )

    fig.update_xaxes(rangeslider_visible=True)

    st.plotly_chart(fig)

    st.caption(
        "Models are evaluated using a chronological "
        "80:20 train-test split and one-day-ahead predictions."
    )

    # Next-day temperature predictions
    st.subheader("Next-Day Temperature Prediction")

    st.write(
        f"Prediction Date: {next_date.strftime('%d %B %Y')}"
    )

    cols = st.columns(len(future_predictions))

    for i, (_, row) in enumerate(
        future_predictions.iterrows()
    ):

        cols[i].metric(
            row["Model"],
            f"{row['Predicted Temperature']:.2f} °C"
        )

    st.info(
        "These predictions are for the day immediately "
        "following the last historical observation, "
        "not necessarily tomorrow."
    )

    # Download prediction results
    st.subheader("Download Prediction Results")

    col1, col2, col3 = st.columns(3)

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

    with col3:

        download_csv(
            future_predictions.assign(time=next_date),
            f"{city_filename}_next_day_prediction.csv",
            "Download Next-Day Prediction"
        )

    st.divider()

    # Anomaly detection
    st.subheader("Weather Anomaly Detection")

    contamination = st.slider(
        "Anomaly Detection Threshold (%)",
        min_value=1,
        max_value=10,
        value=2,
        key="ml_contamination"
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

    total_observations = len(weather_data)
    anomaly_count = len(anomalies)

    anomaly_rate = (
        anomaly_count / total_observations
    ) * 100

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Observations",
        total_observations
    )

    col2.metric(
        "Detected Anomalies",
        anomaly_count
    )

    col3.metric(
        "Anomaly Rate",
        f"{anomaly_rate:.2f}%"
    )

    # Anomaly visualization
    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=weather_data["time"],
            y=weather_data["temperature_2m_mean"],
            mode="lines",
            name="Daily Mean Temperature",
            line=dict(color="#3b82f6")
        )
    )

    fig.add_trace(
        go.Scatter(
            x=anomalies["time"],
            y=anomalies["temperature_2m_mean"],
            mode="markers",
            name="Detected Anomalies",
            marker=dict(
                color="#ef4444",
                size=8
            )
        )
    )

    fig.update_layout(
        title="Weather Anomaly Visualization",
        xaxis_title="Date",
        yaxis_title="Temperature (°C)",
        hovermode="closest"
    )

    fig.update_xaxes(rangeslider_visible=True)

    st.plotly_chart(fig)

    st.caption(
        "Anomalies are detected using seven weather variables. "
        "A marked observation may have normal temperature "
        "but unusual rainfall, humidity, wind or pressure. "
        "These are statistical outliers, not verified "
        "extreme weather events."
    )

    # Display anomaly records
    st.subheader("Most Unusual Weather Observations")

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

    # Download anomaly results
    download_csv(
        anomalies,
        f"{city_filename}_weather_anomalies.csv",
        "Download Detected Anomalies"
    )