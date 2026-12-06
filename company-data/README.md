# STRATA MSCI World extract

`strata-msci-world.json`: the 1,200 MSCI World constituents of the STRATA snapshot of 2026-12-05
(`output/dataset.json` of kutschersteffen-cmd/global-filings-intelligence), without valuations (no price, market value,
EV, P/E or return), plus the period end and revenue breakdowns of the 47 companies STRATA read in depth.

Made with `python backend/scripts/strata_extract.py <dataset.json> --out strata-msci-world.json` in
Agentic-Research-Pipeline-v2. Load it into a database that has the demo pack:

    arp db companies import-strata --dataset arp-demo-data/company-data/strata-msci-world.json

Prints `1200 companies (...)`. A second run changes nothing. The values are provider data (licence `internal_only`).
