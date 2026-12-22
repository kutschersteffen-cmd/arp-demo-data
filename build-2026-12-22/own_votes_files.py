"""Turns the vote records of our own funds into the files `backend/scripts/ingest_vds.py` loads, with neutral fund names.

    PYTHONPATH=<v2>/backend python own_votes_files.py RAW_DIR DSN OUT_DIR HOUSE

RAW_DIR holds the public vote disclosure as fetched: `meetings_<year>.json` ({"data": [one row per meeting and fund]})
and `ballots_<year>.jsonl` ({"meeting_id", "items": [[seq, number, text, management recommendation, [votes], reason, _]]}).
The reason is the published text as it is (`published_reason` makes it neutral, drops repeated parts and shortens it).
HOUSE is the manager's name as the reasons write it; it is an argument because it must not stand in this repository.
DSN is the database the votes go into: its companies, holdings and N-PX meetings decide which company a meeting is of.

The loader links a meeting to a company by ISIN or CUSIP only, but most records carry a national number (SEDOL and the
like). So this step looks the company up and writes an ISIN of it into `SecurityID`; `vote_meetings.isin` can therefore
come from a name match. The first of these that finds one company wins (`Companies.find`):
1. the ISIN, or the CUSIP inside a US or Canadian ISIN;
2. the N-PX filing's meeting with the same company name, on the same day if there is one;
3. the same name and country, legal forms and share classes left out;
4. `ALIAS`; 5. a shortened index name that starts the same way.
A meeting listed twice (same company, day, type and votes) is written once.
"""
from __future__ import annotations

import collections
import itertools
import json
import re
import sys
import unicodedata
from pathlib import Path

import psycopg

from arp.domains.stewardiq.vds_load import COUNTRY_CODES

YEARS = (2024, 2025, 2026)
LAST_DAY = "2026-12-21"
FUNDS = {39024: "MSCI World ETF", 30926: "MSCI Emerging Markets ETF", 32397: "MSCI Europe ETF", 30974: "S&P 500 ETF", 32379: "DAX ETF",
         32378: "Euro Stoxx 50 ETF", 63281: "Artificial Intelligence and Big Data ETF"}

LEGAL = set(["ag", "se", "sa", "nv", "plc", "ltd", "limited", "co", "corp", "corporation", "inc", "incorporated", "company", "group", "holding", "holdings", "the", "spa", "s", "a", "p", "n", "v", "ab", "asa", "as", "oyj", "oy", "kgaa", "bhd", "berhad", "tbk", "pt", "pjsc", "psc", "saog", "kk", "k", "de", "cv", "sab", "b", "c", "class", "cl", "and", "et", "of", "l", "t", "llc", "lp", "trust", "reit", "sgps", "jsc", "ojsc", "pcl", "public", "adr", "ads", "h", "reg", "ord", "shs", "sr", "ev", "societe", "anonyme", "aktiengesellschaft", "non", "voting", "pref", "preference", "npv", "par", "dr", "gdr", "cdi", "units", "unit", "stapled", "sh"])
SHORT_LEGAL = set(["co", "ltd", "limited", "inc", "plc", "the", "company", "sa", "ag", "nv", "se", "spa", "ab", "kgaa", "asa"])
SAME_WORD = {"intl": "international", "tech": "technology", "technologies": "technology", "ind": "industries", "fin": "financial",
             "mfg": "manufacturing", "svcs": "services", "elec": "electric", "bk": "bank"}
