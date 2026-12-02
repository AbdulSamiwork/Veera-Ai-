"""
Live Meteorological Telemetry and Geocoding Service.
"""

from __future__ import annotations

import logging
import urllib.parse
from typing import Dict, Optional, Tuple

import requests

logger = logging.getLogger("veera.services.live.weather")

DEFAULT_CITY: str = "Lahore"

WMO_WEATHER_CODES: Dict[int, str] = {
    0: "clear sky",
    1: "mainly clear",
    2: "partly cloudy",
    3: "overcast",
    45: "foggy",
    48: "depositing rime fog",
    51: "light drizzle",
    53: "moderate drizzle",
    55: "dense drizzle",
    61: "slight rain",
    63: "moderate rain",
    65: "heavy rain",
    71: "slight snow",
    73: "moderate snow",
    75: "heavy snow",
    80: "rain showers",
    81: "moderate rain showers",
    82: "violent rain showers",
    95: "thunderstorm",
    96: "thunderstorm with slight hail",
    99: "thunderstorm with heavy hail",
}

POPULAR_CITIES: Dict[str, Tuple[float, float, str]] = {
    "lahore": (31.5580, 74.3507, "Pakistan"),
    "karachi": (24.8607, 67.0011, "Pakistan"),
    "islamabad": (33.6844, 73.0479, "Pakistan"),
    "rawalpindi": (33.5651, 73.0169, "Pakistan"),
    "faisalabad": (31.4504, 73.1350, "Pakistan"),
    "multan": (30.1575, 71.5249, "Pakistan"),
    "peshawar": (34.0151, 71.5249, "Pakistan"),
    "quetta": (30.1798, 66.9750, "Pakistan"),
    "sialkot": (32.4945, 74.5229, "Pakistan"),
    "gujranwala": (32.1877, 74.1945, "Pakistan"),
    "dubai": (25.2048, 55.2708, "United Arab Emirates"),
    "riyadh": (24.7136, 46.6753, "Saudi Arabia"),
    "london": (51.5074, -0.1278, "United Kingdom"),
    "new york": (40.7128, -74.0060, "United States"),
}


def geocode_city(city_name: str) -> Optional[Tuple[float, float, str]]:
    """Resolves geographic coordinates for a requested city."""
    clean_name = city_name.strip().lower()
    if clean_name in POPULAR_CITIES:
        return POPULAR_CITIES[clean_name]

    safe_name = urllib.parse.quote(city_name.strip())
    url = f"https://geocoding-api.open-meteo.com/v1/search?name={safe_name}&count=1&language=en&format=json"
    headers = {"User-Agent": "VeeraAssistant/2.5"}
    try:
        response = requests.get(url, headers=headers, timeout=5)
        if response.status_code == 200:
            results = response.json().get("results")
            if results:
                first = results[0]
                return float(first["latitude"]), float(first["longitude"]), first.get("country", "")
    except requests.RequestException as err:
        logger.debug("Geocoding lookup failed for '%s': %s", city_name, err)
    return None


def get_live_weather(city: str = "") -> str:
    """Queries current temperature, condition, and humidity for a specified city."""
    target = city.strip().title() if city and city.strip() else DEFAULT_CITY
    geo = geocode_city(target)

    if not geo:
        geo = geocode_city(DEFAULT_CITY)
        target = DEFAULT_CITY

    if not geo:
        return "Boss, I couldn't reach the meteorological service at this time."

    lat, lon, country = geo
    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m"
    )

    try:
        response = requests.get(url, timeout=6)
        if response.status_code == 200:
            current = response.json().get("current", {})
            temp = round(current.get("temperature_2m", 0))
            feels_like = round(current.get("apparent_temperature", temp))
            humidity = current.get("relative_humidity_2m", 0)
            code = current.get("weather_code", 0)
            condition = WMO_WEATHER_CODES.get(code, "clear")
            location_label = f"{target}, {country}" if country else target
            return (
                f"Boss, currently in {location_label} it is {temp} degrees Celsius and {condition}, "
                f"with {humidity} percent humidity. It feels like {feels_like} degrees."
            )
    except requests.RequestException as err:
        logger.error("Weather endpoint query failed: %s", err)
        return f"Sorry Boss, could not retrieve live weather right now: {err}"

    return "Sorry Boss, weather telemetry is currently unavailable."
