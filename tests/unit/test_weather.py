"""FR-007. specs/tools/weather.md. No network."""

from agentic_assistant.tools.weather import lookup_weather


def _getter(geo, forecast):
    def get(url, params, timeout):
        assert timeout == 10.0
        if "search" in url:
            assert params["name"]
            return geo
        assert "latitude" in params
        return forecast

    return get


def test_formats_current_conditions():
    text = lookup_weather(
        "Dhaka",
        _getter(
            {
                "results": [
                    {
                        "name": "Dhaka",
                        "country": "Bangladesh",
                        "latitude": 23.8,
                        "longitude": 90.4,
                    }
                ]
            },
            {"current": {"temperature_2m": 31.5, "weather_code": 1, "wind_speed_10m": 12}},
        ),
    )
    assert "Dhaka" in text
    assert "31.5°C" in text
    assert "mainly clear" in text


def test_location_not_found():
    assert lookup_weather("Nowhere", _getter({"results": []}, {})) == "Error: location not found"


def test_blank_location():
    assert lookup_weather("  ", None) == "Error: location is required"


def test_upstream_failure():
    def get(url, params, timeout):
        raise TimeoutError("slow")

    assert lookup_weather("Dhaka", get) == "Error: weather service unavailable"
