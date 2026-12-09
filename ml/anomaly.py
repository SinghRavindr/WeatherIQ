import pandas as pd

from sklearn.ensemble import IsolationForest

from ml.preprocessing import prepare_data


# Features used for anomaly detection
ANOMALY_FEATURES = [
    "temperature_2m_max",
    "temperature_2m_min",
    "temperature_2m_mean",
    "precipitation_sum",
    "wind_speed_10m_max",
    "relative_humidity_2m_mean",
    "surface_pressure_mean"
]


# Detect unusual weather observations
def detect_anomalies(df, contamination=0.02):

    if not 0 < contamination <= 0.5:
        raise ValueError(
            "Contamination must be between 0 and 0.5."
        )

    df = prepare_data(df)

    # Convert weather features into numerical values
    for column in ANOMALY_FEATURES:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # Remove incomplete observations
    df = df.dropna(subset=ANOMALY_FEATURES)
    df = df.reset_index(drop=True)

    if len(df) < 365:
        raise ValueError(
            "At least 365 complete daily records are required."
        )

    X = df[ANOMALY_FEATURES]

    # Initialize Isolation Forest
    model = IsolationForest(
        n_estimators=100,
        contamination=contamination,
        random_state=42,
        n_jobs=-1
    )

    # Train model and classify observations
    df["anomaly_label"] = model.fit_predict(X)

    # Calculate anomaly scores
    df["anomaly_score"] = model.decision_function(X)

    # Convert numerical labels into readable categories
    df["status"] = df["anomaly_label"].map({
        1: "Normal",
        -1: "Anomaly"
    })

    # Extract anomalous observations
    anomalies = df[df["anomaly_label"] == -1].copy()

    # Rank anomalies by their scores
    anomalies = anomalies.sort_values(
        "anomaly_score"
    ).reset_index(drop=True)

    return df, anomalies


# Testing
if __name__ == "__main__":

    df = pd.read_csv("data/delhi_historical.csv")

    weather_data, anomalies = detect_anomalies(df)

    print("\nTotal observations:", len(weather_data))

    print(
        "Normal observations:",
        len(weather_data) - len(anomalies)
    )

    print("Anomalous observations:", len(anomalies))

    print(
        "Anomaly percentage:",
        round(len(anomalies) / len(weather_data) * 100, 2),
        "%"
    )

    print("\nTop 10 unusual weather observations:")

    print(
        anomalies[
            ["time"] + ANOMALY_FEATURES + ["anomaly_score"]
        ].head(10).to_string(
            index=False,
            float_format="{:.2f}".format
        )
    )