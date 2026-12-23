"""Corrects the stored GICS sector of three companies in the pack's `db.sql`; every other byte stays the same.

    python set_sectors.py OLD_PACK            # dry run: prints the rows before and after
    python set_sectors.py OLD_PACK NEW_PACK   # writes the new pack

Alphabet, Meta and Amazon came in as "Tech" with the US risk-factor companies. GICS puts them in other sectors.
"""
from __future__ import annotations

import io
import sys
import tarfile

SECTORS = {
    b"69ed6545-42e0-4a29-afb3-fd426ee787a7\tAlphabet Inc.\tUS\t": b"Communication Services",
    b"33bbb6f4-0c62-41d3-89e7-276fd78a9916\tMeta Platforms Inc.\tUS\t": b"Communication Services",
    b"0bef02c6-e21e-4ce7-8453-5705fd466201\tAmazon.com Inc.\tUS\t": b"Consumer Discretionary",
}


def corrected(dump: bytes) -> bytes:
    for company, sector in SECTORS.items():
        old = b"\n" + company + b"Tech\t"
        if dump.count(old) != 1:
            raise SystemExit(f"expected one row {old!r}, found {dump.count(old)}")
        dump = dump.replace(old, b"\n" + company + sector + b"\t")
        print(company.split(b"\t")[1].decode(), "| Tech ->", sector.decode())
    return dump


def main(old: str, new: str | None = None) -> None:
    with tarfile.open(old) as src:
        if new is None:
            corrected(src.extractfile("demo-pack/db.sql").read())
            return
        with tarfile.open(new, "w:gz", compresslevel=6) as dst:
            for member in src:
                data = src.extractfile(member) if member.isfile() else None
                if member.name == "demo-pack/db.sql":
                    body = corrected(data.read())
                    member.size, data = len(body), io.BytesIO(body)
                dst.addfile(member, data)


if __name__ == "__main__":
    main(*sys.argv[1:])
