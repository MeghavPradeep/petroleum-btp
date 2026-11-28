# Sources of report version 4

Report: `main.tex` (PDF: `BTP_report_meghav.pdf`). Paths below are from the project root
`C:\MAIN\btp\petroleum-btp`. `T/` means `data/transmission/` and `R/` means
`reports/transmission_report_v4/`. Checked on 28 November 2026.

## 1. What was checked

| Check | Result |
| --- | --- |
| The 14 generated tables, rebuilt from the saved results into a temporary folder | All 14 identical to `R/tables/` |
| Statistical results typed by hand in `main.tex`, compared with result files or recomputed | Match |
| Notebooks and the main test scripts rerun from raw data | **Not done** in this check |
| Event facts taken from news and agency pages | **Not reopened** in this check |
| Bibliographic details of references that had no link | Looked up on Crossref or by web search |

## 2. Raw data files

| File | Content | Original source | How it was obtained |
| --- | --- | --- | --- |
| `data/portwatch_chokepoints_global (1).csv` | Daily transits, 28 chokepoints, 1 Jan 2019 to 23 Aug 2026 | IMF PortWatch, https://portwatch.imf.org/ | Manual download; date not recorded |
| `data/portwatch_ports_global (1).csv` | Daily port calls and imports | IMF PortWatch, Ports dataset | Manual download; date not recorded; not in git (too large) |
| `data/BRENT_spot.xls` | Brent spot FOB, series RBRTE | https://www.eia.gov/dnav/pet/hist/RBRTED.htm | Manual download |
| `data/WTI_spot.xls` | WTI Cushing spot, series RWTC | https://www.eia.gov/dnav/pet/hist/RWTCD.htm | Manual download |
| `data/OPEC.csv` | OPEC Reference Basket | https://www.opec.org/basket.html (as cited in the report) | Converted from `OPEC.xml`; the XML file and converter were not found in `data/` or `scripts/` |
| `data/NIFTY50.csv`, `data/SENSEX.csv`, `data/SP500.csv` | Index closes (`^NSEI`, `^BSESN`, `^GSPC`) | Yahoo Finance | `scripts/download_indices.py` |
| `data/XAU_USD Historical Data.csv` | Gold, XAU/USD | Investing.com historical data | Manual download; page address not recorded |
| `data/INR_USD.csv` | Rupees per US dollar (`INR=X`) | Yahoo Finance | `scripts/download_transmission_data.py` (notes access on 12 Nov 2026) |
| `data/GSCPI.xlsx` | Global Supply Chain Pressure Index | https://www.newyorkfed.org/research/policy/gscpi | Same script |
| `data/CPI - Rural, Urban, Combined.xlsx` | CPI, base 2012 = 100 | RBI Database on Indian Economy, https://data.rbi.org.in/ (see `data/data_source.txt`) | Manual download; read by `load_cpi()` in `scripts/run_extra_tests.py` |

## 3. Processing chain

