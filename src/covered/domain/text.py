"""Policy text helpers shared by the compiler and the services (no I/O)."""


def normalize_whitespace(text: str) -> str:
    """Collapse every run of whitespace (spaces, tabs, newlines) into one space."""
    return " ".join(text.split())


def clause_in_text(clause: str, text: str) -> bool:
    """True if `clause` is a literal substring of `text`, ignoring whitespace runs.

    An empty clause never matches (it would be a substring of anything).
    """
    needle = normalize_whitespace(clause)
    return bool(needle) and needle in normalize_whitespace(text)
