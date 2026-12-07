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

The package also carries the lean Pyodide tarball `pyodide-0.29.3-arp.tar.bz2`, so the Python sandbox works without a
second download.

## Load it

1. Clone (next to the v2 checkout):

       git clone --depth 1 https://github.com/kutschersteffen-cmd/arp-demo-data.git

2. Join the parts and check them (Python standard library only):

       python arp-demo-data/reassemble.py

   It prints `ok .../arpv2-demo-pack.tar.gz (358 MB, 4 parts, sha256 checked)`, or `FAIL` and exit 1.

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
   (the absolute path). A Postgres the bank already runs works too: an empty database with `create extension vector`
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

All model answers were made with Claude in a cloud prep session (no Gemini key there); a run in the bank with Gemini can
answer differently. ESG values, controversial revenue shares, transition grades and the June to October 2026 holdings
history are simulated. The Theme Radar scans use real news and filing feeds with a fixed as-of date per week; they are a sample, not a complete picture. The US risk factors are real 10-K text (20 SEC filings). The War-Room engagements, commitments and the Triage Inbox items are invented; the votes are the
real N-PX records of iShares MSCI World.
