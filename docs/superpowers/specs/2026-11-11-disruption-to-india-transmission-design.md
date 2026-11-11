# Shipping disruptions → India: significance tests for the transmission chain

**Status:** design, awaiting approval · **Date:** 2026-11-11 · **Scope:** statistical tests only (no fitted models yet)

## 1. Intent

My partner's work (`reports/tanker_disruption_report.md`, `notebooks/tanker_eda.ipynb`, `notebooks/total_eda.ipynb`) established **when and where** traffic broke at the 28 PortWatch chokepoints. Those results are CUSUM mean shifts and robust-z spikes with q-values.

My part tests whether those disruptions carried through to India along this chain:

```
chokepoint disruption → rerouting → transport cost ↑ → oil price ↑ → India: inflation, T-bill yields, equities
```

There are two channels:

- **Tanker channel:** tanker disruption → longer crude routes → landed oil cost → fuel and transport inflation.
- **Container channel:** container disruption (for example Red Sea to Cape) → freight cost → imported-goods (core) inflation.

The deliverable answers, for each arrow: **is there a statistically significant link in the hypothesised direction and timing, yes or no?** It uses the test battery of the reference paper, extended with tests built for abrupt spikes and mean shifts.

**Reference paper:** Arora, Daniel & Aditya (2024), *Market dynamics in India: analysing interconnections among oil, stocks, gold and forex markets*, Cogent Economics & Finance 12(1). The PDF is in the repo root. Its tests:

- descriptive statistics
- ADF and Phillips–Perron unit roots
- lag selection (LR / FPE / AIC / SIC / HQ)
- Johansen trace and max-eigenvalue tests
- pairwise Granger causality

Its VECM and simultaneous-equation models are **out of scope for now**.

## 2. Goals, non-goals, anti-goals

**Goals**
- A significance verdict for each link in the chain, on **daily data** wherever daily data exists.
- The reference paper's test battery, reproduced on the chain variables.
- Break-aware tests that use my partner's disruption dates as known events.
- A decision rule fixed before any results are seen (§7).

**Non-goals (later stages)**
- VECM, simultaneous equations, impulse responses, elasticities, forecasting.
- Trading metrics. This is an economic study, not a strategy.

**Anti-goals: the work fails if any of these happen**
- Events or windows are picked after looking at prices (cherry-picking).
- Many tests are run and the significant ones reported without multiple-testing correction.
- Correlation is presented as causation. Granger causality means "helps predict", nothing more, and the report must say so.
- A weak inflation result is reported as "no effect" without mentioning the fuel-price freeze (§8).

## 3. Data

**Common sample:** 2019-01-01 to 2026-08-21, set by the end of PortWatch. Everything is daily.

### Already in the repo

| Series | File | Notes |
|---|---|---|
| Chokepoint transits, by vessel type | `data/portwatch_chokepoints_global (1).csv` | Daily, 28 chokepoints, `n_tanker`, `n_container`, `n_total`, capacities |
| India port imports | `data/portwatch_ports_global (1).csv` | Daily, 37 Indian ports (`ISO3 == 'IND'`), `import_tanker`, `import_container` |
| Disruption dates | `data/tanker_disruption_findings.csv`, `data/total_mean_shifts.csv`, `data/total_spikes.csv` | Partner's breaks and spikes |
| Brent, WTI, OPEC basket | `data/BRENT_spot.xls`, `data/WTI_spot.xls`, `data/OPEC.csv` | Daily USD/bbl. Loaders exist in `notebooks/oil_prices_econometrics.ipynb` |
| NIFTY 50, SENSEX | `data/NIFTY50.csv`, `data/SENSEX.csv` | Daily |

### To download (all free)

| Series | Source | Freq | Role |
|---|---|---|---|
| INR/USD | FRED `DEXINUS` | Daily | Converts Brent to INR. Separates rupee moves from oil moves. |
| 91-day T-bill yield | FBIL daily T-bill benchmark rates (fbil.org.in) | Daily | Policy / government-borrowing response |
| Essential-commodity retail and wholesale prices | Dept. of Consumer Affairs Price Monitoring (fcainfoweb.nic.in) | Daily, by centre | **Daily inflation proxy** |
| CPI combined, with subgroups (fuel & light, transport & communication, core) | MOSPI | Monthly | **T3 test series** (fuel & light) and cross-check (§6.6) |
| WPI, fuel & power group | Office of the Economic Adviser | Monthly | **T3 primary test series** (market-linked, tracks crude) |
| NY Fed GSCPI | newyorkfed.org | Monthly | Validates the freight proxy only |

