# ARPv2 demo data

The prepared demo database of ARPv2 (Agentic-Research-Pipeline-v2) as one package, split into parts under 95 MB so a
plain `git clone` brings it (no Git LFS, no release download). Built on 2026-11-29 from v2 PR #181 (commit 363833b); what it holds and how
it was built: `demo-data/prep/README.md` in the v2 repo.

Since 2026-12-06 the package also holds the **stored document index** of the ten showcase companies (RWE, E.ON, Engie,
BASF, thyssenkrupp, Heidelberg Materials, NextEra, Duke Energy, Dow, Nucor): 19 documents cut into 53,132 chunks
(`document_sections`, `document_chunks`) with one MiniLM vector each (`chunk_embeddings`, model key `minilm`), all in
Postgres. A live extraction on one of these reports therefore skips parsing and indexing and goes straight to
retrieval and the model. The vectors are MiniLM only (384 dimensions, computed locally); no gateway embeddings are
stored. Check it after the import: `python -m arp documents index --company RWE` must print `1 unchanged`.

Since 2026-12-07 it also holds three **Theme Radar scans** (weeks 2026-W46 to 2026-W48, made on 2026-12-01): 3
`signal_scans`, 1,760 `signal_items`, the three `emerging_themes_*` runs with their run folders and the `topic_periods`,
`topic_lineage` and `topic_candidates` documents. R&D Lab then shows 37 themes on the radar and the momentum chart.
They were taken from the pack on branch `claude/project-thread-uqr9a6` and added to this one; nothing else changed.

