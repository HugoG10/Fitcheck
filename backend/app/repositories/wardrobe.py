from __future__ import annotations

import json
from builtins import list as List
from dataclasses import dataclass
from datetime import datetime
from uuid import uuid4

import psycopg
from psycopg.rows import dict_row

from app.core.auth import AuthenticatedUser
from app.schemas.wardrobe import (
    ClassificationSuggestion,
    WardrobeItem,
    WardrobeListResponse,
    WardrobeUpdate,
)
from app.services.storage import StorageUnavailableError, WardrobeStorage


class WardrobeUnavailableError(RuntimeError):
    """Raised when wardrobe storage is not configured or unreachable."""


class WardrobeNotFoundError(RuntimeError):
    """Raised when the item does not belong to the caller."""


@dataclass
class WardrobeFilters:
    q: str | None = None
    category: str | None = None
    color: str | None = None
    style: str | None = None
    season: str | None = None
    favorite: bool | None = None
    limit: int = 24
    offset: int = 0


@dataclass
class WardrobeRepository:
    database_url: str | None
    storage: WardrobeStorage

    def list(
        self, user: AuthenticatedUser, filters: WardrobeFilters
    ) -> WardrobeListResponse:
        clauses = ["user_id = %s"]
        params: list[object] = [user.id]
        if filters.q:
            clauses.append(
                """(
                  coalesce(name, '') ilike %s
                  or coalesce(category, '') ilike %s
                  or coalesce(primary_color, '') ilike %s
                  or coalesce(style, '') ilike %s
                  or coalesce(subcategory, '') ilike %s
                )"""
            )
            needle = f"%{filters.q}%"
            params.extend([needle, needle, needle, needle, needle])
        if filters.category:
            clauses.append("category = %s")
            params.append(filters.category)
        if filters.color:
            clauses.append("(primary_color ilike %s or %s = any(secondary_colors))")
            params.extend([filters.color, filters.color])
        if filters.style:
            clauses.append("style ilike %s")
            params.append(filters.style)
        if filters.season:
            clauses.append("%s = any(seasons)")
            params.append(filters.season)
        if filters.favorite is not None:
            clauses.append("favorite = %s")
            params.append(filters.favorite)

        where = " and ".join(clauses)
        with self._connection(user) as connection:
            total_row = connection.execute(
                f"select count(*) as total from public.wardrobe_items where {where}",
                params,
            ).fetchone()
            rows = connection.execute(
                f"""
                select *
                from public.wardrobe_items
                where {where}
                order by created_at desc
                limit %s offset %s
                """,
                [*params, filters.limit, filters.offset],
            ).fetchall()
        items = [self._to_item(user, row) for row in rows]
        total = _as_int(total_row["total"]) if total_row else 0
        return WardrobeListResponse(
            items=items,
            total=total,
            limit=filters.limit,
            offset=filters.offset,
        )

    def get(self, user: AuthenticatedUser, item_id: str) -> WardrobeItem:
        with self._connection(user) as connection:
            row = self._fetch(connection, user.id, item_id)
        return self._to_item(user, row)

    def create(
        self,
        user: AuthenticatedUser,
        image_path: str,
        name: str | None,
    ) -> WardrobeItem:
        item_id = image_path.split("/")[1]
        with self._connection(user) as connection:
            connection.execute(
                """
                insert into public.wardrobe_items (
                  id, user_id, name, image_path, classification_status
                ) values (%s, %s, %s, %s, 'pending')
                """,
                (item_id, user.id, name, image_path),
            )
            connection.commit()
            row = self._fetch(connection, user.id, item_id)
        return self._to_item(user, row)

    def update(
        self, user: AuthenticatedUser, item_id: str, payload: WardrobeUpdate
    ) -> WardrobeItem:
        fields = payload.model_dump(exclude_unset=True)
        if not fields:
            return self.get(user, item_id)
        assignments = []
        values: list[object] = []
        for key, value in fields.items():
            assignments.append(f"{key} = %s")
            values.append(value)
        edited_classification = any(
            key != "favorite" and key != "name" for key in fields
        )
        if edited_classification:
            assignments.append("classification_status = 'manual'")
        values.extend([user.id, item_id])
        with self._connection(user) as connection:
            updated = connection.execute(
                f"""
                update public.wardrobe_items
                set {", ".join(assignments)}
                where user_id = %s and id = %s
                returning id
                """,
                values,
            ).fetchone()
            if updated is None:
                raise WardrobeNotFoundError
            connection.commit()
            row = self._fetch(connection, user.id, item_id)
        return self._to_item(user, row)

    def apply_classification(
        self,
        user: AuthenticatedUser,
        item_id: str,
        suggestion: ClassificationSuggestion,
        status: str,
    ) -> WardrobeItem:
        uncertain = set(suggestion.uncertain_fields)
        confirmed = {
            "category": None if "category" in uncertain else suggestion.category,
            "subcategory": None
            if "subcategory" in uncertain
            else suggestion.subcategory,
            "primary_color": None
            if "primary_color" in uncertain
            else suggestion.primary_color,
            "secondary_colors": []
            if "secondary_colors" in uncertain
            else suggestion.secondary_colors,
            "pattern": None if "pattern" in uncertain else suggestion.pattern,
            "material": None if "material" in uncertain else suggestion.material,
            "style": None if "style" in uncertain else suggestion.style,
            "seasons": [] if "seasons" in uncertain else suggestion.seasons,
            "formality": None if "formality" in uncertain else suggestion.formality,
        }
        with self._connection(user) as connection:
            updated = connection.execute(
                """
                update public.wardrobe_items
                set
                  category = %s,
                  subcategory = %s,
                  primary_color = %s,
                  secondary_colors = %s,
                  pattern = %s,
                  material = %s,
                  style = %s,
                  seasons = %s,
                  formality = %s,
                  classification_status = %s,
                  classification_suggestions = %s::jsonb
                where user_id = %s and id = %s
                returning id
                """,
                (
                    confirmed["category"],
                    confirmed["subcategory"],
                    confirmed["primary_color"],
                    confirmed["secondary_colors"],
                    confirmed["pattern"],
                    confirmed["material"],
                    confirmed["style"],
                    confirmed["seasons"],
                    confirmed["formality"],
                    status,
                    suggestion.model_dump_json(),
                    user.id,
                    item_id,
                ),
            ).fetchone()
            if updated is None:
                raise WardrobeNotFoundError
            connection.commit()
            row = self._fetch(connection, user.id, item_id)
        return self._to_item(user, row)

    def mark_classification(
        self, user: AuthenticatedUser, item_id: str, status: str
    ) -> None:
        with self._connection(user) as connection:
            connection.execute(
                """
                update public.wardrobe_items
                set classification_status = %s
                where user_id = %s and id = %s
                """,
                (status, user.id, item_id),
            )
            connection.commit()

    def delete(self, user: AuthenticatedUser, item_id: str) -> str:
        with self._connection(user) as connection:
            row = self._fetch(connection, user.id, item_id)
            connection.execute(
                "delete from public.wardrobe_items where user_id = %s and id = %s",
                (user.id, item_id),
            )
            connection.commit()
        return str(row["image_path"])

    def image_bytes(self, user: AuthenticatedUser, item_id: str) -> tuple[bytes, str]:
        with self._connection(user) as connection:
            row = self._fetch(connection, user.id, item_id)
        path = str(row["image_path"])
        data = self.storage.download(user.access_token, path)
        content_type = "image/jpeg"
        if path.endswith(".png"):
            content_type = "image/png"
        elif path.endswith(".webp"):
            content_type = "image/webp"
        return data, content_type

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
                ) values (%s, 'classify', %s, %s, %s, %s, %s)
                """,
                (
                    user.id,
                    model,
                    input_tokens,
                    output_tokens,
                    latency_ms,
                    status,
                ),
            )
            connection.commit()

    def list_owned(self, user: AuthenticatedUser) -> List[WardrobeItem]:
        with self._connection(user) as connection:
            rows = connection.execute(
                """
                select *
                from public.wardrobe_items
                where user_id = %s
                order by created_at desc
                limit 200
                """,
                (user.id,),
            ).fetchall()
        return [self._to_item(user, row) for row in rows]

    def classifications_today(self, user: AuthenticatedUser) -> int:
        with self._connection(user) as connection:
            row = connection.execute(
                """
                select count(*) as total
                from public.ai_usage
                where user_id = %s
                  and operation = 'classify'
                  and created_at >= now() - interval '1 day'
                """,
                (user.id,),
            ).fetchone()
        return _as_int(row["total"]) if row else 0

    def new_image_path(self, user_id: str, extension: str) -> tuple[str, str]:
        item_id = str(uuid4())
        return item_id, f"{user_id}/{item_id}/original.{extension}"

    def _fetch(
        self,
        connection: psycopg.Connection[dict[str, object]],
        user_id: str,
        item_id: str,
    ) -> dict[str, object]:
        row = connection.execute(
            """
            select *
            from public.wardrobe_items
            where user_id = %s and id = %s
            """,
            (user_id, item_id),
        ).fetchone()
        if row is None:
            raise WardrobeNotFoundError
        return row

    def _to_item(self, user: AuthenticatedUser, row: dict[str, object]) -> WardrobeItem:
        suggestions = row.get("classification_suggestions") or {}
        if isinstance(suggestions, str):
            suggestions = json.loads(suggestions)
        image_url = None
        try:
            image_url = self.storage.signed_url(
                user.access_token, str(row["image_path"])
            )
        except StorageUnavailableError:
            image_url = None
        return WardrobeItem(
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
            classification_suggestions=ClassificationSuggestion.model_validate(
                suggestions if isinstance(suggestions, dict) else {}
            ),
            image_url=image_url,
            created_at=_timestamp(row.get("created_at")),
            updated_at=_timestamp(row.get("updated_at")),
        )

    def _connection(
        self, user: AuthenticatedUser
    ) -> psycopg.Connection[dict[str, object]]:
        if self.database_url is None:
            raise WardrobeUnavailableError("Wardrobe storage is not configured")
        try:
            connection = psycopg.connect(self.database_url, row_factory=dict_row)
        except psycopg.Error as error:
            raise WardrobeUnavailableError("Wardrobe storage is unavailable") from error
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
    raise WardrobeUnavailableError("Wardrobe storage is unavailable")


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
