"""
Stock Portfolio Optimizer — Streamlit App
Interactive Modern Portfolio Theory dashboard.
Author: Janki Patel
"""
from __future__ import annotations

from datetime import date, timedelta
from io import BytesIO

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf
from scipy.optimize import minimize

# -------------------- Page config --------------------
st.set_page_config(
    page_title="Stock Portfolio Optimizer",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------- Theme + CSS --------------------
ACCENT = "#20808D"
ACCENT_DK = "#1B474D"
RUST = "#A84B2F"
GOLD = "#FFC553"
MAUVE = "#944454"
TEXT = "#28251D"
MUTED = "#7A7974"
BORDER = "#D4D1CA"

CHART_COLORS = ["#20808D", "#A84B2F", "#1B474D", "#BCE2E7", "#944454",
                "#FFC553", "#848456", "#6E522B", "#006494", "#7A39BB"]

st.markdown(
    f"""
    <style>
    .stApp {{ background-color: #F7F6F2; }}
    .block-container {{ padding-top: 2rem; padding-bottom: 3rem; max-width: 1280px; }}
    h1, h2, h3 {{ color: {TEXT}; font-weight: 700; }}
    .hero-title {{ font-size: 2.4rem; font-weight: 700; color: {TEXT}; margin-bottom: 0.2rem; line-height: 1.15; }}
    .hero-sub {{ color: {MUTED}; font-size: 1.05rem; margin-bottom: 1.5rem; }}
    .kpi-card {{
        background: white; border: 1px solid {BORDER}; border-radius: 10px;
        padding: 1rem 1.2rem; height: 100%;
    }}
    .kpi-label {{ color: {MUTED}; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.05em; margin: 0; }}
    .kpi-value {{ color: {ACCENT_DK}; font-size: 1.85rem; font-weight: 700; margin: 0.2rem 0 0 0; line-height: 1.1; }}
    .kpi-foot {{ color: {MUTED}; font-size: 0.8rem; margin-top: 0.25rem; }}
    .footer-note {{ color: {MUTED}; font-size: 0.85rem; border-top: 1px solid {BORDER}; padding-top: 1rem; margin-top: 2rem; }}
    .stTabs [data-baseweb="tab-list"] {{ gap: 0.5rem; }}
    .stTabs [data-baseweb="tab"] {{
        background: white; border: 1px solid {BORDER}; border-radius: 6px;
        padding: 0.5rem 1rem;
    }}
    .stTabs [aria-selected="true"] {{ background: {ACCENT_DK} !important; color: white !important; }}
    div[data-testid="stMetric"] {{
        background: white; border: 1px solid {BORDER}; border-radius: 10px; padding: 1rem;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# -------------------- Header --------------------
st.markdown('<div class="hero-title">📈 Stock Portfolio Optimizer</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-sub">Interactive Modern Portfolio Theory: pick stocks, set dates, '
    'optimize for risk-adjusted return, and backtest the results — all live.</div>',
    unsafe_allow_html=True,
)

# -------------------- Sidebar controls --------------------
DEFAULT_TICKERS = ["AAPL", "MSFT", "GOOGL", "AMZN", "JPM", "JNJ", "XOM", "WMT", "V", "NVDA"]
POPULAR_TICKERS = sorted(set(DEFAULT_TICKERS + [
    "META", "TSLA", "BRK-B", "UNH", "PG", "MA", "HD", "BAC", "PFE", "KO",
    "PEP", "DIS", "NFLX", "INTC", "AMD", "CRM", "ADBE", "ORCL", "COST", "MCD",
    "CVX", "WFC", "GS", "MS", "T", "VZ", "NKE", "BA", "GE", "F",
]))

with st.sidebar:
    st.header("⚙️ Configure")

    st.subheader("1. Stock universe")
    tickers = st.multiselect(
        "Pick 3–15 tickers",
        options=POPULAR_TICKERS,
        default=DEFAULT_TICKERS,
        help="Defaults to a diversified 10-stock universe across sectors.",
    )

    custom = st.text_input(
        "Add custom tickers (comma-separated)",
        placeholder="e.g. SPY, QQQ, GLD",
        help="Add any Yahoo Finance ticker symbol",
    )
    if custom:
        extra = [t.strip().upper() for t in custom.split(",") if t.strip()]
        tickers = sorted(set(tickers + extra))

    st.subheader("2. Date range")
    today = date.today()
    default_end = today
    default_start = today - timedelta(days=365 * 5)
    col1, col2 = st.columns(2)
    start_date = col1.date_input("Start", value=default_start, max_value=today - timedelta(days=180))
    end_date = col2.date_input("End", value=default_end, min_value=start_date + timedelta(days=180), max_value=today)

    st.subheader("3. Optimization settings")
    risk_free = st.slider(
        "Risk-free rate (annual)",
        min_value=0.0, max_value=0.10, value=0.045, step=0.005,
        format="%.3f",
        help="Used to compute Sharpe ratio. ~4.5% is recent US 3-mo T-bill.",
    )
    n_sims = st.select_slider(
        "Monte Carlo simulations",
        options=[1_000, 5_000, 10_000, 20_000, 50_000],
        value=10_000,
    )
    weight_cap = st.slider(
        "Max weight per stock",
        min_value=0.10, max_value=1.0, value=1.0, step=0.05,
        format="%.2f",
        help="Cap any single stock's weight. 1.0 = no cap.",
    )

    st.divider()
    run = st.button("🚀 Run optimization", type="primary", use_container_width=True)

    st.markdown(
        f'<div style="color:{MUTED};font-size:0.8rem;margin-top:1rem;">'
        "Built with Streamlit · Modern Portfolio Theory · "
        '<a href="https://github.com/Jankipat/stock-portfolio-optimization" '
        f'style="color:{ACCENT};">View source</a></div>',
        unsafe_allow_html=True,
    )

# -------------------- Validation --------------------
if len(tickers) < 3:
    st.warning("⚠️ Please select at least 3 tickers in the sidebar.")
    st.stop()
if len(tickers) > 15:
    st.warning("⚠️ Please limit to 15 tickers for reasonable performance.")
    st.stop()

if weight_cap * len(tickers) < 1.0:
    st.error(
        f"❌ Weight cap of {weight_cap:.0%} × {len(tickers)} stocks = "
        f"{weight_cap * len(tickers):.0%} which is less than 100%. "
        "Either raise the cap or add more stocks."
    )
    st.stop()

# -------------------- Data loading --------------------
@st.cache_data(ttl=3600, show_spinner=False)
def load_prices(tickers: tuple[str, ...], start: str, end: str) -> tuple[pd.DataFrame, list[str]]:
    """Returns (prices_df, failed_tickers). Cached for 1 hour."""
    data = yf.download(list(tickers), start=start, end=end, auto_adjust=True, progress=False, threads=True)
    if data is None or data.empty:
        return pd.DataFrame(), list(tickers)

    if isinstance(data.columns, pd.MultiIndex):
        prices = data["Close"]
    else:
        prices = data[["Close"]].rename(columns={"Close": tickers[0]})

    prices = prices.ffill().dropna(how="all")
    failed = [t for t in tickers if t not in prices.columns or prices[t].isna().all()]
    prices = prices.drop(columns=failed, errors="ignore").dropna()
    return prices, failed


# -------------------- Optimization helpers --------------------
TRADING_DAYS = 252


def portfolio_perf(w: np.ndarray, mean: np.ndarray, cov: np.ndarray, rf: float):
    ret = float(w @ mean)
    vol = float(np.sqrt(w @ cov @ w))
    sharpe = (ret - rf) / vol if vol > 0 else 0.0
    return ret, vol, sharpe


def optimize(mean: np.ndarray, cov: np.ndarray, rf: float, cap: float):
    n = len(mean)
    bounds = tuple((0, cap) for _ in range(n))
    init = np.repeat(1 / n, n)
    sum_to_one = {"type": "eq", "fun": lambda w: w.sum() - 1}

    def neg_sharpe(w):
        return -portfolio_perf(w, mean, cov, rf)[2]

    def port_vol(w):
        return portfolio_perf(w, mean, cov, rf)[1]

    res_ms = minimize(neg_sharpe, init, method="SLSQP", bounds=bounds, constraints=[sum_to_one])
    res_mv = minimize(port_vol, init, method="SLSQP", bounds=bounds, constraints=[sum_to_one])
    return res_ms.x, res_mv.x


def efficient_frontier(mean: np.ndarray, cov: np.ndarray, rf: float, cap: float, points: int = 40):
    n = len(mean)
    bounds = tuple((0, cap) for _ in range(n))
    init = np.repeat(1 / n, n)
    sum_to_one = {"type": "eq", "fun": lambda w: w.sum() - 1}
    targets = np.linspace(mean.min(), mean.max(), points)
    vols, rets = [], []
    for tr in targets:
        cons = [sum_to_one, {"type": "eq", "fun": lambda w, tr=tr: w @ mean - tr}]
        res = minimize(
            lambda w: portfolio_perf(w, mean, cov, rf)[1],
            init, method="SLSQP", bounds=bounds, constraints=cons,
        )
        if res.success:
            vols.append(res.fun)
            rets.append(tr)
    return np.array(vols), np.array(rets)


def drawdown(series: pd.Series) -> pd.Series:
    return (series - series.cummax()) / series.cummax()


# -------------------- Main run --------------------
if not run and "results" not in st.session_state:
    st.info("👈 Configure your portfolio in the sidebar and click **Run optimization** to begin.")
    st.markdown("### What this app does")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"#### 🎲 Monte Carlo")
        st.markdown("Simulates thousands of random portfolios to map the risk-return cloud.")
    with c2:
        st.markdown(f"#### ⚖️ MPT optimization")
        st.markdown("Solves for the **Min Variance** and **Max Sharpe** portfolios using SLSQP.")
    with c3:
        st.markdown(f"#### 📉 Backtest")
        st.markdown("Applies your weights to actual returns, including drawdowns and Sharpe.")
    st.stop()

if run:
    with st.spinner(f"Downloading prices for {len(tickers)} tickers..."):
        prices, failed = load_prices(tuple(sorted(tickers)), str(start_date), str(end_date))

    if prices.empty or len(prices.columns) < 2:
        st.error("❌ Could not load enough data. Try different tickers or a wider date range.")
        st.stop()

    if failed:
        st.warning(f"⚠️ Skipped tickers with no data: {', '.join(failed)}")

    valid_tickers = list(prices.columns)
    n_assets = len(valid_tickers)

    # Compute statistics
    log_ret = np.log(prices / prices.shift(1)).dropna()
    daily_ret = prices.pct_change().dropna()
    mean_annual = (log_ret.mean() * TRADING_DAYS).values
    cov_annual = (log_ret.cov() * TRADING_DAYS).values
    vol_annual = np.sqrt(np.diag(cov_annual))

    # Monte Carlo
    rng = np.random.default_rng(42)
    with st.spinner(f"Running {n_sims:,} Monte Carlo simulations..."):
        weights_mc = rng.random((n_sims, n_assets))
        weights_mc = weights_mc / weights_mc.sum(axis=1, keepdims=True)
        mc_ret = weights_mc @ mean_annual
        mc_vol = np.sqrt(np.einsum("ij,jk,ik->i", weights_mc, cov_annual, weights_mc))
        mc_sharpe = (mc_ret - risk_free) / mc_vol

    # Optimization
    with st.spinner("Optimizing portfolios..."):
        w_max_sharpe, w_min_var = optimize(mean_annual, cov_annual, risk_free, weight_cap)
        w_equal = np.repeat(1 / n_assets, n_assets)
        ef_vols, ef_rets = efficient_frontier(mean_annual, cov_annual, risk_free, weight_cap)

    # Backtest
    bt = pd.DataFrame({
        "Equal-Weight": (1 + (daily_ret.values * w_equal).sum(axis=1)).cumprod(),
        "Min Variance": (1 + (daily_ret.values * w_min_var).sum(axis=1)).cumprod(),
        "Max Sharpe":   (1 + (daily_ret.values * w_max_sharpe).sum(axis=1)).cumprod(),
    }, index=daily_ret.index)

    st.session_state["results"] = dict(
        prices=prices, daily_ret=daily_ret, valid_tickers=valid_tickers,
        mean_annual=mean_annual, vol_annual=vol_annual, cov_annual=cov_annual,
        mc_ret=mc_ret, mc_vol=mc_vol, mc_sharpe=mc_sharpe,
        w_max_sharpe=w_max_sharpe, w_min_var=w_min_var, w_equal=w_equal,
        ef_vols=ef_vols, ef_rets=ef_rets, bt=bt,
        risk_free=risk_free, n_sims=n_sims,
    )

# -------------------- Render results --------------------
R = st.session_state["results"]
prices = R["prices"]
valid_tickers = R["valid_tickers"]
n_assets = len(valid_tickers)
mean_annual = R["mean_annual"]
vol_annual = R["vol_annual"]
cov_annual = R["cov_annual"]
risk_free = R["risk_free"]
w_max_sharpe = R["w_max_sharpe"]
w_min_var = R["w_min_var"]
w_equal = R["w_equal"]
bt = R["bt"]

# KPI row — compute backtest stats
def bt_summary(returns, label):
    ann_ret = (1 + returns).prod() ** (TRADING_DAYS / len(returns)) - 1
    ann_vol = returns.std() * np.sqrt(TRADING_DAYS)
    sharpe = (ann_ret - risk_free) / ann_vol if ann_vol > 0 else 0
    cum = (1 + returns).cumprod()
    max_dd = drawdown(cum).min()
    total = cum.iloc[-1] - 1
    return {"Strategy": label, "Total Return": total, "Annualized Return": ann_ret,
            "Annualized Volatility": ann_vol, "Sharpe": sharpe, "Max Drawdown": max_dd}

daily_ret = R["daily_ret"]
bt_eq = (daily_ret.values * w_equal).sum(axis=1)
bt_mv = (daily_ret.values * w_min_var).sum(axis=1)
bt_ms = (daily_ret.values * w_max_sharpe).sum(axis=1)
summaries = pd.DataFrame([
    bt_summary(pd.Series(bt_eq, index=daily_ret.index), "Equal-Weight"),
    bt_summary(pd.Series(bt_mv, index=daily_ret.index), "Min Variance"),
    bt_summary(pd.Series(bt_ms, index=daily_ret.index), "Max Sharpe"),
])
ms_row = summaries[summaries["Strategy"] == "Max Sharpe"].iloc[0]
mv_row = summaries[summaries["Strategy"] == "Min Variance"].iloc[0]
eq_row = summaries[summaries["Strategy"] == "Equal-Weight"].iloc[0]

st.subheader("📊 Backtest summary")
k1, k2, k3, k4 = st.columns(4)
def kpi(col, label, value, foot, color=ACCENT_DK):
    with col:
        st.markdown(
            f'<div class="kpi-card">'
            f'<p class="kpi-label">{label}</p>'
            f'<p class="kpi-value" style="color:{color}">{value}</p>'
            f'<p class="kpi-foot">{foot}</p>'
            f'</div>',
            unsafe_allow_html=True,
        )

kpi(k1, "Max Sharpe — total return", f"{ms_row['Total Return']:.0%}",
    f"vs {eq_row['Total Return']:.0%} equal-weight", RUST)
kpi(k2, "Max Sharpe — Sharpe ratio", f"{ms_row['Sharpe']:.2f}",
    f"vs {eq_row['Sharpe']:.2f} baseline", ACCENT_DK)
kpi(k3, "Min Variance — max drawdown", f"{mv_row['Max Drawdown']:.1%}",
    f"vs {eq_row['Max Drawdown']:.1%} baseline", "#A86A00")
kpi(k4, "Stocks · Days · Sims", f"{n_assets} · {len(daily_ret)}",
    f"{R['n_sims']:,} simulations", ACCENT)

st.markdown("")

# -------------------- Tabs --------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🌌 Efficient frontier",
    "🥧 Allocations",
    "📈 Backtest",
    "🔗 Correlation",
    "📋 Data",
])

# -------- Tab 1: Efficient frontier --------
with tab1:
    fig = go.Figure()

    # Monte Carlo cloud
    fig.add_trace(go.Scattergl(
        x=R["mc_vol"], y=R["mc_ret"],
        mode="markers",
        marker=dict(size=4, color=R["mc_sharpe"], colorscale="Viridis",
                    showscale=True, colorbar=dict(title="Sharpe", thickness=12),
                    opacity=0.45),
        name="Random portfolios", hovertemplate="Vol: %{x:.1%}<br>Return: %{y:.1%}<extra></extra>",
    ))

    # Efficient frontier
    fig.add_trace(go.Scatter(
        x=R["ef_vols"], y=R["ef_rets"], mode="lines",
        line=dict(color=TEXT, width=3), name="Efficient frontier",
    ))

    # Individual stocks
    fig.add_trace(go.Scatter(
        x=vol_annual, y=mean_annual, mode="markers+text",
        marker=dict(size=12, color="white", line=dict(color=TEXT, width=2)),
        text=valid_tickers, textposition="top right",
        textfont=dict(size=11, color=TEXT, family="Arial Black"),
        name="Stocks", hovertemplate="<b>%{text}</b><br>Vol: %{x:.1%}<br>Return: %{y:.1%}<extra></extra>",
    ))

    # Optimal portfolios
    ms_ret, ms_vol, _ = portfolio_perf(w_max_sharpe, mean_annual, cov_annual, risk_free)
    mv_ret, mv_vol, _ = portfolio_perf(w_min_var, mean_annual, cov_annual, risk_free)
    eq_ret, eq_vol, _ = portfolio_perf(w_equal, mean_annual, cov_annual, risk_free)

    fig.add_trace(go.Scatter(x=[ms_vol], y=[ms_ret], mode="markers",
        marker=dict(size=22, color=RUST, symbol="star", line=dict(color="white", width=2)),
        name="Max Sharpe", hovertemplate="<b>Max Sharpe</b><br>Vol: %{x:.1%}<br>Return: %{y:.1%}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[mv_vol], y=[mv_ret], mode="markers",
        marker=dict(size=18, color=GOLD, symbol="cross", line=dict(color="white", width=2)),
        name="Min Variance", hovertemplate="<b>Min Variance</b><br>Vol: %{x:.1%}<br>Return: %{y:.1%}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[eq_vol], y=[eq_ret], mode="markers",
        marker=dict(size=16, color=MAUVE, symbol="diamond", line=dict(color="white", width=2)),
        name="Equal-Weight", hovertemplate="<b>Equal-Weight</b><br>Vol: %{x:.1%}<br>Return: %{y:.1%}<extra></extra>"))

    # Capital Market Line
    if ms_vol > 0:
        x_cml = np.linspace(0, R["mc_vol"].max() * 1.05, 50)
        slope = (ms_ret - risk_free) / ms_vol
        y_cml = risk_free + slope * x_cml
        fig.add_trace(go.Scatter(x=x_cml, y=y_cml, mode="lines",
            line=dict(color=ACCENT_DK, width=1.5, dash="dash"),
            name="Capital Market Line",
            hovertemplate="Vol: %{x:.1%}<br>Return: %{y:.1%}<extra></extra>"))

    fig.update_layout(
        height=600, hovermode="closest",
        xaxis=dict(title="Annualized volatility (risk)", tickformat=".0%", gridcolor=BORDER),
        yaxis=dict(title="Annualized return", tickformat=".0%", gridcolor=BORDER),
        plot_bgcolor="white", paper_bgcolor="white",
        legend=dict(bgcolor="rgba(255,255,255,0.9)", bordercolor=BORDER, borderwidth=1),
        margin=dict(l=10, r=10, t=10, b=10),
    )
    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Each dot is one of {n:,} random portfolios. The black line is the **efficient frontier** — "
        "the best return achievable for each risk level. The dashed line is the **Capital Market Line**, "
        "drawn from the risk-free rate through the Max Sharpe (tangency) portfolio.".format(n=R["n_sims"])
    )

# -------- Tab 2: Allocations --------
with tab2:
    alloc = pd.DataFrame({
        "Ticker": valid_tickers,
        "Equal-Weight": w_equal,
        "Min Variance": w_min_var,
        "Max Sharpe": w_max_sharpe,
    })

    col1, col2 = st.columns([2, 1])

    with col1:
        alloc_long = alloc.melt(id_vars="Ticker", var_name="Strategy", value_name="Weight")
        fig = px.bar(
            alloc_long, x="Ticker", y="Weight", color="Strategy", barmode="group",
            color_discrete_map={"Equal-Weight": MAUVE, "Min Variance": GOLD, "Max Sharpe": RUST},
        )
        fig.update_layout(
            height=450, plot_bgcolor="white", paper_bgcolor="white",
            yaxis=dict(tickformat=".0%", gridcolor=BORDER, title="Weight"),
            xaxis=dict(title=None, gridcolor=BORDER),
            legend=dict(orientation="h", y=-0.15),
            margin=dict(l=10, r=10, t=20, b=10),
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("##### Max Sharpe holdings")
        ms_alloc = pd.DataFrame({"Ticker": valid_tickers, "Weight": w_max_sharpe})
        ms_alloc = ms_alloc[ms_alloc["Weight"] > 0.001].sort_values("Weight", ascending=False)
        fig = px.pie(ms_alloc, values="Weight", names="Ticker",
                     color_discrete_sequence=CHART_COLORS, hole=0.4)
        fig.update_traces(textposition="outside", textinfo="label+percent")
        fig.update_layout(height=450, showlegend=False,
                          margin=dict(l=10, r=10, t=10, b=10),
                          paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("##### Detailed allocations")
    display = alloc.copy()
    for c in ["Equal-Weight", "Min Variance", "Max Sharpe"]:
        display[c] = display[c].apply(lambda x: f"{x:.2%}")
    st.dataframe(display, use_container_width=True, hide_index=True)

# -------- Tab 3: Backtest --------
with tab3:
    bt100 = bt * 100  # $100 base

    fig = go.Figure()
    for strategy, color in [("Equal-Weight", MAUVE), ("Min Variance", GOLD), ("Max Sharpe", RUST)]:
        fig.add_trace(go.Scatter(
            x=bt100.index, y=bt100[strategy], mode="lines",
            name=strategy, line=dict(color=color, width=2.2),
            hovertemplate=f"<b>{strategy}</b><br>%{{x|%b %Y}}<br>$%{{y:.0f}}<extra></extra>",
        ))
    fig.add_hline(y=100, line=dict(color=BORDER, width=1, dash="dot"))
    fig.update_layout(
        height=420, plot_bgcolor="white", paper_bgcolor="white",
        title=dict(text="Growth of $100 invested in each strategy", x=0, font=dict(size=16)),
        yaxis=dict(title="Portfolio value ($)", gridcolor=BORDER),
        xaxis=dict(title=None, gridcolor=BORDER),
        legend=dict(orientation="h", y=-0.15),
        margin=dict(l=10, r=10, t=50, b=10),
    )
    st.plotly_chart(fig, use_container_width=True)

    # Drawdowns
    dd = pd.DataFrame({c: drawdown(bt[c]) for c in bt.columns})
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dd.index, y=dd["Max Sharpe"] * 100, mode="lines",
        name="Max Sharpe", line=dict(color=RUST, width=1.5),
        fill="tozeroy", fillcolor="rgba(168,75,47,0.20)",
    ))
    fig.add_trace(go.Scatter(
        x=dd.index, y=dd["Equal-Weight"] * 100, mode="lines",
        name="Equal-Weight", line=dict(color=MAUVE, width=1.5),
    ))
    fig.add_trace(go.Scatter(
        x=dd.index, y=dd["Min Variance"] * 100, mode="lines",
        name="Min Variance", line=dict(color=GOLD, width=1.5),
    ))
    fig.update_layout(
        height=320, plot_bgcolor="white", paper_bgcolor="white",
        title=dict(text="Drawdowns — peak-to-trough losses", x=0, font=dict(size=16)),
        yaxis=dict(title="Drawdown (%)", gridcolor=BORDER, ticksuffix="%"),
        xaxis=dict(title=None, gridcolor=BORDER),
        legend=dict(orientation="h", y=-0.20),
        margin=dict(l=10, r=10, t=50, b=10),
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("##### Performance metrics")
    fmt = summaries.copy()
    fmt["Total Return"] = fmt["Total Return"].apply(lambda x: f"{x:.1%}")
    fmt["Annualized Return"] = fmt["Annualized Return"].apply(lambda x: f"{x:.1%}")
    fmt["Annualized Volatility"] = fmt["Annualized Volatility"].apply(lambda x: f"{x:.1%}")
    fmt["Sharpe"] = fmt["Sharpe"].apply(lambda x: f"{x:.2f}")
    fmt["Max Drawdown"] = fmt["Max Drawdown"].apply(lambda x: f"{x:.1%}")
    st.dataframe(fmt, use_container_width=True, hide_index=True)

# -------- Tab 4: Correlation --------
with tab4:
    log_ret = np.log(prices / prices.shift(1)).dropna()
    corr = log_ret.corr()
    fig = px.imshow(
        corr, text_auto=".2f", aspect="auto",
        color_continuous_scale=["#FFFFFF", "#BCE2E7", "#20808D", "#1B474D"],
        zmin=-0.2, zmax=1,
    )
    fig.update_layout(
        height=600, paper_bgcolor="white",
        title=dict(text="Daily-return correlation matrix", x=0, font=dict(size=16)),
        margin=dict(l=10, r=10, t=50, b=10),
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption(
        "Diversification benefits come from **low correlations**. Stocks with lower correlations "
        "to the rest of the universe tend to earn larger weights in the optimized portfolios."
    )

# -------- Tab 5: Data --------
with tab5:
    st.markdown("##### Per-stock metrics")
    stock_df = pd.DataFrame({
        "Ticker": valid_tickers,
        "Annualized Return": mean_annual,
        "Annualized Volatility": vol_annual,
        "Sharpe": (mean_annual - risk_free) / vol_annual,
        "5Y Total Return": (prices.iloc[-1] / prices.iloc[0] - 1).values,
    }).sort_values("Sharpe", ascending=False)

    display = stock_df.copy()
    for col in ["Annualized Return", "Annualized Volatility", "5Y Total Return"]:
        display[col] = display[col].apply(lambda x: f"{x:.1%}")
    display["Sharpe"] = display["Sharpe"].apply(lambda x: f"{x:.2f}")
    st.dataframe(display, use_container_width=True, hide_index=True)

    st.markdown("##### Download results")
    col1, col2, col3 = st.columns(3)

    csv_alloc = pd.DataFrame({
        "Ticker": valid_tickers,
        "Equal-Weight": w_equal, "Min Variance": w_min_var, "Max Sharpe": w_max_sharpe,
    }).to_csv(index=False)
    col1.download_button("📥 Allocations CSV", csv_alloc, "allocations.csv", "text/csv", use_container_width=True)

    csv_bt = bt.to_csv()
    col2.download_button("📥 Backtest CSV", csv_bt, "backtest.csv", "text/csv", use_container_width=True)

    csv_prices = prices.to_csv()
    col3.download_button("📥 Prices CSV", csv_prices, "prices.csv", "text/csv", use_container_width=True)

# -------------------- Footer --------------------
st.markdown(
    f'<div class="footer-note">'
    f"<b>Disclaimer:</b> This tool is for educational purposes only. Past performance does not predict future results. "
    f"Mean-variance optimization is sensitive to its inputs; consider shrinkage estimators and walk-forward validation "
    f"before applying to real capital. "
    f'<br>Built by <a href="https://github.com/Jankipat" style="color:{ACCENT};">Janki Patel</a> · '
    f'<a href="https://github.com/Jankipat/stock-portfolio-optimization" style="color:{ACCENT};">View source on GitHub</a>'
    f"</div>",
    unsafe_allow_html=True,
)
