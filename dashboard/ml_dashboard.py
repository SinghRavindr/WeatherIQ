import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from ml.prediction import train_models, predict_next_day
from ml.anomaly import detect_anomalies

from dashboard.historical_analytics import load_historical_period

from utils.formatting import (
    format_value, get_city_filename, get_location_name
)
from utils.components import (
    horizontal_card, card_grid, empty_state,
    summary_item, summary_panel, render, safe
)
from utils.charts import create_bar_chart, apply_chart_theme
from utils.exports import download_csv


# Independent prediction cache
@st.cache_data(show_spinner=False, max_entries=16)
def run_prediction_analysis(data):
    models, metrics, predictions = train_models(data)
    next_date, future_predictions = predict_next_day(data, models)

    return metrics, predictions, next_date, future_predictions


# Independent anomaly detection cache
@st.cache_data(show_spinner=False, max_entries=32)
def run_anomaly_analysis(data, contamination):
    return detect_anomalies(data, contamination)


# Compact ML statistic cards
def show_ml_cards(metrics, columns=3):
    cards = [
        horizontal_card(icon, label, value)
        for icon, label, value in metrics
    ]

    render(f"""
        <div class="ml-statistics">
            {card_grid(cards, columns)}
        </div>
    """)


# Best-performing model
def show_best_model(metrics):
    best = metrics.loc[metrics["MAE"].idxmin()]

    baseline_mae = metrics.loc[
        metrics["Model"] == "Persistence Baseline", "MAE"
    ].iloc[0]

    if best["Model"] == "Persistence Baseline":
        message = "Neither ML model achieved a lower test MAE."
        status = "neutral"

    elif baseline_mae > 0:
        improvement = (
            (baseline_mae - best["MAE"]) / baseline_mae
        ) * 100

        message = f"{improvement:.2f}% lower MAE than baseline"
        status = "positive"

    else:
        message = "Percentage improvement unavailable."
        status = "neutral"

    render(f"""
        <div class="glass-card ml-best-model">
            <div>
                <div class="metric-label">Lowest-MAE Model</div>
                <div class="ml-model-name">{safe(best["Model"])}</div>
            </div>
            <div class="ml-performance-{status}">
                {safe(message)}
            </div>
        </div>
    """)

    show_ml_cards([
        ("📏", "Mean Absolute Error",
         format_value(best["MAE"], "°C", 3)),

        ("📊", "Root Mean Squared Error",
         format_value(best["RMSE"], "°C", 3)),

        ("🎯", "R² Score",
         format_value(best["R2"], decimals=4))
    ])


# Reusable model error comparison chart
def show_error_chart(metrics, field, title, color):
    fig = create_bar_chart(
        metrics, "Model", field,
        title, f"{field} (°C)", color
    )

    fig.update_traces(
        text=metrics[field],
        texttemplate="%{text:.3f}",
        textposition="outside",
        cliponaxis=False
    )

    fig.update_layout(height=330)

    st.plotly_chart(fig, theme=None)


# Actual versus predicted temperature chart
def show_prediction_chart(predictions):
    fig = go.Figure()

    series = [
        ("Actual", "#00D9FF", "solid"),
        ("Persistence Baseline", "#F59E0B", "dot"),
        ("Linear Regression", "#8B7CFF", "dash"),
        ("Random Forest", "#34D399", "dash")
    ]

    for field, color, dash in series:
        fig.add_trace(go.Scatter(
            x=predictions["time"],
            y=predictions[field],
            mode="lines",
            name=field,
            line=dict(color=color, width=2, dash=dash)
        ))

    apply_chart_theme(fig)

    fig.update_layout(
        title="Actual vs Predicted Temperature",
        xaxis_title="Date",
        yaxis_title="Temperature (°C)",
        hovermode="x unified",
        height=410
    )

    fig.update_xaxes(rangeslider_visible=True)

    st.plotly_chart(fig, theme=None)


