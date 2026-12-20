from fastapi import Request
from fastapi.responses import JSONResponse

from app.core.auth import (
    AuthenticatedUser,
    AuthUnavailableError,
    InvalidTokenError,
    TokenVerifier,
)
from app.schemas.waitlist import ErrorResponse


def error_response(status_code: int, code: str, message: str) -> JSONResponse:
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
        return error_response(
            503, "auth_unavailable", "Authentication is not available."
        )
    except InvalidTokenError:
        return error_response(401, "unauthorized", "Sign in is required.")


def require_verified_user(
    request: Request, authorization: str | None
) -> AuthenticatedUser | JSONResponse:
    user = require_user(request, authorization)
    if isinstance(user, JSONResponse):
        return user
    if not user.email_verified:
        return error_response(
            403,
            "email_unverified",
            "Verify your email before using the wardrobe.",
        )
    return user
