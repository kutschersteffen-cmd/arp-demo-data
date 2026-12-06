# STRATA MSCI World extract

`strata-msci-world.json`: the 1,200 MSCI World constituents of the STRATA snapshot of 2026-12-05
(`output/dataset.json` of kutschersteffen-cmd/global-filings-intelligence), without valuations (no price, market value,
EV, P/E or return), plus the period end and revenue breakdowns of the 47 companies STRATA read in depth, and 19 of the 41 supply edges STRATA found
(`l2_supply_chain.edges`: 10 `CUSTOMER_LINK`, 6 `SUPPLIER_FOUNDRY`, 3 `PPA_CUSTOMER`; co-mentions, partners and competitors are left out, and so are 22 edges whose snippet is no supply relation, listed in `backend/scripts/strata_edge_drop.json` of Agentic-Research-Pipeline-v2).

Made with `python backend/scripts/strata_extract.py <dataset.json> --out strata-msci-world.json` in
Agentic-Research-Pipeline-v2. Load it into a database that has the demo pack:

    arp db companies import-strata --dataset arp-demo-data/company-data/strata-msci-world.json

Prints `1200 companies (...)`. A second run changes nothing. The values are provider data (licence `internal_only`).

Store the supply edges that a stored filing confirms:

    arp db companies enrich --strata arp-demo-data/company-data/strata-msci-world.json

Prints `<sic> sic, <isic5> isic5, <parents> parents, <edges> edges (<dropped> dropped)`. An edge is stored only when its
snippet is found in the parsed text of a filing of the edge's source company (for `SUPPLIER_FOUNDRY` that is the customer) (`arp discover run`, then parsing), so
a database without those filings drops all 19. `--sec-submissions <folder>` (SEC `CIK##########.json` files) adds SIC codes
and `--gleif-rr <csv>` (`child_lei,parent_lei,relationship_type`) adds parents; neither input is in this repo. Do not run `--isic5` yet: matching NACE to ISIC by the same digits is wrong for about 15% of classes until the Eurostat correspondence replaces it.
