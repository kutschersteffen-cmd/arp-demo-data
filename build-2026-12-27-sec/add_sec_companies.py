"""Adds SEC numbers to the companies the portfolios hold, the listed US companies the package lacked, the key figures of all of them from
SEC company facts, and one portfolio of the companies that no other portfolio holds.

    PYTHONPATH=<v2>/backend python add_sec_companies.py companies DSN      # SEC numbers, share classes, new companies
    PYTHONPATH=<v2>/backend python add_sec_companies.py figures DSN FACTS REPORT.csv [PART PARTS]   # FACTS: <cik>.json.gz per company
    PYTHONPATH=<v2>/backend python add_sec_companies.py filings DSN LISTS   # LISTS: <cik>.json.gz per company
    PYTHONPATH=<v2>/backend python add_sec_companies.py reports DSN URLS.csv TEXTS   # after filings; TEXTS: <cik>.txt.gz per company
    PYTHONPATH=<v2>/backend python add_sec_companies.py votes DSN URLS.csv PAGES   # after filings; PAGES: <cik>.html.gz per company
    PYTHONPATH=<v2>/backend python add_sec_companies.py portfolio DSN

DSN is a database made from this package's own `db.sql`, then `arp db upgrade` and `arp db companies import-strata --dataset
company-data/strata-msci-world.json`. `figures` does what `arp db companies load-sec` does, only from downloaded answers and, with PART
and PARTS, on several processes; `load-sec` itself fetches one company a second from SEC.

Next to this file:
- `held_ciks.csv`: ISIN of a held company -> its SEC number, and how it was found. "listing": the ISIN's US ticker (OpenFIGI) is the one SEC
  lists for that number. "name, checked by hand": only the name says so, each one was looked at.
- `share_classes.csv`: two entries of the package that are share classes of one company; the second becomes part of the first.
- `us_companies.csv`: US companies with a listing on NYSE, Nasdaq or Cboe and an annual report since October 2025 that the package lacked.
  No blank check companies, no commodity, currency or crypto funds, none with only a bond or preferred share listed. The sector is filled only where at least 90 % of the companies known
  with the same SEC industry code have it.
"""
from __future__ import annotations

import csv
import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from datetime import date
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

HERE = Path(__file__).resolve().parent
ASKED = date(2026, 12, 27)  # the day SEC was asked for the filing lists
DAY = "2026-11-02"  # the newest date of the other portfolios
PORTFOLIO, PORTFOLIO_NAME = "portfolio_not_in_an_index", "Companies in no index (equal weight)"


