"""Moves the voting research of Nucor and Kinder Morgan from the index fund's filed meetings to the meetings of our own funds.

    cd <v2 checkout>/backend
    ARP_POSTGRES_DSN=... python <this file>            # dry run: prints the change and rolls it back
    ARP_POSTGRES_DSN=... python <this file> --apply

The fund's filing (source `npx_urth_demo`) stays complete as a benchmark: no meeting, item or vote is deleted or changed.
Per meeting the facts move (with the ids that `arp voting load-demo` gives them there, so loading them again adds nothing),
the 23 recommendations on the filed items are dropped with their 23 "evaluate" events, and the same guidelines evaluate our
own items. Two engagement objectives (RWE, BASF) point at our own item instead of the fund's.
Refuses a database where somebody has worked on these recommendations.
"""
from __future__ import annotations

import os
import sys

from arp.db.postgres_models import VoteGovernanceFactModel, VoteItemModel, VoteRecommendationModel
from arp.db.session import transaction
from arp.domains.stewardiq import vote_store, vote_twins
from arp.stewardship.config_store import PolicyStore
from sqlalchemy import text

MEETINGS = {"mtg_138fe90bb798": "mtg_b6e7004bdbd9", "mtg_7b000004e684": "mtg_fd5aae2513b9"}  # filed -> ours
OBJECTIVE_ITEMS = {"vitem_80b95a5d58a1": "vitem_84014b25e782", "vitem_f8368d18af49": "vitem_30849b483f45"}  # RWE, BASF
COUNTED = ("vote_meetings", "vote_items", "vote_decisions", "vote_npx_rows", "vote_governance_facts", "vote_recommendations",
           "vote_recommendation_events", "stw_objective_vote_links")


class DryRun(Exception):
    pass


def counts(s) -> dict[str, int]:
    return {t: s.scalar(text(f"SELECT count(*) FROM {t}")) for t in COUNTED}


def refuse_if_worked_on(s) -> None:
    worked = s.scalar(text("SELECT (SELECT count(*) FROM vote_recommendation_events WHERE action <> 'evaluate' OR jsonb_typeof(before) = 'object')"
                           " + (SELECT count(*) FROM vote_recommendations WHERE meeting_id <> ALL(:m))"
                           " + (SELECT count(*) FROM app_documents WHERE namespace = 'vote_reviews')"
                           " + (SELECT count(*) FROM vote_meeting_freezes) + (SELECT count(*) FROM vote_shadow_disagreements)"),
                      {"m": list(MEETINGS)})
    if worked:
        raise SystemExit(f"FAIL {worked} rows of voting work beyond the pack's 23 filed recommendations, or the research has moved already; otherwise import the new pack")


def by_name(s, meeting_id: str) -> dict[tuple, str]:
    items = s.query(VoteItemModel).filter_by(meeting_id=meeting_id)
    return {name: i.item_id for i in items for name in vote_twins._names(i)}


def drop_old(s, filed: str, own: str) -> dict[str, tuple]:
    """Deletes the recommendations on the filed items; returns their direction and status per item of our own meeting."""
    ours = by_name(s, own)
    twin = {i: ours[name] for name, i in by_name(s, filed).items() if name in ours}
    before = {twin[r.item_id]: (r.policy_direction, r.status) for r in s.query(VoteRecommendationModel).filter_by(meeting_id=filed)}
    s.execute(text("DELETE FROM vote_recommendation_events WHERE rec_id IN (SELECT rec_id FROM vote_recommendations WHERE meeting_id = :m)"), {"m": filed})
    s.execute(text("DELETE FROM vote_recommendations WHERE meeting_id = :m"), {"m": filed})
    return before


def move(s, filed: str, own: str, before: dict[str, tuple], content: dict, version: int) -> None:
    facts = s.query(VoteGovernanceFactModel).filter_by(meeting_id=filed).all()
    for f in facts:
        content_of = {"director_name": f.director_name, "fact_key": f.fact_key, "quote": f.quote}
        if f.fact_id != vote_store.fact_id(filed, content_of):
            raise SystemExit(f"FAIL {f.fact_id} does not have the id of its content")
        f.fact_id, f.meeting_id = vote_store.fact_id(own, content_of), own
    s.flush()
    s.expire_all()
    vote_store.evaluate_meeting(s, own, content, version, "analyst1", "analyst")
    s.flush()
    after = {r.item_id: (r.policy_direction, r.status) for r in s.query(VoteRecommendationModel).filter_by(meeting_id=own)}
    if before != after:
        raise SystemExit(f"FAIL {own}: the recommendations differ: {before.items() ^ after.items()}")
    print(f"{filed} -> {own}: {len(facts)} facts, {len(after)} recommendations, all with the same direction and status")


def main(apply: bool) -> None:
    dsn = os.environ["ARP_POSTGRES_DSN"]
    store = PolicyStore(dsn)
    version = store.active_version("voting_guidelines")
    content = store.content("voting_guidelines", version)
    try:
        with transaction(dsn) as s:
            refuse_if_worked_on(s)
            old = counts(s)
            before = {filed: drop_old(s, filed, own) for filed, own in MEETINGS.items()}  # all events first: the new chain starts afresh
            for filed, own in MEETINGS.items():
                move(s, filed, own, before[filed], content, version)
            for filed, own in OBJECTIVE_ITEMS.items():
                n = s.execute(text("UPDATE stw_objective_vote_links SET vote_item_id = :o WHERE vote_item_id = :f"), {"o": own, "f": filed}).rowcount
                print(f"{filed} -> {own}: {n} objective link")
            if counts(s) != old:
                raise SystemExit(f"FAIL row counts changed: {old} -> {counts(s)}")
            audit = vote_store.verify_audit(s)
            if not audit["valid"]:
                raise SystemExit(f"FAIL audit chain: {audit}")
            print("row counts unchanged:", old)
            print("audit chain valid:", audit["events"], "events")
            if not apply:
                raise DryRun
    except DryRun:
        print("dry run: nothing written")


if __name__ == "__main__":
    main("--apply" in sys.argv[1:])