| Step | Code | Writes |
| --- | --- | --- |
| Tanker shifts and spikes | `notebooks/tanker_eda.ipynb` | `data/tanker_mean_shifts.csv`, `data/tanker_spikes.csv` |
| News-matched episodes | `scripts/tanker_disruptions.py` (event list typed in the script) | `data/tanker_disruption_events.csv`, `data/tanker_disruption_episodes_all.csv` |
| Classification and causes | `scripts/build_disruption_findings.py` | `data/tanker_disruption_findings.csv` |
| Price cleaning and alignment | `notebooks/transmission/01_data_cleaning.ipynb` | `T/oil_panel.csv`, `T/india_panel.csv`, `T/monthly.csv`, `T/cleaning_flags.csv`, `T/price_seasonality.csv` |
| Disruption index, rerouting, containers | `notebooks/transmission/02_shipping_disruption_and_events.ipynb` | `T/shipping_daily.csv`, `T/shipping_seasonality.csv`, `T/container_breaks.csv`, `T/events.csv` |
| Unit roots, lags, Johansen | `notebooks/transmission/03_part_a_paper_battery.ipynb` | `T/stationary_panel.csv`, `T/levels_panel.csv`, `T/partA_*.csv` |
| Spread breaks | `notebooks/transmission/05_breaks_and_regimes.ipynb` | `T/spread_breaks.csv` |
| Cointegration bootstrap without dummies, Gregory-Hansen | `scripts/run_extra_tests.py` | `T/extra_johansen_bootstrap.csv`, `T/extra_gregory_hansen.csv` |
| Daily Granger and Toda-Yamamoto | `scripts/rerun_granger.py` | `T/rerun_granger.csv` |
| Event study, shifts, calibration | `scripts/rerun_event_tests.py` | `T/rerun_event_window.csv`, `rerun_calibration*.csv`, `rerun_spread_shift.csv`, `rerun_variance.csv`, `rerun_correlation.csv` |
| Variance Chow, sub-windows, permutation, pooling | `scripts/rerun_other_tests.py` | `T/rerun_variance_chow.csv`, `rerun_granger_subsample.csv`, `rerun_permutation.csv`, `rerun_pooled.csv` |
| Cointegration with step dummies | `scripts/rerun_other_tests.py coint` | `T/rerun_johansen_bootstrap.csv`, `rerun_gregory_hansen.csv`, `rerun_cointegration_vector.csv` |
| Monthly inflation tests | `scripts/run_extra_tests.py monthly` | `T/extra_monthly_*.csv` |
| Figures and table rows | `scripts/make_report_figures.py` | `R/figures/`, `R/tables/` |

Shared functions: `econ/stat.py` (tests), `econ/detect.py` (break detection, seasonal adjustment),
`econ/viz.py` (plots). Unit tests: `tests/test_econ.py`.

## 4. Tables

| Report table | Source file | Made by |
| --- | --- | --- |
| Hypotheses; test hypotheses | Typed in `main.tex` (design choices); expected signs also in `scripts/rerun_event_tests.py` | Typed |
| Shipping data; price data | Section 2 above | Typed |
| Event catalogue | `EVENTS` list in `scripts/rerun_event_tests.py`; news references in section 7 | Typed |
| Evidence for each event | Section 5 below | Typed |
| Mean shifts, tankers | `data/tanker_mean_shifts.csv`; causes from `data/tanker_disruption_findings.csv` | Typed |
| Mean shifts, containers | `T/container_breaks.csv` | Typed |
| False-alarm rates | `T/rerun_calibration.csv`; monthly rows from `T/extra_monthly_chow_calibration.csv`; the 32.6% variance Chow rate is only printed by `scripts/rerun_other_tests.py` | Typed |
| Code modules; parameters | The code | Typed |
| Descriptive statistics | `T/stationary_panel.csv` → `descriptive.tex` | Generated |
| Unit roots | `T/partA_unit_roots.csv` → `unitroot.tex` | Generated |
| Johansen without dummies | `T/partA_johansen.csv`; bootstrap p from `T/extra_johansen_bootstrap.csv` | Typed |
| Break-robust cointegration | `T/rerun_johansen_bootstrap.csv`, `T/rerun_gregory_hansen.csv` | Typed |
| Whole-sample causality | `T/rerun_granger.csv` → `granger.tex` | Generated |
| Abnormal changes, both windows | `T/rerun_event_window.csv` → `car_short.tex`, `car_medium.tex` | Generated |
| Flags by specification | `T/rerun_event_window.csv` → `rules.tex` | Generated |
| Spread shifts | `T/rerun_spread_shift.csv` → `spread_shift.tex` | Generated |
| Variance ratios | `T/rerun_variance.csv` → `variance.tex` | Generated |
| Correlations | `T/rerun_correlation.csv`, `T/india_panel.csv` → `correlation.tex` | Generated |
| Monthly causality | `T/extra_monthly_granger.csv` → `monthly_granger.tex` | Generated |
| Evidence ledger | `T/rerun_granger.csv` (smallest forward q per hypothesis) and the event tables | Typed |
| Cointegrating combination | `T/rerun_cointegration_vector.csv` | Typed |
| Pooled statistics | `T/rerun_pooled.csv` → `pooled.tex` | Generated |
| Sub-window causality | `T/rerun_granger_subsample.csv` → `granger_sub.tex` | Generated |
| Monthly preparation | `T/extra_monthly_prep.csv` → `monthly_prep.tex` | Generated |
| Monthly shifts | `T/extra_monthly_chow.csv` → `monthly_shift.tex` | Generated |

