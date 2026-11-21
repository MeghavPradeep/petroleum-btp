"""Download the free series for the transmission study that can be fetched without a login or CAPTCHA.

Fetched automatically (accessed 2026-11-12):
  data/INR_USD.csv        Yahoo Finance INR=X, daily close (rupees per USD). FRED DEXINUS is the
                          preferred source but fredgraph.csv timed out from this machine.
  data/GSCPI.xlsx         NY Fed Global Supply Chain Pressure Index, monthly.
                          https://www.newyorkfed.org/research/policy/gscpi
  data/CPI_India_IMF.csv  IMF CPI database via DBnomics, India all-items CPI, monthly
                          (series IMF/CPI/M.IN.PCPI_IX; ends 2025-07 at access date).

Manual downloads (sites need a CAPTCHA or block scripted access); notebooks skip these sections
until the file exists:
  data/FBIL_tbill91.csv   FBIL T-bill benchmark history, 91-day tenor. Columns: date, yield
                          https://www.fbil.org.in/  (Benchmarks > Money Market > T-Bills)
  data/doca_retail/*.csv  Dept of Consumer Affairs daily retail prices, all-India average.
                          Columns: date, commodity, price   https://fcainfoweb.nic.in/
  data/CPI_india.csv      MOSPI CPI Combined: date, general, fuel_light, transport_comm
                          https://cpi.mospi.gov.in/
  data/WPI_fuel.csv       OEA WPI fuel & power group: date, wpi_fuel   https://eaindustry.nic.in/

Usage: .venv/bin/python scripts/download_transmission_data.py
"""
from pathlib import Path
import pandas as pd
import requests
import yfinance as yf

DATA = Path(__file__).resolve().parents[1] / 'data'

inr = yf.download('INR=X', start='2018-01-01', progress=False, auto_adjust=False)['Close'].iloc[:, 0]
inr.rename('INRUSD').rename_axis('date').to_csv(DATA / 'INR_USD.csv')
print('INR_USD.csv', inr.index.min().date(), '->', inr.index.max().date(), len(inr))

r = requests.get('https://www.newyorkfed.org/medialibrary/research/interactives/gscpi/downloads/gscpi_data.xlsx', timeout=60)
r.raise_for_status()
(DATA / 'GSCPI.xlsx').write_bytes(r.content)
print('GSCPI.xlsx', len(r.content), 'bytes')

j = requests.get('https://api.db.nomics.world/v22/series/IMF/CPI/M.IN.PCPI_IX?observations=1', timeout=60).json()
doc = j['series']['docs'][0]
cpi = pd.Series(pd.to_numeric(doc['value'], errors='coerce'), index=pd.to_datetime(doc['period']), name='cpi_all')
cpi.dropna().rename_axis('date').to_csv(DATA / 'CPI_India_IMF.csv')
print('CPI_India_IMF.csv', cpi.dropna().index.min().date(), '->', cpi.dropna().index.max().date())
