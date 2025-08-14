import pandas as pd
import numpy as np

def ensure_types(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out['date'] = pd.to_datetime(out['date'])
    out['vehicle_type'] = out['vehicle_type'].astype('category')
    out['manufacturer'] = out['manufacturer'].astype('category')
    if 'state' in out.columns:
        out['state'] = out['state'].astype('category')
    out['registrations'] = pd.to_numeric(out['registrations'], errors='coerce').fillna(0).astype(int)
    return out.sort_values('date')

def add_period_cols(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out['year'] = out['date'].dt.year
    out['quarter'] = out['date'].dt.to_period('Q').astype(str)
    out['year_quarter'] = out['date'].dt.to_period('Q')
    return out

def aggregate(df: pd.DataFrame, freq: str = 'Q',
              dims=('vehicle_type','manufacturer','state')) -> pd.DataFrame:
    out = df.copy()
    out = out.set_index('date').groupby(list(dims)).resample(freq)['registrations'].sum().reset_index()
    out['year'] = out['date'].dt.year
    out['year_quarter'] = out['date'].dt.to_period('Q')
    out['quarter'] = out['year_quarter'].astype(str)
    return out

def pct_change(group: pd.DataFrame, period_col: str, value_col: str = 'registrations',
               periods: int = 1) -> pd.Series:
    # Compute percentage change by grouping key across period order
    return group.sort_values(period_col)[value_col].pct_change(periods=periods) * 100.0

def yoy_and_qoq(df_period: pd.DataFrame,
                key_cols=('vehicle_type','manufacturer','state','quarter','year','year_quarter')) -> pd.DataFrame:
    # df_period is already aggregated at quarterly level
    out = df_period.copy()
    out = out.sort_values(['vehicle_type','manufacturer','state','year_quarter'])
    out['qoq_pct'] = out.groupby(['vehicle_type','manufacturer','state'])['registrations'].transform(lambda s: s.pct_change(1) * 100.0)
    out['yoy_pct'] = out.groupby(['vehicle_type','manufacturer','state'])['registrations'].transform(lambda s: s.pct_change(4) * 100.0)
    return out

def filter_data(df: pd.DataFrame, start=None, end=None, vehicle_types=None, manufacturers=None, states=None):
    out = df.copy()
    if start is not None:
        out = out[out['date'] >= pd.to_datetime(start)]
    if end is not None:
        out = out[out['date'] <= pd.to_datetime(end)]
    if vehicle_types:
        out = out[out['vehicle_type'].isin(vehicle_types)]
    if manufacturers:
        out = out[out['manufacturer'].isin(manufacturers)]
    if states:
        out = out[out['state'].isin(states)]
    return out
