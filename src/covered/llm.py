"""What the compiler and intake providers share: call metadata, the provider
error and the mock-or-Anthropic switch (SPEC §5.1).
"""

from collections.abc import Mapping
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from covered.domain.errors import InvalidInputError


class CallMeta(BaseModel):
    """What one provider call cost. Fields are None when unknown."""

    model_config = ConfigDict(frozen=True)

    provider: str
    model: str
    prompt_version: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    latency_ms: int | None = None
    cost_usd: Decimal | None = None


class CallError(Exception):
    """A provider produced nothing usable; `meta` says what the call cost."""

    def __init__(self, message: str, meta: CallMeta) -> None:
        super().__init__(message)
        self.message = message
        self.meta = meta


def use_mock(env: Mapping[str, str]) -> bool:
    """True for the mock provider, False for Anthropic.

    - `COVERED_PROVIDER=mock` -> mock.
    - `COVERED_PROVIDER=anthropic` -> Anthropic (requires `ANTHROPIC_API_KEY`).
    - unset -> Anthropic if `ANTHROPIC_API_KEY` is set, else mock.
    """
    choice = env.get("COVERED_PROVIDER", "").strip().lower()
    has_key = bool(env.get("ANTHROPIC_API_KEY", "").strip())
    if choice == "mock" or (not choice and not has_key):
        return True
    if choice not in ("anthropic", ""):
        raise InvalidInputError(f"unknown COVERED_PROVIDER: {choice!r}")
    if not has_key:
        raise InvalidInputError("COVERED_PROVIDER=anthropic requires ANTHROPIC_API_KEY")
    return False
