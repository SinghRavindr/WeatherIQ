import pandas as pd
import numpy as np

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

from ml.preprocessing import (
    prepare_data,
    create_features,
    split_data,
    FEATURES,
    TARGET
)


# Calculate model evaluation metrics
def evaluate_model(y_actual, y_predicted):

    mae = mean_absolute_error(y_actual, y_predicted)

    rmse = np.sqrt(
        mean_squared_error(y_actual, y_predicted)
    )

    r2 = r2_score(y_actual, y_predicted)

    return {
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2
    }


# Train and evaluate ML models
def train_models(df):

    df = create_features(df)

    if len(df) < 365:
        raise ValueError(
            "At least 365 usable daily records are required."
        )

    X_train, X_test, y_train, y_test = split_data(df)

    models = {
        "Linear Regression": LinearRegression(),

        "Random Forest": RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            min_samples_leaf=3,
            random_state=42,
            n_jobs=-1
        )
    }

    results = []

    predictions = pd.DataFrame({
        "time": df.loc[X_test.index, "time"],
        "Actual": y_test
    }).reset_index(drop=True)

    # Persistence baseline
    baseline_pred = X_test["temp_lag_1"].to_numpy()

    baseline_metrics = evaluate_model(
        y_test, baseline_pred
    )

    results.append({
        "Model": "Persistence Baseline",
        **baseline_metrics
    })

    predictions["Persistence Baseline"] = baseline_pred

    # Train and evaluate models
    for name, model in models.items():

        model.fit(X_train, y_train)

        y_predicted = model.predict(X_test)

        metrics = evaluate_model(
            y_test, y_predicted
        )

        results.append({
            "Model": name,
            **metrics
        })

        predictions[name] = y_predicted

    results_df = pd.DataFrame(results)

    results_df = results_df.sort_values(
        "MAE"
    ).reset_index(drop=True)

    return models, results_df, predictions


# Generate features for the next day
def create_future_features(df):

    df = prepare_data(df)

    if len(df) < 7:
        raise ValueError(
            "At least seven daily records are required."
        )

    recent_data = df.tail(7)

    temperatures = recent_data[TARGET]

    if temperatures.isna().any():
        raise ValueError(
            "The latest seven days contain missing temperatures."
        )

    # Determine prediction date
    next_date = df["time"].iloc[-1] + pd.Timedelta(days=1)

    month = next_date.month
    day_of_year = next_date.day_of_year

    # Create input features for the next day
    future_features = {
        "temp_lag_1": temperatures.iloc[-1],
        "temp_lag_3": temperatures.iloc[-3],
        "temp_lag_7": temperatures.iloc[-7],

        "rolling_mean_7": temperatures.mean(),
        "rolling_std_7": temperatures.std(),

        "month_sin": np.sin(
            2 * np.pi * (month - 1) / 12
        ),

        "month_cos": np.cos(
            2 * np.pi * (month - 1) / 12
        ),

        "day_sin": np.sin(
            2 * np.pi * (day_of_year - 1) / 365.25
        ),

        "day_cos": np.cos(
            2 * np.pi * (day_of_year - 1) / 365.25
        )
    }

    future_features = pd.DataFrame(
        [future_features],
        columns=FEATURES
    )

    return next_date, future_features


# Predict next-day temperature
def predict_next_day(df, models):

    next_date, future_features = create_future_features(df)

    # Prepare complete historical training dataset
    processed_data = create_features(df)

    if len(processed_data) < 365:
        raise ValueError(
            "At least 365 usable daily records are required."
        )

    X = processed_data[FEATURES]
    y = processed_data[TARGET]

    # Include persistence baseline
    results = [{
        "Model": "Persistence Baseline",
        "Predicted Temperature": float(
            future_features["temp_lag_1"].iloc[0]
        )
    }]

    # Retrain models using all available observations
    for name, model in models.items():

        model.fit(X, y)

        prediction = model.predict(future_features)[0]

        results.append({
            "Model": name,
            "Predicted Temperature": float(prediction)
        })

    results_df = pd.DataFrame(results)

    return next_date, results_df


# Testing
if __name__ == "__main__":

    df = pd.read_csv("data/delhi_historical.csv")

    models, results_df, predictions = train_models(df)

    print("\nModel Performance:")
    print(results_df.round(4).to_string(index=False))

    print("\nSample Predictions:")
    print(predictions.head(10).to_string(
        index=False,
        float_format="{:.2f}".format
    ))

    print("\nLowest Test MAE:")
    print(results_df.iloc[0]["Model"])

    # Generate next-day predictions
    next_date, future_predictions = predict_next_day(
        df, models
    )

    print("\nPrediction Date:")
    print(next_date.strftime("%d %B %Y"))

    print("\nNext-Day Temperature Predictions:")
    print(future_predictions.round(2).to_string(index=False))