## 5. Figures and numbers in the text

### Figures

| Figure file | Input | Made by |
| --- | --- | --- |
| Pipeline diagram | Drawn in `main.tex` | TikZ |
| `oil_benchmarks.png`, `paths_brent.png` | `T/oil_panel.csv` | `scripts/make_report_figures.py` |
| `spreads.png` | `T/oil_panel.csv`, `econ/detect.py` | Same |
| `tanker_hormuz.png`, `tanker_babelmandeb.png`, `tanker_suez.png`, `tanker_cape.png` | Saved files in `R/figures/` | **No script found that draws them** |
| `disruption_index.png` | `T/shipping_daily.csv` | `scripts/make_report_figures.py` |
| `car_heatmap.png` | `T/rerun_event_window.csv` | Same |
| `volatility.png` | `T/oil_panel.csv`, `T/india_panel.csv` | Same |
| `cpi.png` | RBI CPI workbook | Same |

### Numbers in the text

| Report statement | Source |
| --- | --- |
| Sample dates | `T/oil_panel.csv`, `T/india_panel.csv`, `T/shipping_daily.csv`, `T/stationary_panel.csv` |
| Data-quality points | `T/cleaning_flags.csv`, `data/tanker_disruption_findings.csv`, `data/tanker_mean_shifts.csv`, `data/WTI_spot.xls` |
| Weekday and calendar effects | `T/price_seasonality.csv`, `T/shipping_seasonality.csv`, `T/extra_monthly_prep.csv` |
| 4,800 and 3,400 nautical miles | Approximate constants in notebook 02 (no external reference) |
| Core CPI weights | `CORE_WEIGHTS` in `scripts/run_extra_tests.py` (no external reference in the report) |
| Jarque-Bera, Ljung-Box, ARCH-LM, kurtosis | `T/partA_diagnostics.csv`; Jarque-Bera printed by `scripts/make_report_figures.py` |
| 23 shifts; 53 spikes (27 real, 23 noise, 3 artefact) | `data/tanker_mean_shifts.csv`, `data/tanker_disruption_findings.csv` |
| Index peaks 3.4 and 4.7 | `T/shipping_daily.csv` |
| Spearman correlations with GSCPI | Notebook 02 cell output only |
| Lag selection | `T/partA_lag_selection.csv` |
| "Two, three and two relations" | Printed by `scripts/rerun_other_tests.py coint` (recomputed, matches) |
| Event results and "28 of 1618" | `T/rerun_event_window.csv`, `T/rerun_calibration_by_date.csv` |
| Spread breaks before 2026 | `T/spread_breaks.csv` |
| Six volatility breaks | Printed by `scripts/rerun_other_tests.py` (recomputed, matches) |
| Permutation p values | `T/rerun_permutation.csv` |
| Inflation findings | `T/extra_monthly_granger.csv`, `T/extra_monthly_chow.csv` |

### Evidence for each event

