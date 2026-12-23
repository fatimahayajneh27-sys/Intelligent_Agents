import openmeteo_requests
import requests
import re


# Create Open-Meteo client
openmeteo = openmeteo_requests.Client()


# Get weather information for a location
def get_weather(location):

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
    geocoding_response = requests.get(
        geocoding_url,
        params=geocoding_params,
        timeout=10
    )

    geocoding_response.raise_for_status()
    location_data = geocoding_response.json()

    if not location_data.get("results"):
        print("Error: Location not found.")
        return

    place = location_data["results"][0]

    latitude = float(place["latitude"])
    longitude = float(place["longitude"])
    place_name = place["name"]

    # Weather API URL
    url = "https://api.open-meteo.com/v1/forecast"

    # Weather parameters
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
    responses = openmeteo.weather_api(url, params=params)

    if not responses:
        print("Error: No weather data available.")
        return

    response = responses[0]
    current = response.Current()

    if current is None:
        print("Error: Current weather data is not available.")
        return

    temperature = current.Variables(0).Value()
    humidity = current.Variables(1).Value()
    cloud = current.Variables(2).Value()
    wind = current.Variables(3).Value()

    # Describe cloud conditions
    if cloud < 10:
        cloud_description = "there are no clouds in the sky"
    elif cloud < 50:
        cloud_description = "there are a few clouds in the sky"
    else:
        cloud_description = "there are a lot of clouds in the sky"

    # Display weather information
    print(
        f"The current weather in {place_name} is "
        f"a temperature of {temperature} degrees (C), "
        f"a humidity of {humidity}%, "
        f"{cloud_description} and "
        f"a wind of {wind}km/h."
    )


# Chatbot loop
while True:

    question = input("Ask?: ").strip()

    # Exit the chatbot
    if question.lower() in ["exit", "quit", "bye"]:
        print("Goodbye!")
        break

    # Check if the question is related to weather
    if not any(word in question.lower() for word in [
        "weather", "temperature", "wind", "humidity", "cloud"
    ]):
        print("Sorry, I can only answer weather-related questions.")
        continue

    # Extract location from the question
    match = re.search(r"\bin\s+(.+?)(?:[?.!,]|$)", question, re.IGNORECASE)

    if not match:
        print("Error: Please mention a location in your question.")
        continue

    location = match.group(1).strip()

    if not location:
        print("Error: Please provide a valid location.")
        continue

    # Get weather information
    try:
        get_weather(location)

    except requests.exceptions.RequestException as error:
        print("Error: Unable to retrieve information.")
        print("Details:", error)

    except (ValueError, KeyError, TypeError, IndexError) as error:
        print("Error: Invalid data received.")
        print("Details:", error)

    except Exception as error:
        print("Error: Unable to retrieve weather information.")
        print("Details:", error)
