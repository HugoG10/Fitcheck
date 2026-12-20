from typing import Annotated

from fastapi import APIRouter, File, Form, Header, Query, Request, UploadFile
from fastapi.responses import JSONResponse, Response

from app.api.deps import error_response, require_verified_user
from app.repositories.wardrobe import (
    WardrobeFilters,
    WardrobeNotFoundError,
    WardrobeRepository,
    WardrobeUnavailableError,
)
from app.schemas.waitlist import ErrorResponse
from app.schemas.wardrobe import (
    ClassifyRequest,
    WardrobeItem,
    WardrobeListResponse,
    WardrobeUpdate,
)
from app.services.ai.classify import (
    ClassificationInvalidError,
    ClassificationUnavailableError,
    OpenAIClothingClassifier,
)
from app.services.images import InvalidImageError, validate_image
from app.services.storage import StorageUnavailableError

router = APIRouter()


@router.get(
    "/api/v1/wardrobe",
    response_model=WardrobeListResponse,
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
)
def list_wardrobe(
    request: Request,
    authorization: str | None = Header(default=None),
    q: str | None = Query(default=None, max_length=80),
    category: str | None = Query(default=None, max_length=40),
    color: str | None = Query(default=None, max_length=40),
    style: str | None = Query(default=None, max_length=40),
    season: str | None = Query(default=None, max_length=40),
    favorite: bool | None = None,
    limit: int = Query(default=24, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> WardrobeListResponse | JSONResponse:
    user = require_verified_user(request, authorization)
    if isinstance(user, JSONResponse):
        return user
    repository: WardrobeRepository = request.app.state.wardrobe_repository
    try:
        return repository.list(
            user,
            WardrobeFilters(
                q=q,
                category=category,
                color=color,
                style=style,
                season=season,
                favorite=favorite,
                limit=limit,
                offset=offset,
            ),
        )
    except WardrobeUnavailableError:
        return error_response(
            503, "wardrobe_unavailable", "Wardrobe storage is not available."
        )


@router.post(
    "/api/v1/wardrobe",
    response_model=WardrobeItem,
    status_code=201,
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
)
async def create_wardrobe_item(
    request: Request,
    file: Annotated[UploadFile, File()],
    authorization: str | None = Header(default=None),
    name: Annotated[str | None, Form()] = None,
) -> WardrobeItem | JSONResponse:
    user = require_verified_user(request, authorization)
    if isinstance(user, JSONResponse):
        return user
    repository: WardrobeRepository = request.app.state.wardrobe_repository
    try:
        image = validate_image(await file.read(), file.content_type)
    except InvalidImageError as error:
        return error_response(422, "invalid_image", str(error))

    _, path = repository.new_image_path(user.id, image.extension)
    try:
        repository.storage.upload(
            user.access_token, path, image.data, image.content_type
        )
        return repository.create(user, path, name.strip() if name else None)
    except (StorageUnavailableError, WardrobeUnavailableError):
        try:
            repository.storage.delete(user.access_token, path)
        except StorageUnavailableError:
            pass
        return error_response(
            503, "wardrobe_unavailable", "Wardrobe storage is not available."
        )


@router.get(
    "/api/v1/wardrobe/{item_id}",
    response_model=WardrobeItem,
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
)
def get_wardrobe_item(
    item_id: str,
    request: Request,
    authorization: str | None = Header(default=None),
) -> WardrobeItem | JSONResponse:
    user = require_verified_user(request, authorization)
    if isinstance(user, JSONResponse):
        return user
    repository: WardrobeRepository = request.app.state.wardrobe_repository
    try:
        return repository.get(user, item_id)
    except WardrobeNotFoundError:
        return error_response(404, "not_found", "That clothing item was not found.")
    except WardrobeUnavailableError:
        return error_response(
            503, "wardrobe_unavailable", "Wardrobe storage is not available."
        )


@router.patch(
    "/api/v1/wardrobe/{item_id}",
    response_model=WardrobeItem,
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
)
def patch_wardrobe_item(
    item_id: str,
    payload: WardrobeUpdate,
    request: Request,
    authorization: str | None = Header(default=None),
) -> WardrobeItem | JSONResponse:
    user = require_verified_user(request, authorization)
    if isinstance(user, JSONResponse):
        return user
    repository: WardrobeRepository = request.app.state.wardrobe_repository
    try:
        return repository.update(user, item_id, payload)
    except WardrobeNotFoundError:
        return error_response(404, "not_found", "That clothing item was not found.")
    except WardrobeUnavailableError:
        return error_response(
            503, "wardrobe_unavailable", "Wardrobe storage is not available."
        )


@router.delete(
    "/api/v1/wardrobe/{item_id}",
    status_code=204,
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
)
def delete_wardrobe_item(
    item_id: str,
    request: Request,
    authorization: str | None = Header(default=None),
) -> Response:
    user = require_verified_user(request, authorization)
    if isinstance(user, JSONResponse):
        return user
    repository: WardrobeRepository = request.app.state.wardrobe_repository
    try:
        path = repository.delete(user, item_id)
        repository.storage.delete(user.access_token, path)
    except WardrobeNotFoundError:
        return error_response(404, "not_found", "That clothing item was not found.")
    except (WardrobeUnavailableError, StorageUnavailableError):
        return error_response(
            503, "wardrobe_unavailable", "Wardrobe storage is not available."
        )
    return Response(status_code=204)


@router.post(
    "/api/v1/wardrobe/classify",
    response_model=WardrobeItem,
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        429: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
)
def classify_wardrobe_item(
    payload: ClassifyRequest,
    request: Request,
    authorization: str | None = Header(default=None),
) -> WardrobeItem | JSONResponse:
    user = require_verified_user(request, authorization)
    if isinstance(user, JSONResponse):
        return user
    repository: WardrobeRepository = request.app.state.wardrobe_repository
    classifier: OpenAIClothingClassifier = request.app.state.clothing_classifier
    limit: int = request.app.state.classify_limit
    try:
        repository.get(user, payload.item_id)
        if repository.classifications_today(user) >= limit:
            return error_response(
                429,
                "rate_limited",
                "Classification limit reached for today.",
            )
        if not classifier.configured:
            return error_response(
                503,
                "classification_unavailable",
                "Classification is not configured.",
            )
        image, content_type = repository.image_bytes(user, payload.item_id)
        result = classifier.classify(image, content_type)
        repository.record_usage(
            user,
            model=result.model,
            input_tokens=result.input_tokens,
            output_tokens=result.output_tokens,
            latency_ms=result.latency_ms,
            status="ok",
        )
        return repository.apply_classification(
            user, payload.item_id, result.suggestion, "ready"
        )
    except WardrobeNotFoundError:
        return error_response(404, "not_found", "That clothing item was not found.")
    except ClassificationInvalidError:
        repository.mark_classification(user, payload.item_id, "failed")
        repository.record_usage(
            user,
            model=classifier.model,
            input_tokens=None,
            output_tokens=None,
            latency_ms=None,
            status="invalid",
        )
        return error_response(
            503,
            "classification_invalid",
            "Classification returned data that could not be used.",
        )
    except (ClassificationUnavailableError, StorageUnavailableError):
        repository.mark_classification(user, payload.item_id, "failed")
        repository.record_usage(
            user,
            model=classifier.model,
            input_tokens=None,
            output_tokens=None,
            latency_ms=None,
            status="error",
        )
        return error_response(
            503,
            "classification_unavailable",
            "Classification is not available.",
        )
    except WardrobeUnavailableError:
        return error_response(
            503, "wardrobe_unavailable", "Wardrobe storage is not available."
        )
