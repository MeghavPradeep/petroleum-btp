# Transmission study notebooks

Run in order; each notebook reads the previous ones' outputs from `data/transmission/`.

| # | Notebook | What it does |
|---|---|---|
| 01 | `01_data_cleaning.ipynb` | Loads prices and macro series, removes vendor bad ticks, tests price seasonality (adjusts INR only, where significant), aligns the oil and NSE calendars |
| 02 | `02_shipping_disruption_and_events.ipynb` | PortWatch seasonality tests and adjustment, disruption index D, rerouting proxy R, India arrivals, container break detection, the frozen event catalogue |
| 03 | `03_part_a_paper_battery.ipynb` | Arora et al. (2024) battery: descriptives, ADF/PP/KPSS and Zivot–Andrews, diagnostics, lag selection, Johansen, Granger and Toda–Yamamoto |
| 04 | `04_event_study.ipynb` | Event-window CARs at news and traffic dates, rule calibration with typhoon placebos, pooled evidence |
| 05 | `05_breaks_and_regimes.ipynb` | Spread level shifts and volatility (Chow), CUSUM spread regimes, Brown–Forsythe, ICSS, correlation change, sub-sample Granger, break-timing permutation |
| 06 | `06_inflation_and_verdicts.ipynb` | Monthly CPI tests, the event × link verdict matrix, the pre-registered rule, summary of findings |

Shared code lives in `econ/` (`detect.py` break detection and seasonality, `stat.py` tests, `viz.py` chart style); its checks are in `tests/test_econ.py`.

**Data.** Run `scripts/download_transmission_data.py` first (INR, GSCPI, IMF CPI). Four series need a manual download because the sites use CAPTCHAs; until they exist, notebook 06 lists the affected links (T3, T3b, T4, C1, C2) as not tested:

| File in `data/` | Source |
|---|---|
| `FBIL_tbill91.csv` (date, yield) | https://www.fbil.org.in/ |
| `doca_retail/*.csv` (date, commodity, price) | https://fcainfoweb.nic.in/ |
| `CPI_india.csv` (date, general, fuel_light, transport_comm) | https://cpi.mospi.gov.in/ |
| `WPI_fuel.csv` (date, wpi_fuel) | https://eaindustry.nic.in/ |

Kernel: `petroleum-btp (.venv)`.
