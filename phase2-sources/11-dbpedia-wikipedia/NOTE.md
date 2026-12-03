# DBpedia / Wikipedia

**Status:** Auszug

## Dateien
- `dbpedia/` (377.6 KB)

## Format
CSV mit 2.640 DBpedia-Tripeln (Label, Beschreibung, Kategorien, Hypernym, Wiki-Links) zu 16 Pilot-Begriffen; JSON mit Wikipedia-Kurzfassungen (en/de) samt Wikidata-ID.

## Komplettes Paket
DBpedia-Dumps: https://databus.dbpedia.org (mehrere 100 GB über alle Sprachen). Der öffentliche Endpunkt führt keine Abstracts mehr; Definitionstexte kommen deshalb aus der Wikipedia-REST-API.

## Was es im Themengraph füllt
definition, synonyms.

## Lizenz
CC BY-SA (Share-alike: nur kurze Zitate als Beleg übernehmen).

## Weg in die Bank
Per `git clone` aus dem privaten Repo `arp-demo-data`, Ordner `phase2-sources/<quelle>/` (alle Dateien unter 95 MB).

## Hinweise
9 von 26 Wikipedia-Abrufen bekamen 429 (Drosselung); der Rest ist da.