Since 2026-12-07 the 37 radar themes carry readable names ("Digital-asset and stablecoin regulation" instead of the clustering's top terms "digital, asset, digital asset"). Only the `representative_label` text of the clusters in the `topic_periods` documents changed (42 replacements); counts, scores and ids are untouched.

Since 2026-12-13 the package holds showable data for the newer screens (built on v2 main 49121be, checked by a fresh
import on main 93b13ca). The scripts that made it are in `build-2026-12-13/` (they need a running stack with
`config/users.e2e.json`):

- **Rating Builder 2:** the format-2 rating "Transition plan quality" (pillars Ambition, Governance, Delivery; a cap on
  new unabated coal, a notch on missed progress). v1 ratified, v2 a draft with other weights; an approved override
  (Duke Energy to A) and a pending one (NextEra to AA). `rating.py`.
- **Design Studio:** the ratified project scorecard "Transition plan credibility" with one assessment run, and 1 to 4
  decarbonisation levers per Climate transition company as analyst inputs, each read from that company's own report
  in this pack (Argus does not extract levers yet). The framework places all 10 companies; none is "Not placed".
  `ds_scorecard.py`, `levers.py`.
- **Theme graph and drivers:** the electrolyser theme graph (`tax_electrolyser_makers` v1, 13 approved nodes, 13
  approved edges from the STRATA pilot) with 29 company exposures; the classification backbone imported from
  `phase2-sources` (NACE, CPA, HS, CN, EXIOBASE); NACE classes for 8 steel and cement companies; four drivers with
  a quote from their official page: EU Net-Zero Industry Act, EU Critical Raw Materials Act (Iridium link left
  proposed for the review queue), US clean hydrogen production credit, EU CBAM (NACE code links). `theme_graph*.py`,
  `drivers*.py`, `classifications.csv` (`arp db companies classify --csv`).
- **StewardIQ votes:** the N-PX records and the voting demo set are loaded, and the Nucor and Kinder Morgan meetings
  are evaluated, so the overview shows 23 votes to decide. Before that, 19 companies that existed twice (once with a
  CIK, once with an ISIN, e.g. Apple, Microsoft, Chevron) were merged with `arp db companies merge`.
- **Document index:** re-cut with chunker 2 (53,223 chunks, the old chunker-1 rows removed).
- **Two groups of reports.** Parsed *and* indexed (an extraction starts at retrieval): the 19 annual reports and SEC
  filings of the ten showcase companies above. Parsed live in the demo (no stored parse, so the run shows parsing):
  PowerCell (66 pages, about 4.5 minutes with docling on 4 CPU cores), HydrogenPro (113 pages) and Burckhardt
  Compression (168 pages). The text reader (`pdf_parser=text` in the Argus profile settings) parses them in seconds.
  Before a live docling parse run `scripts/launch_jupyter.sh check`: it must print `ok model cache docling`; from v2
  PR #592 on it also fails when torchvision does not match torch.

Since 2026-12-21 the package is rebuilt on v2 main d3ea217 (Alembic 0033_stw_policy_versions; checked by a fresh
import into an empty database, then the user journeys and a route walk on it):

- **Document index sections fixed:** 31,688 of the 53,223 chunks pointed at a section of an older cut (the 0032
  migration labelled the old sections chunker 2), so a Desk source showed a bare heading. Chunks and sections were
  cut again from the stored parses; same 53,223 chunks and 11,929 sections, every chunk now inside its section, all
  MiniLM vectors kept (same chunk ids).
- **Empty duplicate companies removed:** the 19 companies merged away on 2026-12-13 (e.g. "KINDER MORGAN", "APPLE")
  had no rows left anywhere but still matched a name search before their survivor. They are deleted; each survivor
  keeps its `MERGED_INTO` alias. 2,558 companies.
- **Votes linked to companies:** `arp stewardship link-meetings --apply` linked 3,518 of 4,131 N-PX meetings to
  registry companies, so Ask can answer vote questions by company name.

The steps are in `build-2026-12-21/` (`recut_index.py` with `ARP_POSTGRES_DSN` set, run from `backend/`;
`delete_merged_shells.sql`). The pack was cut from a database the journeys never touched, and its folders are the
2026-12-13 ones unchanged.

The package also carries the lean Pyodide tarball `pyodide-0.29.3-arp.tar.bz2`, so the Python sandbox works without a
second download.

## Load it

1. Clone (next to the v2 checkout):

       git clone --depth 1 https://github.com/kutschersteffen-cmd/arp-demo-data.git

2. Join the parts and check them (Python standard library only):

       python arp-demo-data/reassemble.py

   It prints `ok .../arpv2-demo-pack.tar.gz (466 MB, 6 parts, sha256 checked)`, or `FAIL` and exit 1.

3. Create an empty database with the vector extension, before the first `scripts/launch_jupyter.sh up` (starting the
   API creates tables, and the import refuses a database that already has some).

   **Local Postgres (primary).** Postgres 16 with pgvector on `PATH` (`initdb`, `pg_ctl`, `psql`; from Artifactory or
   `conda install -c conda-forge postgresql=16 pgvector`). This sets it up the way the launcher's
   `ARP_LAUNCH_POSTGRES=conda` mode does, so `up` reuses it later:

       export ARP_LAUNCH_HOME=${ARP_LAUNCH_HOME:-$HOME/.arp}; PGDATA=$ARP_LAUNCH_HOME/pgdata
       initdb -D "$PGDATA" -U arp -A trust -E UTF8
       printf "listen_addresses = ''\nunix_socket_directories = '%s'\n" "$PGDATA" >> "$PGDATA/postgresql.conf"
       pg_ctl -D "$PGDATA" -w -l "$ARP_LAUNCH_HOME/postgres.log" start
       createdb -h "$PGDATA" -U arp arp && psql -h "$PGDATA" -U arp arp -c 'create extension vector'

   In `backend/.env`: `ARP_LAUNCH_POSTGRES=conda` and `ARP_POSTGRES_DSN=postgresql+psycopg://arp@/arp?host=<PGDATA>`
   (the absolute path). A Postgres the corporate environment already runs works too: an empty database with `create extension vector`
   and its DSN in `ARP_POSTGRES_DSN`. pgvector is required (the first migration creates the extension).

   **pgserver (fallback, Python 3.12 or older).** `pip install pgserver`, then:

       python - <<'PY'
       import os, pgserver
       s = pgserver.get_server(os.path.expanduser(os.environ.get("ARP_LAUNCH_HOME", "~/.arp")) + "/pgserver", cleanup_mode=None)
       s.psql("CREATE DATABASE arp;"); print(s.get_uri())
       PY
       export PATH="$(python -c 'import pgserver._commands as c; print(c.POSTGRES_BIN_PATH)'):$PATH"

   Add `create extension vector` in that database (`psql "<printed uri, database arp>" -c 'create extension vector'`),
   put `ARP_LAUNCH_POSTGRES=pgserver` and the DSN (`postgresql+psycopg://...`/arp) in `backend/.env`, and keep that
   `PATH` for step 4, since the import calls `psql`.

4. From the v2 checkout's `backend/`:

       python scripts/demo_pack.py import ../../arp-demo-data/arpv2-demo-pack.tar.gz

   It restores the database and the data folders, restores the report files from the blob store, writes the
   simulated portfolio values again (about 30 s), copies the Pyodide tarball to `${ARP_LAUNCH_HOME:-~/.arp}/pyodide/`,
   runs `arp db upgrade` and checks the row counts. Every line starts `ok`; any `FAIL` means exit 1.

5. Start ARP as usual (`scripts/launch_jupyter.sh up`). Demo users: `config/users.e2e.json` (analyst1, approver1,
   approver2).

## What is not real

The model answers were made with Claude in a cloud prep session (no Gemini key there), except in the four runs of 24 December,
which are real Gemini runs (last paragraph); a run in the corporate environment with Gemini can answer differently. ESG values, controversial revenue shares, transition grades and the June to October 2026 holdings
history are simulated. The Theme Radar scans use real news and filing feeds with a fixed as-of date per week; they are a sample, not a complete picture. The US risk factors are real 10-K text (20 SEC filings). The War-Room engagements, commitments and the Triage Inbox items are invented; the votes are the
real N-PX records of iShares MSCI World.

Since 2026-12-22 the framework "Climate transition" (`fw_climate_transition`) is converted to one verdict engine
(v2 spec `one-verdict-engine`): version 2 carries the metrics of its scorecard groups (Ambition, Governance,
Delivery; the two components without metrics, Levers and Resources, are gone), version 1 is retired. Made with
`arp db verdict-migrate --apply` on the previous release and ratified by a second user. The 10 companies keep
their grades; 4 scores move by 0.1 (rounding). Only the two `design_studio_frameworks` rows of `app_documents`
changed. The new upgrade guard of v2 (0042) refuses the old pack, so this pack is the one to use from then on.

Since 2026-12-22 (second change that day) the votes are read again with the corrected N-PX reading (v2 PR #866): an N-PX
filing says whether a vote was for or against management's recommendation, not what management recommended. 2,011 of the
59,786 votes are now against management (before: 1,894). Only `vote_decisions.against_management` (3,701 rows) and
`vote_items.management_recommendation` (4,018 rows) changed; every other row and file is the same. The step is
`build-2026-12-22/reread_votes.py`; checked by a fresh import on v2 main 976b389.

Since 2026-12-22 (third change that day) the package also holds the **votes of our own funds**, taken from the public
vote disclosure website: 9,988 meetings from January 2024 to 21 December 2026 with 108,271 votes, 28,583 of them
against management (26.4 %), source `vds`. They are the meetings of the seven ETFs whose holdings are in this package,
under plain names (MSCI World ETF, MSCI Emerging Markets ETF, MSCI Europe ETF, S&P 500 ETF, Euro Stoxx 50 ETF, DAX ETF,
Artificial Intelligence and Big Data ETF). A meeting the website lists twice (same company, day, type and votes) is in
the package once; for A and H shares it is linked to the line with the larger holding.

8,344 meetings are linked to a company of this package; most others are companies the ETFs no longer hold. The website
often gives a national number instead of an ISIN, so many links, and with them **`vote_meetings.isin`, come from the
company's name** and country. The steps and the exceptions are in `build-2026-12-22/own_votes_files.py`. Where the iShares
filing has a meeting with the same name and day, 3,142 links agree; 5 name another share line of the same issuer and 2
(HKT) are not linked.

A vote counts as against management when it differs from the recommendation; an abstention never does. The iShares
MSCI World records (source `npx_urth_demo`) stay as they were; from v2 PR #872 on, Ask and the monitoring answer "how did we vote" from our own votes only. The database is now at
Alembic 0043_vote_funds: **the import needs v2 main ee128fbf or later**, and questions about all votes need PR #872. Only
`db.sql` and the revision in `manifest.json` changed (`build-2026-12-22/replace_db.py`); checked by a fresh import.

Since 2026-12-22 (fourth change that day) 23,528 of these 108,271 votes also carry the **reason** the vote disclosure
website publishes, in `vote_decisions.rationale`; only that column changed. Of the votes against management 653 of 10,750
have a reason in 2024 (the website starts in October 2024), 8,836 of 9,025 in 2025 and 8,604 of 8,808 in 2026. The
reasons are word for word, except that the manager's name reads "we", "our" or "us", repeats of the same text are dropped
and 1,850 reasons are shortened: 1,810 quoted the manager's guidelines in full, 40 named an internal watchlist. Their
place reads `[Shortened: …]`; of a quote the number of its section stays. About 200 reasons mention the proxy adviser. The
step is `build-2026-12-22/add_vote_reasons.py`, then the loader
`ingest_vds.py` and `replace_db.py`. The package without the reasons is in this repository's history at commit 91c1cb5.

Since 2026-12-23 three companies carry their GICS sector instead of "Tech": **Alphabet and Meta are Communication Services,
Amazon ("Amazon.com Inc.") is Consumer Discretionary**. Only these three values of `companies.sector` changed; every other
row and file is the same. Information Technology falls from 35.4 % to 30.6 % of MSCI World and from 44.8 % to 38.3 % of the
S&P 500, Communication Services rises by the same share. The step is `build-2026-12-23/set_sectors.py`; checked by a
fresh import on v2 main bdf9d800. A database that is already loaded gets the same values with:

    update companies set sector = 'Communication Services' where sector = 'Tech' and name in ('Alphabet Inc.', 'Meta Platforms Inc.');
    update companies set sector = 'Consumer Discretionary' where sector = 'Tech' and name = 'Amazon.com Inc.';

Since 2026-12-23 (second change that day) the **voting research of Nucor and Kinder Morgan** (83 facts, 23 recommendations)
belongs to the meetings of our own funds instead of the iShares filing's copy of them, and the two engagement objectives of
RWE and BASF point at our own vote item. The filing (source `npx_urth_demo`) stays complete, only as a benchmark: no
meeting, item or vote was deleted or changed, and all row counts are the same. The recommendations were made again with
the same guidelines; all 23 have the same direction and status, with new ids and a new audit chain. The step is
`build-2026-12-23/move_research.py`; it needs the v2 change of 23 December that makes the filing a benchmark (an older v2
shows the research too, but finds no fund votes to compare it with). A database that is already loaded gets the same
change from the v2 checkout's `backend/` (a dry run without `--apply`; it refuses when somebody has worked on the
recommendations):

    ARP_POSTGRES_DSN=... PYTHONPATH=. python ../../arp-demo-data/build-2026-12-23/move_research.py --apply

Since 2026-12-23 (third change that day) three extracted climate targets are converted right: the target year of
**Heidelberg Materials** and of **Dow** is 2030 instead of 2030000000, and the target reduction of Dow is 15 % instead of
15000000 %. The report's sentence also names tonnes in millions, and that "million" had been applied to the year and the
percentage. The printed values were stored right. Only `canonical_value` and `scale_applied` changed, in 12 rows
(`company_facts` 4, `field_observations` 3, `review_items` 3, `run_results` 2); the review decisions and the run's snapshots
stay as they were. The step is `build-2026-12-23/set_scaled_values.py`; checked by a fresh import on v2 main 9655eb9d. A
database that is already loaded gets the same change with:

    psql <dsn> -f build-2026-12-23/set_scaled_values.sql

Since 2026-12-23 (fourth change that day) no company is listed twice any more. Ten companies had two entries and are
**merged into one**: Aluminum Corporation of China, Axia Energia, Lindt & Sprüngli, Chongqing Rural Commercial Bank, COSCO
Shipping Energy Transportation, Industrial and Commercial Bank of China, PhosAgro, Rio Tinto, Yangtze Optical Fibre and
Cable, thyssenkrupp. EQT and Merck are two different companies each and only got clearer names (`EQT (Sweden)`,
`EQT (United States)`, `MERCK (Germany)`, `MERCK & CO INC (United States)`). No row is deleted: the merged entries stay as
retired ones that point to the kept company, and Data Hub > Changes shows all twelve steps, each with Undo. 54 holdings,
9 securities, 5 meetings and thyssenkrupp's few rows moved. The database in the package is now at Alembic
0048_change_journal, so it needs v2 main with PR #1122 (24 December) or later. The step is `build-2026-12-23/merge_twice_listed.py`;
checked by a fresh import. A database that is already loaded gets the same change in the app (Data Hub > Security Master >
Listed twice > `Follow ARP for all`) or from the v2 checkout's `backend/`, both with v2 PRs #1114 and #1122 (a dry run
without `--apply`):

    PYTHONPATH=. python ../../arp-demo-data/build-2026-12-23/merge_twice_listed.py <dsn> --apply

