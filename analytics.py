# load data, convert to pandas dataframe, data cleaning, pandas into numpy , missing values, dict values print , test implementation 

import pandas as pd 
import numpy as np 

def load_data(file_path):
    df = pd.read_csv(file_path)

    df["time"] = pd.to_datetime(df["time"])

    return df 

def clean_data(df):
    df = df.drop_duplicates(subset=["time"])

    df = df.sort_values("time")

    df = df.reset_index(drop = True)

    return df 

def get_statistics(df):
    temperature = df["temperature_2m_mean"].to_numpy()

    stats = {
        "average_temperature": np.nanmean(temperature),
        "maximum_temperature": df["temperature_2m_max"].max(),
        "minimum_temperature": df["temperature_2m_min"].min(),
        "temperature_std": np.nanstd(temperature),
        "average_humidity": df["relative_humidity_2m_mean"].mean(),
        "total_rainfall": df["precipitation_sum"].sum(),
        "average_daily_max_wind_speed": df["wind_speed_10m_max"].mean()
    }

    return stats



def get_monthly_trends(df):
    df = df.copy()

    df["month"] = df["time"].dt.month

    monthly = df.groupby("month").agg(
        average_temperature=("temperature_2m_mean", "mean"),
        maximum_temperature=("temperature_2m_max", "max"),
        minimum_temperature=("temperature_2m_min", "min"),
        average_humidity=("relative_humidity_2m_mean", "mean"),
        average_daily_rainfall=("precipitation_sum", "mean")
    ).reset_index()

    return monthly


def get_yearly_trends(df):
    df = df.copy()

    df["year"] = df["time"].dt.year

    yearly = df.groupby("year").agg(
        average_temperature=("temperature_2m_mean", "mean"),
        maximum_temperature=("temperature_2m_max", "max"),
        minimum_temperature=("temperature_2m_min", "min"),
        total_rainfall=("precipitation_sum", "sum"),
        average_humidity=("relative_humidity_2m_mean", "mean")
    ).reset_index()

    return yearly



if __name__ == "__main__":
    df = load_data("data/delhi_historical.csv")

    print("Original Dataset Shape:", df.shape)

    print("\nMissing Values:")
    print(df.isnull().sum())

    df = clean_data(df)

    print("\nCleaned Dataset Shape:", df.shape)

    stats = get_statistics(df)

    print("\nWeather Statistics:")

    for key,value in stats.items():
        print(f"{key}: {value:.2f}")

    monthly = get_monthly_trends(df)
    yearly = get_yearly_trends(df)

    print("\nMonthly Weather Trends:")
    print(monthly)

    print("\nYearly Weather Trends:")
    print(yearly)

    monthly.to_csv("data/monthly_trends.csv", index=False)
    yearly.to_csv("data/yearly_trends.csv", index=False)