Paid daily freight indices (Baltic tanker, Drewry, Freightos) are **not used**, because only free sources are available.

New download scripts go in `scripts/` next to `download_indices.py`. Raw files go in `data/`.

## 4. Daily variables

All transforms are **trailing** (past data only), so nothing looks ahead.

1. **Disruption level:** the seasonally adjusted daily transits at Suez, Bab el-Mandeb, Hormuz and the Cape of Good Hope, separately for `n_tanker` and `n_container`. Use my partner's month and weekday factors (§4 of `tanker_eda` / `total_eda`), then a trailing 7-day mean to smooth the weekday pattern.
2. **Rerouting share:** `cape / (cape + suez)` on the 7-day series, again separately for tankers and containers.
3. **Chokepoint disruption index (root variable, both chains):** *my call.*
   - For each of the four chokepoints, compute the absolute z-score of the 7-day series against its trailing 365-day mean and SD.
   - Take the volume-weighted mean across the four, with weights equal to each chokepoint's share of 2019 transits for that vessel type.
   - It is direction-free, so the Russia rerouting (Suez *up*), the Red Sea campaign (Suez *down*, Cape *up*) and the Hormuz closure all register as disruption.
   - Build separate tanker and container versions.
   - Seasonal factors for `n_container` don't exist yet. Build them with the same method as `n_tanker` / `n_total`.
4. **Rerouting cost proxy (daily freight stand-in, second root):** rerouting share × the extra sailing distance of the Cape route (a fixed nautical-mile constant per route). *This assumes more ship-miles per cargo means higher transport cost.* Check it against monthly GSCPI by correlation. GSCPI is a sanity check, not a test variable. This proxy is specific to Cape/Suez rerouting (the Red Sea event). It does not capture Russia 2022, where Cape share *fell*, or Hormuz. Those events are carried by the disruption index.
5. **India arrivals:** daily total `import_tanker` and `import_container` across Indian ports, as a 7-day trailing mean. This is a side check on volumes. It is not on the price path.
6. **Oil:** Brent in USD and in INR (Brent × INR/USD).
7. **Daily inflation proxy:** a daily index of essential-commodity retail prices from the DoCA data.
   - Take the all-India average across centres for each commodity, then a weighted mean of log price changes.
   - *My call:* weight by CPI basket weights where a commodity maps to a CPI item, otherwise use equal weights.
   - DoCA covers food items only (no petrol, diesel or LPG; confirm on download). So this index is the **non-fuel** proxy for the container chain. Report imported edible oils as a separate sub-index, because they are the most import-exposed items.
8. **Policy:** 91-day T-bill yield, in levels and daily changes.
9. **Equities:** NIFTY and SENSEX log returns.

**Calendar:** analysis runs on Indian trading days. PortWatch data is 7 days a week and enters as the trailing 7-day mean ending on that day. Commodity prices on non-trading days are dropped. Missing trading-day values are left missing, not filled forward, unless a test needs a gap-free series. In that case fill forward a maximum of 3 days, and say so.

## 5. Events (fixed before looking at outcomes)

- **Headline events:**
  - Russia-sanctions rerouting: 2022-03-28 (Suez, Bab el-Mandeb, Gibraltar breaks)
  - Houthi Red Sea campaign: 2024-01-01 (Bab el-Mandeb −52%, Cape +90%)
  - Hormuz closure: 2026-03-02 (−94%)
- **Container-channel dates:** run my partner's CUSUM detector (`tanker_eda.ipynb` §4, lifted into a function) on seasonally adjusted `n_container`. Add any break at Suez, Bab el-Mandeb, Hormuz, the Cape or Malacca with BH q < 0.01 and a move of at least 15% to the event set, *before* any outcome series is loaded.
- **Excluded:** spikes my partner classified as noise or artefact (Kerch, late Jan 2020), and typhoon spikes. Typhoons are East-Asian 1–6-day stoppages and are irrelevant to India's import routes.
- The event list is written to `data/transmission_events.csv` and committed **before** Part B runs.

