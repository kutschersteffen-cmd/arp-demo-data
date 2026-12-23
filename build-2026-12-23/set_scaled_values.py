"""Corrects three extracted values in the pack's `db.sql` that took a "million" from their sentence; every other byte
stays the same.

    python set_scaled_values.py OLD_PACK            # dry run: prints every row and cell before and after
    python set_scaled_values.py OLD_PACK NEW_PACK   # writes the new pack

"5 million metric tons by 2030" stored the target year 2030 as 2030000000 and "15 percent" as 15000000 %. The printed
values (2030, 15) were stored right; `canonical_value` and `scale_applied` were not. The run's snapshots keep what the
reviewers saw when they decided.
"""
from __future__ import annotations

import io
import json
import sys
import tarfile

# observation id -> field, company, wrong canonical value, right one
VALUES = {
    "234": ("tp_h_target_year", "Heidelberg Materials AG", "2030000000.0", "2030.0"),
    "692": ("tp_h_target_pct", "Dow Inc", "15000000.0", "15.0"),
    "693": ("tp_h_target_year", "Dow Inc", "2030000000.0", "2030.0"),
}
COMPANIES = {"HEI": "Heidelberg Materials AG", "DOW": "Dow Inc"}  # result_key of the run
RUN = "extraction_ab475b6f3b99"
ROWS = {"company_facts": 4, "field_observations": 3, "review_items": 3, "run_results": 2}


def _field(data: dict, row: dict[str, str]) -> list[tuple[str, dict]]:
    """The value objects of a review item or a run result, each with its company."""
    if "payload" in row:
        return [(data["name"], data["field"])]
    return [(COMPANIES.get(row["result_key"], ""), f) for f in data["fields"]]


def _json_cell(cell: str, row: dict[str, str], where: str) -> str:
    data = json.loads(cell.replace("\\\\", "\\"))
    if json.dumps(data, ensure_ascii=False).replace("\\", "\\\\") != cell:
        raise SystemExit(f"{where}: the cell does not survive reading and writing")
    for company, field in _field(data, row):
        for name, of, wrong, right in VALUES.values():
            if (name, of, float(wrong)) == (field["field_id"], company, field["canonical_value"]):
                print(f"{where} | {of} | {name} | canonical_value {wrong} -> {right} | scale_applied {field['scale_applied']} -> 1.0")
                field["canonical_value"], field["scale_applied"] = float(right), 1.0
    return json.dumps(data, ensure_ascii=False).replace("\\", "\\\\")


def _row(table: str, columns: list[str], line: str) -> str:
    cells = line.split("\t")
    row = dict(zip(columns, cells, strict=True))
    where = f"{table} {row['id']}"
    if table in ("field_observations", "company_facts"):
        value = VALUES.get(row["id"] if table == "field_observations" else row["observation_id"])
        if value is None:
            return line
        name, company, wrong, right = value
        if (row["field_id"], row["canonical_value"]) != (name, wrong):
            raise SystemExit(f"{where}: expected {name} = {wrong}, found {row['field_id']} = {row['canonical_value']}")
        note = ""
        if table == "field_observations":
            note = f" | scale_applied {row['scale_applied']} -> 1"
            row["scale_applied"] = "1"
        print(f"{where} | {company} | {name} | canonical_value {wrong} -> {right}{note}")
        row["canonical_value"] = right
    elif row["run_id"] == RUN and any(wrong in line for _, _, wrong, _ in VALUES.values()):
        column = "payload" if table == "review_items" else "result"
        row[column] = _json_cell(row[column], row, where)
    return "\t".join(row.values())


def corrected(dump: str) -> str:
    out, table, columns, changed = [], None, [], dict.fromkeys(ROWS, 0)
    for line in dump.split("\n"):
        if line.startswith("COPY public."):
            table = line.split()[1].removeprefix("public.")
            columns = [c.strip('"') for c in line[line.index("(") + 1 : line.index(")")].split(", ")]
        elif line == "\\.":
            table = None
        elif table in ROWS:
            new = _row(table, columns, line)
            changed[table] += new != line
            line = new
        out.append(line)
    if changed != ROWS:
        raise SystemExit(f"expected {ROWS} changed rows, found {changed}")
    return "\n".join(out)


def main(old: str, new: str | None = None) -> None:
    with tarfile.open(old) as src:
        if new is None:
            corrected(src.extractfile("demo-pack/db.sql").read().decode())
            return
        with tarfile.open(new, "w:gz", compresslevel=6) as dst:
            for member in src:
                data = src.extractfile(member) if member.isfile() else None
                if member.name == "demo-pack/db.sql":
                    body = corrected(data.read().decode()).encode()
                    member.size, data = len(body), io.BytesIO(body)
                dst.addfile(member, data)


if __name__ == "__main__":
    main(*sys.argv[1:])
