# ConceptNet 5.7

**Status:** komplett geladen + Auszug

## Dateien
- `conceptnet_pilot_edges.tsv` (1.6 MB)
- `conceptnet-en-en.csv.gz` (57.4 MB)
- `conceptnet-assertions-5.7.0.csv.gz` (498.0 MB)

## Format
TSV/CSV.gz: Gesamtdump (alle Sprachen, 498 MB gepackt), daraus nur englische Kanten (3,42 Mio. Kanten, 57 MB) und ein Pilot-Auszug (7.265 Kanten zu Elektrolyse, Wasserstoff, Iridium, Platin, Nickel, Ammoniak, Elektrode, Membran).

## Komplettes Paket
https://s3.amazonaws.com/conceptnet/downloads/2019/edges/conceptnet-assertions-5.7.0.csv.gz (498 MB). Die ConceptNet-API (api.conceptnet.io) antwortete heute mit 502.

## Was es im Themengraph füllt
synonyms; Kandidaten für USED_IN (UsedFor), COMPONENT_OF (PartOf), Unterklassen (IsA).

## Lizenz
CC BY-SA 4.0 (Share-alike).

## Weg in die Bank
Per `git clone` aus `arp-demo-data`, Ordner `phase2-sources/<quelle>/`: dort liegen die Auszüge und kleinen Dateien (alle unter 95 MB). Der Gesamtdump (über 95 MB) liegt nur hier in den Projektdateien; wird er in der Bank gebraucht, kommt er in Teilen unter 95 MB plus `reassemble.py` ins Repo.

## Hinweise
Für die Bank reicht `conceptnet-en-en.csv.gz`; der Gesamtdump liegt nur in den Projektdateien.
