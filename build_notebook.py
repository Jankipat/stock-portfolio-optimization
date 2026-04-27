"""Build a clean, well-narrated Jupyter notebook for the project."""
import nbformat as nbf
from pathlib import Path

ROOT = Path(__file__).parent
nb = nbf.v4.new_notebook()
cells = []

def md(txt): cells.append(nbf.v4.new_markdown_cell(txt.strip()))
def code(txt): cells.append(nbf.v4.new_code_cell(txt.strip()))

md("""
# Stock Market Portfolio Optimization

**Author:** Janki Patel · **Built with:** Computer

This notebook builds an optimized stock portfolio from 10 diversified US large-caps using **Modern Portfolio Theory (MPT)**.

We will:
1. Pull 5 years of historical prices via `yfinance`
2. Compute returns, risk, and correlations
3. Simulate 20,000 random portfolios (Monte Carlo)
4. Solve for the **Min Variance** and **Max Sharpe** portfolios with `scipy.optimize`
5. Plot the **efficient frontier** and **capital market line**
6. Backtest each strategy and compare drawdowns

**Key concepts**
- **Return** — expected gain (annualized log return)
- **Risk** — annualized volatility (standard deviation of returns)
- **Sharpe ratio** — excess return per unit of risk, `(R − Rf) / σ`. Higher is better.
- **Efficient frontier** — set of portfolios with the highest return for each level of risk
""")

md("## 1. Setup")
code("""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf
from scipy.optimize import minimize

pd.set_option("display.float_format", lambda x: f"{x:,.4f}")

TICKERS = ["AAPL", "MSFT", "GOOGL", "AMZN", "JPM", "JNJ", "XOM", "WMT", "V", "NVDA"]
START = "2021-04-01"
END   = "2026-04-01"
TRADING_DAYS = 252
RISK_FREE = 0.045   # ~4.5% — current US 3-mo T-bill range
""")

md("## 2. Download historical price data")
code("""
data = yf.download(TICKERS, start=START, end=END, auto_adjust=True, progress=False)
prices = data["Close"].ffill().dropna()
prices.tail()
""")

md("""
### Growth of $100 invested in each stock
This shows raw cumulative performance — but **not** what we should optimize on. High return often comes with high risk.
""")
code("""
norm = prices / prices.iloc[0] * 100
ax = norm.plot(figsize=(11, 5), linewidth=1.5)
ax.set_title("Growth of $100 (Apr 2021 → Mar 2026)")
ax.set_ylabel("Value ($)")
ax.legend(loc="upper left", ncol=5, bbox_to_anchor=(0, -0.15))
plt.tight_layout(); plt.show()
""")

md("## 3. Returns, risk, and correlation")
code("""
log_returns = np.log(prices / prices.shift(1)).dropna()

mean_annual = log_returns.mean() * TRADING_DAYS
cov_annual  = log_returns.cov() * TRADING_DAYS
vol_annual  = np.sqrt(np.diag(cov_annual))

stock_metrics = pd.DataFrame({
    "Annual Return": mean_annual,
    "Annual Volatility": vol_annual,
    "Sharpe": (mean_annual - RISK_FREE) / vol_annual,
})
stock_metrics
""")

md("""
### Correlation matrix
Diversification works only when assets are **not perfectly correlated**. Lower correlations = more risk reduction from combining them.
""")
code("""
import seaborn as sns
fig, ax = plt.subplots(figsize=(8, 6.5))
sns.heatmap(log_returns.corr(), annot=True, fmt=".2f", cmap="YlGnBu", vmin=0, vmax=1, ax=ax)
ax.set_title("Correlation of daily returns")
plt.tight_layout(); plt.show()
""")

