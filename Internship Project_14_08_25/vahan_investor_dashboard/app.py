import streamlit as st
import pandas as pd
from modules import transforms as T
from modules import charts as C
from modules import db as DB
from sqlalchemy import create_engine

st.set_page_config(page_title='Vahan Investor Dashboard', layout='wide')
st.title('Vahan Investor Dashboard')
st.caption('Investor-friendly trends on vehicle registrations (YoY & QoQ).')

# Sidebar controls
st.sidebar.header('Data Source')
use_db = st.sidebar.toggle('Use SQLite (vahan.db)', value=False)
uploaded = st.sidebar.file_uploader('Upload CSV/Excel', type=['csv','xlsx','xls'], accept_multiple_files=True)
date_col = 'date'

if use_db:
    engine = DB.init_db()
    if uploaded:
        # Load and ingest uploads
        frames = []
        for f in uploaded:
            if f.name.endswith('.csv'):
                df = pd.read_csv(f)
            else:
                df = pd.read_excel(f)
            frames.append(df)
        if frames:
            df_up = pd.concat(frames, ignore_index=True)
            df_up = df_up.rename(columns={c: c.lower().strip().replace(' ', '_') for c in df_up.columns})
            # Minimal normalization
            if 'vehicle_type' not in df_up.columns:
                st.error('Uploaded data must include vehicle_type')
            DB.upsert_from_df(df_up, engine)
            st.success('Uploaded data ingested into SQLite.')
    df = DB.load_all(engine)
    if df.empty:
        st.info('Database empty. Loading seed sample...')
        #df = pd.read_csv('data/seed_sample.csv')
        df = pd.read_csv('data/vahan_dashboard_data.csv')
        df.columns = df.columns.str.strip().str.lower()

        
else:
    if uploaded:
        frames = []
        for f in uploaded:
            if f.name.endswith('.csv'):
                frames.append(pd.read_csv(f))
            else:
                frames.append(pd.read_excel(f))
        df = pd.concat(frames, ignore_index=True)
    else:
        df = pd.read_csv('data/seed_sample.csv')

df = T.ensure_types(df)
#st.write("DEBUG - columns before aggregate:", df.columns.tolist())
df = T.add_period_cols(df)

# Filters
st.sidebar.header('Filters')
min_date, max_date = df['date'].min(), df['date'].max()
start, end = st.sidebar.date_input('Date range', (min_date, max_date))
vehicle_types = st.sidebar.multiselect('Vehicle Category', sorted(df['vehicle_type'].unique().tolist()))
manufacturers = st.sidebar.multiselect('Manufacturer', sorted(df['manufacturer'].unique().tolist()))
states = st.sidebar.multiselect('State', sorted([s for s in df['state'].dropna().unique().tolist() if s]))

filtered = T.filter_data(df, start=start, end=end, vehicle_types=vehicle_types or None, manufacturers=manufacturers or None, states=states or None)
q_agg = T.aggregate(filtered, freq='Q', dims=('vehicle_type','manufacturer','state'))
#st.write("DEBUG - columns before aggregate:", df.columns.tolist())
q_metrics = T.yoy_and_qoq(q_agg)

# KPI Tiles
st.subheader('Key KPIs')
kpi_col1, kpi_col2, kpi_col3 = st.columns(3)
total_regs = int(filtered['registrations'].sum())
latest_quarter = q_metrics['year_quarter'].max() if not q_metrics.empty else None
last_q = q_metrics[q_metrics['year_quarter'] == latest_quarter]
last_total = int(last_q['registrations'].sum()) if not last_q.empty else 0
last_qoq = last_q['qoq_pct'].mean() if not last_q.empty else None
last_yoy = last_q['yoy_pct'].mean() if not last_q.empty else None

kpi_col1.metric('Total registrations (range)', f"{total_regs:,}")
kpi_col2.metric('Latest quarter total', f"{last_total:,}", None if last_qoq is None else f"QoQ {last_qoq:.1f}% avg")
kpi_col3.metric('YoY change (latest qtr)', '-' if last_yoy is None else f"{last_yoy:.1f}%")

# Charts
st.subheader('Trends by Vehicle Category')
cat_agg = filtered.groupby(['date','vehicle_type'], as_index=False)['registrations'].sum()
st.plotly_chart(C.trend_line(cat_agg, color='vehicle_type'), use_container_width=True)

st.subheader('Manufacturer Share Over Time')
manu_agg = filtered.groupby(['date','manufacturer'], as_index=False)['registrations'].sum()
st.plotly_chart(C.stacked_area(manu_agg, color='manufacturer'), use_container_width=True)

st.subheader('YoY and QoQ by Manufacturer')
# Build a simple table per manufacturer and quarter
manu_quarter = q_metrics.groupby(['manufacturer','quarter'], as_index=False)[['registrations','qoq_pct','yoy_pct']].mean(numeric_only=True)
st.dataframe(manu_quarter.sort_values(['manufacturer','quarter']))

st.markdown('---')
with st.expander('Download current filtered data (CSV)'):
    st.download_button('Download CSV', filtered.to_csv(index=False).encode('utf-8'), file_name='filtered.csv', mime='text/csv')

st.caption('Built with Streamlit • Replace seed data with official Vahan exports for real insights.')