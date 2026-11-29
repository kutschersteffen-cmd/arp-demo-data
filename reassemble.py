"""Joins parts/arpv2-demo-pack.tar.gz.part* into arpv2-demo-pack.tar.gz and checks every sha256 in SHA256SUMS.

    python reassemble.py            # writes arpv2-demo-pack.tar.gz next to this file; exit 1 on any mismatch

Standard library only.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACK = "arpv2-demo-pack.tar.gz"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    sums = dict(reversed(line.split(maxsplit=1)) for line in (HERE / "SHA256SUMS").read_text().splitlines() if line.strip())
    parts = sorted((HERE / "parts").glob(f"{PACK}.part*"))
    for part in parts:
        if sums.get(part.name) != sha256(part):
            print(f"FAIL {part.name}: sha256 differs (incomplete clone?)")
            return 1
    out = HERE / PACK
    with out.open("wb") as fh:
        for part in parts:
            fh.write(part.read_bytes())
    if sums.get(PACK) != sha256(out):
        print(f"FAIL {PACK}: sha256 differs after joining {len(parts)} parts")
        return 1
    print(f"ok {out} ({out.stat().st_size // 1_000_000} MB, {len(parts)} parts, sha256 checked)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
