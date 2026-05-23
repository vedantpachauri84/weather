import argparse
import requests
import json
import os
import sys
import time
from dotenv import load_dotenv
load_dotenv()
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
CACHE_FILE = "cache.json"
CACHE_DURATION_SECONDS = 600 #

def weather_fetch_api(CITY,API_KEY, units="metric"):
    if os.path.exists(CACHE_FILE):

        with open(CACHE_FILE, 'r') as f:
           try:
            cache_data = json.load(f)

            # Check if the city's data is in the cache
            if CITY.lower() in cache_data:
                # --- NEW TIMESTAMP CHECKING LOGIC ---
                city_cache = cache_data[CITY.lower()]
                cached_timestamp = city_cache.get("timestamp", 0)

                # Get the current time as a Unix timestamp
                current_time = time.time()

                # Calculate the age of the cached data
                age_seconds = current_time - cached_timestamp

                # Check if the cache is still valid
                if age_seconds < CACHE_DURATION_SECONDS:
                    print(f"DEBUG: Cache hit for '{CITY}'. Using cached data.")
                    # Return the weather data directly from the cache
                    return city_cache["data"]
                else:
                    print(f"DEBUG: Cache for '{CITY}' is stale. Fetching new data.")
                # --- END NEW LOGIC ---

           except json.JSONDecodeError:
            print("DEBUG: Cache file is empty or corrupted.")

    # If cache doesn't exist, is stale, or city not found, proceed with the API call.


    print(f"DEBUG: Making a new API call for '{CITY}'.")
    request_url = f"{BASE_URL}?q={CITY}&appid={API_KEY}&units={units}"
    try:

         response = requests.get(request_url)
         response.raise_for_status()

         data=response.json()
         weather_info = {
             "city": data["name"],
             "temperature": data["main"]["temp"],
             "humidity": data["main"]["humidity"],
             "description": data["weather"][0]["description"],
         }
         return weather_info


    except requests.exceptions.HTTPError as http_err:
           if http_err.response.status_code == 401:
              print("Error: Invalid API Key. Please check your API_KEY variable.")
              return None
           elif http_err.response.status_code == 404:
              print("Error: City not found. Please check the spelling of the city name.")
              return None
           else:
              print(f"An HTTP error occurred: {http_err}")

              return None
    except requests.exceptions.RequestException as e:

             print(f"An error occurred: {e}")
             print(f"Details: {e}")
             return None





def weather_info(weather_data):
    print()
    print(f"Weather in {weather_data['city']}:")
    print("-" * 20)
    print(f"Temperature: {weather_data['temperature']}c")
    print(f"Humidity: {weather_data['humidity']}%")
    print(f"Conditions: {weather_data['description'].capitalize()}")
    print()
def main():
    parser = argparse.ArgumentParser(description="Get the current weather for a specific city.")
    parser.add_argument("CITY", help="The name of the city to get the weather for.")
    parser.add_argument(
        "--units",
        choices=["metric", "imperial"],
        default="metric",
        help="The units for temperature (metric=Celsius, imperial=Fahrenheit). Default: metric",
    )
    args = parser.parse_args()
    API_KEY = os.getenv("API_KEY")
    if not API_KEY:
        print("Error: OPENWEATHER_API_KEY not found.")
        print("Please create a .env file and add your API key to it.")
        sys.exit(1)

    weather_data = weather_fetch_api(args.CITY, API_KEY, units="metric")
    if weather_data:
       weather_info(weather_data)
if __name__ == "__main__":
    main()