Since 2026-12-24 the **quotes of the Argus values show the signs the reports print**: "R&D" instead of "R&amp;D". 31 quotes
of 20 values changed (Dow, RWE, Duke Energy, Heidelberg Materials, Engie, Sungrow), with their copies in `run_results` and
`review_items`: 60 rows, only the text of the quote. Values, places in the reports and decisions are the same; the review
snapshots and the run traces are records and stay. **It needs v2 main with PR #1165 or later**: an older v2 does not find a
cleaned quote in the stored text when a value is published. The step is `build-2026-12-24/clean_quotes.py`; checked by a
fresh import. A database that is already loaded gets the same change with (a dry run without `--apply`):

    python build-2026-12-24/clean_quotes.py <dsn> --apply

Since 2026-12-24 (second change that day) the package holds four **real Gemini runs**, made that evening with v2 as it is:
Gemini 3.8 Flash reads, `gemini-helium` checks. They are in the package exactly as ARP stored them, with their cost and
all open review items; the three Argus runs also with every model call and its prompt (Theme Lab stores none). No person has
corrected or approved a value. ARP itself accepted 9 of the 14 theme links, as it does for clear cases.

| Run | What it read | Companies | Cost |
|---|---|---|---|
| `theme_d6da80350a9a` | Theme Lab, theme "Electrolysers Gemini" (no second model checks here) | 14 | 0.37 USD |
| `extraction_f6e6399e454a` | Argus, climate investments and R&D | RWE, Heidelberg Materials, Nucor | 3.48 USD |
| `extraction_2f01f7b190a1` | Argus, key figures (a trial run, so its values are not in the company ledger) | NextEra, Duke Energy, Nucor, Dow | 2.56 USD |
| `extraction_15967dfd70e5` | Argus, executive pay, from two proxy statements that are new here | Nucor, Kinder Morgan | 1.37 USD |

