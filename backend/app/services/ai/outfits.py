from __future__ import annotations

import json
import time
from dataclasses import dataclass
from typing import Any, Protocol
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from pydantic import BaseModel, Field, ValidationError

OUTFIT_PROMPT = """Propose outfits using only the wardrobe item IDs provided.
Each outfit must be wearable: shoes plus either a top and bottom, or a dress or one-piece.
Include outerwear when the weather note asks for it.
Do not invent garments or IDs. Do not repeat an ID inside one outfit.
Explain each outfit from the listed clothes only."""


class OutfitProposalUnavailableError(RuntimeError):
    """Raised when the model provider is not configured or unreachable."""


class OutfitProposalInvalidError(RuntimeError):
    """Raised when the model response cannot be trusted."""


class ProposedOutfit(BaseModel):
    item_ids: list[str] = Field(min_length=1, max_length=8)
    name: str = Field(min_length=1, max_length=120)
    explanation: str = Field(min_length=1, max_length=500)
    advice: str = Field(min_length=1, max_length=280)
    weather_suitability: str = Field(min_length=1, max_length=280)


class OutfitProposal(BaseModel):
    outfits: list[ProposedOutfit] = Field(max_length=3)


@dataclass(frozen=True)
class OutfitProposalResult:
    proposal: OutfitProposal
    model: str
    input_tokens: int | None
    output_tokens: int | None
    latency_ms: int


class OutfitProposer(Protocol):
    def propose(self, prompt: str) -> OutfitProposalResult: ...


class OpenAIOutfitProposer:
    def __init__(self, api_key: str | None, model: str) -> None:
        self.api_key = api_key
        self.model = model

    @property
    def configured(self) -> bool:
        return bool(self.api_key)

    def propose(self, prompt: str) -> OutfitProposalResult:
        if not self.api_key:
            raise OutfitProposalUnavailableError("Outfit generation is not configured")
        payload = {
            "model": self.model,
            "reasoning": {"effort": "none"},
            "input": [
                {
                    "role": "user",
                    "content": [
                        {"type": "input_text", "text": OUTFIT_PROMPT},
                        {"type": "input_text", "text": prompt},
                    ],
                }
            ],
            "text": {
                "format": {
                    "type": "json_schema",
                    "name": "outfit_proposal",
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
        proposal = _parse(response)
        usage = response.get("usage") if isinstance(response, dict) else None
        input_tokens = None
        output_tokens = None
        if isinstance(usage, dict):
            input_tokens = _optional_int(usage.get("input_tokens"))
            output_tokens = _optional_int(usage.get("output_tokens"))
        return OutfitProposalResult(
            proposal=proposal,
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
            raise OutfitProposalUnavailableError("Outfit generation failed") from error
        except TimeoutError:
            raise
        except (URLError, json.JSONDecodeError) as error:
            raise OutfitProposalUnavailableError(
                "Outfit generation is unavailable"
            ) from error
        if not isinstance(body, dict):
            raise OutfitProposalInvalidError(
                "Outfit generation returned an invalid body"
            )
        return body


def build_prompt(
    *,
    occasion: str,
    notes: str | None,
    weather_note: str,
    pinned_ids: list[str],
    items: list[dict[str, object]],
    count: int,
) -> str:
    payload = {
        "occasion": occasion,
        "count": count,
        "notes": notes,
        "weather": weather_note,
        "pinned_item_ids": pinned_ids,
        "wardrobe": items,
    }
    return json.dumps(payload)


def _schema() -> dict[str, Any]:
    return {
        "type": "object",
        "additionalProperties": False,
        "required": ["outfits"],
        "properties": {
            "outfits": {
                "type": "array",
                "maxItems": 3,
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": [
                        "item_ids",
                        "name",
                        "explanation",
                        "advice",
                        "weather_suitability",
                    ],
                    "properties": {
                        "item_ids": {
                            "type": "array",
                            "items": {"type": "string"},
                            "minItems": 1,
                            "maxItems": 8,
                        },
                        "name": {"type": "string"},
                        "explanation": {"type": "string"},
                        "advice": {"type": "string"},
                        "weather_suitability": {"type": "string"},
                    },
                },
            }
        },
    }


def _parse(response: dict[str, Any]) -> OutfitProposal:
    text = _output_text(response)
    try:
        return OutfitProposal.model_validate(json.loads(text))
    except (json.JSONDecodeError, ValidationError) as error:
        raise OutfitProposalInvalidError(
            "Outfit generation returned invalid data"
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
    raise OutfitProposalInvalidError("Outfit generation returned no text")


def _optional_int(value: object) -> int | None:
    return value if isinstance(value, int) else None
