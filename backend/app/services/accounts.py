from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from app.core.auth import AuthenticatedUser
from app.repositories.profiles import ProfileRepository, ProfileUnavailableError


class AccountDeletionUnavailableError(RuntimeError):
    """Raised when account deletion cannot reach Auth or Storage."""


class AccountDeletionService:
    def __init__(
        self,
        repository: ProfileRepository,
        supabase_url: str | None,
        service_role_key: str | None,
    ) -> None:
        self.repository = repository
        self.supabase_url = supabase_url
        self.service_role_key = service_role_key

    def delete(self, user: AuthenticatedUser) -> None:
        if not self.supabase_url or not self.service_role_key:
            raise AccountDeletionUnavailableError("Account deletion is not configured")
        self._delete_storage(user.id)
        try:
            self.repository.delete_owned_rows(user)
        except ProfileUnavailableError as error:
            raise AccountDeletionUnavailableError(
                "Account data could not be deleted"
            ) from error
        self._delete_auth_user(user.id)

    def _delete_storage(self, user_id: str) -> None:
        assert self.supabase_url is not None
        assert self.service_role_key is not None
        names = self._object_paths(user_id)
        if not names:
            return
        self._request(
            "DELETE",
            f"{self.supabase_url}/storage/v1/object/wardrobe",
            {"prefixes": names},
        )

    def _object_paths(self, prefix: str) -> list[str]:
        paths: list[str] = []
        offset = 0
        while True:
            listed = self._request(
                "POST",
                f"{self.supabase_url}/storage/v1/object/list/wardrobe",
                {"prefix": prefix, "limit": 1000, "offset": offset},
            )
            if not isinstance(listed, list) or not listed:
                break
            for entry in listed:
                if not isinstance(entry, dict) or not isinstance(
                    entry.get("name"), str
                ):
                    continue
                child = f"{prefix}/{entry['name']}"
                # Folder entries have no object id. Recurse so nested originals are removed.
                if entry.get("id") is None:
                    paths.extend(self._object_paths(child))
                else:
                    paths.append(child)
            if len(listed) < 1000:
                break
            offset += 1000
        return paths

    def _delete_auth_user(self, user_id: str) -> None:
        assert self.supabase_url is not None
        self._request("DELETE", f"{self.supabase_url}/auth/v1/admin/users/{user_id}")

    def _request(
        self, method: str, url: str, payload: dict[str, object] | None = None
    ) -> object:
        assert self.service_role_key is not None
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        request = Request(
            url,
            data=body,
            method=method,
            headers={
                "Authorization": f"Bearer {self.service_role_key}",
                "apikey": self.service_role_key,
                "Content-Type": "application/json",
            },
        )
        try:
            with urlopen(request, timeout=10) as response:
                raw = response.read().decode("utf-8")
        except HTTPError as error:
            raise AccountDeletionUnavailableError("Account deletion failed") from error
        except (URLError, TimeoutError) as error:
            raise AccountDeletionUnavailableError(
                "Account deletion is unavailable"
            ) from error
        if not raw:
            return None
        return json.loads(raw)