What to know about them:

- Compared with 24 figures for 2025 that the four US companies file with the SEC, 16 are right in value, currency and period.
  Five more have the right amount but no period and wait for a person, two revenue totals (NextEra, Duke Energy) are defined
  differently from the filed figure, and Nucor's equity for 2025 is missing.
- Air Products is one of the 14 theme companies, but no model read its report: it holds none of the search words.
- The two climate investment figures of Heidelberg Materials are empty: the search did not hand their passages to the model.
- The PDFs were read with the plain text reader (`pdf_parser=text`), not with docling. The stored index of the reports is
  unchanged; only the passages these model calls quote were added, with the text the reader produced.
- A few steps are missing in the stored log of the key figures run, because a report contains a character the database
  refuses. The values are complete.

Only rows and files were added: 13 runs instead of 9, 72 results instead of 49, 1,262 review items instead of 897, 63
documents instead of 61. Not one existing row changed. The key figures need v2 main with PR #1197 or later to show their
currency in the tables. The steps are `build-2026-12-24/restore_index.sh`, `copy_runs.py` and `add_to_pack.py`; checked by a
fresh import. There is no short step for a database that is already loaded: import the package into a new, empty one.

Since 2026-12-24 (third change that day) the package holds **every vote the public vote disclosure website shows for 2024,
2025 and 2026**, for all our funds and all countries, instead of only the meetings of the seven ETFs: 16,365 meetings with
176,824 votes, 51,019 of them against management (28.9 %). 6,377 meetings and 68,553 votes are new. Every item and vote that
was there is unchanged; of the meetings, only 195 US ones that had no company got one.

