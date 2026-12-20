from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime

import psycopg
from psycopg.rows import dict_row

from app.core.auth import AuthenticatedUser
from app.repositories.profiles import ProfileRepository, ProfileUnavailableError
from app.schemas.export import (
    AccountExport,
    ExportOutfit,
    ExportUsage,
    ExportWardrobeItem,
)


class ExportUnavailableError(RuntimeError):
    """Raised when export storage is not configured or unreachable."""


@dataclass
class ExportRepository:
    database_url: str | None
    profiles: ProfileRepository

    def build(self, user: AuthenticatedUser) -> AccountExport:
        try:
            profile = self.profiles.get(user)
        except ProfileUnavailableError as error:
            raise ExportUnavailableError("Export storage is unavailable") from error
        with self._connection(user) as connection:
            wardrobe_rows = connection.execute(
                """
                select *
                from public.wardrobe_items
                where user_id = %s
                order by created_at
                """,
                (user.id,),
            ).fetchall()
            outfit_rows = connection.execute(
                """
                select *
                from public.outfits
                where user_id = %s
                order by created_at
                """,
                (user.id,),
            ).fetchall()
            outfits: list[ExportOutfit] = []
            for row in outfit_rows:
                item_rows = connection.execute(
                    """
                    select wardrobe_item_id::text as wardrobe_item_id
                    from public.outfit_items
                    where outfit_id = %s
                    order by position
                    """,
                    (str(row["id"]),),
                ).fetchall()
                feedback = connection.execute(
                    """
                    select liked, rating, note
                    from public.outfit_feedback
                    where user_id = %s and outfit_id = %s
                    """,
                    (user.id, str(row["id"])),
                ).fetchone()
                outfits.append(
                    ExportOutfit(
                        id=str(row["id"]),
                        name=_optional_str(row.get("name")),
                        source=str(row["source"]),
                        favorite=bool(row.get("favorite")),
                        occasion=_optional_str(row.get("occasion")),
                        explanation=_optional_str(row.get("explanation")),
                        item_ids=[str(item["wardrobe_item_id"]) for item in item_rows],
                        feedback=_feedback(feedback),
                        created_at=_timestamp(row.get("created_at")),
                        updated_at=_timestamp(row.get("updated_at")),
                    )
                )
            usage_rows = connection.execute(
                """
                select operation, model, status, created_at
                from public.ai_usage
                where user_id = %s
                order by created_at
                """,
                (user.id,),
            ).fetchall()
        return AccountExport(
            exported_at=datetime.now(UTC).isoformat(),
            profile=profile,
            wardrobe_items=[_wardrobe(row) for row in wardrobe_rows],
            outfits=outfits,
            ai_usage=[
                ExportUsage(
                    operation=str(row["operation"]),
                    model=_optional_str(row.get("model")),
                    status=str(row["status"]),
                    created_at=_timestamp(row.get("created_at")),
                )
                for row in usage_rows
            ],
        )

    def _connection(
        self, user: AuthenticatedUser
    ) -> psycopg.Connection[dict[str, object]]:
        if self.database_url is None:
            raise ExportUnavailableError("Export storage is not configured")
        try:
            connection = psycopg.connect(self.database_url, row_factory=dict_row)
        except psycopg.Error as error:
            raise ExportUnavailableError("Export storage is unavailable") from error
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


def _wardrobe(row: dict[str, object]) -> ExportWardrobeItem:
    return ExportWardrobeItem(
        id=str(row["id"]),
        name=_optional_str(row.get("name")),
        category=_optional_str(row.get("category")),
        subcategory=_optional_str(row.get("subcategory")),
        primary_color=_optional_str(row.get("primary_color")),
        secondary_colors=_str_list(row.get("secondary_colors")),
        pattern=_optional_str(row.get("pattern")),
        material=_optional_str(row.get("material")),
        style=_optional_str(row.get("style")),
        seasons=_str_list(row.get("seasons")),
        formality=_optional_str(row.get("formality")),
        favorite=bool(row.get("favorite")),
        classification_status=str(row.get("classification_status")),
        image_path=str(row["image_path"]),
        created_at=_timestamp(row.get("created_at")),
        updated_at=_timestamp(row.get("updated_at")),
    )


def _feedback(row: dict[str, object] | None) -> dict[str, object] | None:
    if row is None:
        return None
    return {
        "liked": row.get("liked") if isinstance(row.get("liked"), bool) else None,
        "rating": row.get("rating") if isinstance(row.get("rating"), int) else None,
        "note": row.get("note") if isinstance(row.get("note"), str) else None,
    }


def _optional_str(value: object) -> str | None:
    return value if isinstance(value, str) else None


def _str_list(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, str)]


def _timestamp(value: object) -> str:
    if isinstance(value, datetime):
        return value.isoformat()
    return str(value)
