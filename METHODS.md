# Network method

## Source and graph

The app uses monthly UN Comtrade bilateral merchandise trade records for HS 2709, petroleum oils and oils obtained from bituminous minerals, crude. Countries are ISO3 nodes. An edge `i → j` represents crude petroleum reported as traded from exporter `i` to importer `j`; its weight is declared trade value in USD.

The graph is observed from bilateral trade reports. It is not a reconstruction from export and import margins. Zero-value pairs are omitted, and self-trade is rejected.

## Monthly mirror reconciliation

For every month and directed country pair, sum duplicate reporter rows within each flow. Orient exports from reporter to partner; orient imports from partner to reporter. Set the pair's monthly value to the larger of its exporter-reported export value and importer-reported mirror import value, treating a missing side as zero. Sum these reconciled monthly values over the requested period.

This provides one value per directed pair while avoiding double counting the two reports. Values are not converted to tonnes, and no separate re-export flow is added.

## Lookback window and coverage

The slider accepts 1–60 months. A value of 1 includes only the latest month available in the downloaded source. A value of `n` includes that latest month and the preceding `n-1` calendar months. Missing months contribute no rows. The API reports the actual start and end months, months that contain records, and reporter and country counts so incomplete recent coverage is visible.

The downloader requests five years of monthly HS 2709 bilateral reports from the UN Comtrade API. Reporting lags differ by country, and the latest month in the extract is not guaranteed to be complete. API access requires `COMTRADE_API_KEY`.
