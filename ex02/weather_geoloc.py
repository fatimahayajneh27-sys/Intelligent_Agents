
import openmeteo_requests
import requests
import math


# Get location name from the user
location = input("Location?: ").strip()

if not location:
    print("Error: Please enter a location name.")
    exit()


# Geocoding API URL
geocoding_url = "https://geocoding-api.open-meteo.com/v1/search"

# Geocoding parameters
geocoding_params = {
    "name": location,
    "count": 1,
    "language": "en",
    "format": "json"
}


# Get location coordinates
try:
    geocoding_response = requests.get(
        geocoding_url,
        params=geocoding_params,
        timeout=10
    )

    geocoding_response.raise_for_status()
    location_data = geocoding_response.json()

    if not location_data.get("results"):
        print("Error: Location not found.")
        exit()

    place = location_data["results"][0]

    latitude = float(place["latitude"])
    longitude = float(place["longitude"])
    place_name = place["name"]

except requests.exceptions.RequestException as error:
    print("Error: Unable to retrieve location information.")
    print("Details:", error)
    exit()

except (ValueError, KeyError, TypeError) as error:
    print("Error: Invalid location data.")
    print("Details:", error)
    exit()


# Check if coordinates are finite numbers
if not math.isfinite(latitude) or not math.isfinite(longitude):
    print("Error: Coordinates must be finite numbers.")
    exit()


# Check if coordinates are valid
if latitude < -90 or latitude > 90:
    print("Error: Invalid latitude.")
    exit()

if longitude < -180 or longitude > 180:
    print("Error: Invalid longitude.")
    exit()


# Create Open-Meteo client
openmeteo = openmeteo_requests.Client()


# Weather API URL
url = "https://api.open-meteo.com/v1/forecast"

# Weather request parameters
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

    print(f"\nThe current weather in {place_name} is:")
    print(f"- temperature(C): {temperature}")
    print(f"- humidity: {humidity}%")
    print(f"- cloud: {cloud}%")
    print(f"- wind: {wind}km/h")

except Exception as error:
    print("Error: Unable to retrieve weather information.")
    print("Details:", error)
