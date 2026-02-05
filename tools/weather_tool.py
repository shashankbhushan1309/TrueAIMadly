from agno.tools import Toolkit
import requests
import os
from utils.cache import cached
import time

class WeatherTool(Toolkit):
    def __init__(self):
        super().__init__(name="weather_fetch")
        self.register(self.run)

    def _fetch_single_location(self, location: str):
        """Fetch weather for a single location."""
        key = os.getenv("WEATHERAPI_API_KEY") or os.getenv("WEATHER_API_KEY")
        if not key:
            return {"error": "Missing WeatherAPI key. Please set WEATHERAPI_API_KEY in .env"}
        
        # Use location as-is - if user specified "city, country" use that
        # Otherwise API will auto-detect based on the city name
        
        url = f"http://api.weatherapi.com/v1/current.json?key={key}&q={location}"
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                res = requests.get(url, timeout=10)
                res.raise_for_status()
                data = res.json()
                return {
                    "city": data["location"]["name"],
                    "country": data["location"]["country"],
                    "temp": data["current"]["temp_c"],
                    "description": data["current"]["condition"]["text"]
                }
            except Exception as e:
                print(f"[WeatherTool] Attempt {attempt+1} failed: {e}")
                if attempt == max_retries - 1:
                    return {"location": location, "error": str(e)}
                time.sleep(1)
        return {}

    @cached(ttl_seconds=3600)
    def run(self, city: str):
        """
        Fetch weather for one or multiple locations.
        Supports:
        - Single city: "Delhi" (defaults to India)
        - City with country: "London, UK"
        - Multiple cities: "Delhi, Mumbai, Chennai" or "Delhi; Mumbai; Chennai"
        """
        # Check if input contains multiple locations (semicolon or multiple commas with spaces)
        # Use semicolon as primary separator for multiple locations
        if ";" in city:
            locations = [loc.strip() for loc in city.split(";")]
        else:
            # Check if it's "City, Country" format or multiple cities
            parts = [p.strip() for p in city.split(",")]
            if len(parts) == 2 and not any(char.isdigit() for char in parts[1]):
                # Likely "City, Country" format
                locations = [city]
            elif len(parts) > 2:
                # Multiple cities comma-separated
                locations = parts
            else:
                # Single city or "City, Country"
                locations = [city]
        
        # Fetch weather for all locations
        if len(locations) == 1:
            return self._fetch_single_location(locations[0])
        else:
            results = []
            for loc in locations:
                result = self._fetch_single_location(loc.strip())
                results.append(result)
            return results

