"""Domain errors.

Each error carries a stable `code` (SPEC §7) so the API can render
`{"error": code, "message": message}` without knowing every error class.
"""

from collections.abc import Mapping, Sequence
from typing import Any


class CoveredError(Exception):
    """Base class for every expected, user-facing error."""

    code: str = "error"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class InvalidInputError(CoveredError):
    """Input that is well-formed but not acceptable (bad amount, currency, ...)."""

    code = "validation_error"


class InvalidAmountError(InvalidInputError):
    """An amount could not be parsed into positive minor units."""


class UnsupportedCurrencyError(InvalidInputError):
    """The MVP supports only the company currency."""


class NotFoundError(CoveredError):
    code = "not_found"


class NoActivePolicyError(CoveredError):
    """The employee's policy has no active version: never evaluate, never approve."""

    code = "no_active_policy"


class VersionImmutableError(CoveredError):
    code = "version_immutable"


class CompileInProgressError(CoveredError):
    code = "compile_in_progress"


class ActivationBlockedError(CoveredError):
    code = "activation_blocked"


class IdempotencyKeyReusedError(CoveredError):
    code = "idempotency_key_reused"


class InvalidTransitionError(CoveredError):
    code = "invalid_transition"


class UnauthenticatedError(CoveredError):
    """No credentials, or credentials that match no user."""

    code = "unauthenticated"


class ForbiddenError(CoveredError):
    """The caller is known but may not do this."""

    code = "forbidden"


def describe_validation_errors(
    errors: Sequence[Mapping[str, Any]], limit: int | None = None
) -> str:
    """Pydantic `exc.errors()` as one line: `loc: msg; ...` (`msg` if no loc).

    With `limit`, only the first problems are listed, followed by "(+N more)".
    """
    problems = [_problem(error) for error in errors[:limit]]
    more = len(errors) - len(problems)
    return "; ".join(problems) + (f" (+{more} more)" if more > 0 else "")


def _problem(error: Mapping[str, Any]) -> str:
    location = ".".join(str(part) for part in error.get("loc", ()))
    return f"{location}: {error['msg']}" if location else error["msg"]
