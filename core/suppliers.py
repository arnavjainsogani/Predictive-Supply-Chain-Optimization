import numpy as np
import pandas as pd

def supplier_risk_scores(dim_supplier):
    # Lower on_time_pct and higher lead_time_std -> higher risk
    s = dim_supplier.copy()
    # normalize
    lt_std_n = (s['lead_time_std'] - s['lead_time_std'].min()) / (s['lead_time_std'].max() - s['lead_time_std'].min() + 1e-9)
    on_time_n = 1 - (s['on_time_pct'] - s['on_time_pct'].min()) / (s['on_time_pct'].max() - s['on_time_pct'].min() + 1e-9)
    risk = 0.6*lt_std_n + 0.4*on_time_n
    s['risk_score'] = risk.round(3)
    return s.sort_values('risk_score', ascending=False)
