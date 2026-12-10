# Portfolio Risk Platform

A compact portfolio risk product turning raw portfolio and market data into performance, risk, exposure, and stress-scenario views for a portfolio manager.

See [`docs/methodology.md`](./docs/methodology.md) for full assumptions, limitations, testing summary, and a required-conventions-to-code mapping.

**Live demo:** https://portfolio-risk-platform.streamlit.app (synthetic data)

## Data

`data/portfolio.xlsx` is synthetic: 300 securities (120 equities, 120 bonds, 60 loans), six currencies with USD as the base, daily data from 2024-01-02 to 2025-12-31.

It reproduces on purpose the conditions the validation layer catches:

- Country and currency are correlated but not identical, so a country breakdown is a misleading proxy for currency exposure.
- Loans are marked weekly, so prices are flat on roughly four days in five.
- Three stock splits are adjusted in the total return index and not in the raw price; the corporate actions sheet is the only way to tell an adjustment from corrupt data.
- Three observations are missing, and are not filled in anywhere.
- One equity selloff, so the drawdown and VaR backtest describe a real episode.

**Limitation.** Generated data, not a market feed. Figures are properties of this file, not claims about a real portfolio. A live price and FX source is future work.

## Project structure

```
.
├── data/
│   └── portfolio.xlsx
├── docs/
│   └── methodology.md      # One-page methodology note + conventions appendix
├── src/riskplatform/
│   ├── data_loader.py      # Load, validate, FX conversion, missing-data reporting
│   ├── returns.py          # Security/portfolio return calculations
│   ├── risk_metrics.py     # Cumulative return, volatility, VaR, ES, drawdown
│   ├── exposure.py         # Net/gross/short reconciliation, breakdowns by dimension
│   ├── stress.py           # Equity/rate shock scenarios, sensitivity surface
│   ├── kpis.py             # Headline metric assembly, no plotting dependency
│   ├── dashboard.py        # KPI cards and the single-page dashboard figure
│   └── pipeline.py         # Runs the full pipeline end to end, prints results
├── tests/                  # pytest suite, 22 tests
├── dashboard.ipynb         # Interactive dashboard (date range, exposure dimension)
├── app.py                  # Streamlit dashboard (date range, exposure dimension)
├── requirements.txt        # Deployment entry point, installs the package with the app extra
├── pyproject.toml          # Package metadata, dependencies, tool configuration
└── README.md               # This file
```

## Running locally

```bash
# Create and activate a virtual environment (Python 3.11 or later)
python -m venv .venv
.venv\Scripts\activate      # Windows
source .venv/bin/activate   # macOS/Linux

# Install the package and its development and plotting extras
pip install -e ".[dev,viz]"

# Run the full pipeline (prints validation, KPIs, exposure, stress results)
riskplatform
```

## Running the dashboard

Two ways to explore the same results. Both read `data/portfolio.xlsx` and show the same figures.

**Web app.** This is the version deployed at the live demo link above.

```bash
pip install -e ".[app]"
streamlit run app.py
```

It opens at `http://localhost:8501`. Pick a date range and an exposure dimension (Asset Type, Sector, Country, Rating or Currency) and the dashboard redraws. The pipeline's data validation output is in the expander at the bottom of the page.

**Notebook.**

```bash
pip install -e ".[viz]"
jupyter notebook dashboard.ipynb
```

Run both cells. The dashboard renders with a start and end date picker and an exposure-dimension dropdown, and both update the chart immediately.

In both versions, the stress results are point-in-time (based on current security data) and don't change with the date range or the dimension.

## Running tests

```bash
pytest
```

22 tests covering known-answer calculations (e.g. drawdown on a hand-computed wealth path, VaR/ES on a distribution with a calculable percentile), edge cases (day-one NaN, low-coverage exclusion), and validation/reconciliation logic.

## Key design choices

- **TotalReturnIndex_Local**, not RawPrice_Local, is used for all returns; RawPrice_Local contains unadjusted corporate-action jumps (verified against all three documented splits).
- **No forward-fill.** Missing values (3 of 156,600 possible observations) are excluded per-security; portfolio-level coverage is tracked daily, with a two-tier warn/exclude threshold.
- **Constant daily rebalancing.** Weights are a single static vector, so portfolio and group returns are a hypothetical backtest of today's weights rather than a historical performance record.
- **Stress results** are shown as a continuous sensitivity surface (equity shock × rate shock), with the three required scenarios marked as specific points on it, rather than three isolated bars.

Full reasoning and evidence for each of these lives in `docs/methodology.md`.

## Roadmap

Built one phase at a time, each ending in something runnable.

- [x] **0. Repo foundation.** Installable package, ruff, mypy, synthetic dataset, licence
- [x] **1. Deployed dashboard.** Interactive panels, public URL
- [ ] **2. Results storage.** Run and result tables, idempotent writes, one current run per date
- [ ] **3. Generated commentary.** Deterministic selection of what is worth reporting, model phrasing, and a verification harness that checks every number in the output against the computed value
- [ ] **4. Headless and observable.** CLI, structured logging, run status recorded on success and failure
- [ ] **5. Scheduled cloud run.** Terraform, container, scheduled trigger, alarms, keyless deploys
- [ ] **6. API.** Service over the stored results
- [ ] **7. Front end and drill-through.** From a bucket to the names behind it