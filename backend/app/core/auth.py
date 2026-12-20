from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import jwt
from jwt import PyJWKClient


class AuthUnavailableError(RuntimeError):
    """Raised when Auth verification is not configured."""


class InvalidTokenError(RuntimeError):
    """Raised when a bearer token cannot be trusted."""


@dataclass(frozen=True)
class AuthenticatedUser:
    id: str
    email: str | None
    email_verified: bool
    access_token: str


class TokenVerifier:
    def __init__(
        self,
        supabase_url: str | None,
        anon_key: str | None,
        jwt_secret: str | None,
        audience: str,
    ) -> None:
        self.supabase_url = supabase_url
        self.anon_key = anon_key
        self.jwt_secret = jwt_secret
        self.audience = audience
        self._jwk_client: PyJWKClient | None = None
        if supabase_url:
            self._jwk_client = PyJWKClient(
                f"{supabase_url}/auth/v1/.well-known/jwks.json",
                cache_keys=True,
            )

    @property
    def configured(self) -> bool:
        return bool(self.supabase_url and self.anon_key)

    def authenticate(self, authorization: str | None) -> AuthenticatedUser:
        if not self.configured:
            raise AuthUnavailableError("Authentication is not configured")
        token = _bearer_token(authorization)
        claims = self._decode(token)
        user_id = claims.get("sub")
        if not isinstance(user_id, str) or not user_id:
            raise InvalidTokenError("Token is missing a subject")
        profile = self._load_auth_user(token)
        profile_id = profile.get("id")
        if isinstance(profile_id, str) and profile_id != user_id:
            raise InvalidTokenError("Token subject does not match the signed-in user")
        return AuthenticatedUser(
            id=user_id,
            email=profile.get("email")
            if isinstance(profile.get("email"), str)
            else None,
            email_verified=bool(profile.get("email_confirmed_at")),
            access_token=token,
        )

    def _decode(self, token: str) -> dict[str, Any]:
        try:
            header = jwt.get_unverified_header(token)
        except jwt.PyJWTError as error:
            raise InvalidTokenError("Token header is invalid") from error

        algorithm = header.get("alg")
        issuer = f"{self.supabase_url}/auth/v1"
        try:
            if algorithm == "HS256":
                if not self.jwt_secret:
                    raise InvalidTokenError("HS256 verification is not configured")
                return jwt.decode(
                    token,
                    self.jwt_secret,
                    algorithms=["HS256"],
                    audience=self.audience,
                    issuer=issuer,
                )
            if algorithm in {"ES256", "RS256"}:
                if self._jwk_client is None:
                    raise AuthUnavailableError("Authentication is not configured")
                signing_key = self._jwk_client.get_signing_key_from_jwt(token)
                return jwt.decode(
                    token,
                    signing_key.key,
                    algorithms=[algorithm],
                    audience=self.audience,
                    issuer=issuer,
                )
        except (jwt.PyJWTError, jwt.PyJWKClientError) as error:
            raise InvalidTokenError("Token is invalid") from error
        raise InvalidTokenError("Token algorithm is not supported")

    def _load_auth_user(self, token: str) -> dict[str, Any]:
        assert self.supabase_url is not None
        assert self.anon_key is not None
        request = Request(
            f"{self.supabase_url}/auth/v1/user",
            headers={
                "Authorization": f"Bearer {token}",
                "apikey": self.anon_key,
            },
        )
        try:
            with urlopen(request, timeout=5) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except HTTPError as error:
            raise InvalidTokenError("Token is invalid") from error
        except (URLError, TimeoutError, json.JSONDecodeError) as error:
            raise AuthUnavailableError(
                "Authentication service is unavailable"
            ) from error
        if not isinstance(payload, dict):
            raise InvalidTokenError("Token is invalid")
        return payload


def _bearer_token(authorization: str | None) -> str:
    if authorization is None:
        raise InvalidTokenError("Missing bearer token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        raise InvalidTokenError("Missing bearer token")
    return token.strip()
