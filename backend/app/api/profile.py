from fastapi import APIRouter, Header, Request
from fastapi.responses import JSONResponse, Response

from app.core.auth import (
    AuthenticatedUser,
    AuthUnavailableError,
    InvalidTokenError,
    TokenVerifier,
)
from app.repositories.profiles import (
    ProfileRepository,
    ProfileUnavailableError,
    ProfileValidationError,
)
from app.schemas.profile import ProfileResponse, ProfileUpdate
from app.schemas.waitlist import ErrorResponse
from app.services.accounts import (
    AccountDeletionService,
    AccountDeletionUnavailableError,
)

router = APIRouter()


def _error(status_code: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content=ErrorResponse(code=code, message=message).model_dump(),
    )


def require_user(
    request: Request, authorization: str | None
) -> AuthenticatedUser | JSONResponse:
    verifier: TokenVerifier = request.app.state.token_verifier
    try:
        return verifier.authenticate(authorization)
    except AuthUnavailableError:
        return _error(503, "auth_unavailable", "Authentication is not available.")
    except InvalidTokenError:
        return _error(401, "unauthorized", "Sign in is required.")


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
        return _error(503, "profile_unavailable", "Profile storage is not available.")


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
        return _error(422, "invalid_profile", str(error))
    except ProfileUnavailableError:
        return _error(503, "profile_unavailable", "Profile storage is not available.")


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
        return _error(503, "account_unavailable", "Account deletion is not available.")
    return Response(status_code=204)
