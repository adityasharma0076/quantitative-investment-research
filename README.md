# Quantitative Portfolio Management & Strategy Backtesting

Educational research portfolio | Aditya Sharma

![Synthetic demonstration](Demo_Dashboard.png)

## Data and scope
All bundled prices and results are **synthetic**, generated with a fixed random seed, not actual ETF prices or historical investment performance. ETF labels are illustrative. Weekdays include exchange holidays. The original historical study (2015–2025, 2014 warm-up) remains private. No source prices or historical derived outputs are distributed here. No investment recommendations.

## Methodology
Compare SPY-labelled buy-and-hold, monthly equal weight, top-three trailing 252-day momentum and long-only mean-variance optimization (risk aversion 3, maximum target weight 35%). Prior-close signals execute at the next close. Starting capital USD 1 million; transaction cost 10 basis points per dollar traded, counting purchases and sales. Risk metrics include beta, alpha, Sharpe, Sortino, historical VaR and CVaR, tracking error and drawdown. Sensitivity analysis varies costs, lookback, holdings, concentration and risk aversion. Stress-period labels in demo outputs are calendar windows only, not actual market events.

## Run locally
```sh
pip install -r requirements.txt
python generate_demo.py
python backtest.py
python risk_metrics.py
python sensitivity.py
python -m unittest -v test_backtest
```
SQL example: import daily_nav.csv into SQLite as daily_nav, then execute portfolio_analysis.sql. For historical research, obtain authorized data locally; download_data.py is an optional Yahoo Finance retrieval example subject to provider terms. Do not commit downloaded prices or outputs derived from them without permission. Running that script overwrites market_data.csv; regenerate the demo before publishing. Prefer a separate private working directory for historical runs.

See MODEL_VALIDATION.md for limitations. Bundled results are demonstrations only.
