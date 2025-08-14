# Vahan Investor Dashboard (Streamlit)

A clean, investor-friendly dashboard showing YoY and QoQ trends of vehicle registrations by category and manufacturer.

## What this delivers
- **YoY and QoQ** growth for:
  - Total vehicles by category (2W/3W/4W)
  - Each manufacturer
- Date range selection, category/manufacturer filters
- Trend & share visualizations (line/area) and a metrics table
- Optionally persists data in **SQLite** (so you can keep app state between runs)

> Data source expected: exports from the public Vahan Dashboard reports. See the assignment note.

## Project structure
```text
vahan_investor_dashboard/
├─ app.py                  # Streamlit app (UI)
├─ requirements.txt
├─ data/
│  └─ seed_sample.csv      # Tiny demo dataset (replace with real exports)
└─ modules/
   ├─ db.py                # SQLite helpers
   ├─ transforms.py        # Cleaning, aggregation, YoY/QoQ metrics
   └─ vahan_fetch.py       # Import utilities (manual export or Selenium path)
```

## Setup (local)
```bash
python -m venv .venv
. .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
The app will open in your browser. By default it loads `data/seed_sample.csv`.

## Using real data
1. Visit the Vahan dashboard and export relevant reports:
   - Vehicle type-wise data (2W/3W/4W)
   - Manufacturer-wise registration data
2. Save as CSV/Excel. In the app sidebar, upload those files.
   - Or place them under `./data/imports/` and run:
     ```bash
     python modules/vahan_fetch.py --ingest ./data/imports/*.csv --out ./data/ingested.csv
     ```
3. (Optional) Toggle **Use SQLite** in the sidebar to persist data. Upload once; it will be stored in `vahan.db`.

## SQL schema (SQLite)
```sql
CREATE TABLE IF NOT EXISTS registrations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    state TEXT,
    vehicle_type TEXT NOT NULL CHECK(vehicle_type IN ('2W','3W','4W')),
    manufacturer TEXT NOT NULL,
    registrations INTEGER NOT NULL CHECK(registrations >= 0)
);
CREATE INDEX IF NOT EXISTS idx_registrations_date ON registrations (date);
CREATE INDEX IF NOT EXISTS idx_registrations_manu ON registrations (manufacturer);
```

## How YoY & QoQ are computed
- Data is aggregated **quarterly** (`resample('Q')`) over the selected filters.
- **QoQ**: percentage change vs. the immediate previous quarter.
- **YoY**: percentage change vs. the same quarter last year (shift by 4 quarters).

## Notes on scraping
- Prefer **manual exports** to avoid breaking changes and rate limits.
- If automation is necessary, use Selenium to apply filters and parse the resulting page, then normalize to:
  `date, state, vehicle_type, manufacturer, registrations`.

## Roadmap ideas
- Add state-level comparator, market-share waterfall, and top gainers/losers view.
- Add OEM drill-down and EV split (if source provides).
- Schedule batch refresh + cache snapshots in DuckDB/Parquet.

## License
MIT