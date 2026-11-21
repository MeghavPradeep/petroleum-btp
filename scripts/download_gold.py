"""Download daily gold prices from Yahoo Finance.

Yahoo has no spot XAUUSD (XAUUSD=X / XAU=X return 404), so this uses GC=F:
the continuous front-month COMEX gold future, in USD per troy ounce.

Usage: python scripts/download_gold.py
"""
from pathlib import Path

import yfinance as yf

TICKER = 'GC=F'
OUT = Path(__file__).resolve().parents[1] / 'data' / 'gold_GC_F.csv'

df = yf.download(TICKER, period='max', interval='1d', auto_adjust=False, progress=False)
if df.empty:
    raise SystemExit(f'No data returned for {TICKER}')
df.columns = df.columns.get_level_values(0)  # drop the ticker level yfinance adds
df.to_csv(OUT)
print(f'{TICKER}: {len(df)} rows, {df.index.min().date()} -> {df.index.max().date()} -> {OUT}')
