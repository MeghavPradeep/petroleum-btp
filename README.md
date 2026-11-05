# Crude petroleum trade network

This app displays an observed country-to-country network of monthly crude petroleum trade (UN Comtrade HS 2709). Edge weights are reported trade values in USD. Exporter-reported exports and importer-reported mirror imports are reconciled for each month and directed country pair by taking the larger value; monthly values are then summed over the selected window.

## Data

Download the latest 60 months of bilateral HS 2709 data from UN Comtrade:

```sh
COMTRADE_API_KEY=your_key .venv/bin/python scripts/download_comtrade.py
```

The script writes `data/raw/comtrade_hs2709_monthly.csv`. Obtain a free API key through the [UN Comtrade API](https://uncomtrade.org/docs/un-comtrade-api/). The source CSV is not included because it requires an API key and has not been downloaded in this workspace. The latest month can differ by reporter; the UI reports the months with data and reporter coverage.

## Run

```sh
.venv/bin/python run_server.py
```

Open http://127.0.0.1:8000/. The lookback slider selects 1–60 months ending at the latest month in the local extract. The graph uses reported bilateral flows directly; it does not infer links from national totals. CSV downloads use the same selected window and include source provenance.

## API

- `GET /api/methods?product=country_hs2709`
- `GET /api/network/comtrade_observed?lookback_months=12`
- `GET /api/network/comtrade_observed/edges.csv?lookback_months=12`

The network response metadata includes actual start and end months, months with data, reporter and country counts, weight units, and the reconciliation rule. The browser displays up to 1,800 highest-value edges; CSV includes all edges.

Run checks with `.venv/bin/python -m unittest discover -s tests -v`.
