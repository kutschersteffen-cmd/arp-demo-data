# STRATA MSCI World extract

`strata-msci-world.json`: the 1,200 MSCI World constituents of the STRATA snapshot of 2026-12-05
(`output/dataset.json` of kutschersteffen-cmd/global-filings-intelligence), without valuations (no price, market value,
EV, P/E or return), plus the period end and revenue breakdowns of the 47 companies STRATA read in depth, and the 41 supply edges STRATA found
(`l2_supply_chain.edges`: 25 `CUSTOMER_LINK`, 13 `SUPPLIER_FOUNDRY`, 3 `PPA_CUSTOMER`; co-mentions, partners and competitors are left out).

Made with `python backend/scripts/strata_extract.py <dataset.json> --out strata-msci-world.json` in
Agentic-Research-Pipeline-v2. Load it into a database that has the demo pack:

    arp db companies import-strata --dataset arp-demo-data/company-data/strata-msci-world.json

Prints `1200 companies (...)`. A second run changes nothing. The values are provider data (licence `internal_only`).

Enrich the companies (SIC, ISIC Rev 5, GLEIF parents) and store the supply edges that a stored filing confirms:

    arp db companies enrich --strata arp-demo-data/company-data/strata-msci-world.json \
        --isic5 arp-demo-data/phase2-sources/03-isic5-cpc3/isic_rev5_structure.csv

Prints `<sic> sic, <isic5> isic5, <parents> parents, <edges> edges (<dropped> dropped)`. An edge is stored only when its
snippet is found in the parsed text of a filing of the supplying company (`arp discover run`, then parsing), so
a database without those filings drops all 41. `--sec-submissions <folder>` (SEC `CIK##########.json` files) adds SIC codes
and `--gleif-rr <csv>` (`child_lei,parent_lei,relationship_type`) adds parents; neither input is in this repo.
