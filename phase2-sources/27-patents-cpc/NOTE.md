# CPC-Patentklassen, Google Patents Public Data

**Status:** Klassen geladen, Patente nicht

## Dateien
- `patents/` (4.7 MB)

## Format
ZIP mit allen CPC-Titeln (Stand 2026-08), je Sektion eine TXT; darin C25B 1/04 und Y02E 60/36.

## Komplettes Paket
Patentdatensätze: BigQuery `patents-public-data.patents.publications` (Google). Im Container fehlen BigQuery-Zugangsdaten; PatentsView-Bulk (S3) antwortet 403, Google Patents 503.

## Was es im Themengraph füllt
ProductTechnology, DISPLACED_BY-Hinweise.

## Lizenz
CPC frei; Google Patents Public Data frei (BigQuery-Kosten fallen beim Abfragenden an).

## Weg in die Bank
Per `git clone` aus dem privaten Repo `arp-demo-data`, Ordner `phase2-sources/<quelle>/` (alle Dateien unter 95 MB).

## Hinweise
Mit einem GCP-Projekt reicht eine Abfrage auf cpc.code LIKE 'C25B1/04%' (Elektrolyse von Wasser).
