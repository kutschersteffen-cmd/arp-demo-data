# Phase-2-Quellen: Beispieldaten

Geladen am 03.12.2026 für den Themen-Wissensgraphen (Pilot Elektrolyseure). Je Quelle ein Ordner mit den Dateien und einer `NOTE.md` (Format, Größe, was es im Graphen füllt, Lizenz, Weg in die Bank).

Ausgelassen (keine Lizenz): FTSE Green Revenues (GRCS), ECLASS, EPO PATSTAT, ISO-Normtexte.

| Ordner | Quelle | Status | Größe |
|---|---|---|---|
| `01-nace-2.1` | NACE Rev. 2.1 (Eurostat) | vollständig | 15.7 MB |
| `02-cpa-2.1` | CPA 2.1 + CPA↔NACE | vollständig | 3.6 MB |
| `03-isic5-cpc3` | ISIC Rev. 5 / CPC Ver. 3 + Korrespondenzen (UNSD) | vollständig | 1.2 MB |
| `04-naics-2022` | NAICS 2022 + NAICS↔ISIC (US Census) | vollständig | 272.4 KB |
| `05-sic-sec` | SIC (SEC) | vollständig | 30.8 KB |
| `06-gics` | GICS (MSCI/S&P) | vollständig | 492.8 KB |
| `07-hs-cn` | HS 2022 / CN 2026 | vollständig | 3.9 MB |
| `08-prodcom` | PRODCOM 2023 (Eurostat) | vollständig (Liste) | 1.2 MB |
| `09-unspsc-gpc` | UNSPSC / GS1 GPC | teilweise | 9.1 MB |
| `10-wikidata` | Wikidata | Auszug | 1.2 MB |
| `11-dbpedia-wikipedia` | DBpedia / Wikipedia | Auszug | 377.6 KB |
| `12-eurovoc` | EuroVoc | vollständig (en/de) | 2.3 MB |
| `13-conceptnet` | ConceptNet 5.7 | komplett geladen + Auszug | 557.0 MB |
| `14-agrovoc` | AGROVOC (FAO) | komplett geladen | 74.7 MB |
| `15-bonsai` | BONSAI | vollständig | 1.2 MB |
| `16-exiobase` | EXIOBASE 3.10.1 | ein Jahr komplett | 229.8 MB |
| `17-openfoodfacts` | Open Food Facts | Auszug + Taxonomien | 8.9 MB |
| `18-eu-taxonomy` | EU-Taxonomie / Taxonomy Compass | Rechtstext komplett | 4.9 MB |
| `19-climate-bonds` | Climate Bonds Taxonomy | nicht geladen | 0 B |
| `20-sasb` | SASB SICS | Liste geladen | 163.6 KB |
| `21-jrc-strategic-tech` | JRC: Rohstoffe für strategische Technologien (2023) | vollständig | 23.7 MB |
| `22-jrc-rmis-crm` | JRC RMIS + EU-Liste kritischer Rohstoffe | nicht geladen | 0 B |
| `23-usgs` | USGS Mineral Commodity Summaries 2026 | vollständig | 21.0 MB |
| `24-iea-etp-guide` | IEA Clean Energy Technology Guide | nicht geladen | 0 B |
| `25-iea-ghr-irena` | IEA Global Hydrogen Review, IRENA | IEA geladen, IRENA nicht | 10.6 MB |
| `26-clean-hydrogen` | Clean Hydrogen Partnership (SRIA, KPIs) | vollständig | 3.1 MB |
| `27-patents-cpc` | CPC-Patentklassen, Google Patents Public Data | Klassen geladen, Patente nicht | 4.7 MB |
| `28-openalex` | OpenAlex | Auszug | 6.9 MB |
| `29-trade` | UN Comtrade, Eurostat Comext, BACI | BACI komplett, Comtrade/Comext Auszug | 303.5 MB |
| `30-glossaries` | IPCC- und IEA-Glossar | nicht geladen | 0 B |
| `31-edgar` | SEC EDGAR 10-K | Auszug | 12.2 MB |
| `32-esef` | ESEF/XBRL-Segmentdaten | nicht geladen | 0 B |
| `33-llm` | LLM-Anreicherung | keine Daten | 0 B |

## Weg in die Bank
Dort funktioniert nur `git clone`. Alle Auszüge und kleinen Dateien liegen im privaten Repo `kutschersteffen-cmd/arp-demo-data` unter `phase2-sources/` (jede Datei unter 95 MB). Die Gesamtdumps von ConceptNet (498 MB), EXIOBASE 2022 (230 MB) und BACI HS22 (301 MB) liegen nur hier in den Projektdateien; für die Bank reichen die Auszüge daneben.
