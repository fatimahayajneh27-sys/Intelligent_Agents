
import openmeteo_requests
import math

# Create Open-Meteo client
openmeteo = openmeteo_requests.Client()

# Get coordinates from the user
try:
    latitude = float(input("Latitude?: "))
    longitude = float(input("Longitude?: "))
except ValueError:
    print("Error: Please enter valid numbers.")
    exit()

# Check if coordinates are finite numbers
if not math.isfinite(latitude) or not math.isfinite(longitude):
    print("Error: Coordinates must be finite numbers.")
    exit()

# Check if coordinates are valid
if latitude < -90 or latitude > 90:
    print("Error: Latitude must be between -90 and 90.")
    exit()

if longitude < -180 or longitude > 180:
    print("Error: Longitude must be between -180 and 180.")
    exit()

# Open-Meteo API URL
url = "https://api.open-meteo.com/v1/forecast"

# Request parameters
params = {
    "latitude": latitude,
    "longitude": longitude,
    "current": [
        "temperature_2m",
        "relative_humidity_2m",
        "cloud_cover",
        "wind_speed_10m"
    ],
    "temperature_unit": "celsius",
    "wind_speed_unit": "kmh"
}

# Get weather data
try:
    responses = openmeteo.weather_api(url, params=params)

    if not responses:
        print("Error: No weather data available for this location.")
        exit()

    response = responses[0]
    current = response.Current()

    if current is None:
        print("Error: Current weather data is not available.")
        exit()

    temperature = current.Variables(0).Value()
    humidity = current.Variables(1).Value()
    cloud = current.Variables(2).Value()
    wind = current.Variables(3).Value()

    print("\nThe current weather for this location is:")
    print(f"- temperature(C): {temperature}")
    print(f"- humidity: {humidity}%")
    print(f"- cloud: {cloud}%")
    print(f"- wind: {wind}km/h")

except Exception as error:
    print("Error: Unable to retrieve weather information.")
    print("Details:", error)
