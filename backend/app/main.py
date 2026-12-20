from typing import Literal

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.api.outfits import router as outfits_router
from app.api.profile import router as profile_router
from app.api.waitlist import router as waitlist_router
from app.api.wardrobe import router as wardrobe_router
from app.api.weather import router as weather_router
from app.core.auth import TokenVerifier
from app.core.config import Settings
from app.core.rate_limit import SlidingWindowRateLimiter
from app.repositories.export import ExportRepository
from app.repositories.outfits import OutfitRepository
from app.repositories.profiles import ProfileRepository
from app.repositories.waitlist import WaitlistRepository
from app.repositories.wardrobe import WardrobeRepository
from app.services.accounts import AccountDeletionService
from app.services.ai.classify import OpenAIClothingClassifier
from app.services.ai.outfits import OpenAIOutfitProposer
from app.services.storage import WardrobeStorage
from app.services.weather.open_meteo import OpenMeteoWeather


class HealthResponse(BaseModel):
    status: Literal["ok"]


def create_app() -> FastAPI:
    settings = Settings()
    app = FastAPI(title="FitCheck API", debug=settings.app_env == "development")
    app.state.settings = settings
    app.state.waitlist_repository = WaitlistRepository(settings.database_url)
    app.state.profile_repository = ProfileRepository(settings.database_url)
    app.state.export_repository = ExportRepository(
        settings.database_url,
        app.state.profile_repository,
    )
    storage = WardrobeStorage(
        settings.supabase_url,
        settings.supabase_anon_key,
        settings.signed_url_ttl_seconds,
    )
    app.state.wardrobe_repository = WardrobeRepository(settings.database_url, storage)
    app.state.clothing_classifier = OpenAIClothingClassifier(
        settings.openai_api_key,
        settings.openai_model,
    )
    app.state.classify_limit = settings.classify_rate_limit_per_user_per_day
    app.state.outfit_repository = OutfitRepository(
        settings.database_url,
        app.state.wardrobe_repository,
    )
    app.state.outfit_proposer = OpenAIOutfitProposer(
        settings.openai_api_key,
        settings.openai_model,
    )
    app.state.generate_limit = settings.generate_rate_limit_per_user_per_day
    app.state.weather_service = OpenMeteoWeather()
    app.state.token_verifier = TokenVerifier(
        settings.supabase_url,
        settings.supabase_anon_key,
        settings.supabase_jwt_secret,
        settings.supabase_jwt_audience,
    )
    app.state.account_deletion = AccountDeletionService(
        app.state.profile_repository,
        settings.supabase_url,
        settings.supabase_service_role_key,
    )
    app.state.waitlist_limiter = SlidingWindowRateLimiter(
        settings.waitlist_rate_limit_per_ip_per_hour,
        3600,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST", "PATCH", "DELETE"],
        allow_headers=["Content-Type", "Authorization"],
        allow_credentials=False,
    )
    app.include_router(waitlist_router)
    app.include_router(profile_router)
    app.include_router(wardrobe_router)
    app.include_router(outfits_router)
    app.include_router(weather_router)

    @app.get("/health")
    async def health() -> HealthResponse:
        """Check that the API process can serve requests."""
        return HealthResponse(status="ok")

    return app
