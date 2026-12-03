# CPA 2.1 + CPA↔NACE

**Status:** vollständig

## Dateien
- `cpa2_1_sdmx.xml` (3.6 MB)

## Format
SDMX-ML 2.1 Codeliste, 5.580 Codes mit englischen Titeln und Eltern-Code.

## Komplettes Paket
Komplett (https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/codelist/ESTAT/CPA2_1, 3,6 MB).

## Was es im Themengraph füllt
ProductTechnology und InputMaterial, Kante PRODUCES. Die Verbindung CPA↔NACE ergibt sich aus dem Code selbst: die ersten vier Stellen eines CPA-Codes sind die NACE-Klasse (CPA 28.29.xx gehört zu NACE C28.29).

## Lizenz
Eurostat, frei mit Quellenangabe.

## Weg in die Bank
Per `git clone` aus dem privaten Repo `arp-demo-data`, Ordner `phase2-sources/<quelle>/` (alle Dateien unter 95 MB).

## Hinweise
Die Tabelle CPA 2.1↔CPC 2.1 liegt bei 03; BONSAI (15) mappt CPA 2.1 auf seine Produkte.
