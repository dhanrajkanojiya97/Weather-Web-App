from django.shortcuts import render
from django.contrib import messages
import requests
import datetime


WEATHER_CODES = {
    0: ("clear sky", "01"),
    1: ("mainly clear", "02"),
    2: ("partly cloudy", "03"),
    3: ("overcast", "04"),
    45: ("fog", "50"),
    48: ("depositing rime fog", "50"),
    51: ("light drizzle", "09"),
    53: ("moderate drizzle", "09"),
    55: ("dense drizzle", "09"),
    56: ("light freezing drizzle", "09"),
    57: ("dense freezing drizzle", "09"),
    61: ("slight rain", "10"),
    63: ("moderate rain", "10"),
    65: ("heavy rain", "10"),
    66: ("light freezing rain", "10"),
    67: ("heavy freezing rain", "10"),
    71: ("slight snow", "13"),
    73: ("moderate snow", "13"),
    75: ("heavy snow", "13"),
    77: ("snow grains", "13"),
    80: ("slight rain showers", "09"),
    81: ("moderate rain showers", "09"),
    82: ("violent rain showers", "09"),
    85: ("slight snow showers", "13"),
    86: ("heavy snow showers", "13"),
    95: ("thunderstorm", "11"),
    96: ("thunderstorm with hail", "11"),
    99: ("heavy thunderstorm with hail", "11"),
}


def get_weather(city):
    geocode_response = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1, "language": "en", "format": "json"},
        timeout=10,
    )
    geocode_response.raise_for_status()
    geocode_data = geocode_response.json()
    results = geocode_data.get("results", [])

    if not results:
        raise ValueError("City not found")

    location = results[0]
    weather_response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "current_weather": True,
        },
        timeout=10,
    )
    weather_response.raise_for_status()
    weather_data = weather_response.json()["current_weather"]

    description, icon_prefix = WEATHER_CODES.get(
        weather_data["weathercode"], ("unknown conditions", "03")
    )
    icon = f"{icon_prefix}{'d' if weather_data.get('is_day', 1) else 'n'}"

    return {
        "description": description,
        "icon": icon,
        "temp": round(weather_data["temperature"]),
        "city": location.get("name", city),
    }


def home(request):
    city = request.POST.get("city", "Indore").strip() or "Indore"
    day = datetime.date.today()
    exception_occurred = False

    try:
        weather = get_weather(city)
    except (requests.RequestException, KeyError, ValueError):
        exception_occurred = True
        messages.error(request, "City information is not available")
        weather = {
            "description": "clear sky",
            "icon": "01d",
            "temp": 25,
            "city": "Indore",
        }

    return render(
        request,
        "weatherapp/index.html",
        {
            **weather,
            "day": day,
            "exception_occurred": exception_occurred,
        },
    )
