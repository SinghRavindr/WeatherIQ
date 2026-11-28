import requests

from geocoding import get_coordinates
from weather import get_weather
from aqi import get_aqi, classify_aqi
from forecast import get_hourly_forecast, get_daily_forecast
from historical import get_historical_data
from analytics import clean_data, get_statistics, get_monthly_trends, get_yearly_trends


def display_menu():
    print("\nWeather and Air Quality Data Analysis")
    print("1. Get Current Weather")
    print("2. Get Air Quality Index (AQI)")
    print("3. Get Hourly Forecast")
    print("4. Get Daily Forecast")
    print("5. Get Historical Data")
    print("6. Monthly Weather Trends")
    print("7. Yearly Weather Trends")
    print("8. Change Location")
    print("0. Exit")
    print("================================")


def main():
    location = None
    historical_df = None

    while True:
        try:
            if location is None:
                city = input("\nEnter the city name: ").strip()

                if not city:
                    print("City name cannot be empty. Please try again.")
                    continue

                location = get_coordinates(city)

                if location is None:
                    print(f"Could not find coordinates for '{city}'. Please try again.")
                    continue

                lat = location["latitude"]
                lon = location["longitude"]

            print("\nSelected Location:", location["name"],
                  location.get("country", ""))

            display_menu()

            choice = input("Enter your choice: ").strip()

            if choice == "1":
                weather_data = get_weather(lat, lon)

                print("\nCurrent Weather Data:")
                print(f"Temperature: {weather_data['temperature_2m']} °C")
                print(f"Humidity: {weather_data['relative_humidity_2m']} %")
                print(f"Feels Like: {weather_data['apparent_temperature']} °C")
                print(f"Wind Speed: {weather_data['wind_speed_10m']} km/h")

            elif choice == "2":
                data = get_aqi(lat, lon)

                print("\nAir Quality Index (AQI) Data:")

                if data is None:
                    print("No air quality data available.")

                else:
                    print(f"US AQI: {data.get('us_aqi', 'No data')}")
                    print(f"AQI Category: {classify_aqi(data.get('us_aqi'))}")
                    print(f"PM2.5: {data.get('pm2_5', 'No data')} µg/m³")
                    print(f"PM10: {data.get('pm10', 'No data')} µg/m³")

            elif choice == "3":
                print("\nHourly Forecast Data:")
                print(get_hourly_forecast(lat, lon).to_string(index=False))

            elif choice == "4":
                print("\nDaily Forecast Data:")
                print(get_daily_forecast(lat, lon).to_string(index=False))

            elif choice in ["5", "6", "7"]:

                if historical_df is None:
                    print("\nFetching historical data...")

                    historical_df = get_historical_data(
                        lat, lon, "2020-01-01", "2025-12-31"
                    )

                    historical_df = clean_data(historical_df)

                if choice == "5":
                    stats = get_statistics(historical_df)

                    print("\nHistorical Weather Statistics:")

                    for key, value in stats.items():
                        print(f"{key}: {value:.2f}")

                elif choice == "6":
                    monthly_trends = get_monthly_trends(historical_df)

                    print("\nMonthly Weather Trends:")
                    print(monthly_trends.to_string(index=False))

                else:
                    yearly_trends = get_yearly_trends(historical_df)

                    print("\nYearly Weather Trends:")
                    print(yearly_trends.to_string(index=False))

            elif choice == "8":
                location = None
                historical_df = None

            elif choice == "0":
                print("Exiting the program. Goodbye!")
                break

            else:
                print("Invalid choice. Please try again.")

        except requests.exceptions.Timeout:
            print("Request timed out. Please check your internet connection and try again.")

        except requests.exceptions.HTTPError as e:
            print(f"HTTP error occurred: {e.response.status_code} - {e.response.reason}")

        except requests.exceptions.ConnectionError as e:
            print(f"Connection error occurred: {e}. Please check your internet connection.")

        except requests.exceptions.RequestException as e:
            print(f"An error occurred while making the request: {e}")


if __name__ == "__main__":
    main()