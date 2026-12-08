"""Mock fixture lookup by the whitespace-normalized policy text."""

import hashlib

from covered.domain.text import normalize_whitespace


def text_sha256(text: str) -> str:
    """Hex SHA-256 of the whitespace-normalized text (mock fixture file name)."""
    return hashlib.sha256(normalize_whitespace(text).encode("utf-8")).hexdigest()