| Event | Traffic evidence | Traffic date comes from |
| --- | --- | --- |
| E1 | `data/tanker_disruption_events.csv`; share from `scripts/check_event_effects.py` (printed) | Ever Given spike |
| E2, E3, E4 | `data/tanker_mean_shifts.csv` | Detected shift |
| E5, E6 | `scripts/rerun_other_tests.py`, shipping evidence section (printed) | **Typed in the scripts (20 June, 9 July); no detector derives them** |
| E7 | `scripts/screen_events.py`, row "Saudi blockade (corrected date)" (printed) | `data/tanker_disruption_events.csv` (22 July) |

## 6. Methods: no citations in the report

The report names these methods but cites no source for them. Records marked "Crossref" were looked up;
check each one against your use before adding it.

| Method | Standard source | DOI or link | Looked up |
| --- | --- | --- | --- |
| ADF | Dickey and Fuller (1979), JASA | 10.1080/01621459.1979.10482531 | Crossref |
| Phillips-Perron | Phillips and Perron (1988), Biometrika 75 | 10.1093/biomet/75.2.335 | Crossref |
| KPSS | Kwiatkowski et al. (1992), J. Econometrics 54 | 10.1016/0304-4076(92)90104-Y | Crossref |
| Zivot-Andrews | Zivot and Andrews (1992), JBES 10 | 10.1080/07350015.1992.10509904 | Crossref |
| Johansen | Johansen (1991), Econometrica 59 | 10.2307/2938278 | Crossref |
| Johansen with breaks | Johansen, Mosconi and Nielsen (2000), Econometrics Journal 3 | 10.1111/1368-423X.00047 | Crossref |
| Wild bootstrap rank test | Cavaliere, Rahbek and Taylor (2014), Econometric Reviews 33 | 10.1080/07474938.2013.825175 | Crossref |
| Gregory-Hansen | Gregory and Hansen (1996), J. Econometrics 70 | 10.1016/0304-4076(69)41685-7 | Crossref |
| Granger | Granger (1969), Econometrica 37 | 10.2307/1912791 | Crossref |
| Toda-Yamamoto | Toda and Yamamoto (1995), J. Econometrics 66 | 10.1016/0304-4076(94)01616-8 | Crossref |
| Event study | MacKinlay (1997), J. Economic Literature 35, 13-39 | https://www.jstor.org/stable/2729691 | Web search |
| Corrado rank test | Corrado (1989), J. Financial Economics 23 | 10.1016/0304-405X(89)90064-0 | Crossref |
| Benjamini-Hochberg | Benjamini and Hochberg (1995), JRSS B 57 | 10.1111/j.2517-6161.1995.tb02031.x | Crossref |
| HAC errors | Newey and West (1987), Econometrica 55 | 10.2307/1913610 | Crossref |
| Chow | Chow (1960), Econometrica 28 | 10.2307/1910133 | Crossref |
| Brown-Forsythe | Brown and Forsythe (1974), JASA 69 | 10.1080/01621459.1974.10482955 | Crossref |
| CUSUM | Ploberger and Kramer (1992), Econometrica 60 | 10.2307/2951597 | Crossref |
| ICSS | Inclan and Tiao (1994), JASA 89 | 10.1080/01621459.1994.10476824 | Crossref |
| ICSS correction used in `econ/detect.py` | Sanso, Arago and Carrion-i-Silvestre (2004), Revista de Economia Financiera 4 | none found | **Not confirmed** |
| Friedman | Friedman (1937), JASA 32 | 10.1080/01621459.1937.10503522 | Crossref |
| Kruskal-Wallis | Kruskal and Wallis (1952), JASA 47 | 10.1080/01621459.1952.10483441 | Crossref |
| Jarque-Bera | Jarque and Bera (1987), Int. Statistical Review 55 | 10.2307/1403192 | Crossref |
| Ljung-Box | Ljung and Box (1978), Biometrika 65 | 10.1093/biomet/65.2.297 | Crossref |
| ARCH-LM | Engle (1982), Econometrica 50 | 10.2307/1912773 | Crossref |
| Fisher z, Stouffer | No record looked up | | |

## 7. References in the report

