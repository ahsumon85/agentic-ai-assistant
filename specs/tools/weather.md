# Tool: weather

**Name**: `weather`
**Code**: `src/agentic_assistant/tools/weather.py`
**Confirmation**: never (read-only HTTP GET)

## Purpose

Report current weather for a city using Open-Meteo. No API key.

## When to use

The user asks about current conditions, temperature, or wind in a place.

## When not to use

Forecasts beyond the current observation, historical climate, or air quality.
Do not invent weather when this tool fails; say the lookup failed.

## Upstream

1. Geocoding: `GET https://geocoding-api.open-meteo.com/v1/search`
   Query: `name`, `count=1`, `language=en`, `format=json`.
2. Current conditions: `GET https://api.open-meteo.com/v1/forecast`
   Query: `latitude`, `longitude`, `current=temperature_2m,weather_code,wind_speed_10m`,
   `timezone=auto`.

Temperature is Celsius. Wind speed is km/h. Both are Open-Meteo defaults.
Timeout for each call: 10 seconds.

## Inputs

| Field | Type | Required | Rules |
| --- | --- | --- | --- |
| location | string | yes | City or place name, trimmed, 1–120 characters. |

## Outputs

One line:

```text
{name}, {country}: {temperature}°C, wind {wind} km/h, {summary} (code {weather_code})
```

`summary` is a short label for common WMO codes (clear, mainly clear, partly
cloudy, overcast, fog, rain, showers, thunderstorm). Other codes use
`weather code {n}`.

## Errors

| Condition | Output |
| --- | --- |
| Blank location | `Error: location is required` |
| Geocoder returns no results | `Error: location not found` |
| HTTP error, timeout, or a body that is not the expected JSON | `Error: weather service unavailable` |

## Side effects

Network reads only. Nothing is stored.
