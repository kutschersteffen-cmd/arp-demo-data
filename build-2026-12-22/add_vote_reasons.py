"""Writes the stored votes of our own funds as files for `backend/scripts/ingest_vds.py`, now with the published reasons.

    PYTHONPATH=<v2>/backend python add_vote_reasons.py REASONS DSN OUT_DIR HOUSE
    python <v2>/backend/scripts/ingest_vds.py --data-dir OUT_DIR --years 2024 2025 2026 --customer-id 1 --dry-run

REASONS is the public vote disclosure per meeting, one JSON line {"id", "items": [{"BallotItemNumber", "Proposal",
"MgtRecVote", "ClientVoteList", "ResearchNotes"}]}. HOUSE is the manager's name (see `own_votes_files.py`). Meetings,
items and votes come from the database; only the reason is new. An item whose text or vote in the disclosure is no longer
the stored one gets no reason and is printed.
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

import psycopg
from own_votes_files import YEARS, proposals

MEETINGS = """SELECT m.external_id, m.issuer_name, coalesce(m.isin, m.cusip, ''), m.meeting_date::date::text, m.record_date::text,
  m.meeting_type, m.country, array_agg(split_part(f.fund_id, ':', 2)::int ORDER BY f.fund_id)
  FROM vote_meetings m JOIN vote_meeting_funds f USING (meeting_id) WHERE m.source = 'vds' GROUP BY m.meeting_id ORDER BY 4, 1"""
ITEMS = """SELECT i.external_id, i.item_number, i.description, i.management_recommendation, d.vote_label, d.against_management
  FROM vote_items i JOIN vote_decisions d USING (item_id) WHERE i.source = 'vds'"""


def published(path: Path, house: str) -> dict[int, list[dict]]:
    out = {}
    for line in path.open():
        r = json.loads(line)
        out[r["id"]] = proposals([[None, x["BallotItemNumber"], x["Proposal"], x["MgtRecVote"], x["ClientVoteList"].split(", "), x["ResearchNotes"], None]
                                  for x in r["items"]], house)
    return out


def main(reasons: Path, dsn: str, out: Path, house: str) -> None:
    fresh, stored = published(reasons, house), collections.defaultdict(dict)
    with psycopg.connect(dsn) as c:
        meetings = c.execute(MEETINGS).fetchall()
        for external_id, *item in c.execute(ITEMS):
            _, mid, n = external_id.split(":")
            stored[int(mid)][int(n)] = item
    out.mkdir(parents=True, exist_ok=True)
    changed, count = [], collections.Counter()
    for year in YEARS:
        rows, ballots = [], []
        for external_id, name, security, day, record_day, kind, country, funds in meetings:
            if not day.startswith(str(year)):
                continue
            mid = int(external_id.split(":")[1])
            rows += [{"meetingid": mid, "FundID": f, "companyname": name, "Country": country, "SecurityID": security, "MeetingDate": day,
                      "RecordDate": record_day, "MeetingType": kind} for f in funds]
            votes = []
            for n, (number, text, recommended, vote, against) in sorted(stored[mid].items()):
                now = fresh[mid][n - 1] if n <= len(fresh[mid]) else None
                same = now and (now["proposal_text"], now["house_vote"]) == (text, vote)
                if not same:
                    changed.append((external_id, n, text, vote, now and (now["proposal_text"], now["house_vote"])))
                reason = now["rationale"] if same else ""
                count[year, "against" if against else "other", bool(reason)] += 1
                votes.append({"item_number": number, "proposal_text": text, "mgmt_rec": recommended or "", "house_vote": vote,
                              "voted_against_mgmt": against, "rationale": reason})
            ballots.append({"meeting_id": mid, "proposals": votes})
        (out / f"meetings_{year}.json").write_text(json.dumps({"data": rows}))
        (out / f"ballots_{year}.jsonl").write_text("\n".join(map(json.dumps, ballots)))
    for key, n in sorted(count.items()):
        print(*key, n)
    if changed:
        print(f"{len(changed)} items differ from the stored votes and get no reason", *changed[:20], sep="\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), sys.argv[4])
