"""Takes the vote columns that `arp stewardship load-npx` works out again into the pack's database dump.

    python reread_votes.py OLD_PACK DSN NEW_PACK

DSN is a database this pack was imported into and `arp stewardship load-npx data/voting/npx_urth/` was re-run on
(v2 main 809f1b08 or later). Only `vote_decisions.against_management` and `vote_items.management_recommendation` are
read from it; every other row, folder and file of the pack stays byte for byte the same.
"""
from __future__ import annotations

import io
import subprocess
import sys
import tarfile

COLUMNS = {"vote_decisions": ("decision_id", "against_management"), "vote_items": ("item_id", "management_recommendation")}


def stored(dsn: str, table: str) -> dict[str, str]:
    key, column = COLUMNS[table]
    out = subprocess.run(["psql", dsn, "-Atqc", f"copy (select {key}, {column} from {table}) to stdout"],
                         capture_output=True, text=True, check=True).stdout
    return dict(line.split("\t") for line in out.splitlines())


def patched(sql: str, dsn: str) -> str:
    lines, table = sql.split("\n"), None
    changed = dict.fromkeys(COLUMNS, 0)
    for i, line in enumerate(lines):
        if table is None:
            name = line.removeprefix("COPY public.").split(" ", 1)[0] if line.startswith("COPY public.") else None
            if name in COLUMNS:
                table, new = name, stored(dsn, name)
                columns = line[line.index("(") + 1:line.index(")")].split(", ")
                key, column = (columns.index(c) for c in COLUMNS[name])
        elif line == "\\.":
            table = None
        else:
            cells = line.split("\t")
            if cells[column] != new[cells[key]]:
                cells[column] = new[cells[key]]
                lines[i] = "\t".join(cells)
                changed[table] += 1
    print(changed)
    return "\n".join(lines)


def main(old: str, dsn: str, new: str) -> None:
    with tarfile.open(old) as src, tarfile.open(new, "w:gz") as dst:
        for member in src:
            data = src.extractfile(member) if member.isfile() else None
            if member.name == "demo-pack/db.sql":
                body = patched(data.read().decode(), dsn).encode()
                member.size, data = len(body), io.BytesIO(body)
            dst.addfile(member, data)


if __name__ == "__main__":
    main(*sys.argv[1:])