def table(name: str) -> list[dict[str, str]]:
    with (HERE / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def add_companies(s: Session) -> None:
    from arp.db.companies import merge, resolve

    by_isin = lambda isin: s.scalar(text("SELECT company_id FROM company_identifiers WHERE scheme = 'ISIN' AND value = :v AND valid_to IS NULL"), {"v": isin})  # noqa: E731
    merged = 0
    for row in table("share_classes.csv"):
        keep, drop = by_isin(row["keep_isin"]), by_isin(row["merge_isin"])
        if keep and drop and keep != drop:
            merge(s, keep, drop)
            merged += 1
    known = set(s.scalars(text("SELECT ltrim(value, '0') FROM company_identifiers WHERE scheme = 'CIK' AND valid_to IS NULL")))
    found = 0
    for row in table("held_ciks.csv"):
        if row["cik"] not in known and (company := by_isin(row["isin"])):
            s.execute(text("INSERT INTO company_identifiers (company_id, scheme, value) VALUES (:c, 'CIK', :v)"), {"c": company, "v": row["cik"]})
            known.add(row["cik"])
            found += 1
    new = 0
    tickers = set(s.scalars(text("SELECT value FROM company_identifiers WHERE scheme = 'TICKER' AND valid_to IS NULL")))
    for row in table("us_companies.csv"):
        if row["cik"] in known:
            continue
        ids = [("CIK", row["cik"])] + [("TICKER", row["ticker"])] * (row["ticker"] not in tickers)
        attrs = {"country": "United States"} | ({"sector": row["sector"]} if row["sector"] else {})
        resolve(s, ids, name=row["name"], allow_create=True, attrs=attrs)
        tickers.add(row["ticker"])
        new += 1
    print(f"{merged} share classes merged, {found} SEC numbers added, {new} companies added")


def add_figures(dsn: str, facts: Path, report: Path, part: int, parts: int) -> None:
    from arp.db.session import transaction
    from arp.domains.data_hub.public import sec_load, sec_run

    def fetch(cik: str) -> dict | None:
        path = facts / f"{int(cik)}.json.gz"
        return json.loads(gzip.decompress(path.read_bytes())) if path.exists() else None

    with transaction(dsn) as s:
        companies = sec_load.companies(s)[part::parts]
    outcomes = list(sec_run.run(companies, fetch, lambda: transaction(dsn), store=True))
    sec_run.write_report(report, outcomes)
    print(f"{len(outcomes)} companies, {sum(len(o.changes) for o in outcomes)} figures, {sum(o.status == 'failed' for o in outcomes)} failed")


def add_filings(dsn: str, lists: Path) -> None:
    """The filings since 2024 of every company SEC lists any for, from `<cik>.json.gz` per company (columns of SEC's submissions)."""
    from arp.domains.data_hub.public import sec_library as library
    from arp.ingestion.edgar import SecFiling

    kept = 0
    for path in sorted(lists.glob("*.json.gz")):
        answer = json.loads(gzip.decompress(path.read_bytes()))
        cik = answer["cik"]
        rows = sorted((r for r in answer["rows"] if r[0] in library.FORMS), key=lambda r: (r[2], r[1]), reverse=True)
        found = [SecFiling(form=form, accession=accession, filed_at=filed, report_date=report or None, items=items or "",
                           url=f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession.replace('-', '')}/{document or ''}")
                 for form, accession, filed, report, items, document, _ in rows]
        if found:
            library.store_filings(dsn, cik, library.StoredFilings(as_of=ASKED, since=library.SINCE, filings=library.newest_of_each_kind(found)))
            kept += 1
    print(f"filings of {kept} companies")


def _read(path: Path, form: str):
    from arp.domains.data_hub.sec_sections import sections

    return path.name.split(".")[0], sections(gzip.decompress(path.read_bytes()).decode(), form)


def add_reports(dsn: str, urls: Path, texts: Path) -> None:
    """Business, risk factors, legal proceedings and MD&A of the newest annual report of every company a portfolio held before this build."""
    from arp.domains.data_hub.public import sec_library as library

    with urls.open() as f:
        rows = {row["cik"]: row for row in csv.DictReader(f) if row["kind"] == "annual" and (texts / f"{row['cik']}.txt.gz").exists()}
    with ProcessPoolExecutor(4) as pool:
        jobs = [pool.submit(_read, texts / f"{cik}.txt.gz", row["form"]) for cik, row in rows.items()]
        found = dict(job.result() for job in jobs)
    kept = 0
    for cik, read in found.items():
        filing = next(f for f in library.filings(dsn, cik).filings if f.accession == rows[cik]["accession"])
        if any(section.status != "not_found" for section in read):
            library.store_report(dsn, cik, filing, read)
            kept += 1
    print(f"annual reports of {kept} companies, {len(found) - kept} without a section")


def _vote(path: Path, filing):
    from arp.domains.data_hub.public import sec_library as library

    return path.name.split(".")[0], library.vote_on_pay(filing, gzip.decompress(path.read_bytes()).decode())


def add_votes(dsn: str, urls: Path, pages: Path) -> None:
    """The result of the last vote on pay, from each company's newest 8-K about a shareholder meeting."""
    from arp.domains.data_hub.public import sec_library as library

    with urls.open() as f:
        asked = {row["cik"]: row["accession"] for row in csv.DictReader(f) if row["kind"] == "vote" and (pages / f"{row['cik']}.html.gz").exists()}
    lists = {cik: library.filings(dsn, cik) for cik in asked}
    with ProcessPoolExecutor(4) as pool:
        jobs = [pool.submit(_vote, pages / f"{cik}.html.gz", next(f for f in lists[cik].filings if f.accession == accession)) for cik, accession in asked.items()]
        found = {cik: vote for cik, vote in (job.result() for job in jobs) if vote}
    for cik, vote in found.items():
        library.store_filings(dsn, cik, lists[cik].model_copy(update={"vote_on_pay": vote}))
    print(f"votes on pay of {len(found)} companies, {len(asked) - len(found)} without a result")


def add_portfolio(s: Session) -> None:
    """Every company that no portfolio holds, at equal weight. One without an ISIN is listed under its SEC number."""
    rows = s.execute(text("""
        SELECT c.id, c.name,
               (SELECT min(value) FROM company_identifiers i WHERE i.company_id = c.id AND scheme = 'ISIN' AND valid_to IS NULL),
               (SELECT min(value) FROM company_identifiers i WHERE i.company_id = c.id AND scheme = 'CIK' AND valid_to IS NULL)
        FROM companies c
        WHERE NOT EXISTS (SELECT 1 FROM holdings h WHERE h.company_id = c.id AND h.portfolio_id <> :p)
          AND NOT EXISTS (SELECT 1 FROM company_identifiers i WHERE i.scheme = 'MERGED_INTO' AND i.valid_to IS NULL
                          AND i.value = upper(c.id::text) AND i.company_id <> c.id)
        ORDER BY c.name, c.id"""), {"p": PORTFOLIO}).all()
    rows = [r for r in rows if r[2] or r[3]]
    s.execute(text("DELETE FROM holdings WHERE portfolio_id = :p"), {"p": PORTFOLIO})
    s.execute(text("INSERT INTO portfolios (portfolio_id, name, tags) VALUES (:p, :n, '{}') ON CONFLICT (portfolio_id) DO UPDATE SET name = :n"),
              {"p": PORTFOLIO, "n": PORTFOLIO_NAME})
    for company, name, isin, cik in rows:
        security = isin or f"CIK{int(cik):010d}"
        legacy = f"isin_{isin}" if isin else f"cik_{cik}"  # how the older tables name a company
        values = {"p": PORTFOLIO, "s": security, "d": DAY, "i": isin, "w": 100 / len(rows), "v": 1e8 / len(rows), "c": company, "n": name, "l": legacy}
        s.execute(text("INSERT INTO legacy_companies (company_id, name, cik, country, sector, nace_rev) SELECT :l, name, :k, country, sector, '2' "
                       "FROM companies WHERE id = :c ON CONFLICT DO NOTHING"), values | {"k": cik})
        s.execute(text("INSERT INTO company_identifiers (company_id, scheme, value) VALUES (:c, 'UNIVERSE', upper(:l)) ON CONFLICT DO NOTHING"), values)
        s.execute(text("INSERT INTO securities (security_id, isin, name, asset_class, currency, company_id, company_uuid) "
                       "VALUES (:s, :i, :n, 'equity', 'USD', :l, :c) ON CONFLICT (security_id) DO UPDATE SET company_uuid = :c"), values)
        s.execute(text("INSERT INTO holdings (portfolio_id, security_id, as_of_date, quantity, price, market_value, fx_rate_to_eur, market_value_eur, "
                       "weight_pct, company_id) VALUES (:p, :s, :d, :v, 1, :v, 1, :v, :w, :c)"), values)
    print(f"{len(rows)} companies in {PORTFOLIO}")


@contextmanager
def session(dsn: str):
    with Session(create_engine(dsn)) as s, s.begin():
        yield s


def main(step: str, dsn: str, *rest: str) -> None:
    if step == "figures":
        facts, report, part, parts = (*rest, "0", "1")[:4]
        add_figures(dsn, Path(facts), Path(report), int(part), int(parts))
        return
    if step == "filings":
        add_filings(dsn, Path(rest[0]))
        return
    if step == "reports":
        add_reports(dsn, Path(rest[0]), Path(rest[1]))
        return
    if step == "votes":
        add_votes(dsn, Path(rest[0]), Path(rest[1]))
        return
    with session(dsn) as s:
        {"companies": add_companies, "portfolio": add_portfolio}[step](s)


if __name__ == "__main__":
    main(*sys.argv[1:])
