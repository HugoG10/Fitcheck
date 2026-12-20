from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


class StorageUnavailableError(RuntimeError):
    """Raised when wardrobe storage is not configured or unreachable."""


class WardrobeStorage:
    def __init__(
        self,
        supabase_url: str | None,
        anon_key: str | None,
        signed_url_ttl_seconds: int,
    ) -> None:
        self.supabase_url = supabase_url
        self.anon_key = anon_key
        self.signed_url_ttl_seconds = signed_url_ttl_seconds

    @property
    def configured(self) -> bool:
        return bool(self.supabase_url and self.anon_key)

    def upload(
        self, access_token: str, path: str, data: bytes, content_type: str
    ) -> None:
        self._request(
            "POST",
            f"/storage/v1/object/wardrobe/{quote(path)}",
            access_token,
            data=data,
            content_type=content_type,
        )

    def download(self, access_token: str, path: str) -> bytes:
        payload = self._request(
            "GET",
            f"/storage/v1/object/wardrobe/{quote(path)}",
            access_token,
            expect_json=False,
        )
        if not isinstance(payload, bytes):
            raise StorageUnavailableError("Wardrobe image could not be read")
        return payload

    def delete(self, access_token: str, path: str) -> None:
        self._request(
            "DELETE",
            "/storage/v1/object/wardrobe",
            access_token,
            payload={"prefixes": [path]},
        )

    def signed_url(self, access_token: str, path: str) -> str:
        payload = self._request(
            "POST",
            f"/storage/v1/object/sign/wardrobe/{quote(path)}",
            access_token,
            payload={"expiresIn": self.signed_url_ttl_seconds},
        )
        if not isinstance(payload, dict):
            raise StorageUnavailableError("Could not sign the image URL")
        signed = payload.get("signedURL") or payload.get("signedUrl")
        if not isinstance(signed, str) or not signed:
            raise StorageUnavailableError("Could not sign the image URL")
        if signed.startswith("http"):
            return signed
        assert self.supabase_url is not None
        return f"{self.supabase_url}/storage/v1{signed}"

    def _request(
        self,
        method: str,
        path: str,
        access_token: str,
        *,
        data: bytes | None = None,
        payload: dict[str, object] | None = None,
        content_type: str = "application/json",
        expect_json: bool = True,
    ) -> object:
        if not self.configured or self.supabase_url is None or self.anon_key is None:
            raise StorageUnavailableError("Wardrobe storage is not configured")
        body = data
        if payload is not None:
            body = json.dumps(payload).encode("utf-8")
        request = Request(
            f"{self.supabase_url}{path}",
            data=body,
            method=method,
            headers={
                "Authorization": f"Bearer {access_token}",
                "apikey": self.anon_key,
                "Content-Type": content_type,
            },
        )
        try:
            with urlopen(request, timeout=20) as response:
                raw = response.read()
        except HTTPError as error:
            raise StorageUnavailableError("Wardrobe storage request failed") from error
        except (URLError, TimeoutError) as error:
            raise StorageUnavailableError("Wardrobe storage is unavailable") from error
        if not expect_json:
            return raw
        if not raw:
            return None
        return json.loads(raw.decode("utf-8"))
