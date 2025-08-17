import warnings
warnings.filterwarnings('ignore')
import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing

def seasonal_naive_forecast(history, horizon, season=52):
    y = np.array(history)
    if len(y) < season:
        # repeat last value
        return np.repeat(y[-1] if len(y) else 0, horizon)
    base = y[-season:]
    reps = int(np.ceil(horizon/season))
    return np.tile(base, reps)[:horizon]

def ets_forecast(history, horizon, seasonal_periods=52):
    y = np.array(history, dtype=float)
    if len(y) < max(2*seasonal_periods, 24):
        return seasonal_naive_forecast(y, horizon, season=seasonal_periods)
    try:
        model = ExponentialSmoothing(y, trend='add', seasonal='mul', seasonal_periods=seasonal_periods, initialization_method='estimated')
        fit = model.fit(optimized=True)
        fc = fit.forecast(horizon)
        return np.maximum(0, np.round(fc)).astype(int)
    except Exception:
        return seasonal_naive_forecast(y, horizon, season=seasonal_periods)

def forecast_sku(demand_df, sku_id, wh_id, horizon=12):
    df = demand_df[(demand_df['sku_id']==sku_id) & (demand_df['wh_id']==wh_id)].sort_values('date')
    y = df['demand_qty'].values
    yhat = ets_forecast(y, horizon, seasonal_periods=52)
    # simple PI using residual std
    if len(y) > 8:
        res_std = np.std(y - seasonal_naive_forecast(y, len(y)))
    else:
        res_std = np.std(y) if len(y) else 1.0
    mean = yhat
    p05 = np.maximum(0, np.round(mean - 1.645*res_std)).astype(int)
    p95 = np.maximum(0, np.round(mean + 1.645*res_std)).astype(int)
    return pd.DataFrame({'t': range(1, horizon+1), 'forecast_mean': mean, 'forecast_p05': p05, 'forecast_p95': p95})
