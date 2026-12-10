import contextlib
import io

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from riskplatform.dashboard import build_dashboard_page
from riskplatform.pipeline import main
from riskplatform.stress import compute_stress_surface

DIMENSIONS = ["Asset Type", "Sector", "Country", "Rating", "Currency"]
MIN_OBSERVATIONS = 20

st.set_page_config(page_title="Portfolio Risk Platform", layout="wide")


@st.cache_data(show_spinner="Running the pipeline...")
def run_pipeline():
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        results = main()
    equity_shocks = np.linspace(0, -0.25, 26)
    rate_shocks_bps = np.linspace(0, 200, 21)
    stress_grid = compute_stress_surface(
        results["data"]["SecurityMaster"],
        results["data"]["PortfolioWeights"],
        equity_shocks,
        rate_shocks_bps,
    )
    return results, equity_shocks, rate_shocks_bps, stress_grid, log.getvalue()


results, equity_shocks, rate_shocks_bps, stress_grid, log_text = run_pipeline()
portfolio_returns = results["portfolio_returns"]

st.title("Portfolio Risk Platform")
st.caption(
    "Synthetic data: 300 securities across equities, bonds and loans, daily from "
    "2 January 2024 to 31 December 2025."
)
first_day = portfolio_returns.index.min().date()
last_day = portfolio_returns.index.max().date()

left, right = st.columns(2)
chosen = left.date_input(
    "Date range", value=(first_day, last_day), min_value=first_day, max_value=last_day
)
dimension = right.selectbox("Exposure by", DIMENSIONS)

if len(chosen) != 2:
    st.info("Pick an end date to complete the range.")
    st.stop()

start, end = pd.Timestamp(chosen[0]), pd.Timestamp(chosen[1])
filtered = portfolio_returns.loc[start:end]
valid_index = filtered.dropna().index
if len(valid_index) < MIN_OBSERVATIONS:
    st.warning(f"Only {len(valid_index)} valid observations in this range. Choose a wider range.")
    st.stop()

fig = build_dashboard_page(
    filtered,
    results["data"]["PortfolioWeights"],
    equity_shocks,
    rate_shocks_bps,
    stress_grid,
    exposure_dimension=dimension,
    contribution=results["contributions"][dimension].loc[valid_index],
    currency_legs=results["currency_legs"].loc[valid_index],
    fx_by_currency=results["fx_by_currency"].loc[valid_index],
)
st.pyplot(fig)
plt.close(fig)

with st.expander("Data validation and pipeline log"):
    st.code(log_text)
