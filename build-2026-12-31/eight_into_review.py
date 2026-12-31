"""Puts the eight "uncertain" companies of the electrolyser run into review in the pack's `db.sql` and
their count in `manifest.json`; every other byte stays the same.

    python eight_into_review.py DSN OLD_PACK            # dry run: prints every changed or added row
    python eight_into_review.py DSN OLD_PACK NEW_PACK   # writes the new pack

DSN is a database loaded from OLD_PACK on which eight_into_review.sql ran: its rows replace those in the dump. Needs psql.
"""
from __future__ import annotations

import io
import subprocess
import sys
import tarfile
import tempfile

OBSERVATIONS = "(700, 722, 818, 840, 844, 845, 853, 914)"
RUN = "theme_8990bf15d12a"
LAST_ITEM = 1262
WHERE = {
    "company_facts": f"observation_id in {OBSERVATIONS}",
    "field_observations": f"id in {OBSERVATIONS}",
    "run_results": f"run_id = '{RUN}' and company_id in (select company_id from field_observations where id in {OBSERVATIONS})",
    "runs": f"run_id = '{RUN}'",
    "review_items": f"id > {LAST_ITEM}",
    "review_item_observations": f"review_item_id > {LAST_ITEM}",
}
ROWS = {"company_facts": 8, "field_observations": 8, "run_results": 8, "runs": 1, "review_items": 8, "review_item_observations": 8}
MANIFEST = '"review_items": %d'  # the row count that the import compares
SEQUENCE = b"SELECT pg_catalog.setval('public.review_items_id_seq', %d, true);\n"


def _from_database(dsn: str, table: str, columns: str) -> dict[bytes, bytes]:
    query = f"copy (select {columns} from {table} where {WHERE[table]} order by 1) to stdout"
    lines = subprocess.run(["psql", dsn, "-c", query], check=True, capture_output=True).stdout.splitlines(keepends=True)
    return {line.split(b"\t", 1)[0]: line for line in lines}


def change(dsn: str, dump, out) -> None:
    table, rows, changed = None, {}, dict.fromkeys(ROWS, 0)
    for raw in dump:
        if raw.startswith(b"COPY public."):
            line = raw.decode()
            table = line.split()[1].removeprefix("public.")
            rows = _from_database(dsn, table, line[line.index("(") + 1 : line.index(")")]) if table in ROWS else {}
        elif raw == b"\\.\n":
            for added in rows.values():  # what the dump did not have yet
                changed[table] += 1
                print("added", table, added[:90].decode(errors="replace").strip())
                out.write(added)
            table, rows = None, {}
        elif rows and (new := rows.pop(raw.split(b"\t", 1)[0], None)) and new != raw:
            changed[table] += 1
            cells = zip(raw.rstrip(b"\n").split(b"\t"), new.rstrip(b"\n").split(b"\t"), strict=True)
            print("changed", table, new.split(b"\t", 1)[0].decode(), [(a[-40:], b[-40:]) for a, b in cells if a != b])
            raw = new
        elif raw == SEQUENCE % LAST_ITEM:
            raw = SEQUENCE % (LAST_ITEM + 8)
        out.write(raw)
    if changed != ROWS:
        raise SystemExit(f"expected {ROWS} rows, found {changed}")


def main(dsn: str, old: str, new: str | None = None) -> None:
    with tarfile.open(old) as src, tempfile.TemporaryFile() as body:
        change(dsn, src.extractfile("demo-pack/db.sql"), body)
        if new is None:
            return
        size = body.tell()
        body.seek(0)
        with tarfile.open(new, "w:gz", compresslevel=6) as dst:
            for member in src:
                data = src.extractfile(member) if member.isfile() else None
                if member.name == "demo-pack/db.sql":
                    member.size, data = size, body
                elif member.name == "demo-pack/manifest.json":
                    text = data.read().decode()
                    if text.count(MANIFEST % LAST_ITEM) != 1:
                        raise SystemExit("the manifest does not count the review items as expected")
                    text = text.replace(MANIFEST % LAST_ITEM, MANIFEST % (LAST_ITEM + 8)).encode()
                    member.size, data = len(text), io.BytesIO(text)
                dst.addfile(member, data)


if __name__ == "__main__":
    main(*sys.argv[1:])
