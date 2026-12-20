from fastapi import APIRouter, Header, Query, Request
from fastapi.responses import JSONResponse

from app.api.deps import error_response, require_verified_user
from app.repositories.profiles import ProfileRepository, ProfileUnavailableError
from app.schemas.waitlist import ErrorResponse
from app.schemas.weather import WeatherResponse
from app.services.weather.open_meteo import OpenMeteoWeather, unavailable_weather

router = APIRouter()


@router.get(
    "/api/v1/weather",
    response_model=WeatherResponse,
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
)
def get_weather(
    request: Request,
    authorization: str | None = Header(default=None),
    city: str | None = Query(default=None, max_length=120),
    latitude: float | None = Query(default=None, ge=-90, le=90),
    longitude: float | None = Query(default=None, ge=-180, le=180),
) -> WeatherResponse | JSONResponse:
    user = require_verified_user(request, authorization)
    if isinstance(user, JSONResponse):
        return user
    if (latitude is None) != (longitude is None):
        return error_response(
            422,
            "invalid_location",
            "Send both latitude and longitude, or neither.",
        )
    service: OpenMeteoWeather = request.app.state.weather_service
    if latitude is not None and longitude is not None:
        return service.for_coordinates(latitude, longitude, city)
    profiles: ProfileRepository = request.app.state.profile_repository
    try:
        profile_city = city.strip() if city and city.strip() else None
        if profile_city is None:
            profile_city = profiles.get(user).city
    except ProfileUnavailableError:
        return error_response(
            503, "weather_unavailable", "Weather lookup is not available."
        )
    if not profile_city:
        return unavailable_weather(None, "Add a city in settings to include weather.")
    return service.for_city(profile_city)
