# STRATA electrolyser pilot: sourced drafts

Output of `backend/scripts/strata_theme_export.py` in `Agentic-Research-Pipeline-v2` (spec
`docs/superpowers/specs/2026-12-06-strata-electrolyser-pilot.md`) for the STRATA pack
`02_green_hydrogen_electrolysers` (commit `49242cb`). Every edge and every BoM number carries a quote from IRENA (2020),
JRC (2023) or US DOE Record 24005, checked against the cited page. STRATA's edge weights, EU Taxonomy codes, risks and BoM
figures are not included. `report.txt` lists the 11 STRATA edges that were left out and why.

- `theme-graph.json`: 11 nodes and 9 edges, `arp-theme-graph/1`.
- `bom.json`: 2 bills of materials with 7 lines, `arp-bom/1`.

Regenerate (needs the STRATA pack, the curation file and the page texts from the spec's `assets/strata-pilot/` folder; see
`python backend/scripts/strata_theme_export.py --help`):

```
python backend/scripts/strata_theme_export.py --pack <pack.json> --curation <electrolyser-curation.json> --crosswalk backend/arp/research/standards_mapping/reference/eurostat_nace2_nace21.csv --texts <texts-dir> --out-dir strata-pilot/electrolysers
```

Load into a draft taxonomy version (everything arrives as `proposed`, review through the theme graph API):

```
arp theme-graph import <taxonomy_id> <version> strata-pilot/electrolysers/theme-graph.json
arp bom import <taxonomy_id> <version> strata-pilot/electrolysers/bom.json
arp bom show <taxonomy_id> <version> "PEM water electrolyser"
```

`arp bom` exists only once slice 2 of the pilot (the BoM store, Alembic 0015) is on main; until then import just the theme graph.
