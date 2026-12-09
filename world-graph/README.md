# world-graph: country and trade layer extracts (Weltgraph WG-1)

Made by `lab/world-graph/wg.py extract` in arp-lab (branch claude/project-thread-zzhjsw), 2026-12-08.

| File | Rows | What |
|------|------|------|
| countries.csv | 229 | BACI country code -> ISO3 and name. BACI code 490 "Other Asia, nes" = Taiwan (TWN). Historical codes dropped. |
| country_product_shares.csv.gz | 1,710,688 | every HS 2022 six-digit product x exporter, 2022-2024: export value (kUSD), tonnes (blank if unknown), share of world export value |
| country_product_flows.csv.gz | 496,111 | bilateral flows 2022-2024 for pilot products only: copper (2603, 7402, 7403, 7408, 7409, 7413, 8544), semiconductors (8541, 8542, 8486, 3818), helium 2804.29, HF 2811.11, rare earths (2805.30, 2846, 8505.11, 8112.92), oil and gas (2709, 2711) |
| material_production.csv | 2,149 | USGS world production sections, value, unit, share of "World total" |

Regenerate:

```bash
python3 -I lab/world-graph/wg.py extract --baci <folder with BACI_HS22_V202601.zip> \
  --usgs phase2-sources/23-usgs/usgs/MCS2026_Commodities_Data.csv --out world-graph
```

Sources and licences:

- BACI HS22 V202601, CEPII (Gaulier and Zignago 2010), Etalab Open Licence 2.0: reuse allowed with attribution to CEPII.
- USGS Mineral Commodity Summaries 2026, public domain.

Note: shares are export shares, not production shares. Processing hubs and re-exports show up (example:
HS 2846.10 cerium compounds, 2024: Japan 38.3 %, France 24.4 %, China 13.5 % of export value), so mining
and refining questions use material_production, and trade questions use the BACI tables.

## company_segments.csv (segments, products, countries per company)

Made with the v2 XBRL pipeline, no LLM: `arp xbrl fetch --universe <MSCI World SEC filers> --market sec`, then
`lab/world-graph/export_segments.py` in arp-lab. 719 MSCI World companies with an SEC CIK (481 US, 238 non-US filing
20-F or 40-F): 614 fetched, 518 with revenue rows, 411 with business segments, 328 with product lines, 344 with
revenue by country or region. 4,497 rows: revenue of the latest fiscal year per company and axis, share within the
axis, and whether the parts add up to the reported total. company_id is the ISIN. Source: SEC EDGAR (public domain).
EU companies without an SEC filing come from ESEF later (filings.xbrl.org is not reachable from the cloud).
