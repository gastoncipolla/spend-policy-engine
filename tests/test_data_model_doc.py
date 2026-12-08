"""docs/DATA-MODEL.md lists the same foreign keys as a freshly migrated database."""

import re
from pathlib import Path

from covered.store.db import open_database

DOC = Path(__file__).resolve().parents[1] / "docs" / "DATA-MODEL.md"
# A row of the table: | child | columns | parent | columns |
ROW = re.compile(
    r"^\| ([a-z_]+) \| ([a-z_, ]+) \| ([a-z_]+) \| ([a-z_, ]+) \|$", re.MULTILINE
)


def documented_foreign_keys() -> set[tuple[str, str, str, str]]:
    section = DOC.read_text(encoding="utf-8").split("## Foreign keys", 1)[1]
    section = section.split("\n## ", 1)[0]
    return set(ROW.findall(section))


def schema_foreign_keys() -> set[tuple[str, str, str, str]]:
    conn = open_database(":memory:")
    tables = [
        row["name"]
        for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
        )
    ]
    keys = set()
    for table in tables:
        by_id: dict[int, list] = {}
        for row in conn.execute(f"PRAGMA foreign_key_list({table})"):
            by_id.setdefault(row["id"], []).append(row)
        for rows in by_id.values():
            rows.sort(key=lambda row: row["seq"])
            keys.add(
                (
                    table,
                    ", ".join(row["from"] for row in rows),
                    rows[0]["table"],
                    ", ".join(row["to"] for row in rows),
                )
            )
    return keys


def test_documented_foreign_keys_match_the_schema():
    assert documented_foreign_keys() == schema_foreign_keys()
