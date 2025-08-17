import plotly.graph_objects as go
import pandas as pd

def forecast_plot(history_df, forecast_df):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=history_df['date'], y=history_df['demand_qty'], mode='lines', name='History'))
    # Create future x-axis as sequential periods
    last_date = history_df['date'].max()
    future_dates = pd.date_range(last_date, periods=len(forecast_df), freq='W')
    fig.add_trace(go.Scatter(x=future_dates, y=forecast_df['forecast_mean'], mode='lines', name='Forecast'))
    fig.add_trace(go.Scatter(x=future_dates, y=forecast_df['forecast_p05'], mode='lines', name='P05', line=dict(dash='dash')))
    fig.add_trace(go.Scatter(x=future_dates, y=forecast_df['forecast_p95'], mode='lines', name='P95', line=dict(dash='dash')))
    fig.update_layout(title='Demand Forecast', xaxis_title='Date', yaxis_title='Units')
    return fig

def simulation_cost_plot(sim_summary):
    fig = go.Figure()
    fig.add_trace(go.Bar(x=sim_summary['sku_id'] + '-' + sim_summary['wh_id'], y=sim_summary['total_cost_mean'], name='Mean Total Cost'))
    fig.update_layout(title='Simulated Mean Cost per SKU-WH', xaxis_title='SKU-WH', yaxis_title='Cost')
    return fig
