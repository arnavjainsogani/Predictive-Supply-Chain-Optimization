# Predictive Supply Chain Optimization Dashboard

A Python-heavy, end-to-end project that ingests demand & supply data, produces SKU-level forecasts, computes reorder policies (ROP & EOQ), simulates inventory under uncertainty, and exposes everything via a Streamlit dashboard.

## Features
- **ETL & Data Model**: `fact_demand`, `fact_inventory`, `fact_pos`, plus dimensions & external signals.
- **Forecasting**: Exponential Smoothing w/ seasonal weekly cycle (fallback to seasonal naive).
- **Optimization**: Reorder point (ROP) and EOQ per SKU-WH with service-level control.
- **Simulation**: Monte Carlo estimation of service level and cost.
- **Suppliers**: Risk scoring based on on-time % and lead-time variance.
- **UI**: Streamlit app with interactive charts and CSV export.

## Project Structure
```
supplychain-opt/
  app/
    ui.py          # Streamlit UI
    plots.py
  core/
    etl.py         # load CSVs
    features.py    # (helpers if you want to extend ML features)
    forecasting.py # ETS + seasonal-naive forecasting
    optimization.py# ROP/EOQ policy
    simulate.py    # Monte Carlo engine
    suppliers.py   # risk scoring
  conf/config.yaml
  data/*.csv       # synthetic data (60 SKUs x 3 WHs, 78 weeks)
  requirements.txt
  README.md
```

## Quickstart

1. **Create virtual env** (recommended)
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
```

2. **Install requirements**
```bash
pip install -r requirements.txt
```

3. **Run the app**
```bash
streamlit run app/ui.py
```

4. **What you'll see**
- **Overview**: dataset stats.
- **Forecasts**: choose SKU & WH, view forecast & PI bands.
- **Optimization**: auto-computed ROP and EOQ per SKU-WH; export CSV.
- **Simulation**: Monte Carlo summary of mean service level & costs; export CSV.
- **Suppliers**: risk ranking table.

## Notes
- The forecasting module is deliberately simple and fast. You can plug in SARIMA/Prophet/XGBoost later by adding models and a CV selector.
- The simulation is stylized for speed. Replace with your lead-time distributions & purchase order logic as needed.
- All parameters are in `conf/config.yaml`.

## License
MIT
