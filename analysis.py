"""
Stock Market Portfolio Optimization — Core Analysis
Runs the full analysis: returns, risk, correlation, Monte Carlo, and MPT optimization.
Outputs metrics CSV files + chart PNGs that the notebook and report both reuse.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from pathlib import Path
from scipy.optimize import minimize

# ---------- Setup ----------
ROOT = Path(__file__).parent
DATA = ROOT / "data"
CHARTS = ROOT / "charts"
CHARTS.mkdir(exist_ok=True)

# Design system (from skill: Nexus palette + chart sequence)
ACCENT = "#20808D"      # chart primary teal
ACCENT_DK = "#1B474D"
RUST = "#A84B2F"
GOLD = "#FFC553"
MAUVE = "#944454"
CYAN = "#BCE2E7"
TEXT = "#28251D"
MUTED = "#7A7974"
BORDER = "#D4D1CA"
BG = "#F7F6F2"

CHART_COLORS = ["#20808D", "#A84B2F", "#1B474D", "#BCE2E7", "#944454",
                "#FFC553", "#848456", "#6E522B", "#006494", "#7A39BB"]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
    "axes.labelsize": 11,
    "axes.edgecolor": BORDER,
    "axes.labelcolor": TEXT,
    "axes.titlecolor": TEXT,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "grid.color": BORDER,
    "grid.alpha": 0.4,
    "grid.linestyle": "-",
    "grid.linewidth": 0.5,
    "legend.frameon": False,
})

TRADING_DAYS = 252
RISK_FREE = 0.045  # ~4.5% — current US 3-month T-bill range

# ---------- 1. Load + Returns ----------
prices = pd.read_csv(DATA / "prices.csv", index_col=0, parse_dates=True)
prices = prices.sort_index()
tickers = list(prices.columns)
n = len(tickers)

log_returns = np.log(prices / prices.shift(1)).dropna()
daily_returns = prices.pct_change().dropna()

mean_daily = log_returns.mean()
cov_daily = log_returns.cov()
mean_annual = mean_daily * TRADING_DAYS
cov_annual = cov_daily * TRADING_DAYS
vol_annual = np.sqrt(np.diag(cov_annual))

# Per-stock summary table
stock_metrics = pd.DataFrame({
    "Annualized Return": mean_annual,
    "Annualized Volatility": vol_annual,
    "Sharpe Ratio": (mean_annual - RISK_FREE) / vol_annual,
}).round(4)
stock_metrics["Total Return (5Y)"] = (prices.iloc[-1] / prices.iloc[0] - 1).round(4)
stock_metrics.to_csv(ROOT / "stock_metrics.csv")

# ---------- 2. Cumulative growth chart ----------
norm = prices / prices.iloc[0] * 100
fig, ax = plt.subplots(figsize=(11, 5.5))
for i, t in enumerate(tickers):
    ax.plot(norm.index, norm[t], color=CHART_COLORS[i % len(CHART_COLORS)],
            linewidth=1.6, label=t, alpha=0.9)
ax.set_title("Growth of $100 invested in each stock (Apr 2021 → Mar 2026)", loc="left", pad=15)
ax.set_ylabel("Value ($)")
ax.legend(loc="upper left", ncol=5, fontsize=9, bbox_to_anchor=(0, -0.10))
ax.grid(True, axis="y")
ax.axhline(100, color=BORDER, linewidth=0.8)
plt.tight_layout()
plt.savefig(CHARTS / "01_cumulative_growth.png", dpi=160, bbox_inches="tight", facecolor="white")
plt.close()

# ---------- 3. Correlation heatmap ----------
corr = log_returns.corr()
fig, ax = plt.subplots(figsize=(8.5, 7))
# Custom teal colormap
from matplotlib.colors import LinearSegmentedColormap
cmap = LinearSegmentedColormap.from_list("teal", ["#FFFFFF", "#BCE2E7", "#20808D", "#1B474D"])
im = ax.imshow(corr.values, cmap=cmap, vmin=0, vmax=1, aspect="auto")
ax.set_xticks(range(n)); ax.set_yticks(range(n))
ax.set_xticklabels(tickers, rotation=45, ha="right")
ax.set_yticklabels(tickers)
for i in range(n):
    for j in range(n):
        v = corr.values[i, j]
        color = "white" if v > 0.6 else TEXT
        ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=9, color=color)
ax.set_title("Correlation of daily returns (5Y)", loc="left", pad=12)
cbar = plt.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
cbar.outline.set_visible(False)
ax.tick_params(length=0)
plt.tight_layout()
plt.savefig(CHARTS / "02_correlation_heatmap.png", dpi=160, bbox_inches="tight", facecolor="white")
plt.close()

# ---------- 4. Risk vs return scatter ----------
fig, ax = plt.subplots(figsize=(9.5, 6.5))
ax.scatter(vol_annual, mean_annual, s=140, c=ACCENT, alpha=0.85, edgecolor="white", linewidth=2, zorder=3)
for i, t in enumerate(tickers):
    ax.annotate(t, (vol_annual[i], mean_annual.iloc[i]),
                xytext=(8, 6), textcoords="offset points", fontsize=10, color=TEXT, fontweight="bold")
ax.set_xlabel("Annualized volatility (risk)")
ax.set_ylabel("Annualized return")
ax.set_title("Risk vs return — individual stocks", loc="left", pad=12)
ax.xaxis.set_major_formatter(mtick.PercentFormatter(1.0))
ax.yaxis.set_major_formatter(mtick.PercentFormatter(1.0))
ax.grid(True)
plt.tight_layout()
plt.savefig(CHARTS / "03_risk_return_scatter.png", dpi=160, bbox_inches="tight", facecolor="white")
plt.close()

# ---------- 5. Monte Carlo simulation (random portfolios) ----------
np.random.seed(42)
N_SIMS = 20000

def portfolio_perf(weights, mean, cov, rf=RISK_FREE):
    ret = np.dot(weights, mean)
    vol = np.sqrt(weights @ cov @ weights)
    sharpe = (ret - rf) / vol
    return ret, vol, sharpe

results = np.zeros((3, N_SIMS))
weights_record = np.zeros((N_SIMS, n))
for i in range(N_SIMS):
    w = np.random.random(n)
    w /= w.sum()
    weights_record[i] = w
    ret, vol, sharpe = portfolio_perf(w, mean_annual, cov_annual)
    results[:, i] = [ret, vol, sharpe]

mc_df = pd.DataFrame({
    "return": results[0], "volatility": results[1], "sharpe": results[2]
})

# ---------- 6. MPT optimization ----------
def neg_sharpe(w, mean, cov, rf):
    return -portfolio_perf(w, mean, cov, rf)[2]

def port_vol(w, mean, cov):
    return portfolio_perf(w, mean, cov)[1]

def port_ret(w, mean, cov):
    return portfolio_perf(w, mean, cov)[0]

bounds = tuple((0, 1) for _ in range(n))
init = np.repeat(1/n, n)
sum_to_one = {"type": "eq", "fun": lambda w: np.sum(w) - 1}

# Max Sharpe portfolio
opt_max_sharpe = minimize(neg_sharpe, init, args=(mean_annual, cov_annual, RISK_FREE),
                          method="SLSQP", bounds=bounds, constraints=[sum_to_one])
w_max_sharpe = opt_max_sharpe.x

# Min variance portfolio
opt_min_var = minimize(port_vol, init, args=(mean_annual, cov_annual),
                       method="SLSQP", bounds=bounds, constraints=[sum_to_one])
w_min_var = opt_min_var.x

# Efficient frontier
target_returns = np.linspace(mean_annual.min(), mean_annual.max(), 60)
ef_vol = []
ef_weights = []
for tr in target_returns:
    cons = [sum_to_one, {"type": "eq", "fun": lambda w, tr=tr: port_ret(w, mean_annual, cov_annual) - tr}]
    res = minimize(port_vol, init, args=(mean_annual, cov_annual),
                   method="SLSQP", bounds=bounds, constraints=cons)
    if res.success:
        ef_vol.append(res.fun)
        ef_weights.append(res.x)
    else:
        ef_vol.append(np.nan)
        ef_weights.append(np.repeat(np.nan, n))
ef_vol = np.array(ef_vol)
mask = ~np.isnan(ef_vol)

# Equal-weight baseline
w_equal = np.repeat(1/n, n)

def perf_row(w, label):
    r, v, s = portfolio_perf(w, mean_annual, cov_annual)
    return {"Strategy": label, "Return": r, "Volatility": v, "Sharpe": s, **dict(zip(tickers, w))}

portfolios = pd.DataFrame([
    perf_row(w_equal, "Equal-Weight"),
    perf_row(w_min_var, "Min Variance"),
    perf_row(w_max_sharpe, "Max Sharpe (Tangency)"),
])
portfolios.to_csv(ROOT / "portfolios.csv", index=False)
print(portfolios[["Strategy", "Return", "Volatility", "Sharpe"]].round(4))

# ---------- 7. Efficient frontier chart ----------
fig, ax = plt.subplots(figsize=(10.5, 6.5))
sc = ax.scatter(mc_df.volatility, mc_df["return"], c=mc_df.sharpe,
                cmap="viridis", s=6, alpha=0.4)
ax.plot(ef_vol[mask], target_returns[mask], color=TEXT, linewidth=2.2,
        label="Efficient frontier", zorder=4)

# Plot key portfolios
mr, mv, _ = portfolio_perf(w_max_sharpe, mean_annual, cov_annual)
nr, nv, _ = portfolio_perf(w_min_var, mean_annual, cov_annual)
er, ev, _ = portfolio_perf(w_equal, mean_annual, cov_annual)

ax.scatter(mv, mr, c=RUST, s=300, marker="*", edgecolor="white", linewidth=2,
           label="Max Sharpe", zorder=5)
ax.scatter(nv, nr, c=GOLD, s=220, marker="P", edgecolor="white", linewidth=2,
           label="Min Variance", zorder=5)
ax.scatter(ev, er, c=MAUVE, s=180, marker="D", edgecolor="white", linewidth=2,
           label="Equal-Weight", zorder=5)

# Capital market line: from rf through tangency
x_line = np.linspace(0, max(mc_df.volatility) * 1.05, 50)
slope = (mr - RISK_FREE) / mv
y_line = RISK_FREE + slope * x_line
ax.plot(x_line, y_line, color=ACCENT_DK, linestyle="--", linewidth=1.4,
        label="Capital Market Line", alpha=0.8)

# Plot individual stocks
import matplotlib.patheffects as pe
ax.scatter(vol_annual, mean_annual, c="white", s=90, edgecolor=TEXT, linewidth=1.4, zorder=3)
for i, t in enumerate(tickers):
    ax.annotate(t, (vol_annual[i], mean_annual.iloc[i]),
                xytext=(7, 5), textcoords="offset points", fontsize=9.5, color=TEXT,
                fontweight="bold",
                path_effects=[pe.withStroke(linewidth=2.5, foreground="white")])

ax.set_xlabel("Annualized volatility (risk)")
ax.set_ylabel("Annualized return")
ax.set_title("Efficient frontier — 20,000 simulated portfolios + optimized strategies", loc="left", pad=12)
ax.xaxis.set_major_formatter(mtick.PercentFormatter(1.0))
ax.yaxis.set_major_formatter(mtick.PercentFormatter(1.0))
ax.grid(True)
ax.legend(loc="lower right")
cbar = plt.colorbar(sc, ax=ax, pad=0.02)
cbar.set_label("Sharpe ratio", color=MUTED)
cbar.outline.set_visible(False)
plt.tight_layout()
plt.savefig(CHARTS / "04_efficient_frontier.png", dpi=160, bbox_inches="tight", facecolor="white")
plt.close()

# ---------- 8. Allocation comparison (grouped bar) ----------
alloc_df = pd.DataFrame({
    "Equal-Weight": w_equal,
    "Min Variance": w_min_var,
    "Max Sharpe": w_max_sharpe,
}, index=tickers)

fig, ax = plt.subplots(figsize=(11, 5.5))
x = np.arange(n)
w_bar = 0.27
ax.bar(x - w_bar, alloc_df["Equal-Weight"], w_bar, color=MAUVE, label="Equal-Weight")
ax.bar(x, alloc_df["Min Variance"], w_bar, color=GOLD, label="Min Variance")
ax.bar(x + w_bar, alloc_df["Max Sharpe"], w_bar, color=RUST, label="Max Sharpe")
ax.set_xticks(x)
ax.set_xticklabels(tickers)
ax.yaxis.set_major_formatter(mtick.PercentFormatter(1.0))
ax.set_title("Optimal allocations by strategy", loc="left", pad=12)
ax.set_ylabel("Portfolio weight")
ax.grid(True, axis="y")
ax.legend(loc="upper right")
plt.tight_layout()
plt.savefig(CHARTS / "05_allocations.png", dpi=160, bbox_inches="tight", facecolor="white")
plt.close()

# ---------- 9. Backtest: cumulative returns of each strategy ----------
# Use daily simple returns and rebalance monthly to be realistic
def backtest_static(weights, daily_ret):
    """Daily portfolio return assuming continuous rebalance to fixed weights."""
    return (daily_ret * weights).sum(axis=1)

bt_eq = backtest_static(w_equal, daily_returns)
bt_mv = backtest_static(w_min_var, daily_returns)
bt_ms = backtest_static(w_max_sharpe, daily_returns)

cum = pd.DataFrame({
    "Equal-Weight": (1 + bt_eq).cumprod(),
    "Min Variance": (1 + bt_mv).cumprod(),
    "Max Sharpe": (1 + bt_ms).cumprod(),
})
cum.to_csv(ROOT / "backtest_cumulative.csv")

fig, ax = plt.subplots(figsize=(11, 5.5))
ax.plot(cum.index, cum["Equal-Weight"] * 100, color=MAUVE, linewidth=1.8, label="Equal-Weight")
ax.plot(cum.index, cum["Min Variance"] * 100, color=GOLD, linewidth=1.8, label="Min Variance")
ax.plot(cum.index, cum["Max Sharpe"] * 100, color=RUST, linewidth=2.2, label="Max Sharpe")
ax.axhline(100, color=BORDER, linewidth=0.8)
ax.set_title("Backtest: $100 invested in each strategy (Apr 2021 → Mar 2026)", loc="left", pad=12)
ax.set_ylabel("Portfolio value ($)")
ax.grid(True, axis="y")
ax.legend(loc="upper left")
plt.tight_layout()
plt.savefig(CHARTS / "06_backtest.png", dpi=160, bbox_inches="tight", facecolor="white")
plt.close()

# ---------- 10. Drawdown chart for max-sharpe ----------
def drawdown(series):
    peak = series.cummax()
    return (series - peak) / peak

dd = pd.DataFrame({s: drawdown(cum[s]) for s in cum.columns})
dd.to_csv(ROOT / "drawdowns.csv")

fig, ax = plt.subplots(figsize=(11, 4.5))
ax.fill_between(dd.index, dd["Max Sharpe"] * 100, 0, color=RUST, alpha=0.35, label="Max Sharpe")
ax.plot(dd.index, dd["Equal-Weight"] * 100, color=MAUVE, linewidth=1.4, label="Equal-Weight")
ax.plot(dd.index, dd["Min Variance"] * 100, color=GOLD, linewidth=1.4, label="Min Variance")
ax.set_title("Drawdowns over time — peak-to-trough losses", loc="left", pad=12)
ax.set_ylabel("Drawdown (%)")
ax.yaxis.set_major_formatter(mtick.PercentFormatter())
ax.grid(True, axis="y")
ax.legend(loc="lower right")
plt.tight_layout()
plt.savefig(CHARTS / "07_drawdowns.png", dpi=160, bbox_inches="tight", facecolor="white")
plt.close()

# ---------- 11. Summary metrics for backtest ----------
def summary(returns_series, label):
    ann_ret = (1 + returns_series).prod() ** (TRADING_DAYS / len(returns_series)) - 1
    ann_vol = returns_series.std() * np.sqrt(TRADING_DAYS)
    sharpe = (ann_ret - RISK_FREE) / ann_vol
    max_dd = drawdown((1 + returns_series).cumprod()).min()
    total_ret = (1 + returns_series).prod() - 1
    return {
        "Strategy": label,
        "Total Return": total_ret,
        "Annualized Return": ann_ret,
        "Annualized Volatility": ann_vol,
        "Sharpe Ratio": sharpe,
        "Max Drawdown": max_dd,
    }

backtest_summary = pd.DataFrame([
    summary(bt_eq, "Equal-Weight"),
    summary(bt_mv, "Min Variance"),
    summary(bt_ms, "Max Sharpe"),
])
backtest_summary.to_csv(ROOT / "backtest_summary.csv", index=False)
print("\n=== Backtest summary ===")
print(backtest_summary.round(4).to_string(index=False))

print("\nAll charts + CSVs written.")
