from fastapi import APIRouter, Header, Request
from fastapi.responses import JSONResponse, Response

from app.api.deps import error_response, require_user
from app.repositories.export import ExportRepository, ExportUnavailableError
from app.repositories.profiles import (
    ProfileRepository,
    ProfileUnavailableError,
    ProfileValidationError,
)
from app.schemas.export import AccountExport
from app.schemas.profile import ProfileResponse, ProfileUpdate
from app.schemas.waitlist import ErrorResponse
from app.services.accounts import (
    AccountDeletionService,
    AccountDeletionUnavailableError,
)

router = APIRouter()


@router.get(
    "/api/v1/profile",
    response_model=ProfileResponse,
    responses={401: {"model": ErrorResponse}, 503: {"model": ErrorResponse}},
)
def get_profile(
    request: Request, authorization: str | None = Header(default=None)
) -> ProfileResponse | JSONResponse:
    user = require_user(request, authorization)
    if isinstance(user, JSONResponse):
        return user
    repository: ProfileRepository = request.app.state.profile_repository
    try:
        return repository.get(user)
    except ProfileUnavailableError:
        return error_response(
            503, "profile_unavailable", "Profile storage is not available."
        )


@router.patch(
    "/api/v1/profile",
    response_model=ProfileResponse,
    responses={
        401: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
)
def patch_profile(
    payload: ProfileUpdate,
    request: Request,
    authorization: str | None = Header(default=None),
) -> ProfileResponse | JSONResponse:
    user = require_user(request, authorization)
    if isinstance(user, JSONResponse):
        return user
    repository: ProfileRepository = request.app.state.profile_repository
    try:
        return repository.update(user, payload)
    except ProfileValidationError as error:
        return error_response(422, "invalid_profile", str(error))
    except ProfileUnavailableError:
        return error_response(
            503, "profile_unavailable", "Profile storage is not available."
        )


@router.get(
    "/api/v1/account/export",
    response_model=AccountExport,
    responses={401: {"model": ErrorResponse}, 503: {"model": ErrorResponse}},
)
def export_account(
    request: Request, authorization: str | None = Header(default=None)
) -> AccountExport | JSONResponse:
    user = require_user(request, authorization)
    if isinstance(user, JSONResponse):
        return user
    repository: ExportRepository = request.app.state.export_repository
    try:
        return repository.build(user)
    except ExportUnavailableError:
        return error_response(
            503, "export_unavailable", "Account export is not available."
        )


@router.delete(
    "/api/v1/account",
    status_code=204,
    responses={401: {"model": ErrorResponse}, 503: {"model": ErrorResponse}},
)
def delete_account(
    request: Request, authorization: str | None = Header(default=None)
) -> Response:
    user = require_user(request, authorization)
    if isinstance(user, JSONResponse):
        return user
    service: AccountDeletionService = request.app.state.account_deletion
    try:
        service.delete(user)
    except AccountDeletionUnavailableError:
        return error_response(
            503, "account_unavailable", "Account deletion is not available."
        )
    return Response(status_code=204)
