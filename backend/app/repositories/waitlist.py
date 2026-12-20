from dataclasses import dataclass
from datetime import UTC, datetime

import psycopg
from psycopg.errors import UniqueViolation

from app.schemas.waitlist import WaitlistRequest


class WaitlistUnavailableError(RuntimeError):
    """Raised when waitlist storage is not configured or unreachable."""


class DuplicateWaitlistEmailError(RuntimeError):
    """Raised when the email is already on the waitlist."""


@dataclass
class WaitlistRepository:
    database_url: str | None

    def insert(self, payload: WaitlistRequest) -> None:
        if self.database_url is None:
            raise WaitlistUnavailableError("Waitlist storage is not configured")

        try:
            with psycopg.connect(self.database_url) as connection:
                connection.execute(
                    """
                    insert into public.waitlist (
                      email, consent_at, utm_source, utm_medium, utm_campaign,
                      utm_content, utm_term
                    ) values (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        payload.email,
                        datetime.now(UTC),
                        payload.utm_source,
                        payload.utm_medium,
                        payload.utm_campaign,
                        payload.utm_content,
                        payload.utm_term,
                    ),
                )
                connection.commit()
        except UniqueViolation as error:
            raise DuplicateWaitlistEmailError from error
        except psycopg.Error as error:
            raise WaitlistUnavailableError("Waitlist storage is unavailable") from error
