import os
import yaml
import pandas as pd
import streamlit as st

import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from core.etl import load_all
from core.forecasting import forecast_sku
from core.optimization import plan_all
from core.simulate import simulate_policy
from core.suppliers import supplier_risk_scores
from app.plots import forecast_plot, simulation_cost_plot

hide_anchors = """
<style>
header[data-testid="stHeader"] a, 
[data-testid="stHeading"] a {
    display: none !important;
}
</style>
"""
st.markdown(hide_anchors, unsafe_allow_html=True)

st.set_page_config(page_title="Predictive Supply Chain Optimization", layout="wide")

st.title("📦 Predictive Supply Chain Optimization")
st.subheader("Arnav Jain\n IIT Bombay")

# Load config
CONF_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "conf")
with open(os.path.join(CONF_DIR, "config.yaml"), "r") as f:
    conf = yaml.safe_load(f)

data = load_all()

sku_list = data['dim_sku']['sku_id'].unique().tolist()
wh_list = data['dim_wh']['wh_id'].unique().tolist()

tab1, tab2, tab3, tab4, tab5 = st.tabs(["Overview", "Forecasts", "Optimization", "Simulation", "Suppliers"])

with tab1:
    st.subheader("Dataset Snapshot")
    c1, c2, c3 = st.columns(3)
    c1.metric("SKUs", len(sku_list))
    c2.metric("Warehouses", len(wh_list))
    c3.metric("Suppliers", data['dim_supplier'].shape[0])
    st.dataframe(data['fact_demand'].head(20))

with tab2:
    st.subheader("SKU-Level Forecasts")
    sku = st.selectbox("Select SKU", sku_list, key="fc_sku")
    wh = st.selectbox("Select Warehouse", wh_list, key="fc_wh")
    horizon = st.slider("Horizon (weeks)", 4, 26, int(conf.get('horizon_weeks', 12)),key="forecast_horizon")
    hist = data['fact_demand'][(data['fact_demand']['sku_id']==sku) & (data['fact_demand']['wh_id']==wh)].sort_values('date')
    fc = forecast_sku(data['fact_demand'], sku, wh, horizon=horizon)
    fig = forecast_plot(hist, fc)
    st.plotly_chart(fig, use_container_width=True)
    st.write("Forecast Table")
    st.dataframe(fc)

with tab3:
    st.subheader("Reorder Plan (ROP & EOQ)")
    service = st.slider("Target Service Level (%)", 80, 99, int(conf.get('service_level_target',0.95)*100)) / 100.0
    plan = plan_all(data['fact_demand'], data['fact_pos'],
                    service_level=service,
                    h_cost=float(conf.get('holding_cost_per_unit_year',2.5)),
                    order_cost=float(conf.get('order_cost_per_order',50.0)))
    st.dataframe(plan)
    st.download_button("⬇️ Export Plan (CSV)", data=plan.to_csv(index=False), file_name="reorder_plan.csv", mime="text/csv")

with tab4:
    st.subheader("Policy Simulation (Monte Carlo)")
    st.caption("Simulates weekly inventory under uncertainty to estimate service levels and cost.")
    trials = st.slider("Trials", 100, 2000, 500, step=100)
    horizon_sim = st.slider("Horizon (weeks)", 4, 26, int(conf.get('horizon_weeks', 12)),key="simulation_horizon")
    # Reuse latest plan
    plan = plan_all(data['fact_demand'], data['fact_pos'],
                    service_level=float(conf.get('service_level_target',0.95)),
                    h_cost=float(conf.get('holding_cost_per_unit_year',2.5)),
                    order_cost=float(conf.get('order_cost_per_order',50.0)))
    summary = simulate_policy(data['fact_demand'], plan, trials=trials, horizon_weeks=horizon_sim,
                              holding_cost=float(conf.get('holding_cost_per_unit_year',2.5)),
                              penalty_cost=float(conf.get('penalty_cost_per_unit',8.0)))
    st.dataframe(summary)
    st.plotly_chart(simulation_cost_plot(summary), use_container_width=True)
    st.download_button("⬇️ Export Simulation Summary", data=summary.to_csv(index=False), file_name="simulation_summary.csv", mime="text/csv")

with tab5:
    st.subheader("Supplier Risk")
    sr = supplier_risk_scores(data['dim_supplier'])
    st.dataframe(sr)