# Model performance dashboard
def show_model_performance(metrics, predictions, filename):
    show_best_model(metrics)

    st.caption(
        "Lower MAE and RMSE indicate smaller prediction errors. "
        "Higher R² indicates better predictive performance "
        "relative to the mean-value reference."
    )

    show_prediction_chart(predictions)

    st.caption(
        "Chronological 80:20 train-test split. "
        "Models are evaluated on one-day-ahead predictions."
    )

    st.subheader("Model Comparison")

    st.dataframe(metrics.round(4), hide_index=True)

    col1, col2 = st.columns(2)

    with col1:
        show_error_chart(
            metrics, "MAE",
            "Mean Absolute Error Comparison", "#00D9FF"
        )

    with col2:
        show_error_chart(
            metrics, "RMSE",
            "Root Mean Squared Error Comparison", "#8B7CFF"
        )

    # Export evaluation results
    col1, col2 = st.columns(2)

    with col1:
        download_csv(
            metrics,
            f"{filename}_model_performance.csv",
            "Download Model Performance"
        )

    with col2:
        download_csv(
            predictions,
            f"{filename}_test_predictions.csv",
            "Download Test Predictions"
        )


# Next-day temperature prediction dashboard
def show_temperature_prediction(next_date, predictions, filename):
    st.subheader("Next-Day Temperature Prediction")

    render(horizontal_card(
        "📅",
        "Prediction Date",
        next_date.strftime("%d %B %Y"),
        "Day following the last historical observation"
    ))

    icons = {
        "Persistence Baseline": "📏",
        "Linear Regression": "📈",
        "Random Forest": "🌳"
    }

    colors = {
        "Persistence Baseline": "#F59E0B",
        "Linear Regression": "#00D9FF",
        "Random Forest": "#34D399"
    }

    cards = [
        horizontal_card(
            icons.get(row["Model"], "🌡️"),
            row["Model"],
            format_value(row["Predicted Temperature"], "°C", 2),
            "Predicted daily mean"
        )
        for _, row in predictions.iterrows()
    ]

    render(card_grid(cards, columns=3))

    # Model prediction comparison
    fig = go.Figure(go.Bar(
        x=predictions["Model"],
        y=predictions["Predicted Temperature"],
        marker_color=[
            colors.get(model, "#00D9FF")
            for model in predictions["Model"]
        ],
        text=predictions["Predicted Temperature"],
        texttemplate="%{text:.2f}°C",
        textposition="outside",
        cliponaxis=False
    ))

    apply_chart_theme(fig)

    fig.update_layout(
        title="Temperature Prediction Comparison",
        xaxis_title="Model",
        yaxis_title="Predicted Temperature (°C)",
        height=350
    )

    st.plotly_chart(fig, theme=None)

    st.info(
        "The prediction is for the day immediately following "
        "the final historical observation, not necessarily tomorrow."
    )

    download_csv(
        predictions.assign(time=next_date),
        f"{filename}_next_day_prediction.csv",
        "Download Next-Day Prediction"
    )


# Historical anomaly visualization
def show_anomaly_chart(data, anomalies):
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=data["time"],
        y=data["temperature_2m_mean"],
        mode="lines",
        name="Daily Mean Temperature",
        line=dict(color="#00D9FF", width=1.5)
    ))

    fig.add_trace(go.Scatter(
        x=anomalies["time"],
        y=anomalies["temperature_2m_mean"],
        mode="markers",
        name="Detected Anomalies",
        marker=dict(
            color="#FB7185",
            size=8,
            line=dict(color="#FFE4E6", width=1)
        ),
        customdata=anomalies[["anomaly_score"]].to_numpy(),
        hovertemplate=(
            "Date: %{x|%d %b %Y}<br>"
            "Temperature: %{y:.2f}°C<br>"
            "Anomaly Score: %{customdata[0]:.4f}"
            "<extra></extra>"
        )
    ))

    apply_chart_theme(fig)

    fig.update_layout(
        title="Historical Weather Anomalies",
        xaxis_title="Date",
        yaxis_title="Temperature (°C)",
        hovermode="closest",
        height=400
    )

    fig.update_xaxes(rangeslider_visible=True)

    st.plotly_chart(fig, theme=None)


