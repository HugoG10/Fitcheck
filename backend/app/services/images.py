from dataclasses import dataclass

MAX_IMAGE_BYTES = 10 * 1024 * 1024

_SIGNATURES: tuple[tuple[bytes, str, str], ...] = (
    (b"\xff\xd8\xff", "image/jpeg", "jpg"),
    (b"\x89PNG\r\n\x1a\n", "image/png", "png"),
)


class InvalidImageError(ValueError):
    """Raised when an upload is not an allowed image."""


@dataclass(frozen=True)
class ValidatedImage:
    content_type: str
    extension: str
    data: bytes


def validate_image(data: bytes, declared_type: str | None) -> ValidatedImage:
    if not data:
        raise InvalidImageError("Choose a JPEG, PNG, or WebP image.")
    if len(data) > MAX_IMAGE_BYTES:
        raise InvalidImageError("Images must be 10 MB or smaller.")

    detected = _detect(data)
    if detected is None:
        raise InvalidImageError("Only JPEG, PNG, and WebP images are allowed.")
    content_type, extension = detected
    if declared_type and declared_type not in {
        content_type,
        "application/octet-stream",
    }:
        raise InvalidImageError("The file type does not match the image contents.")
    return ValidatedImage(content_type=content_type, extension=extension, data=data)


def _detect(data: bytes) -> tuple[str, str] | None:
    for signature, content_type, extension in _SIGNATURES:
        if data.startswith(signature):
            return content_type, extension
    if len(data) >= 12 and data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return "image/webp", "webp"
    return None
