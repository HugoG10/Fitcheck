from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Protocol
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from pydantic import ValidationError

from app.schemas.wardrobe import ClassificationSuggestion

CLASSIFY_PROMPT = """Classify the clothing item in this photo.
Return only the requested fields.
Use the allowed category and formality values.
If a field is uncertain, still give your best value and list that field name in uncertain_fields.
Do not invent a garment that is not visible."""


class ClassificationUnavailableError(RuntimeError):
    """Raised when the model provider is not configured or unreachable."""


class ClassificationInvalidError(RuntimeError):
    """Raised when the model response cannot be trusted."""


@dataclass(frozen=True)
class ClassificationResult:
    suggestion: ClassificationSuggestion
    model: str
    input_tokens: int | None
    output_tokens: int | None
    latency_ms: int


class ClothingClassifier(Protocol):
    def classify(self, image: bytes, content_type: str) -> ClassificationResult: ...


class OpenAIClothingClassifier:
    def __init__(self, api_key: str | None, model: str) -> None:
        self.api_key = api_key
        self.model = model

    @property
    def configured(self) -> bool:
        return bool(self.api_key)

    def classify(self, image: bytes, content_type: str) -> ClassificationResult:
        if not self.api_key:
            raise ClassificationUnavailableError("Classification is not configured")

        import base64
        import time

        encoded = base64.b64encode(image).decode("ascii")
        payload = {
            "model": self.model,
            "reasoning": {"effort": "none"},
            "input": [
                {
                    "role": "user",
                    "content": [
                        {"type": "input_text", "text": CLASSIFY_PROMPT},
                        {
                            "type": "input_image",
                            "image_url": f"data:{content_type};base64,{encoded}",
                        },
                    ],
                }
            ],
            "text": {
                "format": {
                    "type": "json_schema",
                    "name": "clothing_classification",
                    "strict": True,
                    "schema": _schema(),
                }
            },
        }
        started = time.monotonic()
        try:
            response = self._post(payload)
        except TimeoutError:
            response = self._post(payload)
        latency_ms = int((time.monotonic() - started) * 1000)
        suggestion = _parse_suggestion(response)
        usage = response.get("usage") if isinstance(response, dict) else None
        input_tokens = None
        output_tokens = None
        if isinstance(usage, dict):
            input_tokens = _optional_int(usage.get("input_tokens"))
            output_tokens = _optional_int(usage.get("output_tokens"))
        return ClassificationResult(
            suggestion=suggestion,
            model=self.model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_ms=latency_ms,
        )

    def _post(self, payload: dict[str, Any]) -> dict[str, Any]:
        assert self.api_key is not None
        request = Request(
            "https://api.openai.com/v1/responses",
            data=json.dumps(payload).encode("utf-8"),
            method="POST",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
        )
        try:
            with urlopen(request, timeout=30) as response:
                body = json.loads(response.read().decode("utf-8"))
        except HTTPError as error:
            raise ClassificationUnavailableError("Classification failed") from error
        except TimeoutError:
            raise
        except (URLError, json.JSONDecodeError) as error:
            raise ClassificationUnavailableError(
                "Classification is unavailable"
            ) from error
        if not isinstance(body, dict):
            raise ClassificationInvalidError("Classification returned an invalid body")
        return body


def _schema() -> dict[str, Any]:
    nullable_string = {"type": ["string", "null"]}
    return {
        "type": "object",
        "additionalProperties": False,
        "required": [
            "category",
            "subcategory",
            "primary_color",
            "secondary_colors",
            "pattern",
            "material",
            "style",
            "seasons",
            "formality",
            "uncertain_fields",
        ],
        "properties": {
            "category": {
                "type": ["string", "null"],
                "enum": [
                    "tops",
                    "bottoms",
                    "outerwear",
                    "shoes",
                    "accessories",
                    "dresses",
                    "one_piece",
                    None,
                ],
            },
            "subcategory": nullable_string,
            "primary_color": nullable_string,
            "secondary_colors": {"type": "array", "items": {"type": "string"}},
            "pattern": nullable_string,
            "material": nullable_string,
            "style": nullable_string,
            "seasons": {
                "type": "array",
                "items": {
                    "type": "string",
                    "enum": ["spring", "summer", "fall", "winter"],
                },
            },
            "formality": {
                "type": ["string", "null"],
                "enum": [
                    "casual",
                    "smart_casual",
                    "business",
                    "formal",
                    "athletic",
                    None,
                ],
            },
            "uncertain_fields": {"type": "array", "items": {"type": "string"}},
        },
    }


def _parse_suggestion(response: dict[str, Any]) -> ClassificationSuggestion:
    text = _output_text(response)
    try:
        payload = json.loads(text)
        return ClassificationSuggestion.model_validate(payload)
    except (json.JSONDecodeError, ValidationError) as error:
        raise ClassificationInvalidError(
            "Classification returned invalid data"
        ) from error


def _output_text(response: dict[str, Any]) -> str:
    output = response.get("output")
    if isinstance(output, list):
        for item in output:
            if not isinstance(item, dict):
                continue
            content = item.get("content")
            if not isinstance(content, list):
                continue
            for part in content:
                if isinstance(part, dict) and isinstance(part.get("text"), str):
                    return str(part["text"])
    text = response.get("output_text")
    if isinstance(text, str) and text:
        return text
    raise ClassificationInvalidError("Classification returned no text")


def _optional_int(value: object) -> int | None:
    return value if isinstance(value, int) else None
