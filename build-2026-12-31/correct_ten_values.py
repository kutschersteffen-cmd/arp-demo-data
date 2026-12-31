"""Corrects ten extracted values in the pack's `db.sql`; every other byte stays the same.

    python correct_ten_values.py OLD_PACK            # dry run: prints every changed row
    python correct_ten_values.py OLD_PACK NEW_PACK   # writes the new pack

Heidelberg Materials' two low-carbon capex figures were stored in EUR although the table is headed "in €m". Eight companies
of the electrolyser run count as "exclude" with confidence 1 although no passage was found; v2 calls that "uncertain", 0.
Snapshots, logs and traces of the runs are records and stay.
"""
from __future__ import annotations

import json
import sys
import tarfile
import tempfile

CAPEX_RUN, THEME_RUN = "extraction_bfd585c1f692", "theme_8990bf15d12a"
CAPEX = {"727": "264.5", "728": "261.8"}  # observation id -> printed value
THEME = {  # observation id -> company
    "700": "f29b5bd1-dfdb-4c5c-9328-3ddc1c94be28",  # Shuangliang Eco-Energy Systems
    "722": "17b7d674-e833-4aec-95f5-cb76318f11b2",  # Asahi Kasei
    "818": "fe817bd7-5247-4705-8794-23705e45b624",  # Sany Heavy Industry
    "840": "8e586274-2ebb-489d-adaf-51671c7837d4",  # Atlas Copco
    "844": "ef10e1f7-a598-4543-8e99-4697c1815143",  # AFC Energy
    "845": "bedf951f-813a-438e-91af-59be523b4c41",  # Kawasaki Heavy Industries
    "853": "23ec1ccb-71a0-4550-9bf1-62f1112135db",  # Electric Hydrogen
    "914": "ec041eaf-be35-4e3e-8db3-190da4db98dc",  # Air Products
}
ROWS = {"company_facts": 10, "field_observations": 10, "company_theme_exposures": 8, "review_items": 2, "run_results": 9}


def _swap(row: dict[str, str], column: str, old: str, new: str) -> None:
    if row[column] != old:
        raise SystemExit(f"row {row['id']}: expected {column} = {old}, found {row[column]}")
    row[column] = new


def _swap_text(row: dict[str, str], column: str, old: str, new: str) -> None:
    if row[column].count(old) != 1:
        raise SystemExit(f"row {row['id']}: {old} is {row[column].count(old)} times in {column}")
    row[column] = row[column].replace(old, new)


def _capex_json(cell: str) -> str:
    """The review item or run result with every figure read "in €m" put into EUR."""
    def read(text: str) -> dict:
        return json.loads(text.replace("\\\\", "\\"))

    def written(data: dict) -> str:
        return json.dumps(data, ensure_ascii=False).replace("\\", "\\\\")

    data = read(cell)
    if written(data) != cell:
        raise SystemExit("a cell does not survive reading and writing")
    fields = [data["field"]] if "field" in data else data["fields"]
    for field in fields:
        if field.get("unit") == "in €m":
            field.update(unit="EUR million", canonical_unit="EUR", scale_applied=1000000.0,
                         canonical_value=field["canonical_value"] * 1_000_000)
    return written(data)


def _correct(table: str, row: dict[str, str]) -> None:
    if table in ("company_facts", "field_observations"):
        observation = row["id" if table == "field_observations" else "observation_id"]
        if observation in CAPEX:
            _swap(row, "canonical_value", CAPEX[observation], f"{float(CAPEX[observation]) * 1_000_000}")
            _swap(row, "canonical_unit", "in €m", "EUR")
            if table == "field_observations":
                _swap(row, "unit", "in €m", "EUR million")
                _swap(row, "scale_applied", "1", "1000000")
        elif observation in THEME:
            _swap_text(row, "value", '"verdict": "exclude"', '"verdict": "uncertain"')
            if table == "field_observations":
                _swap(row, "confidence", "1", "0")
    elif table == "company_theme_exposures":
        if row["run_id"] == THEME_RUN and row["company_id"] in THEME.values():
            _swap(row, "verdict", "exclude", "uncertain")
    elif table == "run_results" and row["run_id"] == THEME_RUN and row["company_id"] in THEME.values():
        _swap_text(row, "result", '"verdict": "exclude"', '"verdict": "uncertain"')
        _swap_text(row, "result", '"confidence": 1.0', '"confidence": 0.0')
    elif row["run_id"] == CAPEX_RUN:
        column = "payload" if table == "review_items" else "result"
        if '"unit": "in €m"' in row[column]:
            row[column] = _capex_json(row[column])


def correct(dump, out) -> None:
    table, columns, changed = None, [], dict.fromkeys(ROWS, 0)
    for raw in dump:
        if raw.startswith(b"COPY public."):
            line = raw.decode()
            table = line.split()[1].removeprefix("public.")
            columns = [c.strip('"') for c in line[line.index("(") + 1 : line.index(")")].split(", ")]
        elif raw == b"\\.\n":
            table = None
        elif table in ROWS:
            cells = raw.decode().removesuffix("\n").split("\t")
            row = dict(zip(columns, cells, strict=True))
            _correct(table, row)
            if list(row.values()) != cells:
                changed[table] += 1
                short = [f"{c}: {a[:60]} -> {b[:60]}" for c, a, b in zip(columns, cells, row.values(), strict=True) if a != b]
                print(table, row["id"], "|", " | ".join(short))
                raw = ("\t".join(row.values()) + "\n").encode()
        out.write(raw)
    if changed != ROWS:
        raise SystemExit(f"expected {ROWS} changed rows, found {changed}")


def main(old: str, new: str | None = None) -> None:
    with tarfile.open(old) as src, tempfile.TemporaryFile() as body:
        correct(src.extractfile("demo-pack/db.sql"), body)
        if new is None:
            return
        size = body.tell()
        body.seek(0)
        with tarfile.open(new, "w:gz", compresslevel=6) as dst:
            for member in src:
                data = src.extractfile(member) if member.isfile() else None
                if member.name == "demo-pack/db.sql":
                    member.size, data = size, body
                dst.addfile(member, data)


if __name__ == "__main__":
    main(*sys.argv[1:])
