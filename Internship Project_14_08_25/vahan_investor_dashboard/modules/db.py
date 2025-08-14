from __future__ import annotations
import pandas as pd
from sqlalchemy import create_engine, text

DEFAULT_DB_URL = "sqlite:///vahan.db"

def init_db(db_url: str = DEFAULT_DB_URL):
    engine = create_engine(db_url, future=True)
    with engine.begin() as conn:
        conn.execute(text('''
            CREATE TABLE IF NOT EXISTS registrations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                state TEXT,
                vehicle_type TEXT NOT NULL CHECK(vehicle_type IN ('2W','3W','4W')),
                manufacturer TEXT NOT NULL,
                registrations INTEGER NOT NULL CHECK(registrations >= 0)
            );
        '''))
        conn.execute(text('''
            CREATE INDEX IF NOT EXISTS idx_registrations_date ON registrations (date);
        '''))
        conn.execute(text('''
            CREATE INDEX IF NOT EXISTS idx_registrations_manu ON registrations (manufacturer);
        '''))
    return engine

def upsert_from_df(df: pd.DataFrame, engine):
    assert set(["date","state","vehicle_type","manufacturer","registrations"]).issubset(df.columns)
    # For SQLite, simplest approach: delete+insert for the given (date, state, vehicle_type, manufacturer)
    temp_view = "__temp_upload"
    df.to_sql(temp_view, engine, if_exists="replace", index=False)
    with engine.begin() as conn:
        conn.execute(text(f'''
            DELETE FROM registrations
            WHERE (date, COALESCE(state,''), vehicle_type, manufacturer) IN (
                SELECT date, COALESCE(state,''), vehicle_type, manufacturer FROM {temp_view}
            );
        '''))
        conn.execute(text(f'''
            INSERT INTO registrations (date,state,vehicle_type,manufacturer,registrations)
            SELECT date,state,vehicle_type,manufacturer,registrations FROM {temp_view};
        '''))
        conn.execute(text(f"DROP TABLE IF EXISTS {temp_view};"))

def load_all(engine) -> pd.DataFrame:
    return pd.read_sql("SELECT date, state, vehicle_type, manufacturer, registrations FROM registrations", engine)