"""Adds the votes of all our funds in all countries to the votes the package already holds, and the US companies it lacks.

    PYTHONPATH=<v2>/backend python add_all_votes.py files RAW_DIR DSN OUT_DIR HOUSE   # registers companies, writes the loader files
    python <v2>/backend/scripts/ingest_vds.py --data-dir OUT_DIR --years 2024 2025 2026 --customer-id 1   (--dry-run first)
    PYTHONPATH=<v2>/backend python add_all_votes.py link DSN                          # links US meetings that still have no company

RAW_DIR holds the public vote disclosure as fetched: `meetings/*.json` ({"data": [one row per meeting and fund]}) and
`ballots/<meetingid>.json` (the rows of one meeting for one of its funds; the funds never vote differently on an item).
HOUSE is the manager's name as the reasons write it. DSN is a database made from this package's own `db.sql`.

Next to this file:
- `funds.csv`: fund id and plain name. A fund that is not listed counts as fund 0, "Other own funds".
- `us_companies.csv`: US companies the package lacked, with sector, SEC number (CIK) and ISINs.
- `us_meetings.csv`: US meeting -> ISIN or CIK of its company. Checked by hand where the name was not the same.
Outside the US no company is created: a meeting is linked if `own_votes_files.Companies` or an earlier meeting of the same
name finds one, else it keeps only the company's name.
"""
from __future__ import annotations

import collections
import csv
import json
import sys
from pathlib import Path

import psycopg

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "build-2026-12-22"))
import own_votes_files as own
from arp.domains.stewardiq.vds_load import COUNTRY_CODES

LAST_DAY = "2026-12-24"
MEETING_FIELDS = ("companyname", "Country", "MeetingDate", "RecordDate", "MeetingType")
# `Companies.find` takes these for another company of almost the same name.
NOT_THE_SAME = {"First BanCorp.", "AMOREPACIFIC Holdings Corp.", "AmorePacific Group, Inc.", "Hulic Reit, Inc.", "Domino's Pizza Group Plc", "Keppel REIT", "Sekisui House Reit, Inc."}
# The Australian line of a US company, listed as a meeting of its own -> the same meeting of the US line.
SECOND_LISTING = {1909646: 1903380, 1941825: 1940945, 2059481: 2059331}


