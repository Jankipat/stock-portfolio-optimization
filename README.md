# 📈 Stock Market Portfolio Optimizer

> An **interactive web app** that builds risk-adjusted portfolios of US large-caps using Modern Portfolio Theory, Monte Carlo simulation, and the efficient frontier — implemented from scratch in Python.

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://stock-portfolio-optimization.streamlit.app)
[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Notebook](https://img.shields.io/badge/Jupyter-notebook-orange.svg)](notebook/portfolio_optimization.ipynb)
[![Report](https://img.shields.io/badge/PDF-report-red.svg)](report/Portfolio_Optimization_Report.pdf)

![Streamlit dashboard](charts/streamlit/01_dashboard.png)

## 🚀 Try the live app

**👉 [Launch the interactive optimizer](https://stock-portfolio-optimization.streamlit.app)**

Pick your own stocks, set the date range, choose Monte Carlo settings, and watch the efficient frontier and backtests update live.

---

## 🎯 Project overview

This project applies **Modern Portfolio Theory (MPT)** to a diversified universe of US large-cap stocks across multiple sectors. It answers a simple question: *given these stocks, what's the best way to combine them?*

The analysis covers **5 years of daily price history** (2021 → 2026) and produces three benchmark portfolios:

| Strategy | Total Return | Sharpe Ratio | Max Drawdown |
|---|---|---|---|
| Equal-Weight (1/N baseline) | 184% | 1.04 | -23.5% |
| Min Variance | 127% | 1.07 | -11.5% |
| **Max Sharpe (Tangency)** | **339%** | **1.84** | -16.6% |

**Key finding:** the Max Sharpe portfolio improves risk-adjusted return by **77%** over a naive equal-weight allocation — while holding only 6 of 10 stocks.

---

## 🧩 What's included

| Component | What it is |
|---|---|
| 🌐 **[Streamlit web app](streamlit_app.py)** | Interactive dashboard — pick tickers, set dates, run optimization live |
| 📓 **[Jupyter notebook](notebook/portfolio_optimization.ipynb)** | End-to-end analysis with explanations and code |
| 📄 **[PDF report](report/Portfolio_Optimization_Report.pdf)** | 10-page polished writeup with figures, tables, recommendations |
| 🐍 **[Python pipeline](analysis.py)** | Reproducible scripts for fetching data, computing optimization, generating charts |

---

## 🧠 Skills demonstrated

- **Quantitative finance** — Modern Portfolio Theory, Sharpe ratio, efficient frontier, Capital Market Line
- **Optimization** — sequential quadratic programming (`scipy.optimize.minimize` with SLSQP)
- **Simulation** — vectorized Monte Carlo with up to 50,000 random portfolios
- **Statistics** — annualized returns, covariance matrices, correlation analysis
- **Backtesting** — applying static weights to actual returns + drawdown analysis
- **Data engineering** — pulling live market data via `yfinance`, caching, error handling
- **Web app development** — Streamlit dashboard with Plotly charts, custom theming, session state
- **Communication** — narrative PDF report with figures, tables, and recommendations

---

## 📸 App screenshots

### Interactive efficient frontier
![Efficient frontier](charts/streamlit/01_dashboard.png)

### Allocation comparison
![Allocations](charts/streamlit/02_allocations.png)

### Backtest with drawdowns
![Backtest](charts/streamlit/03_backtest.png)

---

## 🚀 Run it locally

```bash
git clone https://github.com/Jankipat/stock-portfolio-optimization.git
cd stock-portfolio-optimization
pip install -r requirements.txt
streamlit run streamlit_app.py
```

The app opens at `http://localhost:8501`.

### Or run the offline pipeline
```bash
python data/fetch_data.py     # download 5Y of prices
python analysis.py            # full MPT analysis (writes CSVs + charts)
python build_notebook.py      # generate the Jupyter notebook
```

---

## ☁️ Deploy your own copy on Streamlit Cloud (free)

1. Fork this repo to your GitHub account
2. Sign in at [share.streamlit.io](https://share.streamlit.io) with GitHub
3. Click **New app** → pick your fork → set main file to `streamlit_app.py`
4. Click **Deploy** — your live URL is ready in 60 seconds

That's it. No credit card, no infrastructure, no Docker.

---

## 📊 The analysis

### Investment universe (default)
10 US large-caps across 5 sectors:

| Sector | Tickers |
|---|---|
| Technology | AAPL, MSFT, GOOGL, NVDA |
| Finance | JPM, V |
| Healthcare | JNJ |
| Energy | XOM |
| Consumer | AMZN, WMT |

The Streamlit app lets you swap in any Yahoo Finance ticker — defaults are just a starting point.

### Methodology
1. Fetch daily adjusted-close prices via `yfinance`
2. Compute log returns, annualized return, volatility, and the covariance matrix
3. Generate Monte Carlo random portfolios (weights sum to 1)
4. Solve constrained optimization for **Min Variance** and **Max Sharpe** portfolios
5. Sweep target returns to plot the full **efficient frontier**
6. Backtest each strategy against actual daily returns
7. Compare drawdowns, total return, and Sharpe ratio

---

## 📁 Repository structure

```
stock-portfolio-optimization/
├── README.md
├── streamlit_app.py                             ← the interactive web app
├── requirements.txt
├── LICENSE
├── .streamlit/config.toml                       ← app theme
├── data/
│   ├── fetch_data.py                            ← downloads 5Y of prices
│   └── prices.csv
├── analysis.py                                  ← MPT analysis pipeline
├── build_notebook.py                            ← builds the Jupyter notebook
├── notebook/
│   └── portfolio_optimization.ipynb
├── report/
│   └── Portfolio_Optimization_Report.pdf        ← 10-page PDF writeup
├── charts/                                      ← publication-quality PNGs
│   └── streamlit/                               ← app screenshots
└── *.csv                                        ← results files
```

---

## 🔍 Key findings

1. **Optimization beats naive diversification.** Max Sharpe improves Sharpe by 77% over 1/N weighting.
2. **Defensive low-correlation names anchor optimal portfolios.** WMT and XOM appear with large weights in both Min Variance and Max Sharpe — their stability pairs well with growth names.
3. **The risk-return trade-off is sharp.** Choosing Min Variance over Max Sharpe gives up ~17 percentage points of annual return in exchange for half the drawdown.
4. **Concentration is acceptable when uncorrelated.** Max Sharpe holds only 6 of 10 names and still beats a broad equal-weight portfolio.

---

## ⚠️ Limitations & extensions

Mean-variance optimization is famously sensitive to its inputs. Practical extensions worth exploring:

- **Shrinkage covariance** (Ledoit-Wolf) for more stable estimates
- **Black-Litterman** to combine market priors with investor views
- **Walk-forward backtesting** to avoid overfitting to past data
- **Transaction costs** and rebalancing frequency analysis
- **Risk parity** weighting as an alternative

---

## 🛠️ Tech stack

`Python 3.11` · `Streamlit` · `Plotly` · `pandas` · `NumPy` · `scipy.optimize` · `matplotlib` · `seaborn` · `yfinance` · `Jupyter` · `ReportLab`

---

## 📖 References

- Markowitz, H. (1952). *Portfolio Selection*. The Journal of Finance, 7(1), 77–91.
- Sharpe, W. F. (1966). *Mutual Fund Performance*. The Journal of Business, 39(1), 119–138.
- Ledoit, O. & Wolf, M. (2004). *A well-conditioned estimator for large-dimensional covariance matrices*. Journal of Multivariate Analysis, 88(2), 365–411.

---

## 👤 Author

**Janki Patel** — aspiring data/research analyst exploring quantitative finance and AI.

📫 [pateljanki539@gmail.com](mailto:pateljanki539@gmail.com) · 🐙 [GitHub](https://github.com/Jankipat)

> 💡 *This is project 1 of 5 in my Finance & Stock Market analysis series.*
> *Coming soon: Stock Market Crash Analysis, Mutual Fund Planning, Financial Data Analysis, and Quantitative Stock Analysis.*

---

## 📜 Disclaimer

This tool is for **educational purposes only**. Past performance does not predict future results. Mean-variance optimization is sensitive to its inputs; consider shrinkage estimators and walk-forward validation before applying to real capital. Not financial advice.

⭐ **If you found this project useful, give it a star!**