"Abstract only" means the study was read from its abstract or listing page when it was added.
"Not rechecked" means its content was not checked again for this version.

| Reference | Used for | Link | Content check |
| --- | --- | --- | --- |
| EIA 2026 | Hormuz flows, bypass capacity | https://www.eia.gov/international/analysis/special-topics/World_Oil_Transit_Chokepoints | Not rechecked |
| Al Jazeera, 3 Mar 2026 | 70% share; closure facts | https://www.aljazeera.com/economy/2026/3/3/shutdown-of-hormuz-strait-raises-fears-of-soaring-oil-prices | Not rechecked |
| Brooks et al. 2026 | Sanctions | https://www.brookings.edu/articles/stiffening-european-sanctions-against-the-russian-oil-trade | Not rechecked |
| Pratson 2023 | Closure simulations | https://doi.org/10.1016/j.commtr.2022.100083 | Not rechecked |
| Si et al. 2026 | Network resilience | https://doi.org/10.1080/03088839.2026.2649342 | Not rechecked |
| Wang et al. 2023 | Route choice | https://doi.org/10.1016/j.ress.2023.109254 | Not rechecked |
| Yuan et al. 2022 | Trade network | https://doi.org/10.3390/su142316059 ; `references/evolution_global_crude_oil_network_2022.pdf` | Not rechecked |
| Verschuur et al. 2025 | Chokepoint risk | https://doi.org/10.1038/s41467-025-65403-w | Abstract or listing only |
| Squartini et al. 2018 | Network reconstruction | https://doi.org/10.1016/j.physrep.2018.06.008 ; `references/network_reconstruction_review_2018.pdf` | Not rechecked |
| Xu et al. 2023 | Network reconstruction | https://doi.org/10.1016/j.chaos.2022.113031 | Not rechecked |
| Ding and Li 2016 | Network reconstruction | https://doi.org/10.1016/j.neucom.2015.11.127 (vol. 210, 66-80) | Not rechecked |
| Li et al. 2021 | Refinery planning | https://doi.org/10.1016/j.compchemeng.2021.107361 | Not rechecked |
| Stratiev et al. 2024 | Refinery cost | https://doi.org/10.3390/resources13060086 | Not rechecked |
| Kilian 2009 | Oil shock sources | https://doi.org/10.1257/aer.99.3.1053 | Abstract or listing only |
| Kilian and Park 2009 | Stock response | https://doi.org/10.1111/j.1468-2354.2009.00568.x | Abstract or listing only |
| Kanzig 2021 | Supply news | https://doi.org/10.1257/aer.20190964 | Abstract or listing only |
| Boungou and Yatie 2022 | War and stocks | https://doi.org/10.1016/j.econlet.2022.110516 | Abstract or listing only |
| Boubaker et al. 2022 | War and stocks | https://doi.org/10.1016/j.frl.2022.102934 | Abstract or listing only |
| Yudaruddin et al. 2025 | Red Sea and firms | https://doi.org/10.1515/peps-2024-0052 | Abstract or listing only |
| Park and Ratti 2008 | Oil and stocks | https://doi.org/10.1016/j.eneco.2008.04.003 | Abstract or listing only |
| Choi et al. 2018 | Oil and inflation | https://doi.org/10.1016/j.jimonfin.2017.12.004 | Abstract or listing only |
| Carriere-Swallow et al. 2023 | Freight and inflation | https://doi.org/10.1016/j.jimonfin.2022.102771 (journal, vol. 130; Crossref); working paper https://doi.org/10.5089/9798400204685.001 | Abstract or listing only |
| Arora et al. 2024 | Anchor study | https://doi.org/10.1080/23322039.2024.2431528 ; PDF in the project root | Not rechecked |
| Jain and Biswal 2016 | India | https://doi.org/10.1016/j.resourpol.2016.06.001 | Not rechecked |
| Kumar et al. 2019 | India | https://www.revistaespacios.com/a19v40n06/a19v40n06p20.pdf | **Read the PDF: search summaries of its findings disagree** |
| Nath Sahu et al. 2014 | India | https://doi.org/10.1108/MF-06-2013-0131 | Not rechecked |
| Diaz and Neuman 2021 | E1 | https://www.wusf.org/2021-03-29/ever-given-partially-afloat-as-salvage-teams-race-to-reopen-suez-canal | Not rechecked |
| Gubash et al. 2021 | E1 | https://www.nbcnews.com/news/world/suez-canal-ship-ever-given-partially-refloated-after-huge-effort-n1262299 | Not rechecked |
| EIA 2023 | E2 | https://www.eia.gov/todayinenergy/detail.php?id=61025 | Not rechecked |
| LaRocco 2023 | E3 | https://www.cnbc.com/2023/12/15/shipping-giants-hapag-lloyd-and-maersk-pause-red-sea-travel.html | Not rechecked |
| EIA 2024 | E3 | https://www.eia.gov/todayinenergy/detail.php?id=61363 | Not rechecked |
| Al Jazeera, 14 Jun 2026 | E5 | https://www.aljazeera.com/news/2026/6/14/us-iran-ceasefire-deal-announced-trump-says-strait-of-hormuz-reopening | Not rechecked |
| Hafezi and Holland 2026 | E6 | https://www.gmanetwork.com/news/topstories/world/994572/strait-of-hormuz-closed-until-further-notice-iran-s-irgc-navy-says-report/story/ | Not rechecked |
| Kimball 2026 | E7 | https://www.cnbc.com/2026/07/22/houthis-red-sea-bab-el-mandeb-saudi-oil-iran.html | Not rechecked |
| Al Jazeera, 21 Jul 2026 | E7 | https://www.aljazeera.com/news/2026/7/21/saudi-condemns-houthi-blockade-how-will-the-rest-of-the-world-be-impacted | Not rechecked |
| UNCTAD 2024 | E3 context | https://unctad.org/publication/navigating-troubled-waters-impact-global-trade-disruption-shipping-routes-red-sea-black | Existence confirmed by search |
| Wood Mackenzie 2026 | E4 production loss | https://www.hellenicshippingnews.com/strait-of-hormuz-closure-risks-greatest-global-energy-supply-shock-in-decades-wood-mackenzie-warns/ | Not rechecked |

