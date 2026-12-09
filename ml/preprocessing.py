import pandas as pd
import numpy as np


# Define input features
FEATURES = [
    "temp_lag_1",
    "temp_lag_3",
    "temp_lag_7",
    "rolling_mean_7",
    "rolling_std_7",
    "month_sin",
    "month_cos",
    "day_sin",
    "day_cos"
]

TARGET = "temperature_2m_mean"


# Prepare historical weather data
def prepare_data(df):

    df = df.copy()

    # Convert time column into datetime
    df["time"] = pd.to_datetime(df["time"])

    # Remove duplicate dates and sort
    df = df.drop_duplicates(subset=["time"])
    df = df.sort_values("time")

    # Convert temperature into numeric values
    df[TARGET] = pd.to_numeric(
        df[TARGET], errors="coerce"
    )

    # Ensure one row per calendar day
    df = df.set_index("time")
    df = df.asfreq("D")
    df = df.reset_index()

    return df


# Create machine learning features
def create_features(df):

    df = prepare_data(df)

    # Lag features
    df["temp_lag_1"] = df[TARGET].shift(1)
    df["temp_lag_3"] = df[TARGET].shift(3)
    df["temp_lag_7"] = df[TARGET].shift(7)

    # Rolling statistics
    df["rolling_mean_7"] = (
        df[TARGET].shift(1).rolling(window=7).mean()
    )

    df["rolling_std_7"] = (
        df[TARGET].shift(1).rolling(window=7).std()
    )

    # Calendar features
    month = df["time"].dt.month
    day_of_year = df["time"].dt.day_of_year

    # Cyclical encoding
    df["month_sin"] = np.sin(2 * np.pi * (month - 1) / 12)
    df["month_cos"] = np.cos(2 * np.pi * (month - 1) / 12)

    df["day_sin"] = np.sin(2 * np.pi * (day_of_year - 1) / 365.25)
    df["day_cos"] = np.cos(2 * np.pi * (day_of_year - 1) / 365.25)

    # Remove rows with unavailable features or target
    df = df.dropna(subset=FEATURES + [TARGET])
    df = df.reset_index(drop=True)

    return df


# Chronological train-test split
def split_data(df, test_size=0.2):

    if not 0 < test_size < 1:
        raise ValueError("test_size must be between 0 and 1.")

    split_index = int(len(df) * (1 - test_size))

    if split_index == 0 or split_index == len(df):
        raise ValueError("Insufficient data for train-test splitting.")

    train_data = df.iloc[:split_index]
    test_data = df.iloc[split_index:]

    X_train = train_data[FEATURES]
    y_train = train_data[TARGET]

    X_test = test_data[FEATURES]
    y_test = test_data[TARGET]

    return X_train, X_test, y_train, y_test


# Testing
if __name__ == "__main__":

    df = pd.read_csv("data/delhi_historical.csv")

    print("Original dataset shape:", df.shape)

    df = create_features(df)

    print("\nProcessed dataset shape:", df.shape)

    print("\nGenerated features:")
    print(df[["time"] + FEATURES + [TARGET]].head())

    X_train, X_test, y_train, y_test = split_data(df)

    print("\nTraining data:", X_train.shape)
    print("Testing data:", X_test.shape)

    print("\nTraining period:")
    print(df.iloc[:len(X_train)]["time"].min())
    print(df.iloc[:len(X_train)]["time"].max())

    print("\nTesting period:")
    print(df.iloc[len(X_train):]["time"].min())
    print(df.iloc[len(X_train):]["time"].max())