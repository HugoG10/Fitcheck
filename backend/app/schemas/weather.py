from pydantic import BaseModel


class WeatherResponse(BaseModel):
    available: bool
    city: str | None
    temperature_c: float | None
    condition: str | None
    weather_code: int | None
    precipitation_mm: float | None
    wind_kmh: float | None
    attribution: str
    message: str | None
