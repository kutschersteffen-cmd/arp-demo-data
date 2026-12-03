# PRODCOM 2023 (Eurostat)

**Status:** vollständig (Liste)

## Dateien
- `prodcom2023_en.csv` (1.2 MB)

## Format
CSV, 5.788 PRODCOM-Codes mit englischem Titel und Eltern.

## Komplettes Paket
Liste komplett vom EU-SPARQL-Endpunkt. Produktionsmengen je Code: Eurostat-Datensatz DS-056120 (Abfrage über die Eurostat-API, pro Code/Land), hier nicht geladen.

## Was es im Themengraph füllt
ProductTechnology (8-stellige Produkte unter NACE-Klassen), metric_pattern über Produktionsmengen.

## Lizenz
Eurostat, frei.

## Weg in die Bank
Per `git clone` aus dem privaten Repo `arp-demo-data`, Ordner `phase2-sources/<quelle>/` (alle Dateien unter 95 MB).
