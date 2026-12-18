"""Bluestock Mutual Fund Analytics - Day 1 data ingestion.
Run from project root: python data_ingestion.py
"""
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

DATASETS = [
    "01_fund_master.csv", "02_nav_history.csv", "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv", "05_category_inflows.csv",
    "06_industry_folio_count.csv", "07_scheme_performance.csv",
    "08_investor_transactions.csv", "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv",
]

data = {}
summary = []
print("=" * 72)
print("BLUESTOCK MUTUAL FUND ANALYTICS | DAY 1 DATA INGESTION")
print("=" * 72)

for filename in DATASETS:
    path = RAW_DIR / filename
    if not path.exists():
        print(f"\n[MISSING] {filename}")
        continue
    df = pd.read_csv(path)
    key = filename.removesuffix(".csv")
    data[key] = df
    print(f"\n{'-' * 72}\nDATASET: {filename}\n{'-' * 72}")
    print("Shape:", df.shape)
    print("Data types:\n", df.dtypes.to_string())
    print("First 5 rows:\n", df.head().to_string(index=False))
    print("Missing values by column:\n", df.isna().sum().to_string())
    print("Duplicate rows:", int(df.duplicated().sum()))
    summary.append({
        "dataset": filename, "rows": len(df), "columns": len(df.columns),
        "missing_cells": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum())
    })

summary_df = pd.DataFrame(summary)
summary_df.to_csv(REPORT_DIR / "dataset_inventory.csv", index=False)
print("\nDATASET INVENTORY\n", summary_df.to_string(index=False))

if "01_fund_master" in data:
    fund = data["01_fund_master"]
    print("\nFUND MASTER EXPLORATION")
    for col in ["fund_house", "category", "sub_category", "risk_category"]:
        if col in fund.columns:
            print(f"\nUnique values in {col} ({fund[col].nunique(dropna=True)}):")
            print(sorted(fund[col].dropna().astype(str).unique().tolist()))

if "01_fund_master" in data and "02_nav_history" in data:
    fund = data["01_fund_master"]
    nav = data["02_nav_history"]
    fund_codes = set(pd.to_numeric(fund["amfi_code"], errors="coerce").dropna().astype("int64"))
    nav_codes = set(pd.to_numeric(nav["amfi_code"], errors="coerce").dropna().astype("int64"))
    missing = sorted(fund_codes - nav_codes)
    extra = sorted(nav_codes - fund_codes)
    print("\nAMFI CODE VALIDATION")
    print("Fund master unique codes:", len(fund_codes))
    print("NAV history unique codes:", len(nav_codes))
    print("Master codes missing from NAV history:", missing)
    print("NAV codes not in fund master:", extra)
    validation = [
        "BLUESTOCK DATA QUALITY SUMMARY", "=" * 40,
        f"Datasets loaded: {len(data)} / 10",
        f"Fund master unique AMFI codes: {len(fund_codes)}",
        f"NAV history unique AMFI codes: {len(nav_codes)}",
        f"Missing master codes in NAV history: {missing}",
        f"Extra NAV codes: {extra}",
        "See dataset_inventory.csv for missing-cell and duplicate counts."
    ]
    (REPORT_DIR / "data_quality_report.txt").write_text("\n".join(validation), encoding="utf-8")

print("\nData ingestion completed. Reports saved in reports/.")
