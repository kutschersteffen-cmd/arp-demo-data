# Wikidata

**Status:** Auszug

## Dateien
- `wikidata/` (1.3 MB), darin `wikidata_electrolysis_neighbourhood.csv`

## Format
CSV aus SPARQL: Suchtreffer für die Pilot-Begriffe, Nachbarschaft um 11 Pilot-Items wie Elektrolyse von Wasser, SOEC, grüner Wasserstoff, Iridium, Platin, Nickel (798 Kanten über P31, P279, P361, P527, P186, P1056, P366, P2283, P1535; eine Ebene ein- und ausgehend), und Crosswalks Wikidata-ID↔HS 2022 (158), NACE (1.014), EuroVoc (5.946), UNSPSC (1.517), GPC (426), NAICS (3.137), SIC (1.790), AGROVOC (2.391).

## Komplettes Paket
Vollständiger Dump: https://dumps.wikimedia.org/wikidatawiki/entities/latest-all.json.gz = 157,6 GB (Stand 02.12.2026), truthy N-Triples latest-truthy.nt.gz = 72,1 GB. Passt nicht auf die Container-Platte (60 GB frei). Für einen gefilterten Teil: WDumper (https://wdumps.toolforge.org) oder weitere SPARQL-Abfragen.

## Was es im Themengraph füllt
external_ids wikidata für alle Knotenarten; Kandidaten für COMPONENT_OF (P527/P361), INPUT_TO (P186), PRODUCES (P1056), USED_IN (P366), Unterklassen (P279), Übersetzungen.

## Lizenz
CC0.

## Weg in die Bank
Per `git clone` aus dem privaten Repo `arp-demo-data`, Ordner `phase2-sources/<quelle>/` (alle Dateien unter 95 MB).

## Hinweise
Der Wikidata-Endpunkt drosselte heute auf 1 Abfrage pro Minute (Ausfallregel); deshalb Auszug statt großer Abfragen. Wichtige ID-Properties: P5471 HS 2022, P4496 NACE Rev. 2, P5437 EuroVoc, P8061 AGROVOC, P2167 UNSPSC, P8957 GPC, P3224 NAICS, P3242 SIC, P10283 OpenAlex.
