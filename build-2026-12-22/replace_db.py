"""Puts a new database dump into the pack; every other member stays byte for byte the same.

    python replace_db.py OLD_PACK DSN NEW_PACK

DSN is a database made from this pack's own `db.sql` (`psql -f`), then `arp db upgrade` and, for the votes of our own
funds, `own_votes_files.py` for the files and `backend/scripts/ingest_vds.py --data-dir <files> --years 2024 2025 2026
--customer-id 1` (v2 main 350dc708) to load them.
Not a database `demo_pack.py import` filled: that one holds the paths of this machine.
"""
from __future__ import annotations

import io
import json
import subprocess
import sys
import tarfile


def run(*cmd: str) -> bytes:
    return subprocess.run(cmd, capture_output=True, check=True).stdout


def main(old: str, dsn: str, new: str) -> None:
    dump = run("pg_dump", "--no-owner", "--no-privileges", "--format=plain", "--exclude-table=schema_migrations", dsn)
    revision = run("psql", dsn, "-Atc", "select version_num from alembic_version").decode().strip()
    with tarfile.open(old) as src, tarfile.open(new, "w:gz") as dst:
        for member in src:
            data = src.extractfile(member) if member.isfile() else None
            body = None
            if member.name == "demo-pack/db.sql":
                body = dump
            elif member.name == "demo-pack/manifest.json":
                manifest = json.loads(data.read())
                counts = {t: int(run("psql", dsn, "-Atc", f"select count(*) from {t}")) for t in manifest["counts"]}
                body = json.dumps({**manifest, "alembic_revision": revision, "counts": counts}, indent=2).encode()
            if body is not None:
                member.size, data = len(body), io.BytesIO(body)
            dst.addfile(member, data)


if __name__ == "__main__":
    main(*sys.argv[1:])
