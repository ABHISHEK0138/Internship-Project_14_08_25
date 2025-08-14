"""
Data collection helpers for Vahan Dashboard public data.

Two recommended approaches:

1) Manual export (fastest to get started):
   - Use the public Vahan dashboard reports UI to select: vehicle type-wise and manufacturer-wise registrations.
   - Export/download as CSV/Excel where available.
   - Place the files under ./data/imports/ and run `python modules/vahan_fetch.py --ingest ./data/imports/*.csv`

2) Programmatic extraction (if export is not available):
   - The dashboard is built with server-side JSF; often it renders tables via XHR.
   - Use Selenium to automate filters and capture the resulting HTML table for each period and state.
   - Parse the table to normalized rows (date, state, vehicle_type, manufacturer, registrations) and store as CSV.

Caution: Be mindful of rate limits, TOS, and robots.txt. Prefer caching and minimal requests.
"""
from __future__ import annotations
import argparse
import pandas as pd
import glob, os
from lxml import html
from bs4 import BeautifulSoup

def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    cols = {c.lower().strip().replace(' ', '_'): c for c in df.columns}
    df.columns = [c.lower().strip().replace(' ', '_') for c in df.columns]
    # Try to map likely column names
    rename_map = {}
    for c in df.columns:
        if c in ('dt','date','month','period'):
            rename_map[c] = 'date'
        if c in ('veh_type','vehicle_type','category','segment'):
            rename_map[c] = 'vehicle_type'
        if c in ('oem','maker','manufacturer','brand'):
            rename_map[c] = 'manufacturer'
        if c in ('count','registrations','total','registration_count'):
            rename_map[c] = 'registrations'
        if c in ('state','rto','location'):
            rename_map[c] = 'state'
    df = df.rename(columns=rename_map)
    return df

def load_and_clean(paths) -> pd.DataFrame:
    frames = []
    for p in paths:
        if p.lower().endswith(('.csv','.tsv')):
            df = pd.read_csv(p)
        elif p.lower().endswith(('.xlsx','.xls')):
            df = pd.read_excel(p)
        else:
            continue
        df = normalize_columns(df)
        frames.append(df)
    if not frames:
        return pd.DataFrame(columns=['date','state','vehicle_type','manufacturer','registrations'])
    out = pd.concat(frames, ignore_index=True)
    # minimal required columns
    required = ['date','vehicle_type','manufacturer','registrations']
    for col in required:
        if col not in out.columns:
            out[col] = None
    if 'state' not in out.columns:
        out['state'] = None
    # Coerce types
    out['date'] = pd.to_datetime(out['date'], errors='coerce')
    out = out.dropna(subset=['date'])
    out['vehicle_type'] = out['vehicle_type'].astype(str).str.upper().str.replace('WHEELER','W').str.replace(' ','')
    out['manufacturer'] = out['manufacturer'].astype(str).str.title().str.strip()
    out['registrations'] = pd.to_numeric(out['registrations'], errors='coerce').fillna(0).astype(int)
    out['state'] = out['state'].astype(str).str.upper().str.strip()
    return out[['date','state','vehicle_type','manufacturer','registrations']]

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument('--ingest', nargs='+', help='Paths to CSV/Excel files exported from Vahan')
    ap.add_argument('--out', default='./data/ingested.csv')
    args = ap.parse_args()
    paths = []
    for pat in args.ingest or []:
        paths.extend(glob.glob(pat))
    df = load_and_clean(paths)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    df.to_csv(args.out, index=False)
    print(f"Wrote {len(df):,} rows to {args.out}")