def table(name: str) -> list[dict[str, str]]:
    with (HERE / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def company_ids(db: psycopg.Connection) -> dict[str, str]:
    """ISIN or CIK (without leading zeros) -> company id."""
    return dict(db.execute("SELECT ltrim(value, '0'), company_id::text FROM company_identifiers "
                           "WHERE scheme IN ('ISIN', 'CIK') AND valid_to IS NULL").fetchall())


def register_us_companies(db: psycopg.Connection) -> int:
    known = company_ids(db)
    created = 0
    for row in table("us_companies.csv"):
        ids = [("CIK", row["cik"])] * bool(row["cik"]) + [("ISIN", i) for i in row["isins"].split()]
        if any(value in known for _, value in ids):
            continue
        cid = db.execute("INSERT INTO companies (name, country, sector) VALUES (%s, 'United States', %s) RETURNING id",
                         (row["name"], row["sector"] or None)).fetchone()[0]
        for scheme, value in ids:
            db.execute("INSERT INTO company_identifiers (company_id, scheme, value) VALUES (%s, %s, %s)", (cid, scheme, value))
        created += 1
    return created


def ballot(rows: list[dict], house: str) -> list[dict]:
    items: dict[int, list] = {}
    for x in rows:
        recommended = "" if x["MgtRecVote"] in (None, "None") else x["MgtRecVote"]
        item = items.setdefault(x["ItemOnAgendaID"], [x["SeqNumber"], (x.get("BallotItemNumber") or "").strip(), x["Proposal"],
                                                      recommended, set(), x.get("ResearchNotes"), None])
        item[4] |= {v.strip() for v in (x["ClientVoteList"] or "").split(",")} - {"", "None"}
    return own.proposals(sorted(items.values(), key=lambda i: i[0]), house)


class Stored:
    """The own votes the database already holds."""

    def __init__(self, db: psycopg.Connection) -> None:
        self.meetings, self.on_day = {}, collections.defaultdict(list)
        self.company_named, votes = collections.defaultdict(set), collections.defaultdict(list)
        for ext, name, day, country, record, kind, isin, cusip, cid in db.execute(
            "SELECT external_id, issuer_name, meeting_date::date::text, country, record_date::text, meeting_type, isin, cusip, company_uuid::text "
            "FROM vote_meetings WHERE source = 'vds'"):
            key = int(ext.split(":")[1])
            self.meetings[key] = {"companyname": name, "Country": country, "MeetingDate": day, "RecordDate": record, "MeetingType": kind,
                                  "SecurityID": isin or cusip}
            self.on_day[own.strict_key(name or ""), day].append(key)
            if cid:
                self.company_named[own.strict_key(name or ""), country].add(cid)
        for ext, text, vote in db.execute("SELECT vote_items.external_id, description, vote_label FROM vote_items JOIN vote_decisions USING (item_id) "
                                          "WHERE vote_items.source = 'vds'"):
            votes[int(ext.split(":")[1])].append((text, vote))
        self.votes = {k: sorted(v) for k, v in votes.items()}

    def same_as(self, row: dict, cast: list[dict]) -> int | None:
        mine = sorted((p["proposal_text"], p["house_vote"]) for p in cast)
        return next((k for k in self.on_day.get((own.strict_key(row["companyname"]), row["MeetingDate"][:10]), ()) if self.votes.get(k) == mine), None)


def security_of(m: dict, companies: own.Companies, stored: Stored, us: dict[str, str], isins: dict[str, list[str]], ids: dict[str, str]) -> str:
    """What the loader finds the meeting's company by: an ISIN of it, else the number the source gives."""
    row = m["row"]
    given = row["SecurityID"].strip().upper()
    if row["Country"] == "USA":
        cid = ids.get(us.get(f"1:{row['meetingid']}", ""))
    elif row["companyname"] in NOT_THE_SAME:
        cid = None
    else:
        found = (companies.find(row["companyname"], row["Country"], s, row["MeetingDate"][:10])[0] for s in sorted(m["securities"]))
        cid = next(filter(None, found), None)
        named = stored.company_named.get((own.strict_key(row["companyname"]), COUNTRY_CODES.get(row["Country"], row["Country"])), set())
        if not cid and len(named) == 1:
            (cid,) = named
    if not cid or ids.get(given) == cid:
        return given
    return (isins.get(cid) or [given])[0]


def files(raw: Path, dsn: str, out: Path, house: str) -> None:
    fund_names = {int(r["fund_id"]): r["name"] for r in table("funds.csv")}
    db = psycopg.connect(dsn)
    print("US companies created", register_us_companies(db))
    db.commit()
    stored, companies, ids = Stored(db), own.Companies(dsn), company_ids(db)
    isins = collections.defaultdict(list)
    for value, cid in sorted(ids.items()):
        if len(value) == 12:
            isins[cid].append(value)
    listed = collections.defaultdict(list)
    for path in sorted((raw / "meetings").glob("*.json")):
        for r in json.loads(path.read_text())["data"]:
            listed[r["meetingid"]].append(r)
    count = collections.Counter()
    funds = {key: set() for key in stored.meetings}
    new: dict[tuple, dict] = {}
    for key, rows in sorted(listed.items()):
        held_by = {r["FundID"] if r["FundID"] in fund_names else 0 for r in rows}
        if key in stored.meetings:
            funds[key] |= held_by
            continue
        if key in SECOND_LISTING:
            funds[SECOND_LISTING[key]] |= held_by
            count["merged: listed twice"] += 1
            continue
        row = rows[0]
        day = row["MeetingDate"][:10]
        cast = ballot(json.loads((raw / "ballots" / f"{key}.json").read_text()), house) if day <= LAST_DAY else []
        if not cast:
            count["left out: no vote published yet"] += 1
        elif (same := stored.same_as(row, cast)) is not None:
            funds[same] |= held_by
            count["merged: listed twice"] += 1
        else:
            m = new.setdefault((own.strict_key(row["companyname"]), day, row["MeetingType"], json.dumps(cast)),
                               {"row": row, "votes": cast, "funds": set(), "securities": set()})
            count["merged: listed twice" if m["funds"] else "new"] += 1
            m["funds"] |= held_by
            m["securities"] |= {r["SecurityID"].strip().upper() for r in rows}
    us = {r["meeting"]: r["company"] for r in table("us_meetings.csv")}
    out.mkdir(parents=True, exist_ok=True)
    for year in own.YEARS:
        kept = [m for m in new.values() if m["row"]["MeetingDate"][:4] == str(year)]
        rows = []
        for m in kept:
            security = security_of(m, companies, stored, us, isins, ids)
            rows += [{**{k: m["row"].get(k) for k in MEETING_FIELDS}, "meetingid": m["row"]["meetingid"], "SecurityID": security, "FundID": f}
                     for f in sorted(m["funds"])]
        for key, held_by in funds.items():
            if stored.meetings[key]["MeetingDate"][:4] == str(year):
                rows += [{**stored.meetings[key], "meetingid": key, "FundID": f} for f in sorted(held_by)]
        (out / f"meetings_{year}.json").write_text(json.dumps({"data": rows}))
        with (out / f"ballots_{year}.jsonl").open("w") as f:
            for m in kept:
                f.write(json.dumps({"meeting_id": m["row"]["meetingid"], "proposals": m["votes"]}) + "\n")
        print(year, len(kept), "new meetings", sum(len(m["votes"]) for m in kept), "votes")
    (out / "funds.json").write_text(json.dumps({"data": [
        {"fundID": i, "fundName": n, "FundFamilyID": 1, "FundFamilyName": "Own funds"} for i, n in fund_names.items()]}))
    print("meetings at the source", len(listed), "already stored", len(stored.meetings), dict(count))


def link(dsn: str) -> None:
    with psycopg.connect(dsn) as db:
        ids = company_ids(db)
        linked = 0
        for r in table("us_meetings.csv"):
            linked += db.execute("UPDATE vote_meetings SET company_uuid = %s WHERE source = 'vds' AND external_id = %s AND company_uuid IS NULL",
                                 (ids[r["company"]], r["meeting"])).rowcount
    print("US meetings linked", linked)


if __name__ == "__main__":
    if sys.argv[1] == "files":
        files(Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4]), sys.argv[5])
    else:
        link(sys.argv[2])
