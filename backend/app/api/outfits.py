from fastapi import APIRouter, Header, Query, Request
from fastapi.responses import JSONResponse, Response

from app.api.deps import error_response, require_verified_user
from app.repositories.outfits import (
    OutfitNotFoundError,
    OutfitRepository,
    OutfitUnavailableError,
)
from app.repositories.profiles import ProfileRepository, ProfileUnavailableError
from app.repositories.wardrobe import WardrobeRepository, WardrobeUnavailableError
from app.schemas.outfits import (
    FeedbackRequest,
    GenerateRequest,
    GenerateResponse,
    OutfitCreate,
    OutfitListResponse,
    OutfitRecord,
    OutfitUpdate,
)
from app.schemas.waitlist import ErrorResponse
from app.services.ai.outfits import OpenAIOutfitProposer
from app.services.recommendations.generate import generate_outfits
from app.services.weather.open_meteo import OpenMeteoWeather, unavailable_weather

router = APIRouter()


@router.post(
    "/api/v1/outfits/generate",
    response_model=GenerateResponse,
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        429: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
)
def generate(
    payload: GenerateRequest,
    request: Request,
    authorization: str | None = Header(default=None),
) -> GenerateResponse | JSONResponse:
    user = require_verified_user(request, authorization)
    if isinstance(user, JSONResponse):
        return user
    outfits: OutfitRepository = request.app.state.outfit_repository
    wardrobe: WardrobeRepository = request.app.state.wardrobe_repository
    profiles: ProfileRepository = request.app.state.profile_repository
    proposer: OpenAIOutfitProposer = request.app.state.outfit_proposer
    weather_service: OpenMeteoWeather = request.app.state.weather_service
    limit: int = request.app.state.generate_limit
    try:
        if proposer.configured and outfits.generations_today(user) >= limit:
            return error_response(
                429,
                "rate_limited",
                "Outfit generation limit reached for today.",
            )
        profile = profiles.get(user)
        items = wardrobe.list_owned(user)
        weather = (
            weather_service.for_city(profile.city)
            if profile.city
            else unavailable_weather(None, "Add a city in settings to include weather.")
        )
        response, usage_status = generate_outfits(
            request=payload,
            wardrobe=items,
            profile=profile,
            weather=weather,
            proposer=proposer,
        )
    except KeyError:
        return error_response(404, "not_found", "That clothing item was not found.")
    except (
        OutfitUnavailableError,
        WardrobeUnavailableError,
        ProfileUnavailableError,
    ):
        return error_response(
            503, "outfits_unavailable", "Outfit storage is not available."
        )
    if usage_status is not None:
        outfits.record_usage(
            user,
            model=proposer.model,
            input_tokens=None,
            output_tokens=None,
            latency_ms=None,
            status=usage_status,
        )
    return response


@router.get(
    "/api/v1/outfits",
    response_model=OutfitListResponse,
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
)
def list_outfits(
    request: Request,
    authorization: str | None = Header(default=None),
    favorite: bool | None = None,
    limit: int = Query(default=24, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> OutfitListResponse | JSONResponse:
    user = require_verified_user(request, authorization)
    if isinstance(user, JSONResponse):
        return user
    repository: OutfitRepository = request.app.state.outfit_repository
    try:
        return repository.list(user, favorite=favorite, limit=limit, offset=offset)
    except OutfitUnavailableError:
        return error_response(
            503, "outfits_unavailable", "Outfit storage is not available."
        )


@router.post(
    "/api/v1/outfits",
    response_model=OutfitRecord,
    status_code=201,
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
)
def create_outfit(
    payload: OutfitCreate,
    request: Request,
    authorization: str | None = Header(default=None),
) -> OutfitRecord | JSONResponse:
    user = require_verified_user(request, authorization)
    if isinstance(user, JSONResponse):
        return user
    repository: OutfitRepository = request.app.state.outfit_repository
    try:
        return repository.create(user, payload)
    except OutfitNotFoundError:
        return error_response(404, "not_found", "That clothing item was not found.")
    except OutfitUnavailableError:
        return error_response(
            503, "outfits_unavailable", "Outfit storage is not available."
        )


@router.get(
    "/api/v1/outfits/{outfit_id}",
    response_model=OutfitRecord,
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
)
def get_outfit(
    outfit_id: str,
    request: Request,
    authorization: str | None = Header(default=None),
) -> OutfitRecord | JSONResponse:
    user = require_verified_user(request, authorization)
    if isinstance(user, JSONResponse):
        return user
    repository: OutfitRepository = request.app.state.outfit_repository
    try:
        return repository.get(user, outfit_id)
    except OutfitNotFoundError:
        return error_response(404, "not_found", "That outfit was not found.")
    except OutfitUnavailableError:
        return error_response(
            503, "outfits_unavailable", "Outfit storage is not available."
        )


@router.patch(
    "/api/v1/outfits/{outfit_id}",
    response_model=OutfitRecord,
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
)
def patch_outfit(
    outfit_id: str,
    payload: OutfitUpdate,
    request: Request,
    authorization: str | None = Header(default=None),
) -> OutfitRecord | JSONResponse:
    user = require_verified_user(request, authorization)
    if isinstance(user, JSONResponse):
        return user
    repository: OutfitRepository = request.app.state.outfit_repository
    try:
        return repository.update(user, outfit_id, payload)
    except OutfitNotFoundError:
        return error_response(404, "not_found", "That outfit was not found.")
    except OutfitUnavailableError:
        return error_response(
            503, "outfits_unavailable", "Outfit storage is not available."
        )


@router.delete(
    "/api/v1/outfits/{outfit_id}",
    status_code=204,
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
)
def delete_outfit(
    outfit_id: str,
    request: Request,
    authorization: str | None = Header(default=None),
) -> Response:
    user = require_verified_user(request, authorization)
    if isinstance(user, JSONResponse):
        return user
    repository: OutfitRepository = request.app.state.outfit_repository
    try:
        repository.delete(user, outfit_id)
    except OutfitNotFoundError:
        return error_response(404, "not_found", "That outfit was not found.")
    except OutfitUnavailableError:
        return error_response(
            503, "outfits_unavailable", "Outfit storage is not available."
        )
    return Response(status_code=204)


@router.post(
    "/api/v1/outfits/{outfit_id}/feedback",
    response_model=OutfitRecord,
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
)
def outfit_feedback(
    outfit_id: str,
    payload: FeedbackRequest,
    request: Request,
    authorization: str | None = Header(default=None),
) -> OutfitRecord | JSONResponse:
    user = require_verified_user(request, authorization)
    if isinstance(user, JSONResponse):
        return user
    repository: OutfitRepository = request.app.state.outfit_repository
    try:
        return repository.save_feedback(user, outfit_id, payload)
    except OutfitNotFoundError:
        return error_response(404, "not_found", "That outfit was not found.")
    except OutfitUnavailableError:
        return error_response(
            503, "outfits_unavailable", "Outfit storage is not available."
        )
