from typing import Literal

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.core.config import Settings


class HealthResponse(BaseModel):
    status: Literal["ok"]


def create_app() -> FastAPI:
    settings = Settings()
    app = FastAPI(title="FitCheck API", debug=settings.app_env == "development")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET"],
        allow_credentials=False,
    )

    @app.get("/health")
    async def health() -> HealthResponse:
        """Check that the API process can serve requests."""
        return HealthResponse(status="ok")

    return app