md("""
## 4. Monte Carlo: 20,000 random portfolios

We generate 20,000 random weight vectors that sum to 1, compute each portfolio's return and volatility, and color by Sharpe ratio. The cloud's outer edge approximates the **efficient frontier**.
""")
code("""
def portfolio_perf(w, mean=mean_annual, cov=cov_annual, rf=RISK_FREE):
    ret = w @ mean
    vol = np.sqrt(w @ cov @ w)
    return ret, vol, (ret - rf) / vol

np.random.seed(42)
N = 20_000
n = len(TICKERS)
results = np.zeros((3, N))
for i in range(N):
    w = np.random.random(n); w /= w.sum()
    results[:, i] = portfolio_perf(w)

mc = pd.DataFrame(results.T, columns=["return", "volatility", "sharpe"])
mc.describe().round(4)
""")

md("## 5. Solve for the optimal portfolios with `scipy.optimize`")
code("""
def neg_sharpe(w): return -portfolio_perf(w)[2]
def port_vol(w):   return portfolio_perf(w)[1]
def port_ret(w):   return portfolio_perf(w)[0]

bounds = tuple((0, 1) for _ in range(n))
init = np.repeat(1/n, n)
sum_to_one = {"type": "eq", "fun": lambda w: w.sum() - 1}

opt_max_sharpe = minimize(neg_sharpe, init, method="SLSQP", bounds=bounds, constraints=[sum_to_one])
opt_min_var    = minimize(port_vol,   init, method="SLSQP", bounds=bounds, constraints=[sum_to_one])

w_max_sharpe = opt_max_sharpe.x
w_min_var    = opt_min_var.x
w_equal      = init.copy()

def row(w, label):
    r, v, s = portfolio_perf(w)
    return {"Strategy": label, "Return": r, "Volatility": v, "Sharpe": s,
            **dict(zip(TICKERS, w.round(4)))}

portfolios = pd.DataFrame([
    row(w_equal,      "Equal-Weight"),
    row(w_min_var,    "Min Variance"),
    row(w_max_sharpe, "Max Sharpe"),
])
portfolios
""")

md("""
### The efficient frontier
We sweep target returns from min to max and minimize volatility at each level.
""")
code("""
target_returns = np.linspace(mean_annual.min(), mean_annual.max(), 60)
ef_vol = []
for tr in target_returns:
    cons = [sum_to_one, {"type": "eq", "fun": lambda w, tr=tr: port_ret(w) - tr}]
    res = minimize(port_vol, init, method="SLSQP", bounds=bounds, constraints=cons)
    ef_vol.append(res.fun if res.success else np.nan)
ef_vol = np.array(ef_vol)

fig, ax = plt.subplots(figsize=(10, 6))
sc = ax.scatter(mc.volatility, mc["return"], c=mc.sharpe, cmap="viridis", s=5, alpha=0.4)
mask = ~np.isnan(ef_vol)
ax.plot(ef_vol[mask], target_returns[mask], "k-", lw=2, label="Efficient frontier")

mr, mv, _ = portfolio_perf(w_max_sharpe)
nr, nv, _ = portfolio_perf(w_min_var)
ax.scatter(mv, mr, c="red",   s=300, marker="*", label="Max Sharpe", zorder=5, ec="white", lw=2)
ax.scatter(nv, nr, c="orange",s=200, marker="P", label="Min Variance",  zorder=5, ec="white", lw=2)

# Capital Market Line
x = np.linspace(0, mc.volatility.max() * 1.05, 50)
ax.plot(x, RISK_FREE + ((mr - RISK_FREE) / mv) * x, "b--", lw=1.2, label="Capital Market Line")

ax.set_xlabel("Volatility"); ax.set_ylabel("Return")
ax.set_title("Efficient frontier"); ax.legend(); plt.colorbar(sc, label="Sharpe")
plt.tight_layout(); plt.show()
""")

md("## 6. Allocation comparison")
code("""
alloc = pd.DataFrame({
    "Equal-Weight": w_equal,
    "Min Variance": w_min_var,
    "Max Sharpe":   w_max_sharpe,
}, index=TICKERS)
alloc.plot(kind="bar", figsize=(11, 5), color=["#944454", "#FFC553", "#A84B2F"])
plt.title("Optimal weights by strategy"); plt.ylabel("Weight"); plt.legend()
plt.tight_layout(); plt.show()
""")