| Year | Meetings at the source | In the package | Listed twice, merged | Vote not published yet |
|---|---|---|---|---|
| 2024 | 5,892 | 5,644 | 248 | 0 |
| 2025 | 5,623 | 5,347 | 276 | 0 |
| 2026 | 5,666 | 5,374 | 280 | 12 |

- **Funds:** 148 entries instead of 7, under the plain name of their index. All funds without an index name share one entry,
  "Other own funds". The funds do not vote differently on an item (checked on 40 meetings), so no vote is lost by that. The
  meetings that were there also got the links to the other funds that held the company.
- **Companies:** 3,722 instead of 2,558. The 1,164 new ones are US companies the package lacked, nearly all with sector, ISIN and SEC
  number; every US meeting now has its company. Outside the US no company was created: 5,379 of 12,595 meetings there carry
  only the company's name, as it was before for companies the package does not hold.
- The website publishes a vote after the meeting. The 12 meetings of 24 to 27 December 2026 are therefore missing.

Only `db.sql` and `manifest.json` changed. The steps are `build-2026-12-24-votes/add_all_votes.py` (with its three tables), the
loader `ingest_vds.py` and `build-2026-12-22/replace_db.py`; checked by a fresh import on v2 main 34b973a7. A database that is
already loaded gets the same votes by importing the package into a new, empty one.

Since 2026-12-27 the package holds the **figures and filings that listed companies report to the SEC**, as SEC published them that day:

