import numpy as np
import pandas as pd

def simulate_policy(fact_demand, policy_df, trials=500, horizon_weeks=12, holding_cost=2.5, penalty_cost=8.0):
    results = []
    # Precompute demand history per (sku, wh)
    history = {}
    for (sku, wh), grp in fact_demand.groupby(['sku_id','wh_id']):
        history[(sku, wh)] = grp.sort_values('date')['demand_qty'].values

    for idx, row in policy_df.iterrows():
        sku = row['sku_id']; wh = row['wh_id']
        rop = float(row['ROP']); q = max(1.0, float(row['Q']))
        y = history.get((sku, wh), np.array([0]))
        mu = y[-26:].mean() if y.size>26 else y.mean() if y.size else 0.0
        sigma = y[-26:].std(ddof=1) if y.size>26 else y.std(ddof=1) if y.size else 1.0
        for t in range(trials):
            on_hand = max(0, int(mu*2))  # start with 2 weeks of stock
            cost_hold = 0.0; cost_pen = 0.0; stockouts = 0; sales = 0; demand_total = 0
            pipeline = 0
            for w in range(horizon_weeks):
                demand = max(0, int(np.random.normal(mu, max(1.0, sigma))))
                demand_total += demand
                # reorder check
                if on_hand <= rop:
                    pipeline += int(q)
                # receive half of pipeline randomly (simplified)
                if np.random.rand() < 0.5 and pipeline > 0:
                    on_hand += pipeline
                    pipeline = 0
                # fulfill demand
                sold = min(on_hand, demand)
                on_hand -= sold
                sales += sold
                lost = demand - sold
                if lost > 0:
                    stockouts += 1
                    cost_pen += lost * penalty_cost
                cost_hold += on_hand * (holding_cost/52.0)  # weekly holding
            total_cost = cost_hold + cost_pen
            service_level = sales / max(1, demand_total)
            results.append([sku, wh, service_level, total_cost])
    df = pd.DataFrame(results, columns=['sku_id','wh_id','service_level','total_cost'])
    summary = df.groupby(['sku_id','wh_id']).agg(
        service_level_mean=('service_level','mean'),
        total_cost_mean=('total_cost','mean'),
        total_cost_p95=('total_cost', lambda x: np.quantile(x, 0.95))
    ).reset_index()
    return summary