# Words an index provider's shortened name may leave out.
FILLER = set(["public", "nvdr", "esp", "ksc", "sak", "kscp", "nyrt", "kaisha", "adp", "class", "clas", "red", "ubl", "ubd", "thai", "thailand", "construccion", "servicios", "e", "consumer", "sries", "o", "subordinate", "bank", "pc", "cooperative", "insurance", "polska", "rs", "bcn", "sad", "ohg", "psu"])
# ISIN prefixes a company of a country may have, where `COUNTRY_CODES` names one or none.
ISIN_PREFIXES = {
    "India": "IN", "China": "CN KY HK BM", "South Africa": "ZA", "Saudi Arabia": "SA", "Brazil": "BR", "Cayman Islands": "KY CN US",
    "Indonesia": "ID", "Mexico": "MX", "Malaysia": "MY", "Thailand": "TH", "Turkey": "TR", "Israel": "IL", "Greece": "GR",
    "Chile": "CL", "Philippines": "PH", "Qatar": "QA", "Kuwait": "KW", "United Arab Emirates": "AE", "Hungary": "HU",
    "Czech Republic": "CZ", "Colombia": "CO", "Peru": "PE", "Egypt": "EG", "Hong Kong": "HK KY BM CN", "Bermuda": "BM HK KY",
    "Ireland": "IE US", "Netherlands": "NL US FR GB", "Switzerland": "CH IE US", "United Kingdom": "GB JE US IE GG IM",
    "Luxembourg": "LU FR US PL", "Jersey": "JE GB US", "USA": "US IE NL BM CH GB CA LR PA", "Canada": "CA US", "Liberia": "LR",
    "Panama": "PA", "Curacao": "AN CW", "Singapore": "SG KY", "Australia": "AU US", "Taiwan": "TW KY", "South Korea": "KR",
}
ANY_COUNTRY = {"TE Connectivity Ltd.", "Unibail-Rodamco-Westfield NV", "Wise Plc", "Carnival Plc", "Eurofins Scientific SE"}
# Another company of the pack has almost the same name; the company itself is not in the pack.
NOT_BY_NAME = {"LG H&H Co., Ltd.", "MITSUI E&S Co., Ltd.", "Samsung E&A Co., Ltd.", "Rakuten Bank Ltd.",
               "Beijing Enterprises Water Group Limited", "China State Construction International Holdings Limited"}
ALIAS = {  # company name in the records -> how the pack's name starts
    "Honeywell International Inc.": "HONEYWELL INTERNATIONAL", "FinecoBank SpA": "FINECOBANK", "L'Oreal SA": "L OREAL",
    "Bangkok Dusit Medical Services Public Co. Ltd.": "BANGKOK DUSIT", "Exxon Mobil Corporation": "EXXONMOBIL",
    "Assicurazioni Generali SpA": "GENERALI", "JD.com, Inc.": "JD.COM", "Blackstone Inc.": "BLACKSTONE",
    "The Blackstone Group Inc.": "BLACKSTONE", "Casey's General Stores, Inc.": "CASEYS", "A.P. Moller-Maersk A/S": "A P MOLLER",
    "A.P. Moller - Maersk A/S": "A P MOLLER", "Telia Co. AB": "TELIA", "Maplebear Inc.": "MAPLEBEAR", "Atlas Copco AB": "ATLAS COPCO",
    "PTT Public Company Limited": "PTT PCL", "PTT Exploration & Production Plc": "PTT EXPLOR",
    "PTT Exploration and Production Public Company Limited": "PTT EXPLOR",
}
FREQUENCIES = {"One Year", "Two Years", "Three Years"}


def _words(name: str) -> list[str]:
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower().replace("'", "").replace(".", "").replace(" & ", " and ")
    return re.sub(r"[^a-z0-9&]+", " ", plain).split()


def strict_key(name: str) -> str:
    """Keeps the words that tell sister companies apart: "SoftBank Corp." is not "SoftBank Group Corp."."""
    same = {"corporation": "corp", "holdings": "holding"}
    return " ".join(same.get(w, w) for w in _words(name) if w not in SHORT_LEGAL)


def loose_key(name: str) -> str:
    words = _words(re.sub(r"\(.*?\)", " ", name).replace("&", " "))
    return " ".join(w for w in (SAME_WORD.get(w, w) for w in words) if w not in LEGAL)


