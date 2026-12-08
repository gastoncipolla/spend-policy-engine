"""Types of an intake: the provider contract and the validated draft.

The draft is only a suggestion for the employee's check form. It has no
outcome, no rule and no decision: coverage is decided later by the engine,
on whatever the employee confirms.
"""

from datetime import datetime
from typing import Protocol

from pydantic import BaseModel, ConfigDict

from covered.domain import Category
from covered.llm import CallError, CallMeta


class IntakeMeta(CallMeta):
    """What one intake provider call cost."""


class IntakeReply(BaseModel):
    """Raw provider output (JSON text, not yet validated) plus its metadata."""

    model_config = ConfigDict(frozen=True)

    payload: str
    meta: IntakeMeta


class IntakeProviderError(CallError):
    """The provider produced nothing usable (API error, refusal, truncation...)."""


class IntakeProvider(Protocol):
    """Anything that turns one sentence into an `IntakePayload` JSON payload."""

    name: str

    def read(self, text: str) -> IntakeReply:
        """Return the raw JSON payload, or raise `IntakeProviderError`."""
        ...


class IntakeFlag(BaseModel):
    """Something the employee must look at before checking the expense."""

    model_config = ConfigDict(frozen=True)

    code: str
    field: str | None = None
    message: str


class ExpenseDraft(BaseModel):
    """Prefill for the check form. Every field may be missing; nothing is invented."""

    model_config = ConfigDict(frozen=True)

    category: Category | None = None
    amount_minor: int | None = None
    currency: str | None = None
    occurred_at: datetime | None = None
    merchant: str | None = None
    description: str | None = None
    justification: str | None = None


class IntakeResult(BaseModel):
    """`POST /expenses/parse` response: a draft, what is missing, what to review."""

    model_config = ConfigDict(frozen=True)

    draft: ExpenseDraft
    missing: tuple[str, ...]
    flags: tuple[IntakeFlag, ...]
    provider: str
    model: str
    meta: IntakeMeta