## 6. Tests

All tests use daily data unless marked otherwise. **Multiple testing:** Benjamini–Hochberg within each test family (one family per §6 subsection), q < 0.05.

### 6.1 Part A: the reference paper's battery

**The links tested (my call).** The chain fans out from oil, so the links are listed explicitly rather than as one serial path. *D* is the disruption index (§4.3) and *R* is the rerouting cost proxy (§4.4). Each is built in a tanker version and a container version.

| # | Chain | Link (X → Y) | Expected sign of Y when X rises |
|---|---|---|---|
| T1 | Tanker | D_tanker, R_tanker → Brent (USD) | + |
| T2 | Tanker | Brent (USD) → INR/USD (INR per USD) | + (rupee weakens) |
| T3 | Tanker | Brent (INR) → WPI fuel & power, CPI fuel & light (**monthly**, decided with the user) | + |
| T4 | Tanker | Brent (INR) → 91-day T-bill | + |
| T5 | Tanker | Brent (INR) → NIFTY | − |
| C1 | Container | D_container, R_container → non-fuel inflation proxy | + |
| C2 | Container | non-fuel inflation proxy → 91-day T-bill | + |
| C3 | Container | D_container, R_container → NIFTY | − |
| S1 | Side check | D → India arrivals (tanker / container) | − |

- Link 0, disruption → rerouting, was **established by my partner** and is not retested. Retesting it would be circular, because the events were detected in that same traffic data.
- Brent (INR) → INR/USD is **not** tested, because it is mechanical (Brent INR = Brent USD × INR/USD).

Tests:

1. **Descriptive statistics:** mean, SD, min, max, skewness, kurtosis, Jarque–Bera, laid out as in the paper's Table 2.
2. **Unit roots:** ADF and Phillips–Perron on levels and first differences (`arch.unitroot`), plus KPSS as a confirmation. KPSS has the opposite null hypothesis, so agreement between them is stronger evidence.
3. **Lag selection:** LR, FPE, AIC, SIC, HQ (`statsmodels` `VAR.select_order`). Use SIC as the primary criterion, as the paper does, and report all five.
4. **Johansen cointegration:** trace and max-eigenvalue tests on the I(1) series, with **step dummies at the headline event dates** as exogenous terms. No standard Python routine handles breaks inside Johansen, so the dummies are the workaround, and that limitation is stated in the report.
5. **Pairwise Granger causality:** for every link in the table, run both directions (F-test on stationary transforms, at the selected lag). **Robustness:** Toda–Yamamoto (lag-augmented Wald test on levels), which stays valid whatever the integration and cointegration status.

### 6.2 Part B1: unit roots with a break

- **Zivot–Andrews** (`statsmodels.tsa.stattools.zivot_andrews`) on every series.
- **Purpose:** ADF misreads a level shift as a unit root.
- **Report:** whether the I(0)/I(1) verdict changes, and whether the estimated break date falls near an event in §5.

### 6.3 Part B2: known-date break tests (Chow)

- For each outcome series and each headline or container event, run a Chow test for a shift in mean (and, as a second test, in variance). Use a window of ±60 trading days around the event date plus lag *k*.
- *k* ∈ {0, 5, 20, 60} trading days, fixed in advance, so that the series later in the chain are allowed to react later.
- **Standard errors:** HAC (Newey–West).
- **Report:** the sign and size of each shift, not only p-values.

### 6.4 Part B3: break-timing permutation test

**Detecting breaks in the outcome series (my call).** Running CUSUM on price *levels* finds spurious breaks in random walks. My partner's 15% ratio filter also fails on returns, whose means are near zero. So:

- **Prices and yields** (Brent, INR/USD, T-bill, NIFTY): detect **variance breaks** in daily returns or changes. Use ICSS (Inclán–Tiao) with the Sansó–Aragó–Carrion κ₂ correction for fat tails (a short custom function). A shock shows up as a volatility regime change.
- **Stationary series** (the disruption index, the inflation-proxy changes): detect **mean breaks** with my partner's CUSUM. Use the weekly-mean, Newey–West version, but replace the 15% ratio filter with "segment means differ by ≥ 0.5 SD of the series".

