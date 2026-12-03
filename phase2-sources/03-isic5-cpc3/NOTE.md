# ISIC Rev. 5 / CPC Ver. 3 + Korrespondenzen (UNSD)

**Status:** vollständig

## Dateien
- `isic_rev5_structure.csv` (45.5 KB)
- `isic5_exp_notes.xlsx` (276.8 KB)
- `cpc_v3_structure.csv` (329.4 KB)
- `cpc_v3_exp_notes.xlsx` (332.4 KB)
- `isic4_isic5_correspondence.xlsx` (65.4 KB)
- `CPC21-ISIC4.txt` (54.3 KB)
- `CPC21-HS2017.csv` (111.1 KB)

## Format
CSV/XLSX: ISIC 5 (830 Zeilen) mit Erläuterungen, CPC 3.0 (4.586 Zeilen) mit Erläuterungen, ISIC4↔ISIC5, CPC2.1↔ISIC4, CPC2.1↔HS2017.

## Komplettes Paket
Das sind die kompletten Dateien von https://unstats.un.org/unsd/classifications/Econ. Eine offizielle Tabelle ISIC5↔CPC3 gibt es noch nicht (UNSD plant sie); bis dahin über ISIC4/CPC2.1 verketten.

## Was es im Themengraph füllt
`industry_codes` ISIC und CPC; CPC2.1↔HS verbindet Produkte mit HS-Materialcodes.

## Lizenz
UN, frei mit Quellenangabe.

## Weg in die Bank
Per `git clone` aus dem privaten Repo `arp-demo-data`, Ordner `phase2-sources/<quelle>/` (alle Dateien unter 95 MB).
