"""Return types of a compilation and the provider contract.

`compile_text` returns `CompileSuccess | CompileFailure`; both carry `CompileMeta`
so the caller can store and log it (SPEC §2 `compile_meta`, §10).
"""

from typing import Literal, Protocol

from pydantic import BaseModel, ConfigDict

from covered.domain import Category, RuleParams, UncompilableEffect
from covered.llm import CallError, CallMeta

CONFLICT_FLAG = "conflict"
CLAUSE_NOT_FOUND = "clause_not_found_in_text"


class CompileMeta(CallMeta):
    """What one compiler provider call cost (stored as `compile_meta`)."""


class ValidatedRule(BaseModel):
    """A rule that passed deterministic validation, ready to store as `proposed`."""

    model_config = ConfigDict(frozen=True)

    clause: str
    params: RuleParams
    flags: tuple[str, ...] = ()


class ValidatedUncompilable(BaseModel):
    """An uncompilable clause, ready to store as `proposed`."""

    model_config = ConfigDict(frozen=True)

    clause: str
    reason: str
    categories: tuple[Category | Literal["*"], ...]
    effect: UncompilableEffect


class CompileSuccess(BaseModel):
    model_config = ConfigDict(frozen=True)

    ok: Literal[True] = True
    rules: tuple[ValidatedRule, ...]
    uncompilable: tuple[ValidatedUncompilable, ...]
    meta: CompileMeta


class CompileFailure(BaseModel):
    """Nothing usable came back; store `error` as `compile_error`."""

    model_config = ConfigDict(frozen=True)

    ok: Literal[False] = False
    error: str
    meta: CompileMeta


CompileOutcome = CompileSuccess | CompileFailure


class ProviderReply(BaseModel):
    """Raw provider output (JSON text, not yet validated) plus its metadata."""

    model_config = ConfigDict(frozen=True)

    payload: str
    meta: CompileMeta


class ProviderError(CallError):
    """The provider could not produce output (API error, refusal, unknown text...)."""


class Provider(Protocol):
    """Anything that turns policy text into a `CompilationResult` JSON payload."""

    name: str

    def propose(self, text: str) -> ProviderReply:
        """Return the raw JSON payload, or raise `ProviderError`."""
        ...
