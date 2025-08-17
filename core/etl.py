import os
import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

def load_all():
    dim_sku = pd.read_csv(os.path.join(DATA_DIR, "dim_sku.csv"))
    dim_wh = pd.read_csv(os.path.join(DATA_DIR, "dim_wh.csv"))
    dim_supplier = pd.read_csv(os.path.join(DATA_DIR, "dim_supplier.csv"))
    ext_signals = pd.read_csv(os.path.join(DATA_DIR, "ext_signals.csv"), parse_dates=["date"])
    fact_demand = pd.read_csv(os.path.join(DATA_DIR, "fact_demand.csv"), parse_dates=["date"])
    fact_inventory = pd.read_csv(os.path.join(DATA_DIR, "fact_inventory.csv"), parse_dates=["date"])
    fact_pos = pd.read_csv(os.path.join(DATA_DIR, "fact_pos.csv"), parse_dates=["order_date","eta_date","actual_arrival"])
    return {
        "dim_sku": dim_sku,
        "dim_wh": dim_wh,
        "dim_supplier": dim_supplier,
        "ext_signals": ext_signals,
        "fact_demand": fact_demand,
        "fact_inventory": fact_inventory,
        "fact_pos": fact_pos,
    }
