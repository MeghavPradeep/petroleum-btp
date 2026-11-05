# Country petroleum trade network specification

## Product

Provide one observed country-to-country network from monthly UN Comtrade HS 2709 bilateral trade values. Use ISO3 country nodes and USD edge weights. Do not provide PortWatch or AIS port products or infer bilateral flows from national export/import totals.

## Data contract

The prepared source is `data/raw/comtrade_hs2709_monthly.csv` with `period,hs_code,reporterISO3,partnerISO3,flow,tradeValueUSD`. Periods use `YYYYMM`; HS code is 2709; flow is `export` or `import`; reporters and partners use ISO3. Values must be finite and nonnegative. Exclude self-trade. The downloader requests the latest 60 calendar months and requires an UN Comtrade API key.

## Window and aggregation

The API and slider accept `lookback_months` from 1 through 60, default 12. The end month is the greatest period in the local extract. The start month is the end month minus `lookback_months - 1` calendar months. For each month and oriented exporter/importer pair, sum duplicate rows by flow, take the larger of exporter exports and importer mirror imports, then sum reconciled monthly values across the window. Report the selected dates, observed months, reporter count, country count, and reconciliation rule.

## Interfaces and acceptance

- `GET /api/methods?product=country_hs2709` returns the observed Comtrade product's availability.
- `GET /api/network/comtrade_observed?lookback_months=N` returns country nodes, directed observed edges, USD totals, and period provenance.
- `GET /api/network/comtrade_observed/edges.csv?lookback_months=N` exports the same edge set with source snapshot and window metadata.
- The web UI has a 1–60 month lookback slider and reports actual dates and coverage. It displays up to 1,800 edges; CSV includes the complete graph.
- Remove the PortWatch and AIS product implementations, controls, docs, notebook, and local PortWatch CSVs.
- Tests cover window boundaries, duplicate aggregation, mirror reconciliation, observed edge direction, invalid data, cache separation by lookback, and CSV provenance.

## Assumptions

The latest month present in the downloaded file anchors the window, even when country reporting is incomplete. One-month lookback means the latest available month only. No additional HS chapters or physical quantity units are included.
