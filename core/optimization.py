import numpy as np
import pandas as pd

def lead_time_stats(fact_pos, sku_id, wh_id):
    df = fact_pos[(fact_pos['sku_id']==sku_id) & (fact_pos['wh_id']==wh_id)].copy()
    if df.empty:
        return 14.0, 5.0
    lt = (df['actual_arrival'] - df['order_date']).dt.days.clip(lower=1)
    return float(lt.mean()), float(lt.std(ddof=1) if len(lt)>1 else 3.0)

def annual_demand_estimate(fact_demand, sku_id, wh_id):
    df = fact_demand[(fact_demand['sku_id']==sku_id) & (fact_demand['wh_id']==wh_id)].copy()
    if df.empty: 
        return 0.0
    # weekly to annual
    weekly_mean = df.sort_values('date')['demand_qty'][-52:].mean() if len(df)>=8 else df['demand_qty'].mean()
    return float(weekly_mean * 52)

def compute_policy(fact_demand, fact_pos, sku_id, wh_id, service_level=0.95, h_cost=2.5, order_cost=50.0):
    z = 1.645 if service_level>=0.95 else 1.28
    mu_L_days, sigma_L_days = lead_time_stats(fact_pos, sku_id, wh_id)
    mu_L_weeks = mu_L_days/7.0
    sigma_L_weeks = sigma_L_days/7.0
    df = fact_demand[(fact_demand['sku_id']==sku_id) & (fact_demand['wh_id']==wh_id)].sort_values('date')
    if df.empty:
        return {'ROP':0,'Q':0,'mu_L_weeks':mu_L_weeks,'sigma_L_weeks':sigma_L_weeks}
    # mean & std of weekly demand
    weekly_mean = df['demand_qty'][-26:].mean() if len(df)>26 else df['demand_qty'].mean()
    weekly_std = df['demand_qty'][-26:].std(ddof=1) if len(df)>2 else df['demand_qty'].std(ddof=1)
    mu_L = weekly_mean * mu_L_weeks
    sigma_L = np.sqrt(mu_L_weeks)*weekly_std  # rough
    SS = z * sigma_L
    ROP = mu_L + SS
    D = annual_demand_estimate(fact_demand, sku_id, wh_id)
    h = h_cost
    K = order_cost
    Q = np.sqrt(max(1e-6, 2*D*K/max(1e-6, h)))
    return {'ROP': float(ROP), 'Q': float(Q), 'mu_L_weeks': float(mu_L_weeks), 'sigma_L_weeks': float(sigma_L_weeks)}

def plan_all(fact_demand, fact_pos, service_level=0.95, h_cost=2.5, order_cost=50.0):
    skus = fact_demand[['sku_id','wh_id']].drop_duplicates().values.tolist()
    rows = []
    for sku_id, wh_id in skus:
        pol = compute_policy(fact_demand, fact_pos, sku_id, wh_id, service_level, h_cost, order_cost)
        rows.append({'sku_id': sku_id, 'wh_id': wh_id, 'ROP': round(pol['ROP'],2), 'Q': round(pol['Q'],0), 'mu_L_weeks': round(pol['mu_L_weeks'],2)})
    return pd.DataFrame(rows).sort_values(['sku_id','wh_id'])