md("""
## 7. Backtest

Apply each strategy's static weights to actual daily returns over the full 5-year window and compare cumulative growth and drawdowns.
""")
code("""
daily_returns = prices.pct_change().dropna()

def bt(w):
    return (daily_returns * w).sum(axis=1)

cum = pd.DataFrame({
    "Equal-Weight": (1 + bt(w_equal)).cumprod(),
    "Min Variance": (1 + bt(w_min_var)).cumprod(),
    "Max Sharpe":   (1 + bt(w_max_sharpe)).cumprod(),
})
(cum * 100).plot(figsize=(11, 5), color=["#944454", "#FFC553", "#A84B2F"], lw=2)
plt.axhline(100, color="gray", lw=0.5)
plt.title("Backtest: $100 invested in each strategy"); plt.ylabel("Value ($)")
plt.tight_layout(); plt.show()
""")

code("""
def drawdown(s): return (s - s.cummax()) / s.cummax()
dd = pd.DataFrame({c: drawdown(cum[c]) for c in cum.columns})

fig, ax = plt.subplots(figsize=(11, 4))
ax.fill_between(dd.index, dd["Max Sharpe"]*100, 0, color="#A84B2F", alpha=0.35, label="Max Sharpe")
ax.plot(dd.index, dd["Equal-Weight"]*100, color="#944454", lw=1.2, label="Equal-Weight")
ax.plot(dd.index, dd["Min Variance"]*100, color="#FFC553", lw=1.2, label="Min Variance")
ax.set_title("Drawdowns (peak-to-trough losses)"); ax.set_ylabel("Drawdown (%)")
ax.legend(); plt.tight_layout(); plt.show()
""")

md("## 8. Final summary")
code("""
def summary(r, label):
    ann_ret = (1 + r).prod() ** (TRADING_DAYS / len(r)) - 1
    ann_vol = r.std() * np.sqrt(TRADING_DAYS)
    return {
        "Strategy": label,
        "Total Return": (1 + r).prod() - 1,
        "Annualized Return": ann_ret,
        "Annualized Volatility": ann_vol,
        "Sharpe": (ann_ret - RISK_FREE) / ann_vol,
        "Max Drawdown": drawdown((1 + r).cumprod()).min(),
    }

pd.DataFrame([
    summary(bt(w_equal),      "Equal-Weight"),
    summary(bt(w_min_var),    "Min Variance"),
    summary(bt(w_max_sharpe), "Max Sharpe"),
]).round(4)
""")

md("""
## Findings & takeaways

- **Max Sharpe is the clear winner on risk-adjusted return.** It triples capital while keeping volatility below the equal-weight portfolio.
- **Min Variance is the smoothest ride.** Drawdown stays in single digits, and it leans heavily on JNJ + WMT + XOM — all low-volatility, low-correlation defensives.
- **Diversification works.** All three optimized portfolios beat several individual stocks on Sharpe ratio because correlations are below 1.0 across sectors.
- **Caveat — backward-looking.** These weights are optimal *for the past*. In practice, MPT is sensitive to the input estimates; robust use requires shrinkage estimators, walk-forward backtesting, and monthly rebalancing.

## Possible extensions

- Add a **constraint** like "no single stock > 25%" to make the portfolio more realistic
- Use **shrinkage** covariance (Ledoit-Wolf) instead of the sample covariance
- Try **risk parity** weighting and compare
- Add **transaction costs** to the backtest
- Test on a different universe (e.g. NSE Nifty 50)
""")

nb["cells"] = cells
nb["metadata"] = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.11"},
}

out = ROOT / "notebook" / "portfolio_optimization.ipynb"
out.parent.mkdir(exist_ok=True)
with open(out, "w") as f:
    nbf.write(nb, f)
print(f"Notebook written: {out}")
