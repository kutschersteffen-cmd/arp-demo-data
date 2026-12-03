# HS 2022 / CN 2026

**Status:** vollständig

## Dateien
- `cn2026_en.csv` (2.4 MB)
- `hs_datasets.csv` (850.6 KB)
- `product_codes_HS22_V202601.csv` (630.1 KB)

## Format
CSV: CN 2026 (15.071 Positionen, englisch, mit Eltern), HS-Liste (6.940 Zeilen, datasets/harmonized-system), HS 2022 6-Steller mit Beschreibung aus BACI (5.609).

## Komplettes Paket
CN 2026 komplett vom EU-SPARQL-Endpunkt (Graph `http://data.europa.eu/xsp/cn2026/cn2026`; auch CN 2025/2027 liegen dort). Die WCO-Fassung des HS mit Anmerkungen ist kostenpflichtig; die Codes selbst sind frei.

## Was es im Themengraph füllt
InputMaterial und ProductTechnology über das neue Schema HS (PR #261): 2804.10 Wasserstoff, 7110.41 Iridium, 8543.30 Elektrolyse-Maschinen. HS 6-Steller = erste 6 Stellen der CN.

## Lizenz
CN: EU, frei. HS-Codes frei; WCO-Erläuterungen eingeschränkt.

## Weg in die Bank
Per `git clone` aus dem privaten Repo `arp-demo-data`, Ordner `phase2-sources/<quelle>/` (alle Dateien unter 95 MB).
