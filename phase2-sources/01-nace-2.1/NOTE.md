# NACE Rev. 2.1 (Eurostat)

**Status:** vollständig

## Dateien
- `nace2.1.ttl` (15.7 MB)

## Format
RDF Turtle (SKOS/XKOS), alle 24 EU-Sprachen, mit Erläuterungen (includes/excludes), 1.047 Konzepte.

## Komplettes Paket
Das ist das komplette Paket (Graph `http://data.europa.eu/ux2/nace2.1/nace2.1` am SPARQL-Endpunkt https://publications.europa.eu/webapi/rdf/sparql, 15,7 MB).

## Was es im Themengraph füllt
BusinessActivity-Knoten, `industry_codes` NACE, Definitionen und Grenzfälle aus den Include/Exclude-Notizen (z. B. C28.29, C20.11).

## Lizenz
Eurostat, Wiederverwendung frei mit Quellenangabe.

## Weg in die Bank
Per `git clone` aus dem privaten Repo `arp-demo-data`, Ordner `phase2-sources/<quelle>/` (alle Dateien unter 95 MB).

## Hinweise
Eionet-Spiegel (dd.eionet.europa.eu) war heute gestört; der Publications-Office-Endpunkt liefert dieselben Daten.