# Anomaly distribution chart
def show_anomaly_distribution(normal, anomalies, rate):
    fig = go.Figure(go.Pie(
        labels=["Normal Observations", "Anomalies"],
        values=[normal, anomalies],
        hole=0.72,
        marker=dict(colors=["#00D9FF", "#FB7185"]),
        textinfo="none"
    ))

    apply_chart_theme(fig)

    fig.update_layout(
        title="Observation Distribution",
        height=320,
        annotations=[
            dict(
                text=f"{rate:.2f}%",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(size=27, color="#F1F5F9")
            )
        ]
    )

    st.plotly_chart(fig, theme=None)


# Anomaly detection dashboard
def show_anomaly_detection(historical_data, filename):
    with st.container(border=True):
        contamination = st.slider(
            "Expected Anomaly Proportion (%)",
            min_value=1,
            max_value=10,
            value=2,
            key="ml_contamination"
        )

        st.caption(
            "Controls the expected proportion of observations "
            "classified as statistical outliers."
        )

    try:
        with st.spinner("Detecting weather anomalies..."):
            data, anomalies = run_anomaly_analysis(
                historical_data, contamination / 100
            )

    except ValueError as e:
        st.warning(str(e))
        return

    total = len(data)
    count = len(anomalies)
    normal = total - count

    if total == 0:
        st.warning("No complete observations available.")
        return

    rate = count / total * 100

    # Compact anomaly statistics
    show_ml_cards([
        ("📊", "Total Observations", f"{total:,}"),
        ("✅", "Normal Observations", f"{normal:,}"),
        ("⚠️", "Detected Anomalies", f"{count:,}"),
        ("📈", "Anomaly Rate", f"{rate:.2f}%")
    ], columns=4)

    show_anomaly_chart(data, anomalies)

    st.caption(
        "Isolation Forest detects anomalies using seven weather "
        "variables, not temperature alone."
    )

    chart_col, info_col = st.columns([1, 1])

    with chart_col:
        show_anomaly_distribution(normal, count, rate)

    with info_col:
        render(empty_state(
            "🧠",
            "Isolation Forest",
            "Identifies unusual combinations of temperature, "
            "precipitation, humidity, wind speed and pressure."
        ))

        st.caption(
            "Lower anomaly scores indicate more unusual observations."
        )

    st.subheader("Most Unusual Weather Observations")

    columns = [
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

    st.dataframe(anomalies[columns], hide_index=True)

    download_csv(
        anomalies,
        f"{filename}_weather_anomalies.csv",
        "Download Detected Anomalies"
    )

    st.info(
        "Detected anomalies are statistical outliers, "
        "not verified extreme weather events."
    )


# Main ML Insights dashboard
def show_ml_dashboard(location):
    st.header(get_location_name(location))

    # Independent historical data selection
    selected_range = load_historical_period(location)

    historical_data = st.session_state.get("historical_data")

    if historical_data is None or historical_data.empty:
        render(empty_state(
            "🧠",
            "Machine Learning Insights",
            "Select a historical period and load weather data "
            "to evaluate prediction models and detect anomalies."
        ))
        return

    loaded_range = st.session_state["historical_range"]
    start, end = loaded_range

    st.caption(
        f"Loaded dataset: {start} to {end}"
        f" | {len(historical_data):,} daily observations"
    )

    if selected_range != loaded_range:
        st.info(
            "Click Load Historical Data to apply the selected range."
        )

    filename = get_city_filename(location["name"])

    # Execute only the selected ML section
    section = st.radio(
        "ML Analysis",
        [
            "Model Performance",
            "Temperature Prediction",
            "Anomaly Detection"
        ],
        horizontal=True,
        label_visibility="collapsed",
        key="ml_section"
    )

    # Anomaly detection runs independently
    if section == "Anomaly Detection":
        show_anomaly_detection(historical_data, filename)
        return

    # Regression analysis runs only when required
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

    if section == "Model Performance":
        show_model_performance(
            metrics, predictions, filename
        )

    elif section == "Temperature Prediction":
        show_temperature_prediction(
            next_date, future_predictions, filename
        )