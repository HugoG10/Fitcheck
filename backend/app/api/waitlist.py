from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from app.core.rate_limit import SlidingWindowRateLimiter
from app.repositories.waitlist import (
    DuplicateWaitlistEmailError,
    WaitlistRepository,
    WaitlistUnavailableError,
)
from app.schemas.waitlist import ErrorResponse, WaitlistRequest, WaitlistResponse

router = APIRouter()


def client_ip(request: Request) -> str:
    if request.client is None:
        return "unknown"
    return request.client.host


@router.post(
    "/api/v1/waitlist",
    response_model=WaitlistResponse,
    status_code=201,
    responses={
        409: {"model": ErrorResponse},
        429: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
)
def join_waitlist(
    payload: WaitlistRequest, request: Request
) -> WaitlistResponse | JSONResponse:
    limiter: SlidingWindowRateLimiter = request.app.state.waitlist_limiter
    repository: WaitlistRepository = request.app.state.waitlist_repository

    if payload.website.strip():
        return WaitlistResponse(status="joined")

    if not limiter.allow(client_ip(request)):
        return JSONResponse(
            status_code=429,
            content=ErrorResponse(
                code="rate_limited",
                message="Too many waitlist attempts. Try again later.",
            ).model_dump(),
        )

    try:
        repository.insert(payload)
    except DuplicateWaitlistEmailError:
        return JSONResponse(
            status_code=409,
            content=ErrorResponse(
                code="already_joined",
                message="This email is already on the waitlist.",
            ).model_dump(),
        )
    except WaitlistUnavailableError:
        return JSONResponse(
            status_code=503,
            content=ErrorResponse(
                code="waitlist_unavailable",
                message="Waitlist storage is not available.",
            ).model_dump(),
        )

    return WaitlistResponse(status="joined")
