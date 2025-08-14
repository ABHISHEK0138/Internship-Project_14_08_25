import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def trend_line(df: pd.DataFrame, x='date', y='registrations', color='vehicle_type'):
    fig = px.line(df, x=x, y=y, color=color, markers=True)
    fig.update_layout(margin=dict(l=10,r=10,t=30,b=10))
    return fig

def stacked_area(df: pd.DataFrame, x='date', y='registrations', color='manufacturer'):
    fig = px.area(df, x=x, y=y, color=color, groupnorm=None)
    fig.update_layout(margin=dict(l=10,r=10,t=30,b=10))
    return fig

def bar_change(df: pd.DataFrame, x='quarter', y='value', color='metric', barmode='group'):
    fig = px.bar(df, x=x, y=y, color=color, barmode=barmode, text_auto='.1f')
    fig.update_layout(margin=dict(l=10,r=10,t=30,b=10))
    return fig