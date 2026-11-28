# Transmission study notebooks

Run in order; each notebook reads the previous ones' outputs from `data/transmission/`.

| # | Notebook | What it does |
|---|---|---|
| 01 | `01_data_cleaning.ipynb` | Loads prices and macro series, removes vendor bad ticks, tests price seasonality (adjusts INR only, where significant), aligns the oil and NSE calendars |
| 02 | `02_shipping_disruption_and_events.ipynb` | PortWatch seasonality tests and adjustment, disruption index D, rerouting proxy R, India arrivals, container break detection |
| 03 | `03_part_a_paper_battery.ipynb` | Arora et al. (2024) battery: descriptives, ADF/PP/KPSS and Zivot–Andrews, diagnostics, lag selection, Johansen, Granger and Toda–Yamamoto |
| 05 | `05_breaks_and_regimes.ipynb` | Spread level shifts and volatility, CUSUM spread regimes |

The notebooks' saved outputs come from an earlier specification (an older event list and a
rupee-priced oil series). The report's event, causality and inflation results come from the scripts
in `scripts/`. The report uses notebook 02's measures, notebook 03's whole-sample results and
notebook 05's spread breaks.

Shared code lives in `econ/` (`detect.py` break detection and seasonality, `stat.py` tests,
`viz.py` chart style); its checks are in `tests/test_econ.py`.
