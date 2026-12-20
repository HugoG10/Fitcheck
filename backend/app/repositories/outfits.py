from __future__ import annotations

import json
from builtins import list as List
from dataclasses import dataclass
from datetime import datetime
from uuid import uuid4

import psycopg
from psycopg.rows import dict_row

from app.core.auth import AuthenticatedUser
from app.repositories.wardrobe import WardrobeRepository
from app.schemas.outfits import (
    FeedbackRequest,
    OutfitCreate,
    OutfitFeedback,
    OutfitListResponse,
    OutfitRecord,
    OutfitSource,
    OutfitUpdate,
)
from app.schemas.wardrobe import WardrobeItem


class OutfitUnavailableError(RuntimeError):
    """Raised when outfit storage is not configured or unreachable."""


class OutfitNotFoundError(RuntimeError):
    """Raised when the outfit or a clothing item does not belong to the caller."""


@dataclass
class OutfitRepository:
    database_url: str | None
    wardrobe: WardrobeRepository

    def list(
        self,
        user: AuthenticatedUser,
        *,
        favorite: bool | None,
        limit: int,
        offset: int,
    ) -> OutfitListResponse:
        clauses = ["user_id = %s"]
        params: list[object] = [user.id]
        if favorite is not None:
            clauses.append("favorite = %s")
            params.append(favorite)
        where = " and ".join(clauses)
        with self._connection(user) as connection:
            total_row = connection.execute(
                f"select count(*) as total from public.outfits where {where}",
                params,
            ).fetchone()
            rows = connection.execute(
                f"""
                select *
                from public.outfits
                where {where}
                order by created_at desc
                limit %s offset %s
                """,
                [*params, limit, offset],
            ).fetchall()
            records = [self._to_record(connection, user, row) for row in rows]
        total = _as_int(total_row["total"]) if total_row else 0
        return OutfitListResponse(
            items=records, total=total, limit=limit, offset=offset
        )

    def get(self, user: AuthenticatedUser, outfit_id: str) -> OutfitRecord:
        with self._connection(user) as connection:
            row = self._fetch(connection, user.id, outfit_id)
            return self._to_record(connection, user, row)

    def create(self, user: AuthenticatedUser, payload: OutfitCreate) -> OutfitRecord:
        items = self._owned_items(user, payload.item_ids)
        outfit_id = str(uuid4())
        with self._connection(user) as connection:
            connection.execute(
                """
                insert into public.outfits (
                  id, user_id, name, source, occasion, explanation
                ) values (%s, %s, %s, %s, %s, %s)
                """,
                (
                    outfit_id,
                    user.id,
                    payload.name,
                    payload.source,
                    payload.occasion,
                    payload.explanation,
                ),
            )
            for position, item in enumerate(items):
                connection.execute(
                    """
                    insert into public.outfit_items (
                      outfit_id, wardrobe_item_id, position
                    ) values (%s, %s, %s)
                    """,
                    (outfit_id, item.id, position),
                )
            connection.commit()
            row = self._fetch(connection, user.id, outfit_id)
            return self._to_record(connection, user, row)

    def update(
        self, user: AuthenticatedUser, outfit_id: str, payload: OutfitUpdate
    ) -> OutfitRecord:
        with self._connection(user) as connection:
            self._fetch(connection, user.id, outfit_id)
            connection.execute(
                """
                update public.outfits
                set
                  name = coalesce(%s, name),
                  favorite = coalesce(%s, favorite)
                where user_id = %s and id = %s
                """,
                (payload.name, payload.favorite, user.id, outfit_id),
            )
            connection.commit()
            row = self._fetch(connection, user.id, outfit_id)
            return self._to_record(connection, user, row)

    def delete(self, user: AuthenticatedUser, outfit_id: str) -> None:
        with self._connection(user) as connection:
            self._fetch(connection, user.id, outfit_id)
            connection.execute(
                "delete from public.outfits where user_id = %s and id = %s",
                (user.id, outfit_id),
            )
            connection.commit()

    def save_feedback(
        self, user: AuthenticatedUser, outfit_id: str, payload: FeedbackRequest
    ) -> OutfitRecord:
        with self._connection(user) as connection:
            self._fetch(connection, user.id, outfit_id)
            connection.execute(
                """
                insert into public.outfit_feedback (
                  user_id, outfit_id, liked, rating, note
                ) values (%s, %s, %s, %s, %s)
                on conflict (user_id, outfit_id) do update
                set
                  liked = excluded.liked,
                  rating = excluded.rating,
                  note = excluded.note
                """,
                (user.id, outfit_id, payload.liked, payload.rating, payload.note),
            )
            connection.commit()
            row = self._fetch(connection, user.id, outfit_id)
            return self._to_record(connection, user, row)

    def generations_today(self, user: AuthenticatedUser) -> int:
        with self._connection(user) as connection:
            row = connection.execute(
                """
                select count(*) as total
                from public.ai_usage
                where user_id = %s
                  and operation = 'generate'
                  and created_at >= now() - interval '1 day'
                """,
                (user.id,),
            ).fetchone()
        return _as_int(row["total"]) if row else 0

    def record_usage(
        self,
        user: AuthenticatedUser,
        *,
        model: str | None,
        input_tokens: int | None,
        output_tokens: int | None,
        latency_ms: int | None,
        status: str,
    ) -> None:
        with self._connection(user) as connection:
            connection.execute(
                """
                insert into public.ai_usage (
                  user_id, operation, model, input_tokens, output_tokens,
                  latency_ms, status
                ) values (%s, 'generate', %s, %s, %s, %s, %s)
                """,
                (user.id, model, input_tokens, output_tokens, latency_ms, status),
            )
            connection.commit()

    def owned_items(
        self, user: AuthenticatedUser, item_ids: List[str]
    ) -> List[WardrobeItem]:
        return self._owned_items(user, item_ids)

    def _owned_items(
        self, user: AuthenticatedUser, item_ids: List[str]
    ) -> List[WardrobeItem]:
        owned = {item.id: item for item in self.wardrobe.list_owned(user)}
        items: List[WardrobeItem] = []
        for item_id in item_ids:
            item = owned.get(item_id)
            if item is None:
                raise OutfitNotFoundError
            items.append(item)
        return items

    def _fetch(
        self,
        connection: psycopg.Connection[dict[str, object]],
        user_id: str,
        outfit_id: str,
    ) -> dict[str, object]:
        row = connection.execute(
            """
            select *
            from public.outfits
            where user_id = %s and id = %s
            """,
            (user_id, outfit_id),
        ).fetchone()
        if row is None:
            raise OutfitNotFoundError
        return row

    def _to_record(
        self,
        connection: psycopg.Connection[dict[str, object]],
        user: AuthenticatedUser,
        row: dict[str, object],
    ) -> OutfitRecord:
        item_rows = connection.execute(
            """
            select wardrobe_item_id
            from public.outfit_items
            where outfit_id = %s
            order by position
            """,
            (str(row["id"]),),
        ).fetchall()
        owned = {item.id: item for item in self.wardrobe.list_owned(user)}
        items: List[WardrobeItem] = []
        for item_row in item_rows:
            item = owned.get(str(item_row["wardrobe_item_id"]))
            if item is not None:
                items.append(item)
        feedback_row = connection.execute(
            """
            select liked, rating, note
            from public.outfit_feedback
            where user_id = %s and outfit_id = %s
            """,
            (user.id, str(row["id"])),
        ).fetchone()
        feedback = None
        if feedback_row is not None:
            rating = feedback_row.get("rating")
            feedback = OutfitFeedback(
                liked=feedback_row.get("liked")
                if isinstance(feedback_row.get("liked"), bool)
                else None,
                rating=rating if isinstance(rating, int) else None,
                note=feedback_row.get("note")
                if isinstance(feedback_row.get("note"), str)
                else None,
            )
        source = _source(row.get("source"))
        return OutfitRecord(
            id=str(row["id"]),
            name=_optional_str(row.get("name")),
            source=source,
            favorite=bool(row.get("favorite")),
            occasion=_optional_str(row.get("occasion")),
            explanation=_optional_str(row.get("explanation")),
            items=items,
            feedback=feedback,
            created_at=_timestamp(row.get("created_at")),
            updated_at=_timestamp(row.get("updated_at")),
        )

    def _connection(
        self, user: AuthenticatedUser
    ) -> psycopg.Connection[dict[str, object]]:
        if self.database_url is None:
            raise OutfitUnavailableError("Outfit storage is not configured")
        try:
            connection = psycopg.connect(self.database_url, row_factory=dict_row)
        except psycopg.Error as error:
            raise OutfitUnavailableError("Outfit storage is unavailable") from error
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


def _as_int(value: object) -> int:
    if isinstance(value, int):
        return value
    raise OutfitUnavailableError("Outfit storage is unavailable")


def _source(value: object) -> OutfitSource:
    if value in {"generated", "manual", "fallback"}:
        return value
    raise OutfitUnavailableError("Outfit storage is unavailable")


def _optional_str(value: object) -> str | None:
    return value if isinstance(value, str) else None


def _timestamp(value: object) -> str:
    if isinstance(value, datetime):
        return value.isoformat()
    return str(value)