**The test itself:**

- **Statistic:** the number of outcome breaks that fall within [0, +60] trading days *after* an event.
- **Events:** the headline events for the tanker chain. The container-channel events (§5) for the container chain.
- **Null distribution:** shift the event dates randomly as a block, keeping the gaps between them, and recompute. Use 10,000 permutations.
- **One-sided p-value:** one per chain. The question is whether the chain lines up more often than chance.

### 6.5 Part B4: event-window tests on daily returns

- **Variables:** Brent (INR), INR/USD, T-bill changes, NIFTY, inflation-proxy changes.
- **Method:** mean-adjusted abnormal moves. The estimation window is [−120, −21] trading days and the event windows are [0, +5] and [0, +20].
- **Tests:**
  - cumulative abnormal move with a t-test
  - sign test
  - Corrado rank test, because returns are fat-tailed
- **Report:** results per event and pooled across events.

### 6.6 Monthly tests: fuel inflation (T3) and CPI cross-check

This section is the **main test for link T3**, because no free daily fuel-price series moves with the market. It is also the monthly cross-check for C1. Variables: WPI fuel & power and CPI subgroups, against the monthly mean of Brent (INR), D and R. Tests:

- ADF and PP unit roots
- Granger causality and Toda–Yamamoto
- Chow test at the event months

There are roughly 92 observations. This is the only monthly piece, and the only place the daily-everywhere rule bends (agreed with the user).

## 7. Decision rule (per link, fixed in advance)

A link counts as **supported** if both hold:

1. Granger causality (or Toda–Yamamoto) is significant in the hypothesised direction after BH correction.
2. Either the Chow test or the event-window test is significant with the **expected sign from the §6.1 table** for at least 2 of the qualifying events.
   - **Tanker links:** the 3 headline events. All three raise the disruption index, so the expected sign is the same at each one.
   - **Container links:** the container-channel events from §5. If fewer than 2 qualify, criterion 2 needs at least 1 event, and the report flags this as weak.

A link is **partially supported** if only one of the two holds, and **not supported** if neither does. The permutation test (§6.4) gives one verdict per chain.

Event-window tests (§6.5) also run for T1 (Brent) and C1, so every daily link has both a Chow test and an event test. T3 is monthly, so its criterion 2 uses the monthly Chow test at the event months only.

## 8. Known confounds and limitations (must appear in the report)

- **Transport cost vs supply/risk premium.** Hormuz 2026 is also a supply shock and a war, so oil moves there are not purely a freight effect. The Red Sea campaign is the closest thing to a pure rerouting shock, with little supply loss. Compare the two explicitly. Driving Granger tests with the rerouting cost proxy, not just event dummies, helps separate the channels.
- **Fuel-price freeze.** Indian retail petrol and diesel prices have been largely frozen since 2022, and oil marketing companies absorb the shocks. A weak oil→inflation result can be a policy result, not the absence of an effect.
- **The freight proxy is built from traffic data**, not prices. It measures rerouting, not freight rates.
- **Few events.** Three headline events limit how much the event tests can show. Significance there means "clearly detectable for these events", not a general elasticity.
- The paper's VECM and simultaneous equations are deferred.

## 9. Outputs

- `notebooks/transmission_tests.ipynb`: data assembly, then Part A, then Part B, then the monthly cross-check, with a short "Reading the table" note under each result, in the style of the existing notebooks.
- `data/transmission_events.csv`: the frozen event list (§5).
- `data/transmission_results.csv`: one row per test, with columns: link, test, event, lag, statistic, p, q, sign, verdict.
- `reports/transmission_report.md`: the summary in the style of `reports/tanker_disruption_report.md`. It contains a verdict table per link (§7), the method, the caveats (§8) and next steps (VECM / simultaneous equations).

## 10. Left to the builder

- Whether to use one notebook or split it (for example data vs tests). Plot choices.
- Exact Cape-vs-Suez distance constants (cite the source used).
- How to scrape DoCA. If it turns out to be impractical, fall back to the monthly CPI cross-check for the inflation link and flag it. Do not substitute a different daily series silently.
- If FBIL history does not reach back to 2019, use the shortest available start and note it.
