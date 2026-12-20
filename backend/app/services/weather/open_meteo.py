from __future__ import annotations

import json
import time
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from app.schemas.weather import WeatherResponse

ATTRIBUTION = "Weather data by Open-Meteo.com"
CACHE_TTL_SECONDS = 30 * 60

CONDITIONS = {
    0: "Clear",
    1: "Mostly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Fog",
    51: "Light drizzle",
    53: "Drizzle",
    55: "Heavy drizzle",
    61: "Light rain",
    63: "Rain",
    65: "Heavy rain",
    71: "Light snow",
    73: "Snow",
    75: "Heavy snow",
    80: "Rain showers",
    81: "Rain showers",
    82: "Heavy rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm",
    99: "Thunderstorm",
}


class WeatherUnavailableError(RuntimeError):
    """Raised when Open-Meteo cannot be reached and no cache exists."""


@dataclass
class _CacheEntry:
    stored_at: float
    weather: WeatherResponse


class OpenMeteoWeather:
    def __init__(self) -> None:
        self._cache: dict[str, _CacheEntry] = {}

    def for_city(self, city: str) -> WeatherResponse:
        key = f"city:{city.strip().lower()}"
        cached = self._fresh(key)
        if cached is not None:
            return cached
        try:
            place = self._geocode(city)
            if place is None:
                return _unavailable(city, "That city was not found.")
            weather = self._forecast(place[0], place[1], place[2])
        except WeatherUnavailableError:
            stale = self._stale(key)
            if stale is not None:
                return stale.model_copy(
                    update={"message": "Showing the last weather reading."}
                )
            return _unavailable(city, "Weather is unavailable.")
        self._cache[key] = _CacheEntry(time.monotonic(), weather)
        return weather

    def for_coordinates(
        self, latitude: float, longitude: float, label: str | None
    ) -> WeatherResponse:
        key = f"coord:{latitude:.2f}:{longitude:.2f}"
        cached = self._fresh(key)
        if cached is not None:
            return cached
        try:
            weather = self._forecast(latitude, longitude, label)
        except WeatherUnavailableError:
            stale = self._stale(key)
            if stale is not None:
                return stale.model_copy(
                    update={"message": "Showing the last weather reading."}
                )
            return _unavailable(label, "Weather is unavailable.")
        self._cache[key] = _CacheEntry(time.monotonic(), weather)
        return weather

    def _fresh(self, key: str) -> WeatherResponse | None:
        entry = self._cache.get(key)
        if entry is None:
            return None
        if time.monotonic() - entry.stored_at > CACHE_TTL_SECONDS:
            return None
        return entry.weather

    def _stale(self, key: str) -> WeatherResponse | None:
        entry = self._cache.get(key)
        return None if entry is None else entry.weather

    def _geocode(self, city: str) -> tuple[float, float, str] | None:
        query = urlencode({"name": city, "count": 1})
        payload = _get(f"https://geocoding-api.open-meteo.com/v1/search?{query}")
        results = payload.get("results")
        if not isinstance(results, list) or not results:
            return None
        first = results[0]
        if not isinstance(first, dict):
            return None
        latitude = first.get("latitude")
        longitude = first.get("longitude")
        name = first.get("name")
        if not isinstance(latitude, int | float) or not isinstance(
            longitude, int | float
        ):
            return None
        label = name if isinstance(name, str) and name else city
        return float(latitude), float(longitude), label

    def _forecast(
        self, latitude: float, longitude: float, label: str | None
    ) -> WeatherResponse:
        query = urlencode(
            {
                "latitude": f"{latitude:.4f}",
                "longitude": f"{longitude:.4f}",
                "current": "temperature_2m,precipitation,weather_code,wind_speed_10m",
                "wind_speed_unit": "kmh",
            }
        )
        payload = _get(f"https://api.open-meteo.com/v1/forecast?{query}")
        current = payload.get("current")
        if not isinstance(current, dict):
            raise WeatherUnavailableError("Weather response was incomplete")
        code = _optional_int(current.get("weather_code"))
        return WeatherResponse(
            available=True,
            city=label,
            temperature_c=_optional_float(current.get("temperature_2m")),
            condition=(
                CONDITIONS.get(code, "Current conditions") if code is not None else None
            ),
            weather_code=code,
            precipitation_mm=_optional_float(current.get("precipitation")),
            wind_kmh=_optional_float(current.get("wind_speed_10m")),
            attribution=ATTRIBUTION,
            message=None,
        )


def unavailable_weather(city: str | None, message: str) -> WeatherResponse:
    return _unavailable(city, message)


def _unavailable(city: str | None, message: str) -> WeatherResponse:
    return WeatherResponse(
        available=False,
        city=city,
        temperature_c=None,
        condition=None,
        weather_code=None,
        precipitation_mm=None,
        wind_kmh=None,
        attribution=ATTRIBUTION,
        message=message,
    )


def _get(url: str) -> dict[str, object]:
    request = Request(url, method="GET", headers={"Accept": "application/json"})
    try:
        with urlopen(request, timeout=8) as response:
            body = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as error:
        raise WeatherUnavailableError("Weather is unavailable") from error
    if not isinstance(body, dict):
        raise WeatherUnavailableError("Weather response was incomplete")
    return body


def _optional_float(value: object) -> float | None:
    if isinstance(value, bool) or not isinstance(value, int | float):
        return None
    return float(value)


def _optional_int(value: object) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value