class Companies:
    def __init__(self, dsn: str) -> None:
        with psycopg.connect(dsn) as c:
            self.by_isin = dict(c.execute("SELECT upper(value), company_id::text FROM company_identifiers WHERE scheme = 'ISIN'").fetchall())
            self.names = {i: n for i, n in c.execute("SELECT id::text, name FROM companies") if i in set(self.by_isin.values())}
            weights = c.execute("SELECT company_id::text, sum(w) FROM (SELECT company_id, portfolio_id, max(coalesce(weight_pct, 0)) w "
                                "FROM holdings WHERE company_id IS NOT NULL GROUP BY 1, 2) x GROUP BY 1").fetchall()
            filing = c.execute("SELECT issuer_name, meeting_date::date::text, upper(isin) FROM vote_meetings "
                               "WHERE source = 'npx_urth_demo' AND isin IS NOT NULL").fetchall()
        self.weight = {i: float(w) for i, w in weights}
        self.isins = collections.defaultdict(list)
        self.by_cusip = collections.defaultdict(set)
        for isin, cid in sorted(self.by_isin.items()):
            self.isins[cid].append(isin)
            self.by_cusip[isin[2:11]].add(cid)
        self.filed = collections.defaultdict(set)  # strict key, and (strict key, day) -> companies
        for name, day, isin in filing:
            if cid := self.by_isin.get(isin):
                self.filed[strict_key(name)].add(cid)
                self.filed[strict_key(name), day].add(cid)
        self.by_name = collections.defaultdict(set)
        for cid, name in self.names.items():
            if key := loose_key(name):
                self.by_name[key].add(cid)
        self.by_first_word = collections.defaultdict(list)
        for key, cids in self.by_name.items():
            self.by_first_word[key.split()[0]].append((key.split(), cids))

    def largest(self, cids: set[str]) -> str:
        """Several companies are share lines of one issuer: the one with the largest holding."""
        return max(cids, key=lambda i: (self.weight.get(i, 0), i))

    def _in_country(self, country: str, cid: str) -> bool:
        prefixes = ISIN_PREFIXES.get(country) or COUNTRY_CODES.get(country) or ""
        return not prefixes or any(i[:2] in prefixes.split() for i in self.isins[cid])

    def find(self, name: str, country: str, security: str, day: str) -> tuple[str | None, str]:
        if security in self.by_isin:
            return self.by_isin[security], "isin"
        if len(security) == 9 and security in self.by_cusip:
            return self.largest(self.by_cusip[security]), "cusip"
        strict = strict_key(name)
        filed = {i for i in self.filed.get((strict, day)) or self.filed.get(strict) or () if self._in_country(country, i)}
        if len(filed) == 1:
            return filed.pop(), "filing"
        if name in NOT_BY_NAME:
            return None, "none"
        key = loose_key(name)
        if same := {i for i in self.by_name.get(key, ()) if name in ANY_COUNTRY or self._in_country(country, i)}:
            return self.largest(same), "name"
        if name in ALIAS and (same := {i for i, n in self.names.items() if n.upper().startswith(ALIAS[name])}):
            return self.largest(same), "alias"
        if key and (same := self._shortened(key, country)) and len({loose_key(self.names[i]) for i in same}) == 1:
            return self.largest(same), "prefix"
        return None, "none"

    def _shortened(self, key: str, country: str) -> set[str]:
        words, found = key.split(), set()
        for other, cids in self.by_first_word.get(words[0], ()):
            rest = words[len(other):] or other[len(words):]
            starts_alike = other == words[:len(other)] or words == other[:len(words)]
            for cid in cids:
                if not self._in_country(country, cid):
                    continue
                cut = len(self.names[cid].strip()) >= 31 and len(other) >= 2  # the index provider cut the name off
                if cut and (key.startswith(" ".join(other)) or len(other) >= 4 and key.startswith(" ".join(other[:-1]))) or other != words and starts_alike and set(rest) <= FILLER:
                    found.add(cid)
        return found


def against_management(recommended: str, vote: str) -> bool:
    if vote in FREQUENCIES:
        return recommended in FREQUENCIES and recommended != vote
    if vote == "Withhold":
        return recommended == "For"
    if vote == "For":
        return recommended in {"Against", "Withhold"}
    return vote == "Against" and recommended == "For"  # abstained or did not vote: neither side


def _neutral(house: str) -> list[tuple[re.Pattern[str], str]]:
    """Who the published reasons speak of, in our own words. The order matters: the first pattern that fits wins."""
    return [(re.compile(p.replace("HOUSE", re.escape(house))), w) for p, w in (
        (r"\bHOUSE (?:will|vill)\b", "we will"), (r"\bHOUSE considers\b", "we consider"), (r"\bHOUSE supports\b", "we support"),
        (r"\bHOUSE votes\b", "we vote"), (r"\bby HOUSE\b", "by us"), (r"\bHOUSE GUIDELINES\b", "OUR GUIDELINES"), (r"\bthe HOUSE\b", "our"),
        (r"\bHOUSE\b", "our"))]


_SENTENCE_START = re.compile(r"(^|[.:!?]\s+|\n\s*|- )(we|our)\b")
_QUOTED = re.compile(r"\s*^ *(?:OUR GUIDELINES *|In evaluating resolutions that [^\n]*:)$(.*)\Z", re.M | re.S)
_SECTION = re.compile(r"^\s*(\d+(?:\.\d+)+)", re.M)
_WATCHLIST = re.compile(r"^[ \t]*-?[ \t]*The company is on (?:the|our)\s+watchlist.*$", re.M | re.I)


