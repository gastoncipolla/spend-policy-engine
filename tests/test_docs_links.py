"""Line links in the docs, like [`name`](../src/x.py#L10-L20), must still point at name."""

import ast
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DOCS = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
LINK = re.compile(r"\[([^\]]*)\]\(\.\./(src/[^)#]+)#L(\d+)(?:-L(\d+))?\)")
SYMBOL = re.compile(r"`([A-Za-z_]\w*)`")


def symbol_links() -> list[tuple[str, str, int, int]]:
    """(name, path, start, end) for each line link whose text names a symbol."""
    links = []
    for doc in DOCS:
        for text, path, start, end in LINK.findall(doc.read_text(encoding="utf-8")):
            if names := SYMBOL.findall(text):
                links.append((names[-1], path, int(start), int(end or start)))
    return links


def definition_span(source: str, name: str) -> tuple[int, int] | None:
    for node in ast.walk(ast.parse(source)):
        if getattr(node, "name", None) == name:
            decorators = [d.lineno for d in getattr(node, "decorator_list", [])]
            return min([node.lineno, *decorators]), node.end_lineno
    return None


def test_docs_have_symbol_links():
    assert len(symbol_links()) > 30


@pytest.mark.parametrize(("name", "path", "start", "end"), symbol_links())
def test_link_points_at_named_symbol(name: str, path: str, start: int, end: int):
    """The first line names the symbol, or the range sits inside its definition."""
    source = (ROOT / path).read_text(encoding="utf-8")
    span = definition_span(source, name)
    inside = span is not None and span[0] <= start <= end <= span[1]
    assert name in source.splitlines()[start - 1] or inside
