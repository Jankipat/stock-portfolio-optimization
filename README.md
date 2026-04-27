# 📈 Stock Market Portfolio Optimization

> Building a risk-adjusted portfolio of US large-caps using Modern Portfolio Theory, Monte Carlo simulation, and the efficient frontier — implemented from scratch in Python.

![Efficient Frontier](charts/04_efficient_frontier.png)

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Notebook](https://img.shields.io/badge/Jupyter-notebook-orange.svg)](notebook/portfolio_optimization.ipynb)
[![Report](https://img.shields.io/badge/PDF-report-red.svg)](report/Portfolio_Optimization_Report.pdf)

---

## 🎯 Project overview

This project applies **Modern Portfolio Theory (MPT)** to a diversified universe of 10 US large-cap stocks across 5 sectors. It answers a simple question: *given these stocks, what's the best way to combine them?*

The analysis covers **5 years of daily price history** (April 2021 → March 2026) and produces three benchmark portfolios:

| Strategy | Total Return | Sharpe Ratio | Max Drawdown |
|---|---|---|---|
| Equal-Weight (1/N baseline) | 184% | 1.04 | -23.5% |
| Min Variance | 127% | 1.07 | -11.5% |
| **Max Sharpe (Tangency)** | **339%** | **1.84** | -16.6% |

**Key finding:** the Max Sharpe portfolio improves risk-adjusted return by **77%** over a naive equal-weight allocation — while holding only 6 of 10 stocks.

---

## 🧠 Skills demonstrated

- **Quantitative finance** — Modern Portfolio Theory, Sharpe ratio, efficient frontier, Capital Market Line
- **Optimization** — sequential quadratic programming (`scipy.optimize.minimize` with SLSQP)
- **Simulation** — 20,000-portfolio Monte Carlo with random weight generation
- **Statistics** — annualized returns, covariance matrices, correlation analysis
- **Backtesting** — applying static weights to actual returns + drawdown analysis
- **Data engineering** — pulling live market data via `yfinance`
- **Visualization** — publication-quality charts with `matplotlib` and `seaborn`
- **Communication** — narrative PDF report with figures, tables, and recommendations

---

## 📊 The analysis

### 1. Investment universe
10 US large-caps across 5 sectors:

| Sector | Tickers |
|---|---|
| Technology | AAPL, MSFT, GOOGL, NVDA |
| Finance | JPM, V |
| Healthcare | JNJ |
| Energy | XOM |
| Consumer | AMZN, WMT |

### 2. Methodology
1. Fetch 5 years of daily adjusted-close prices via `yfinance`
2. Compute log returns, annualized return, volatility, and the covariance matrix
3. Generate 20,000 random portfolios (weights sum to 1) — Monte Carlo
4. Solve constrained optimization for **Min Variance** and **Max Sharpe** portfolios
5. Sweep target returns to plot the full **efficient frontier**
6. Backtest each strategy against actual daily returns
7. Compare drawdowns, total return, and Sharpe ratio

### 3. Key visualizations

| Chart | What it shows |
|---|---|
| `charts/01_cumulative_growth.png` | Growth of $100 invested in each individual stock |
| `charts/02_correlation_heatmap.png` | Daily-return correlations across the universe |
| `charts/03_risk_return_scatter.png` | Risk vs return for each stock |
| `charts/04_efficient_frontier.png` | The full frontier with 20K simulated portfolios |
| `charts/05_allocations.png` | Optimal portfolio weights side by side |
| `charts/06_backtest.png` | Strategy backtest — cumulative growth |
| `charts/07_drawdowns.png` | Peak-to-trough drawdown comparison |

---

## 🚀 How to reproduce

### Setup
```bash
git clone https://github.com/<your-username>/stock-portfolio-optimization.git
cd stock-portfolio-optimization
pip install -r requirements.txt
```

### Run end-to-end
```bash
python data/fetch_data.py     # download 5Y of prices
python analysis.py            # run the full MPT analysis (writes CSVs + charts)
python build_notebook.py      # generate the Jupyter notebook
```

Or just open the notebook and "Run All":
```bash
jupyter lab notebook/portfolio_optimization.ipynb
```

---

## 📁 Repository structure

```
stock-portfolio-optimization/
├── README.md
├── requirements.txt
├── LICENSE
├── data/
│   ├── fetch_data.py                            ← downloads 5Y of prices
│   └── prices.csv                               ← daily adjusted close (1255 rows × 10 stocks)
├── analysis.py                                  ← full MPT analysis pipeline
├── build_notebook.py                            ← builds the Jupyter notebook
├── notebook/
│   └── portfolio_optimization.ipynb             ← end-to-end interactive notebook
├── report/
│   └── Portfolio_Optimization_Report.pdf        ← polished 10-page PDF writeup
├── charts/                                      ← 7 publication-quality PNGs
├── stock_metrics.csv                            ← per-stock annualized stats
├── portfolios.csv                               ← optimal weights for each strategy
├── backtest_summary.csv                         ← backtested performance metrics
├── backtest_cumulative.csv                      ← daily cumulative growth
└── drawdowns.csv                                ← daily drawdown series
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

`Python 3.11` · `pandas` · `NumPy` · `scipy.optimize` · `matplotlib` · `seaborn` · `yfinance` · `Jupyter` · `ReportLab`

---

## 📖 References

- Markowitz, H. (1952). *Portfolio Selection*. The Journal of Finance, 7(1), 77–91.
- Sharpe, W. F. (1966). *Mutual Fund Performance*. The Journal of Business, 39(1), 119–138.
- Ledoit, O. & Wolf, M. (2004). *A well-conditioned estimator for large-dimensional covariance matrices*. Journal of Multivariate Analysis, 88(2), 365–411.

---

## 👤 Author

**Janki Patel** — aspiring data/research analyst exploring quantitative finance and AI.

📫 Connect on [LinkedIn](#) · 🌐 [Portfolio](#) · 📧 pateljanki539@gmail.com

> 💡 *This is project 1 of 5 in my Finance & Stock Market analysis series. Coming soon: Stock Market Crash Analysis, Mutual Fund Planning, Financial Data Analysis, and Quantitative Stock Analysis.*

---

⭐ **If you found this project useful, give it a star!** It helps others discover it.
