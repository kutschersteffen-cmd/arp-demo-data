# UN Comtrade, Eurostat Comext, BACI

**Status:** BACI komplett, Comtrade/Comext Auszug

## Dateien
- `comtrade_preview_711041_2024.json` (253.8 KB)
- `comtrade_preview_280410_2024.json` (448.0 KB)
- `comtrade_preview_854330_2024.json` (446.7 KB)
- `comext_DS-045409_711041_2024.json` (13.5 KB)
- `comext_DS-045409_711011_2024.json` (13.6 KB)
- `comext_DS-045409_280410_2024.json` (13.5 KB)
- `comext_DS-045409_854330_2024.json` (13.9 KB)
- `baci_hs22_2024_pilot_codes.csv` (250.8 KB)
- `baci_meta/` (636.0 KB)
- `baci/` (301.4 MB)

## Format
Comtrade-Vorschau-API (JSON, Importe 2024 je Meldeland für Iridium 711041, Wasserstoff 280410, Elektrolyse-Maschinen 854330); Comext-JSON-stat (EU-Importe 2024 nach Partner); BACI HS22 komplett (2022–2024, 301 MB gepackt, 1,1 GB entpackt) und Pilot-Auszug 2024 (7.741 Handelsflüsse für Iridium, Platin, Wasserstoff, Elektrolyse-Maschinen, Nickel, Titan).

## Komplettes Paket
BACI: https://www.cepii.fr/DATA_DOWNLOAD/baci/data/BACI_HS22_V202601.zip (301 MB). Comtrade voll nur mit API-Schlüssel (Vorschau max. 500 Zeilen je Abfrage).

## Was es im Themengraph füllt
geography, dependency-Band (Importabhängigkeit je Material und Land).

## Lizenz
BACI: Etalab 2.0 (offen); Comext frei; Comtrade eingeschränkt.

## Weg in die Bank
Per `git clone` aus `arp-demo-data`, Ordner `phase2-sources/<quelle>/`: dort liegen die Auszüge und kleinen Dateien (alle unter 95 MB). Der Gesamtdump (über 95 MB) liegt nur hier in den Projektdateien; wird er in der Bank gebraucht, kommt er in Teilen unter 95 MB plus `reassemble.py` ins Repo.
