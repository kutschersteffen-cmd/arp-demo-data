"""Merges the ten companies the pack lists twice and gives EQT and Merck, two companies each, a name that tells them apart.

    python merge_twice_listed.py DSN            # dry run: prints every pair and what would move
    python merge_twice_listed.py DSN --apply    # merges and renames, recorded in Data Hub > Changes, so it can be undone

Run it from the `backend/` folder of v2 with the change of PR #1114 or later: an older v2 keeps the empty entry of
thyssenkrupp. It stops when ARP suggests anything else than these twelve names. For the pack, DSN is a database made
from its own `db.sql` (`psql -f`), then `arp db upgrade`; `build-2026-12-22/replace_db.py` puts the result into the pack.
"""
from __future__ import annotations

import sys

from arp.core.auth import Principal
from arp.db.session import transaction
from arp.domains.data_hub.changes import merge_preview
from arp.domains.data_hub.master.twice import follow_advice, list_twice

EXPECTED = {
    **dict.fromkeys(("EQT", "MERCK"), "Keep apart"),
    **dict.fromkeys((
        "ALUMINUM CORPORATION OF CHINA LTD", "AXIA ENERGIA SA", "CHOCOLADEFABRIKEN LINDT & SPRUENGL",
        "CHONGQING RURAL COMMERCIAL BANK LT", "COSCO SHIPPING ENERGY TRANSPORTATI", "INDUSTRIAL AND COMMERCIAL BANK OF",
        "PHOSAGRO PJSC", "RIO TINTO", "YANGTZE OPTICAL FIBRE AND CABLE JO", "thyssenkrupp AG"), "Merge"),
}


def main(dsn: str, apply: bool) -> None:
    with transaction(dsn) as s:
        groups = list_twice(s).groups
        if not groups:
            raise SystemExit("No name is listed twice, nothing to do.")
        for g in groups:
            print(f"{g.advice}: {g.name}")
            for e in g.entries:
                print(f"    {e.company_id} {e.country} / {e.sector}")
            if g.advice == "Merge":
                for other in g.entries[1:]:
                    print(f"    moves to the first: {merge_preview(s, g.entries[0].company_id, other.company_id)}")
    found = {g.name: g.advice for g in groups}
    if found != EXPECTED:
        raise SystemExit(f"Not the twelve expected names, nothing changed. Different: {set(found.items()) ^ set(EXPECTED.items())}")
    if apply:
        print(follow_advice(dsn, Principal(user_id="dev", name="dev", role="approver", approves_own=True)))


if __name__ == "__main__":
    main(sys.argv[1], "--apply" in sys.argv[2:])