## 8. Gaps to fix before submission

1. **Methods are uncited** (section 6).
2. **Code table in the report is incomplete.** It omits `notebooks/tanker_eda.ipynb` (source of the tanker
   shifts and spikes), `scripts/build_disruption_findings.py`, `scripts/check_event_effects.py` and
   `scripts/screen_events.py`. It credits notebook 05 with the ICSS breaks, but the reported six come from
   `scripts/rerun_other_tests.py`.
3. **Four tanker figures have no generating script.**
4. **E5 and E6 traffic dates have no rule behind them.** State how they were chosen.
5. **One wording error.** "Three simultaneous traffic spikes in unrelated straits" covers the Panama Canal,
   the Taiwan Strait and the Cape of Good Hope; "chokepoints" is correct.
6. **Download records are incomplete:** access dates, the OPEC XML file and the gold page address.
7. **Authorship note.** Comments in `econ/detect.py` call the tanker notebook a "partner's" work. If
   another person wrote it, credit them; otherwise correct those comments.

## 9. Older files

Files that are not used by this report were removed from the repository; git history keeps the
tracked ones. Two kinds of older content remain:

- The saved outputs inside the notebooks come from an earlier specification (older event list and a
  rupee-priced oil series). Cite the files in `data/transmission/`, not the notebook outputs, except
  where section 5 says otherwise.
- `T/events.csv` holds the older event list (including typhoons). Version 4 still reads it for the
  E1-E3 monthly tests, whose dates match. `T/partA_granger.csv` is kept as a replication check.