- **Key figures:** 26 per company for its five newest fiscal years (income statement, per share, cash flow, balance sheet), for
  4,109 companies. Amounts are in US dollars; a figure reported in another currency carries the exchange rate and its source. A figure
  that contradicts the same company's other figures is left empty. Where SEC has a figure, it replaces the one from
  `company-data/strata-msci-world.json`; that dataset is now part of the package, so importing it again changes nothing.
- **Companies:** 5,907 instead of 3,722. 2,177 new ones are US companies with a listing on NYSE, Nasdaq or Cboe that the package lacked.
  201 held companies got their SEC number, and eight pairs of entries that were share classes of one company became one each.
- **Filings:** the list of filings since 2024 for 4,151 companies, the sections Business, Risk factors, Legal proceedings and
  Management discussion of the newest annual report for 740 held companies, and the result of the last vote on executive pay for 548.
  A section whose beginning and end are not certain is left out: this concerns about a third of the 20-F reports of foreign companies, and
  all reports on form 40-F, which have their text in exhibits.
- **Portfolio "Companies in no index (equal weight)":** the 3,369 companies with figures that no other portfolio holds.
- **Six wrong SEC numbers** in `company-data/strata-msci-world.json` are corrected: Compass Group, NN Group, EQT AB, Orion Oyj, APA Group and
  SoftBank Corp. had the number of another company with a similar name.

Only `db.sql` and `manifest.json` changed. **It needs v2 main with the company page's Filings tab** to show all of it; an older v2 imports it and shows
the key figures it knows. The steps are in `build-2026-12-27-sec/add_sec_companies.py`, then `build-2026-12-22/replace_db.py`; checked by a
fresh import and the browser journeys. A database that is already loaded gets the same by importing the package into a new, empty one.

Since 2026-12-28 the package also holds the figures behind the ratios on debt and returns, from the same SEC answers of 2026-12-27:

- **Four more figures per company:** income before tax (17,277 values), interest expense (13,266), total debt (10,966) and net debt (9,555).
  Where a filing does not state its debt clearly, the figure stays empty.
- **Depreciation and amortization** for 405 more companies: a filer that tags the two parts and no total gets their sum.
- **Net debt from SEC replaces the imported one** where the filing states it. At 262 companies the value changes:
  `build-2026-12-28-sec-debt/net_debt_changes.csv`. No other stored figure changed.

Only `db.sql` and `manifest.json` changed. The step is `arp db companies load-sec` on v2 main e635cac7 (here `add_sec_companies.py figures`
from `build-2026-12-27-sec/`, which does the same from downloaded answers), then `build-2026-12-22/replace_db.py`; checked by a fresh import.

Later on 2026-12-28 **short-term debt** was added, the part of total debt due within a year: 8,522 values for 2,051 companies. The valuation
calculator needs it for the working capital. No stored value changed. Same steps as above, on v2 main 89ccfe15.

Since 2026-12-31 ten extracted values are corrected, found with `arp ontology check`:

- **Heidelberg Materials, low-carbon capex 2025 and 2024:** 264.5 and 261.8 *million* euros. The table's heading "in €m" had not been read, so
  ARP calculated with 264.5 and 261.8 euros. The printed values are the same; both still wait for review.
- **Electrolyser run `theme_8990bf15d12a`, eight companies** (Shuangliang, Asahi Kasei, Sany, Atlas Copco, AFC Energy, Kawasaki Heavy Industries,
  Electric Hydrogen, Air Products): "uncertain" with confidence 0 instead of "exclude" with confidence 1. The run found no passage about
  electrolysers in their documents, which proves nothing; v2 decides it this way since then.

39 rows changed (`company_facts` 10, `field_observations` 10, `company_theme_exposures` 8, `review_items` 2, `run_results` 9); snapshots,
logs and traces of the runs are records and stay. The step is `build-2026-12-31/correct_ten_values.py`; checked by a fresh import on v2 main,
after which the check reports no fact in a wrong unit. A database that is already loaded gets the same change with:

    psql <dsn> -f build-2026-12-31/correct_ten_values.sql

The eight companies of that run then wait for a person, as v2 does it for every "uncertain" verdict: eight review items more (1,270), and the
run counts 19 instead of 11. The step is `build-2026-12-31/eight_into_review.py`, checked by a fresh import on v2 main. For a database that is
already loaded, after the file above (verdicts that a person decided stay as they are):

    psql <dsn> -f build-2026-12-31/eight_into_review.sql
