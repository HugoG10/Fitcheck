from __future__ import annotations

import json
from dataclasses import dataclass

import psycopg
from psycopg.rows import dict_row

from app.core.auth import AuthenticatedUser
from app.schemas.profile import ProfileResponse, ProfileUpdate, StylePreferences


class ProfileUnavailableError(RuntimeError):
    """Raised when profile storage is not configured or unreachable."""


class ProfileValidationError(RuntimeError):
    """Raised when an onboarding update is incomplete."""


@dataclass
class ProfileRepository:
    database_url: str | None

    def get(self, user: AuthenticatedUser) -> ProfileResponse:
        with self._connection(user) as connection:
            self._ensure_rows(connection, user.id)
            return self._read(connection, user)

    def update(
        self, user: AuthenticatedUser, payload: ProfileUpdate
    ) -> ProfileResponse:
        with self._connection(user) as connection:
            self._ensure_rows(connection, user.id)
            current = self._read(connection, user)
            preferences = payload.preferences or current.preferences

            if payload.complete_onboarding and not preferences.aesthetics:
                raise ProfileValidationError(
                    "Choose at least one aesthetic before finishing onboarding."
                )

            connection.execute(
                """
                update public.profiles
                set
                  display_name = coalesce(%s, display_name),
                  city = coalesce(%s, city),
                  onboarding_completed_at = case
                    when %s then coalesce(onboarding_completed_at, now())
                    else onboarding_completed_at
                  end,
                  onboarding_skipped_at = case
                    when %s then coalesce(onboarding_skipped_at, now())
                    else onboarding_skipped_at
                  end
                where id = %s
                """,
                (
                    payload.display_name,
                    payload.city,
                    payload.complete_onboarding,
                    payload.skip_onboarding,
                    user.id,
                ),
            )
            # Allow explicit clears by sending empty strings, which validators turn into None.
            if "display_name" in payload.model_fields_set:
                connection.execute(
                    "update public.profiles set display_name = %s where id = %s",
                    (payload.display_name, user.id),
                )
            if "city" in payload.model_fields_set:
                connection.execute(
                    "update public.profiles set city = %s where id = %s",
                    (payload.city, user.id),
                )
            if payload.preferences is not None:
                connection.execute(
                    """
                    update public.style_preferences
                    set
                      aesthetics = %s,
                      favorite_colors = %s,
                      preferred_fits = %s,
                      typical_occasions = %s,
                      styling_goals = %s
                    where user_id = %s
                    """,
                    (
                        preferences.aesthetics,
                        preferences.favorite_colors,
                        preferences.preferred_fits,
                        preferences.typical_occasions,
                        preferences.styling_goals,
                        user.id,
                    ),
                )
            connection.commit()
            return self._read(connection, user)

    def delete_owned_rows(self, user: AuthenticatedUser) -> None:
        with self._connection(user) as connection:
            connection.execute("delete from public.profiles where id = %s", (user.id,))
            connection.commit()

    def _connection(
        self, user: AuthenticatedUser
    ) -> psycopg.Connection[dict[str, object]]:
        if self.database_url is None:
            raise ProfileUnavailableError("Profile storage is not configured")
        try:
            connection = psycopg.connect(self.database_url, row_factory=dict_row)
        except psycopg.Error as error:
            raise ProfileUnavailableError("Profile storage is unavailable") from error
        claims = json.dumps(
            {"sub": user.id, "role": "authenticated", "email": user.email}
        )
        connection.execute(
            "select set_config('request.jwt.claims', %s, true)", (claims,)
        )
        connection.execute(
            "select set_config('request.jwt.claim.sub', %s, true)", (user.id,)
        )
        connection.execute("set local role authenticated")
        return connection

    def _ensure_rows(
        self, connection: psycopg.Connection[dict[str, object]], user_id: str
    ) -> None:
        connection.execute(
            "insert into public.profiles (id) values (%s) on conflict (id) do nothing",
            (user_id,),
        )
        connection.execute(
            """
            insert into public.style_preferences (user_id)
            values (%s)
            on conflict (user_id) do nothing
            """,
            (user_id,),
        )

    def _read(
        self,
        connection: psycopg.Connection[dict[str, object]],
        user: AuthenticatedUser,
    ) -> ProfileResponse:
        row = connection.execute(
            """
            select
              p.id::text as id,
              p.display_name,
              p.city,
              p.onboarding_completed_at is not null as onboarding_completed,
              p.onboarding_skipped_at is not null as onboarding_skipped,
              s.aesthetics,
              s.favorite_colors,
              s.preferred_fits,
              s.typical_occasions,
              s.styling_goals
            from public.profiles p
            join public.style_preferences s on s.user_id = p.id
            where p.id = %s
            """,
            (user.id,),
        ).fetchone()
        if row is None:
            raise ProfileUnavailableError("Profile storage is unavailable")
        return ProfileResponse(
            id=str(row["id"]),
            email=user.email,
            email_verified=user.email_verified,
            display_name=_optional_str(row["display_name"]),
            city=_optional_str(row["city"]),
            onboarding_completed=bool(row["onboarding_completed"]),
            onboarding_skipped=bool(row["onboarding_skipped"]),
            preferences=StylePreferences(
                aesthetics=_str_list(row["aesthetics"]),
                favorite_colors=_str_list(row["favorite_colors"]),
                preferred_fits=_str_list(row["preferred_fits"]),
                typical_occasions=_str_list(row["typical_occasions"]),
                styling_goals=_optional_str(row["styling_goals"]),
            ),
        )


def _optional_str(value: object) -> str | None:
    return value if isinstance(value, str) else None


def _str_list(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, str)]
