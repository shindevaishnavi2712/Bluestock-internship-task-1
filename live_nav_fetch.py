"""Fetch current scheme NAV history from mfapi.in for the six Day 1 schemes.
Run: python live_nav_fetch.py
Requires internet access. Failed schemes are logged; existing project data is not overwritten.
"""
from pathlib import Path
import time
import requests
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

SCHEMES = {
    "HDFC_Top_100": 125497,
    "SBI_Bluechip": 119551,
    "ICICI_Bluechip": 120503,
    "Nippon_Large_Cap": 118632,
    "Axis_Bluechip": 119092,
    "Kotak_Bluechip": 120841,
}

all_frames = []
failures = []
for scheme_name, code in SCHEMES.items():
    url = f"https://api.mfapi.in/mf/{code}"
    try:
        response = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        response.raise_for_status()
        payload = response.json()
        records = payload.get("data", [])
        metadata = payload.get("meta", {})
        if not records:
            raise ValueError("API returned no NAV records")
        df = pd.DataFrame(records)
        if not {"date", "nav"}.issubset(df.columns):
            raise ValueError("Unexpected API response: date/nav fields missing")
        df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
        df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
        df = df.dropna(subset=["date", "nav"])
        df.insert(0, "amfi_code", int(code))
        df.insert(1, "scheme_name", metadata.get("scheme_name", scheme_name))
        df = df[["amfi_code", "scheme_name", "date", "nav"]].sort_values("date")
        out = RAW_DIR / f"{scheme_name}_NAV.csv"
        df.to_csv(out, index=False, date_format="%Y-%m-%d")
        all_frames.append(df)
        print(f"SUCCESS | {scheme_name} | code={code} | records={len(df):,} | saved={out.name}")
    except (requests.RequestException, ValueError, KeyError) as exc:
        failures.append({"scheme": scheme_name, "amfi_code": code, "error": str(exc)})
        print(f"FAILED  | {scheme_name} | code={code} | {exc}")
    time.sleep(0.4)

if all_frames:
    combined = pd.concat(all_frames, ignore_index=True)
    combined.to_csv(RAW_DIR / "all_schemes_live_NAV.csv", index=False, date_format="%Y-%m-%d")
    print(f"\nCombined live NAV records: {len(combined):,}")
if failures:
    pd.DataFrame(failures).to_csv(BASE_DIR / "reports" / "live_nav_fetch_errors.csv", index=False)
    print(f"\n{len(failures)} scheme(s) could not be fetched. See reports/live_nav_fetch_errors.csv")
else:
    print("\nAll six scheme NAV histories fetched successfully.")
