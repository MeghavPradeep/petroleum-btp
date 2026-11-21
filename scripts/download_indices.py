"""Download daily NIFTY 50, SENSEX and S&P 500 index levels from Yahoo Finance.

Saves one CSV per index to data/ (Date index, Open/High/Low/Close/Adj Close/Volume).

Usage: python scripts/download_indices.py
"""
from pathlib import Path

import yfinance as yf

TICKERS = {'^NSEI': 'NIFTY50', '^BSESN': 'SENSEX', '^GSPC': 'SP500'}
DATA = Path(__file__).resolve().parents[1] / 'data'

for ticker, name in TICKERS.items():
    df = yf.download(ticker, period='max', interval='1d', auto_adjust=False, progress=False)
    if df.empty:
        raise SystemExit(f'No data returned for {ticker}')
    df.columns = df.columns.get_level_values(0)  # drop the ticker level yfinance adds
    out = DATA / f'{name}.csv'
    df.to_csv(out)
    print(f'{ticker}: {len(df)} rows, {df.index.min().date()} -> {df.index.max().date()} -> {out}')
