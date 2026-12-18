# Bluestock Mutual Fund Analytics Platform

**Day 1: Project Setup + Data Ingestion (ETL)**

This repository contains the 10 CSV datasets supplied for the Bluestock capstone, the ingestion script, a live NAV API fetcher, and Day 1 reports.

## Project structure
```text
Mutual_Fund_Analytics/
├── data/raw/                 # 10 supplied CSVs + live NAV CSVs
├── data/processed/
├── notebooks/
├── sql/
├── dashboard/
├── reports/                  # inventory and quality report
├── data_ingestion.py
├── live_nav_fetch.py
├── requirements.txt
└── README.md
```

## Run in Google Colab
1. Open https://colab.research.google.com/ and create a notebook.
2. Upload this project ZIP to the Colab session and extract it, or upload the 10 CSVs into `data/raw/`.
3. Install dependencies: `!pip install -r /content/Mutual_Fund_Analytics/requirements.txt`
4. Run ingestion: `%run /content/Mutual_Fund_Analytics/data_ingestion.py`
5. Fetch live NAV: `%run /content/Mutual_Fund_Analytics/live_nav_fetch.py`

The live NAV step requires an internet connection. It requests six schemes from the public mfapi.in endpoint (125497, 119551, 120503, 118632, 119092, 120841). API availability and returned history can change. A failure log is written if any request fails.

## Run locally
```bash
pip install -r requirements.txt
python data_ingestion.py
python live_nav_fetch.py
```

## Day 1 outputs
- `data_ingestion.py`
- `live_nav_fetch.py`
- `requirements.txt`
- `data/raw/` containing the 10 supplied datasets
- `reports/dataset_inventory.csv`
- `reports/data_quality_report.txt`

**Data note:** The supplied project datasets are used as received. Data cleaning and SQL database design are part of Day 2. This is an educational analytics project, not investment advice.