def shortened(reason: str) -> str:
    """The reason without the guidelines some reasons quote at their end, and without the sentence about a watchlist. Their place is
    marked; of a quote the number of its section stays, so that the reason still names its guideline."""

    def section(quote: re.Match[str]) -> str:
        numbers = [n.split(".") for n in _SECTION.findall(quote[1])]
        same = itertools.takewhile(lambda parts: len(set(parts)) == 1, zip(*numbers))
        return f"\n{'.'.join(p[0] for p in same)}. [Shortened: the quoted guideline is left out]"

    return _WATCHLIST.sub("- [Shortened: one sentence is left out]", _QUOTED.sub(section, reason))


def published_reason(text: str | None, house: str) -> str:
    """The published reason without `NA` and repeated parts, with "we" and "our" for `house`, the name of the manager; shortened."""
    parts = dict.fromkeys(p.strip() for p in (text or "").split("<br>"))
    reason = "\n".join(p for p in parts if p not in ("", "NA"))
    for pattern, words in _neutral(house):
        reason = pattern.sub(words, reason)
    return shortened(_SENTENCE_START.sub(lambda m: m[1] + m[2].capitalize(), reason))


def proposals(items: list, house: str) -> list[dict]:
    out = []
    for _seq, number, text, recommended, votes, reason, _ in items:
        cast = {v for v in votes if v and v != "None"}
        if not cast or not (text or "").strip():
            continue
        (vote,) = cast  # every fund's vote on an item is the same
        out.append({"item_number": number, "proposal_text": text.strip(), "mgmt_rec": recommended or "",
                    "house_vote": "Do Not Vote" if vote == "Did Not Vote" else vote, "rationale": published_reason(reason, house),
                    "voted_against_mgmt": against_management(recommended or "", vote)})
    return out


def main(raw: Path, dsn: str, out: Path, house: str) -> None:
    companies, how, meetings = Companies(dsn), collections.Counter(), {}
    out.mkdir(parents=True, exist_ok=True)
    for year in YEARS:
        ballots = {b["meeting_id"]: b["items"] for b in map(json.loads, (raw / f"ballots_{year}.jsonl").open())}
        for r in json.loads((raw / f"meetings_{year}.json").read_text())["data"]:
            day = r["MeetingDate"][:10]
            if r["FundID"] not in FUNDS or day > LAST_DAY or not ballots.get(r["meetingid"]):
                continue
            cast = proposals(ballots[r["meetingid"]], house)
            same = (strict_key(r["companyname"]), day, r["MeetingType"], json.dumps(cast))
            m = meetings.setdefault(same, {"id": r["meetingid"], "year": year, "votes": cast, "funds": {}, "companies": set(), "row": r})
            m["funds"][r["FundID"]] = None
            security = r["SecurityID"].strip().upper()
            cid, found_by = companies.find(r["companyname"], r["Country"], security, day)
            how[found_by] += 1
            if cid:
                m["companies"].add((cid, security if security in companies.by_isin else companies.isins[cid][0]))
    for year in YEARS:
        kept = [m for m in meetings.values() if m["year"] == year]
        rows = []
        for m in kept:
            linked = dict(sorted(m["companies"], reverse=True))  # A and H shares: the line with the largest holding
            security = linked[companies.largest(set(linked))] if linked else m["row"]["SecurityID"]
            fields = {k: m["row"].get(k) for k in ("companyname", "Country", "MeetingDate", "RecordDate", "MeetingType")}
            rows += [{**fields, "meetingid": m["id"], "SecurityID": security, "FundID": fund} for fund in m["funds"]]
        (out / f"meetings_{year}.json").write_text(json.dumps({"data": rows}))
        with (out / f"ballots_{year}.jsonl").open("w") as f:
            for m in kept:
                f.write(json.dumps({"meeting_id": m["id"], "proposals": m["votes"]}) + "\n")
        print(year, len(kept), "meetings", sum(len(m["votes"]) for m in kept), "votes")
    funds = [{"fundID": i, "fundName": n, "FundFamilyID": 1, "FundFamilyName": "Own funds"} for i, n in FUNDS.items()]
    (out / "funds.json").write_text(json.dumps({"data": funds}))
    print("records linked by", dict(how))


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), sys.argv[4])
