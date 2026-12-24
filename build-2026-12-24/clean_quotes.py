"""Quotes of Argus values show the signs the report prints: "R&D" instead of "R&amp;D".

    python clean_quotes.py OLD_PACK            # dry run: prints what would change
    python clean_quotes.py OLD_PACK NEW_PACK   # writes the new pack; every other byte of db.sql stays the same
    python clean_quotes.py DSN [--apply]       # the same change in a loaded database (needs psycopg)

Only the text of quotes changes, in `value_citations`, `run_results` and `review_items`. The snapshots of the reviews and
the run traces are records of what was shown, and stay.
"""
from __future__ import annotations

import io
import re
import sys
import tarfile
from html import unescape

SIGN = re.compile(r"&(?:amp|lt|gt);")
JSON_TABLES = {"run_results": "result", "review_items": "payload"}
JSON_QUOTE = re.compile(r'("quote": ")((?:[^"\\]|\\.)*)"')
COPIED_JSON_QUOTE = re.compile(r'("quote": ")((?:[^"\\]|\\\\(?:\\\\|.))*)"')  # COPY doubles every backslash


def plain(text: str) -> tuple[str, int]:
    """The text with its signs as printed, and 1 when that changed it."""
    clean = SIGN.sub(lambda sign: unescape(sign.group()), text)
    return clean, int(clean != text)


def plain_json(text: str, quote: re.Pattern) -> tuple[str, int]:
    changed = 0

    def clean(m: re.Match) -> str:
        nonlocal changed
        body, n = plain(m[2])
        changed += n
        return f'{m[1]}{body}"'

    return quote.sub(clean, text), changed


def clean_dump(dump: str) -> str:
    out, table, columns, counts = [], "", [], {}
    for line in dump.split("\n"):
        if m := re.match(r"COPY public\.(\w+) \((.*)\) FROM stdin;$", line):
            table, columns = m[1], m[2].split(", ")
        elif line == "\\.":
            table = ""
        elif table in ("value_citations", *JSON_TABLES) and SIGN.search(line):
            cells = line.split("\t")
            at = columns.index(JSON_TABLES.get(table, "quote"))
            cells[at], n = plain_json(cells[at], COPIED_JSON_QUOTE) if table in JSON_TABLES else plain(cells[at])
            line = "\t".join(cells)
            rows, quotes = counts.get(table, (0, 0))
            counts[table] = rows + (n > 0), quotes + n
        out.append(line)
    for name, (rows, quotes) in counts.items():
        print(f"{name}: {rows} rows, {quotes} quotes")
    return "\n".join(out)


def clean_pack(old: str, new: str | None) -> None:
    with tarfile.open(old) as src:
        body = clean_dump(src.extractfile("demo-pack/db.sql").read().decode()).encode()
        if new is None:
            return
        with tarfile.open(new, "w:gz", compresslevel=6) as dst:
            for member in src:
                data = src.extractfile(member) if member.isfile() else None
                if member.name == "demo-pack/db.sql":
                    member.size, data = len(body), io.BytesIO(body)
                dst.addfile(member, data)


def clean_database(dsn: str, apply: bool) -> None:
    import psycopg

    with psycopg.connect(dsn.replace("postgresql+psycopg://", "postgresql://", 1)) as db:
        for table, column in {"value_citations": "quote", **JSON_TABLES}.items():
            rows = quotes = 0
            for key, text in db.execute(f"select id, {column}::text from {table} where {column}::text ~ '&(amp|lt|gt);'").fetchall():
                clean, n = plain_json(text, JSON_QUOTE) if table in JSON_TABLES else plain(text)
                if n:
                    rows, quotes = rows + 1, quotes + n
                    db.execute(f"update {table} set {column} = %s{'::jsonb' if table in JSON_TABLES else ''} where id = %s", (clean, key))
            print(f"{table}: {rows} rows, {quotes} quotes")
        if not apply:
            db.rollback()
            print("dry run, nothing changed; add --apply")


if __name__ == "__main__":
    if sys.argv[1].startswith("postgresql"):
        clean_database(sys.argv[1], "--apply" in sys.argv)
    else:
        clean_pack(*sys.argv[1:])
