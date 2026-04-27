"""Fetch 5 years of historical price data for a diversified set of US stocks."""
import yfinance as yf
import pandas as pd
from pathlib import Path

# 10 diversified US large-cap stocks across sectors
TICKERS = {
    "AAPL": "Apple (Tech)",
    "MSFT": "Microsoft (Tech)",
    "GOOGL": "Alphabet (Tech)",
    "AMZN": "Amazon (Consumer)",
    "JPM": "JPMorgan (Finance)",
    "JNJ": "Johnson & Johnson (Healthcare)",
    "XOM": "ExxonMobil (Energy)",
    "WMT": "Walmart (Consumer)",
    "V": "Visa (Finance)",
    "NVDA": "NVIDIA (Tech)",
}

OUT_DIR = Path(__file__).parent
START = "2021-04-01"
END = "2026-04-01"

print(f"Downloading {len(TICKERS)} tickers from {START} to {END}...")
data = yf.download(
    list(TICKERS.keys()),
    start=START,
    end=END,
    auto_adjust=True,
    progress=False,
)

# auto_adjust=True returns a column index; pick "Close" (adjusted)
prices = data["Close"]
prices = prices.dropna(how="all").ffill().dropna()
prices.to_csv(OUT_DIR / "prices.csv")
print(f"Saved {len(prices)} rows × {len(prices.columns)} tickers to prices.csv")
print(prices.tail(3).round(2))
print(f"\nDate range: {prices.index.min().date()} → {prices.index.max().date()}")
