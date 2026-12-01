"""Current weather via Open-Meteo. Spec: specs/tools/weather.md. FR-007."""

from __future__ import annotations

from collections.abc import Callable

import httpx
from langchain_core.tools import tool

from agentic_assistant.limits import LOCATION_MAX

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
TIMEOUT_SECONDS = 10.0

SUMMARIES = {
    0: "clear",
    1: "mainly clear",
    2: "partly cloudy",
    3: "overcast",
    45: "fog",
    48: "fog",
    61: "rain",
    63: "rain",
    65: "rain",
    80: "showers",
    81: "showers",
    82: "showers",
    95: "thunderstorm",
}

Getter = Callable[[str, dict, float], dict]


def default_getter(url: str, params: dict, timeout: float) -> dict:
    try:
        response = httpx.get(url, params=params, timeout=timeout)
        response.raise_for_status()
        data = response.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise RuntimeError("weather service unavailable") from exc
    if not isinstance(data, dict):
        raise RuntimeError("weather service unavailable")
    return data


def lookup_weather(location: str, getter: Getter | None = None) -> str:
    place = (location or "").strip()
    if not place or len(place) > LOCATION_MAX:
        return "Error: location is required"
    get = getter or default_getter
    try:
        geo = get(
            GEO_URL,
            {"name": place, "count": 1, "language": "en", "format": "json"},
            TIMEOUT_SECONDS,
        )
    except Exception:
        return "Error: weather service unavailable"
    results = geo.get("results") if isinstance(geo, dict) else None
    if not results:
        return "Error: location not found"
    top = results[0]
    try:
        forecast = get(
            FORECAST_URL,
            {
                "latitude": top["latitude"],
                "longitude": top["longitude"],
                "current": "temperature_2m,weather_code,wind_speed_10m",
                "timezone": "auto",
            },
            TIMEOUT_SECONDS,
        )
        current = forecast["current"]
        temp = current["temperature_2m"]
        wind = current["wind_speed_10m"]
        code = int(current["weather_code"])
    except Exception:
        return "Error: weather service unavailable"
    summary = SUMMARIES.get(code, f"weather code {code}")
    name = top.get("name") or place
    country = top.get("country") or ""
    label = f"{name}, {country}" if country else str(name)
    return f"{label}: {temp}°C, wind {wind} km/h, {summary} (code {code})"


def build_weather_tool(getter: Getter | None = None):
    """LangChain tool closed over the HTTP getter so tests skip the network."""

    @tool
    def weather(location: str) -> str:
        """Get the current temperature and wind for a city or place."""
        return lookup_weather(location, getter)

    return weather
