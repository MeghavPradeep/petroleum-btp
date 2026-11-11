# Disruption → India Transmission Tests: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce significance verdicts for each link in the chain *chokepoint disruption → oil → India inflation, T-bills, equities*, using the Arora et al. (2024) test battery plus break-aware tests, on daily data.

**Architecture:**
- A small `econ/` package holds pure, unit-tested functions:
  - `detect`: your partner's CUSUM (lifted) plus variance breaks
  - `data`: loaders
  - `series`: daily variables
  - `events`: the frozen event list
  - `battery`: Part A
  - `breaktests`: Part B
  - `results`: BH correction and verdicts
- `scripts/run_transmission_tests.py` runs everything end to end and writes the CSVs.
- `notebooks/transmission_tests.ipynb` only reads those CSVs and presents them. *Planner's call:* nbconvert isn't installed, so the computation has to be runnable and verifiable from `.venv` without Jupyter.

**Tech Stack:** Python (`.venv`), pandas, numpy, scipy, statsmodels 0.15, arch 8, `unittest`. One new dependency: `openpyxl` (GSCPI ships as `.xlsx`).

**Spec:** `docs/superpowers/specs/2026-11-11-disruption-to-india-transmission-design.md` (read it first; this plan argues from it).

## Global Constraints

- **Free data only.** No paid freight indices.
- **Sample** is 2019-01-01 to 2026-08-21. The **calendar** is Indian trading days, taken from the NIFTY file's dates.
- **Daily everywhere.** The only monthly pieces are link T3 (WPI fuel & power, CPI fuel & light) and the §6.6 cross-check.
- **All transforms are trailing.** Nothing uses future data (no `center=True`, no forward-looking windows). The one exception is seasonal-factor estimation, which copies your partner's method exactly.
- **Missing trading-day values stay missing.** A test that needs a gap-free series may forward-fill at most **3** days, and the number of filled cells is reported.
- **Multiple testing:** Benjamini–Hochberg (`scipy.stats.false_discovery_control`) within each family, with q < 0.05.
  - Families: `granger` (Granger + Toda–Yamamoto), `zivot_andrews`, `chow`, `permutation`, `event_window`, `monthly`.
  - Unit-root and Johansen results are diagnostics and are reported raw. *Planner's call.*
- **Event list:** `data/transmission_events.csv` is written and **committed before** any outcome series is loaded. The run script refuses to overwrite it without `--rebuild-events`.
- **Granger wording:** results are described as "helps predict", never "causes".
- **Partner's files** (`notebooks/tanker_eda.ipynb`, `notebooks/total_eda.ipynb`, `data/tanker_*`, `data/total_*`, `reports/tanker_disruption_report.md`) are read-only.
- **Tests** are `unittest` modules in `tests/`, run with `.venv/bin/python -m unittest discover -s tests -v`. This is an economic study, so there are no trading metrics.

## Review Focus

1. **Event window runs past the end of the data.** Example: Hormuz 2026-03-02 + k = 60 + half-window 60 goes past 2026-08-21. Expect a NaN result with note `window beyond data`, never a silently truncated window. Pinned in Task 6.
2. **Flat or zero-variance window.** Example: a T-bill yield unchanged for weeks, or frozen fuel prices. Expect NaN with note `zero variance`, not `inf`, a crash, or p = 0. Pinned in Task 6.
3. **Event date on a non-trading day** (container break dates are partner-style week starts and can land on holidays). Expect a mapping to the next trading day on or after. Pinned in Task 2.
4. **Holiday mismatch** (a US holiday gives a NaN Brent on an Indian trading day). Expect Brent (INR) NaN that day, and `gapfill` filling only gaps of ≤ 3 days. Pinned in Task 4.
5. **CPI/WPI base-year revision inside the sample.** Expect old and new bases spliced at the overlap month into one continuous series with no duplicate months. Pinned in Task 3.

---

## File Structure

| File | Responsibility |
|---|---|
| `econ/__init__.py` | empty |
| `econ/detect.py` | Your partner's LRV / CUSUM / binary segmentation (lifted from `tanker_eda.ipynb` cells 13, 24, 25), mean and variance breaks, seasonal factors and adjustment |
| `econ/data.py` | One loader per source → tidy pandas objects, plus `splice` |
| `econ/series.py` | Daily variables: disruption index, rerouting proxy, arrivals, Brent INR, DoCA index; calendar alignment, gap-filling, monthly aggregation |
| `econ/events.py` | Headline events, container-break events, trading-day mapping, event CSV |
| `econ/battery.py` | Part A: descriptives, unit roots, lag selection, Johansen, Granger, Toda–Yamamoto, Zivot–Andrews |
| `econ/breaktests.py` | Part B: Chow, event-window tests, Stouffer pooling, break-timing permutation |
| `econ/results.py` | `LINKS` table, result schema, BH, verdicts |
| `scripts/download_transmission_data.py` | Fetches the free sources, or prints manual-download instructions |
| `scripts/run_transmission_tests.py` | End-to-end run → `data/transmission_*.csv` |
| `notebooks/transmission_tests.ipynb` | Presentation: tables, plots, "Reading the table" notes |
| `reports/transmission_report.md` | Final report |
| `tests/test_econ_*.py` | One test module per `econ` module |

---

### Task 1: Lift your partner's detector and add variance breaks

**Files:**
- Create: `econ/__init__.py`, `econ/detect.py`
- Test: `tests/test_econ_detect.py`

**Interfaces:**
- Consumes: nothing
- Produces:
  - `lrv(x: np.ndarray) -> float`
  - `cusum(x: np.ndarray) -> tuple[int, float]`
  - `binseg(x, lo, hi, out: dict, alpha=0.01, minseg=8) -> None`
  - `mean_breaks(x: np.ndarray, min_move=0.15, rule='ratio', alpha=0.01, minseg=8) -> tuple[list[int], list[float], dict[int, float]]`
  - `variance_breaks(r: np.ndarray, alpha=0.01, minseg=20) -> tuple[list[int], dict[int, float]]`
  - `seasonal_factors(p: pd.DataFrame, mask: dict[str, str] | None = None) -> tuple[dict[str, pd.Series], dict[str, pd.Series]]`
  - `seasonal_adjust(p: pd.DataFrame, mf: dict, dwf: dict) -> pd.DataFrame`

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_econ_detect.py
import unittest, numpy as np, pandas as pd
from econ.detect import mean_breaks, variance_breaks, seasonal_factors, seasonal_adjust

class DetectTests(unittest.TestCase):
    def test_mean_break_found_at_step(self):
        rng = np.random.default_rng(0)
        x = np.r_[rng.normal(10, 1, 100), rng.normal(14, 1, 100)]
        ks, mu, pv = mean_breaks(x)
        self.assertEqual(len(ks), 1); self.assertLessEqual(abs(ks[0] - 100), 2)
        self.assertLess(pv[ks[0]], 0.01)

    def test_no_break_in_white_noise(self):
        x = np.random.default_rng(1).normal(10, 1, 300)
        self.assertEqual(mean_breaks(x)[0], [])

    def test_sd_rule_works_for_zero_mean_series(self):
        rng = np.random.default_rng(2)
        x = np.r_[rng.normal(-0.5, 1, 150), rng.normal(0.5, 1, 150)]
        ks, _, _ = mean_breaks(x, min_move=0.5, rule='sd')
        self.assertEqual(len(ks), 1)

    def test_variance_break_found(self):
        rng = np.random.default_rng(3)
        r = np.r_[rng.normal(0, 1, 400), rng.normal(0, 3, 400)]
        ks, pv = variance_breaks(r)
        self.assertTrue(any(abs(k - 400) <= 20 for k in ks))

    def test_seasonal_factor_recovers_month_effect(self):
        idx = pd.date_range('2019-01-01', '2025-12-31', freq='D')
        rng = np.random.default_rng(4)
        y = 100 * np.where(idx.month == 7, 1.5, 1.0) * rng.lognormal(0, .05, len(idx))
        p = pd.DataFrame({'A': y}, index=idx)
        mf, dwf = seasonal_factors(p)
        self.assertAlmostEqual(mf['A'][7] / mf['A'][1], 1.5, delta=0.05)
        adj = seasonal_adjust(p, mf, dwf)
        self.assertLess(abs(adj['A'][idx.month == 7].mean() / adj['A'][idx.month == 1].mean() - 1), 0.05)

    def test_reproduces_partner_suez_tanker_breaks(self):
        # real-data regression check against reports/tanker_disruption_report.md §3
        d = pd.read_csv('data/portwatch_chokepoints_global (1).csv', parse_dates=['date'])
        p = d.pivot_table(index='date', columns='portname', values='n_tanker').asfreq('D')
        mf, dwf = seasonal_factors(p, mask={'Strait of Hormuz': '2026-02-28'})
        w = seasonal_adjust(p, mf, dwf)['Suez Canal'].resample('W').mean()
        ks, _, _ = mean_breaks(w.values)
        starts = {(w.index[k] - pd.Timedelta(days=6)).date().isoformat() for k in ks}
        self.assertTrue({'2022-03-28', '2024-01-08'} <= starts)
```

- [ ] **Step 2: Run the tests and check they fail**

Run: `.venv/bin/python -m unittest tests.test_econ_detect -v`
Expected: ERROR `ModuleNotFoundError: No module named 'econ'`

- [ ] **Step 3: Implement `econ/detect.py`**

- **Copied verbatim from `tanker_eda.ipynb` cell 24:** `lrv`, `cusum`, `binseg`.
- **`mean_breaks`:** your partner's `breaks()` with two options:
  - `rule='ratio'` keeps their `|mu[i+1]/mu[i]-1| >= min_move` merge.
  - `rule='sd'` merges while `|mu[i+1]-mu[i]| < min_move * np.std(x)`.
  - `alpha` and `minseg` are passed through to `binseg`.
- **`variance_breaks(r)`:** `binseg` on `e = (r - r.mean())**2`, with no practical filter. This *is* the Sansó–Aragó–Carrion κ₂ statistic: the CUSUM of squared residuals normalised by the Bartlett LRV of the squares, compared with sup|Brownian bridge|. Add the comment `# ponytail: ICSS without the step-3 refinement pass; add it if neighbouring breaks look duplicated`.
- **`seasonal_factors`:** cells 13 and 25 of `tanker_eda.ipynb`:
  - centred 365-day trend on 2019–2025, values NaN from each `mask` date onward
  - Friedman tests, with BH across columns
  - month factors kept only if annual q < 0.05, else 1.0, floored at 0.1
  - weekday factors kept only if weekly q < 0.05, else 1.0
  - returns `(month_factors indexed 1..12, weekday_factors indexed 0..6)`
- **`seasonal_adjust`:** `p / mf[month] / dwf[weekday]`, column-wise, as in cell 25.

- [ ] **Step 4: Run the tests and check they pass**

Run: `.venv/bin/python -m unittest tests.test_econ_detect -v`
Expected: 6 tests OK

- [ ] **Step 5: Commit**

```bash
git add econ/__init__.py econ/detect.py tests/test_econ_detect.py
git commit -m "Lift partner's CUSUM detector into econ.detect, add variance breaks"
```

---

### Task 2: Freeze the event list (before any outcome data is loaded)

**Files:**
- Create: `econ/events.py`
- Test: `tests/test_econ_events.py`
- Output: `data/transmission_events.csv`

**Interfaces:**
- Consumes: `seasonal_factors`, `seasonal_adjust`, `mean_breaks` (Task 1)
- Produces:
  - `HEADLINE: list[tuple[str, str, str]]`, with entries `(event_id, date, channel)`
  - `CONTAINER_CHOKES: list[str]`
  - `container_events(adj: pd.DataFrame) -> pd.DataFrame`
  - `build_event_list(adj_container: pd.DataFrame) -> pd.DataFrame`, with columns `event_id, date, channel, chokepoint, pct_change, q, source`
  - `to_trading_day(dates, calendar: pd.DatetimeIndex) -> pd.DatetimeIndex`

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_econ_events.py
import unittest, numpy as np, pandas as pd
from econ.events import HEADLINE, build_event_list, container_events, to_trading_day

class EventTests(unittest.TestCase):
    def test_headline_events_fixed(self):
        self.assertEqual([h[1] for h in HEADLINE], ['2022-03-28', '2024-01-01', '2026-03-02'])
        self.assertEqual({h[2] for h in HEADLINE}, {'tanker'})

    def test_container_events_keep_only_large_significant_breaks(self):
        idx = pd.date_range('2019-01-01', '2024-12-31', freq='D')
        rng = np.random.default_rng(0)
        suez = np.where(idx < '2022-06-01', 50, 25) + rng.normal(0, 2, len(idx))
        small = 50 + np.where(idx < '2022-06-01', 0, 2) + rng.normal(0, 2, len(idx))  # 4% move
        adj = pd.DataFrame({'Suez Canal': suez, 'Cape of Good Hope': small}, index=idx)
        ev = container_events(adj)
        self.assertEqual(list(ev.chokepoint), ['Suez Canal'])
        self.assertTrue((ev.q < 0.01).all() and (ev.pct_change.abs() >= 15).all())

    def test_build_event_list_schema(self):
        idx = pd.date_range('2019-01-01', '2020-12-31', freq='D')
        ev = build_event_list(pd.DataFrame({'Suez Canal': 50.0}, index=idx))
        self.assertEqual(list(ev.columns), ['event_id', 'date', 'channel', 'chokepoint', 'pct_change', 'q', 'source'])
        self.assertEqual((ev.channel == 'tanker').sum(), 3)

    def test_non_trading_day_maps_forward(self):
        cal = pd.DatetimeIndex(['2024-01-01', '2024-01-02', '2024-01-05'])
        out = to_trading_day(['2024-01-03', '2024-01-01'], cal)
        self.assertEqual(list(out), [pd.Timestamp('2024-01-05'), pd.Timestamp('2024-01-01')])
```

- [ ] **Step 2: Run the tests and check they fail**

Run: `.venv/bin/python -m unittest tests.test_econ_events -v`
Expected: ERROR `cannot import name 'HEADLINE'`

- [ ] **Step 3: Implement `econ/events.py`**

- **`HEADLINE`:** `[('russia_2022','2022-03-28','tanker'), ('red_sea_2024','2024-01-01','tanker'), ('hormuz_2026','2026-03-02','tanker')]`, with `source='partner report'`.
- **`CONTAINER_CHOKES`:** `['Suez Canal','Bab el-Mandeb Strait','Strait of Hormuz','Cape of Good Hope','Malacca Strait']`.
- **`container_events`:** for each of those columns present in `adj`:
  - weekly means → `mean_breaks(rule='ratio', min_move=0.15)`
  - pool all break p-values → BH → keep q < 0.01
  - date = `w.index[k] - 6 days`, as your partner does
  - `pct_change = 100*(mu[i+1]/mu[i]-1)`
  - `event_id = f'container_{chokepoint_slug}_{date}'`, `channel='container'`, `source='CUSUM n_container'`
- **`to_trading_day`:** `calendar[calendar.searchsorted(pd.to_datetime(dates))]`.

- [ ] **Step 4: Run the tests and check they pass**

Run: `.venv/bin/python -m unittest tests.test_econ_events -v`
Expected: 4 tests OK

- [ ] **Step 5: Generate and freeze the event list**

Run a one-off command:

```bash
.venv/bin/python -c "
import pandas as pd
from econ.detect import seasonal_factors, seasonal_adjust
from econ.events import build_event_list
d = pd.read_csv('data/portwatch_chokepoints_global (1).csv', parse_dates=['date'])
p = d.pivot_table(index='date', columns='portname', values='n_container').asfreq('D')
mf, dwf = seasonal_factors(p, mask={'Strait of Hormuz': '2026-02-28'})
build_event_list(seasonal_adjust(p, mf, dwf)).to_csv('data/transmission_events.csv', index=False)
print(pd.read_csv('data/transmission_events.csv'))"
```

Expected: 3 tanker rows plus N container rows. The Red Sea break (Bab el-Mandeb or the Cape, around Dec 2023 to Jan 2024) should be among the container rows. If it is not, stop and report; do not tune parameters.

- [ ] **Step 6: Commit (this is the freeze)**

```bash
git add econ/events.py tests/test_econ_events.py data/transmission_events.csv
git commit -m "Freeze transmission event list before loading outcome series"
```

---

### Task 3: Data acquisition and loaders

**Files:**
- Create: `scripts/download_transmission_data.py`, `econ/data.py`
- Modify: `requirements.txt` (add `openpyxl  # GSCPI .xlsx`)
- Test: `tests/test_econ_data.py`

**Interfaces:**
- Consumes: nothing
- Produces:
  - **Daily loaders**, each returning a `pd.Series` with a sorted, unique `DatetimeIndex`, float values, and the name shown:
    - `load_brent()` → 'Brent'
    - `load_nifty()` → 'NIFTY'
    - `load_sensex()` → 'SENSEX'
    - `load_inr()` → 'INRUSD'
    - `load_tbill()` → 'TBILL91'
  - **Daily frames:**
    - `load_doca() -> pd.DataFrame`: date × commodity, all-India average retail price
    - `load_chokepoints(var: str) -> pd.DataFrame`: date × chokepoint, `asfreq('D')`
    - `load_india_ports(var: str) -> pd.Series`: daily sum over `ISO3 == 'IND'`, named `f'arrivals_{var}'`
  - **Monthly loaders** (`MS` index):
    - `load_cpi() -> pd.DataFrame` with columns `general, fuel_light, transport_comm`
    - `load_wpi() -> pd.Series` 'WPI_fuel'
    - `load_gscpi() -> pd.Series` 'GSCPI'
  - **Helper:** `splice(old: pd.Series, new: pd.Series) -> pd.Series`

**Target raw files** (the download script writes them; the loaders read them):

| File | Source |
|---|---|
| `data/DEXINUS.csv` | `https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXINUS` (missing values are `.`) |
| `data/GSCPI.xlsx` | NY Fed GSCPI page, data download |
| `data/FBIL_tbill91.csv` | FBIL T-bill benchmark history |
| `data/doca_retail/*.csv` | DoCA price monitoring reports |
| `data/CPI_india.csv` | MOSPI |
| `data/WPI_fuel.csv` | Office of the Economic Adviser |

- [ ] **Step 1: Write the download script and fetch the data**
  - FRED and GSCPI are fetched automatically with `requests`.
  - FBIL, DoCA, MOSPI and OEA: try to automate. If a site needs interactive forms or CAPTCHAs, the script prints manual-download steps with the exact target path, and you **stop and ask the user** to download those files.
  - Record in the script's docstring: the URL used, the date accessed, and the history start date actually obtained (spec §10: if FBIL starts after 2019, use what exists and note it).
  - Confirm that DoCA has no fuel items. If it does have any, note them; do not change the design.

- [ ] **Step 2: Write the failing tests**

```python
# tests/test_econ_data.py
import unittest, os, pandas as pd
from econ import data

DAILY = [('load_brent', 'Brent', 'data/BRENT_spot.xls'), ('load_nifty', 'NIFTY', 'data/NIFTY50.csv'),
         ('load_inr', 'INRUSD', 'data/DEXINUS.csv'), ('load_tbill', 'TBILL91', 'data/FBIL_tbill91.csv')]

class LoaderTests(unittest.TestCase):
    def test_daily_loader_contract(self):
        for fn, name, path in DAILY:
            with self.subTest(fn):
                if not os.path.exists(path): self.skipTest(f'{path} not downloaded')
                s = getattr(data, fn)()
                self.assertEqual(s.name, name); self.assertIsInstance(s.index, pd.DatetimeIndex)
                self.assertTrue(s.index.is_monotonic_increasing and s.index.is_unique)
                self.assertEqual(s.dtype.kind, 'f')

    def test_india_ports_sums_indian_ports_only(self):
        s = data.load_india_ports('tanker')
        self.assertEqual(s.name, 'arrivals_tanker'); self.assertGreater(s.mean(), 0)

    def test_splice_rescales_old_base_at_overlap(self):
        old = pd.Series([100., 110., 120.], index=pd.date_range('2025-01-01', periods=3, freq='MS'))
        new = pd.Series([50., 55.], index=pd.date_range('2025-03-01', periods=2, freq='MS'))
        s = data.splice(old, new)
        self.assertEqual(list(s.index), list(pd.date_range('2025-01-01', periods=4, freq='MS')))
        self.assertAlmostEqual(s['2025-03-01'], 50.); self.assertAlmostEqual(s['2025-02-01'], 110 * 50 / 120)

    def test_monthly_loaders_have_unique_month_index(self):
        for fn in ['load_cpi', 'load_wpi', 'load_gscpi']:
            with self.subTest(fn):
                try: x = getattr(data, fn)()
                except FileNotFoundError: self.skipTest(fn)
                self.assertTrue(x.index.is_unique); self.assertEqual(x.index.freqstr, 'MS')
```

- [ ] **Step 3: Run the tests and check they fail**

Run: `.venv/bin/python -m unittest tests.test_econ_data -v`
Expected: ERROR `cannot import name 'data'`

- [ ] **Step 4: Implement `econ/data.py`**

- **Paths** are relative to the repo root via `Path(__file__).parents[1] / 'data'`.
- **Reused loaders:**
  - `load_brent`: the `eia()` helper from `oil_prices_econometrics.ipynb`
  - `load_nifty` / `load_sensex`: `yahoo()` from the same notebook
- **`splice`:** multiply `old` by `new[first_overlap] / old[first_overlap]`, keep the rescaled `old` before the overlap, and use `new` from the overlap onward. If MOSPI or OEA publish a re-based series inside 2019–2026, `load_cpi` / `load_wpi` must splice it.

- [ ] **Step 5: Run the tests and check they pass**

Run: `.venv/bin/python -m unittest tests.test_econ_data -v`
Expected: all tests OK, with skips only for files the user has not yet downloaded. List any skips in the commit message.

- [ ] **Step 6: Commit**

```bash
git add scripts/download_transmission_data.py econ/data.py tests/test_econ_data.py requirements.txt
git add data/DEXINUS.csv data/GSCPI.xlsx data/FBIL_tbill91.csv data/doca_retail data/CPI_india.csv data/WPI_fuel.csv  # only the files that exist
git commit -m "Add free-source downloaders and loaders for transmission study"
```

---

### Task 4: Daily variables and calendar alignment

**Files:**
- Create: `econ/series.py`
- Test: `tests/test_econ_series.py`

**Interfaces:**
- Consumes: Task 1 (`seasonal_adjust` output), Task 3 loaders
- Produces:
  - `CHOKES = ['Suez Canal','Bab el-Mandeb Strait','Strait of Hormuz','Cape of Good Hope']`
  - `CAPE_EXTRA_NM: dict[str, float]`
  - `trailing7(adj: pd.DataFrame) -> pd.DataFrame`
  - `disruption_index(adj7: pd.DataFrame, weight_year=2019) -> pd.Series`
  - `reroute_share(adj7: pd.DataFrame) -> pd.Series`
  - `reroute_proxy(adj7: pd.DataFrame, vessel: str) -> pd.Series`
  - `brent_inr(brent: pd.Series, inr: pd.Series) -> pd.Series` (name 'BrentINR')
  - `doca_index(prices: pd.DataFrame, weights: dict[str, float] | None = None) -> pd.Series`
  - `trading_calendar(nifty: pd.Series, start='2019-01-01', end='2026-08-21') -> pd.DatetimeIndex`
  - `align_daily(series: dict[str, pd.Series], calendar: pd.DatetimeIndex) -> pd.DataFrame`
  - `gapfill(df: pd.DataFrame, limit=3) -> tuple[pd.DataFrame, int]`
  - `to_monthly(s: pd.Series | pd.DataFrame)`

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_econ_series.py
import unittest, numpy as np, pandas as pd
from econ import series as S

def frame(vals: dict, start='2019-01-01', n=900):
    idx = pd.date_range(start, periods=n, freq='D')
    return pd.DataFrame({k: (v(idx) if callable(v) else v) for k, v in vals.items()}, index=idx)

class SeriesTests(unittest.TestCase):
    def test_trailing7_uses_past_only(self):
        f = frame({'A': lambda i: np.arange(len(i), dtype=float)})
        t = S.trailing7(f)
        self.assertAlmostEqual(t['A'].iloc[10], np.mean(range(4, 11)))

    def test_disruption_index_rises_after_drop_and_is_direction_free(self):
        base = lambda i: 20 + np.random.default_rng(0).normal(0, 1, len(i))
        drop = lambda i: np.where(i < '2020-06-01', 20, 5) + np.random.default_rng(1).normal(0, 1, len(i))
        f = S.trailing7(frame({'Suez Canal': drop, 'Bab el-Mandeb Strait': base,
                               'Strait of Hormuz': base, 'Cape of Good Hope': base}))
        d = S.disruption_index(f)
        self.assertGreater(d['2020-06-15'], 3 * d['2020-05-15'])
        self.assertTrue(d['2019-01-01':'2019-06-28'].isna().all())  # needs 180 days of past

    def test_reroute_share(self):
        f = frame({'Suez Canal': 30.0, 'Cape of Good Hope': 10.0})
        self.assertAlmostEqual(S.reroute_share(f).iloc[-1], 0.25)

    def test_brent_inr_nan_on_us_holiday(self):
        idx = pd.date_range('2024-07-03', periods=3, freq='D')
        b = pd.Series([80., np.nan, 81.], idx); r = pd.Series([83., 83.1, 83.2], idx)
        out = S.brent_inr(b, r)
        self.assertTrue(np.isnan(out.iloc[1])); self.assertAlmostEqual(out.iloc[0], 80 * 83)

    def test_gapfill_fills_three_not_four(self):
        idx = pd.date_range('2024-01-01', periods=10, freq='D')
        df = pd.DataFrame({'a': [1, np.nan, np.nan, np.nan, 5, np.nan, np.nan, np.nan, np.nan, 10.]}, idx)
        out, n = S.gapfill(df)
        self.assertEqual(n, 6); self.assertNotIn(pd.Timestamp('2024-01-09'), out.index)

    def test_doca_index_equal_weight_log_changes(self):
        idx = pd.date_range('2024-01-01', periods=3, freq='D')
        p = pd.DataFrame({'rice': [10., 11., 11.], 'dal': [20., 20., 22.]}, idx)
        ix = S.doca_index(p)
        self.assertAlmostEqual(ix.iloc[0], 100.)
        self.assertAlmostEqual(np.log(ix.iloc[2] / 100), (np.log(1.1) + np.log(1.1)) / 2)

    def test_align_daily_no_fill(self):
        cal = pd.DatetimeIndex(['2024-01-01', '2024-01-02'])
        out = S.align_daily({'x': pd.Series([1.], pd.DatetimeIndex(['2024-01-01']))}, cal)
        self.assertTrue(np.isnan(out.loc['2024-01-02', 'x']))
```

- [ ] **Step 2: Run the tests and check they fail**

Run: `.venv/bin/python -m unittest tests.test_econ_series -v`
Expected: ERROR `cannot import name 'series'`

- [ ] **Step 3: Implement `econ/series.py`**

- **`trailing7`:** `rolling(7, min_periods=5).mean()`.
- **`disruption_index`:**
  - For each column in `CHOKES` that is present, standardise against the past year: `m = x.shift(1).rolling(365, min_periods=180)`, then `z = (x - m.mean()) / m.std()`.
  - Weights `w_c` are each column's mean over `weight_year`, divided by the sum of those means.
  - Index = `Σ w_c·|z_c| / Σ w_c`, where the sum runs only over the columns non-NaN that day.
  - Name it 'D'.
- **`reroute_share`:** `cape / (cape + suez)`.
- **`reroute_proxy`:** `reroute_share * CAPE_EXTRA_NM[vessel]`.
  - Approximate values: tanker = 4800 nm (Ras Tanura–Rotterdam, Cape vs Suez) and container = 3400 nm (Shanghai–Rotterdam). Check both against a cited distance source in a comment.
  - These are scale constants only. Every test is scale-invariant, and a comment must say so.
- **`doca_index`:**
  - Per commodity, take `diff(log(price))` against its previous non-NaN observation.
  - Each day, average across the commodities observed that day, using `weights` (renormalised over those present). If `weights` is None, use equal weights.
  - Then `100*exp(cumsum)`.
  - The weights dict `DOCA_CPI_WEIGHTS` goes in this module, filled from the MOSPI CPI 2012 item weights for the commodities that map to a CPI item. Commodities with no mapping get the mean weight. *Spec call.*
- **`trading_calendar`:** the NIFTY dates in `[start, end]`.
- **`gapfill`:** `ffill(limit=3)`, then `dropna()`. Return the number of cells filled.
- **`to_monthly`:** `resample('MS').mean()`.

- [ ] **Step 4: Run the tests and check they pass**

Run: `.venv/bin/python -m unittest tests.test_econ_series -v`
Expected: 7 tests OK

- [ ] **Step 5: Commit**

```bash
git add econ/series.py tests/test_econ_series.py
git commit -m "Add daily transmission variables and calendar alignment"
```

---

### Task 5: Part A, the reference paper's battery

**Files:**
- Create: `econ/battery.py`
- Test: `tests/test_econ_battery.py`

**Interfaces:**
- Consumes: nothing from earlier tasks (pure functions on pandas objects)
- Produces:
  - `describe(df: pd.DataFrame) -> pd.DataFrame`, with rows `mean, sd, min, max, skew, kurt, jb, jb_p`
  - `unit_roots(s: pd.Series) -> dict`, with keys `adf_lvl, adf_lvl_p, pp_lvl, pp_lvl_p, kpss_lvl, kpss_lvl_p, adf_d1, adf_d1_p, pp_d1, pp_d1_p, kpss_d1, kpss_d1_p`
  - `integration_order(s: pd.Series) -> int`
  - `stationary_form(s: pd.Series, log: bool) -> pd.Series`
  - `lag_order(df: pd.DataFrame, maxlags: int, exog: pd.DataFrame | None = None) -> dict`, with keys `lr, fpe, aic, bic, hqic`
  - `johansen(df: pd.DataFrame, k_ar_diff: int, dummies: pd.DataFrame | None = None) -> pd.DataFrame`, with columns `r, trace, trace_crit95, maxeig, maxeig_crit95`
  - `granger(df: pd.DataFrame, caused: str, causing: str, lags: int, exog: pd.DataFrame | None = None) -> dict`, returning `{'F', 'p'}`
  - `toda_yamamoto(df_levels: pd.DataFrame, caused: str, causing: str, p: int, dmax: int = 1) -> dict`, returning `{'W', 'p'}`
  - `zivot_andrews_test(s: pd.Series) -> dict`, returning `{'stat', 'p', 'break_date'}`

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_econ_battery.py
import unittest, numpy as np, pandas as pd
from econ import battery as B

idx = pd.date_range('2019-01-01', periods=1500, freq='B')
rng = np.random.default_rng(0)
rw = pd.Series(np.cumsum(rng.normal(0, 1, 1500)) + 100, idx)
wn = pd.Series(rng.normal(0, 1, 1500), idx)
x = rng.normal(0, 1, 1500); y = np.r_[0, 0.8 * x[:-1]] + rng.normal(0, .5, 1500)
lead = pd.DataFrame({'x': x, 'y': y}, idx)

class BatteryTests(unittest.TestCase):
    def test_integration_orders(self):
        self.assertEqual(B.integration_order(rw), 1); self.assertEqual(B.integration_order(wn), 0)

    def test_stationary_form_keeps_I0_and_diffs_I1(self):
        pd.testing.assert_series_equal(B.stationary_form(wn, log=False), wn)
        self.assertAlmostEqual(B.stationary_form(rw, log=True).iloc[1], np.log(rw.iloc[1] / rw.iloc[0]))

    def test_granger_direction(self):
        self.assertLess(B.granger(lead, 'y', 'x', 2)['p'], 1e-6)
        self.assertGreater(B.granger(lead, 'x', 'y', 2)['p'], 0.01)

    def test_toda_yamamoto_direction_on_levels(self):
        lv = lead.cumsum()
        self.assertLess(B.toda_yamamoto(lv, 'y', 'x', 2)['p'], 1e-6)

    def test_johansen_rank_one_for_cointegrated_pair(self):
        a = rw.values; b = 2 * a + rng.normal(0, 1, 1500)
        j = B.johansen(pd.DataFrame({'a': a, 'b': b}, idx), k_ar_diff=1)
        self.assertGreater(j.loc[0, 'trace'], j.loc[0, 'trace_crit95'])
        self.assertLess(j.loc[1, 'trace'], j.loc[1, 'trace_crit95'])

    def test_lag_order_keys(self):
        self.assertEqual(set(B.lag_order(lead, 5)), {'lr', 'fpe', 'aic', 'bic', 'hqic'})

    def test_zivot_andrews_finds_level_break(self):
        s = pd.Series(np.r_[rng.normal(0, 1, 500), rng.normal(5, 1, 500)], idx[:1000])
        r = B.zivot_andrews_test(s)
        self.assertLess(r['p'], 0.05); self.assertLess(abs((r['break_date'] - idx[500]).days), 30)

    def test_describe_rows(self):
        self.assertEqual(list(B.describe(lead).index), ['mean', 'sd', 'min', 'max', 'skew', 'kurt', 'jb', 'jb_p'])
```

- [ ] **Step 2: Run the tests and check they fail**

Run: `.venv/bin/python -m unittest tests.test_econ_battery -v`
Expected: ERROR `cannot import name 'battery'`

- [ ] **Step 3: Implement `econ/battery.py`**

- **`unit_roots`:** `arch.unitroot` `ADF`, `PhillipsPerron` and `KPSS`, with `trend='c'`, on the levels and on `diff().dropna()`.
- **`integration_order`:**
  - 0 if ADF and PP both reject at 5% in levels.
  - Otherwise 1 if both reject on the first difference.
  - Otherwise 2.
- **`stationary_form`:** if `integration_order(s) == 0`, return `s` unchanged. Otherwise return `np.log(s).diff()` if `log` else `s.diff()`.
- **`lag_order`:** `VAR(df, exog).select_order(maxlags)` gives `aic`, `bic`, `hqic` and `fpe`. `lr` is the sequential modified LR test (Sims), the one EViews uses as "LR" in the paper's Table 3:
  - Fit every order on the same sample, i.e. drop the first `maxlags` rows.
  - Going from `p = maxlags` down to 1, compute `LR = (T - (1 + k·p))·(log|Σ_{p-1}| − log|Σ_p|)` against `χ²(k²)`.
  - Return the first `p` that rejects at 5%, or 0 if none does.
- **`johansen`:**
  - If `dummies` is given, first replace each column by its OLS residual on `[1, dummies]`. Add the comment `# ponytail: partialling out dummies shifts Johansen critical values (Johansen–Mosconi–Nielsen 2000); stated in the report`.
  - Then run `coint_johansen(df, det_order=0, k_ar_diff)`, with `lr1 / cvt[:,1]` for trace and `lr2 / cvm[:,1]` for max-eigen.
- **`granger`:** `VAR(df[[caused, causing]], exog).fit(lags).test_causality(caused, [causing], kind='f')` → `test_statistic`, `pvalue`.
- **`toda_yamamoto`:**
  - OLS of `caused` on a constant plus lags 1..`p+dmax` of both columns.
  - Wald χ² test that the `causing` lags 1..`p` are zero: `OLS.wald_test(R, use_f=False, scalar=True)`.
- **`zivot_andrews_test`:** `statsmodels.tsa.stattools.zivot_andrews(s.dropna(), regression='c', autolag='AIC')`. `break_date` is `s.dropna().index[bpidx]`.

- [ ] **Step 4: Run the tests and check they pass**

Run: `.venv/bin/python -m unittest tests.test_econ_battery -v`
Expected: 8 tests OK

- [ ] **Step 5: Commit**

```bash
git add econ/battery.py tests/test_econ_battery.py
git commit -m "Add Part A test battery (unit roots, lag order, Johansen, Granger, TY, ZA)"
```

---

### Task 6: Part B, Chow tests, event windows and the permutation test

**Files:**
- Create: `econ/breaktests.py`
- Test: `tests/test_econ_breaktests.py`

**Interfaces:**
- Consumes: nothing (series are already on the trading calendar)
- Produces:
  - `chow(y: pd.Series, event: pd.Timestamp, k: int, half: int = 60, what: str = 'mean') -> dict`, with keys `statistic, p, sign, n, note`
  - `event_window(r: pd.Series, event: pd.Timestamp, est=(-120, -21), win=(0, 5)) -> dict`, with keys `car, t, p_t, p_sign, z_rank, p_rank, sign, note`
  - `stouffer(signed_z: list[float]) -> tuple[float, float]`
  - `permutation_alignment(break_pos: list[int], event_pos: list[int], n: int, horizon: int = 60, n_perm: int = 10000, seed: int = 0) -> dict`, returning `{'observed', 'p'}`

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_econ_breaktests.py
import unittest, numpy as np, pandas as pd
from econ import breaktests as T

idx = pd.date_range('2020-01-01', periods=600, freq='B')
rng = np.random.default_rng(0)

class BreakTestTests(unittest.TestCase):
    def test_chow_detects_mean_shift_with_sign(self):
        y = pd.Series(np.r_[rng.normal(0, 1, 300), rng.normal(1, 1, 300)], idx)
        r = T.chow(y, idx[300], k=0)
        self.assertLess(r['p'], 0.01); self.assertEqual(r['sign'], 1); self.assertEqual(r['n'], 120)

    def test_chow_variance_mode(self):
        y = pd.Series(np.r_[rng.normal(0, 1, 300), rng.normal(0, 3, 300)], idx)
        self.assertLess(T.chow(y, idx[300], k=0, what='var')['p'], 0.01)

    def test_chow_window_beyond_data_is_nan_not_truncated(self):
        y = pd.Series(rng.normal(0, 1, 600), idx)
        r = T.chow(y, idx[550], k=20)
        self.assertTrue(np.isnan(r['p'])); self.assertEqual(r['note'], 'window beyond data')

    def test_zero_variance_window_is_nan(self):
        y = pd.Series(5.0, idx)
        self.assertEqual(T.chow(y, idx[300], k=0)['note'], 'zero variance')
        self.assertEqual(T.event_window(y, idx[300])['note'], 'zero variance')

    def test_event_window_detects_jump(self):
        r = pd.Series(rng.normal(0, 0.01, 600), idx); r.iloc[300:306] += 0.03
        out = T.event_window(r, idx[300])
        self.assertLess(out['p_t'], 0.01); self.assertLess(out['p_rank'], 0.05); self.assertEqual(out['sign'], 1)

    def test_stouffer(self):
        z, p = T.stouffer([1.96, 1.96, 1.96])
        self.assertAlmostEqual(z, 1.96 * np.sqrt(3), places=6)

    def test_permutation_aligned_vs_random(self):
        ev = [100, 400, 700]
        aligned = T.permutation_alignment([110, 420, 730], ev, n=3000)
        self.assertEqual(aligned['observed'], 3); self.assertLess(aligned['p'], 0.05)
        far = T.permutation_alignment([300, 600, 900], ev, n=3000)
        self.assertGreater(far['p'], 0.5)
```

- [ ] **Step 2: Run the tests and check they fail**

Run: `.venv/bin/python -m unittest tests.test_econ_breaktests -v`
Expected: ERROR `cannot import name 'breaktests'`

- [ ] **Step 3: Implement `econ/breaktests.py`**

**`chow`**
1. `i = y.index.searchsorted(event) + k`. The window is positions `[i-half, i+half)`. If it falls outside `[0, len(y))`, return NaNs with note `'window beyond data'`.
2. Drop NaNs inside the window. If fewer than 80% of `2*half` observations remain, return NaNs with note `'too many missing'`.
3. Set `z = y_w` for `what='mean'`, or `(y_w - y_w.mean())**2` for `'var'`. If `z.std() == 0`, return NaNs with note `'zero variance'`.
4. Run OLS `z ~ 1 + post`, where `post = position ≥ i`, with HAC covariance and `maxlags = int(4*(n/100)**(2/9))`.
5. `statistic` is the t on `post`, `p` is its p-value, `sign = int(np.sign(coef))`, `note = ''`.

**`event_window`**
- Estimation and event windows are trading-day offsets from `i = r.index.searchsorted(event)`. If either window falls outside the data, return NaNs with note `'window beyond data'`. If the estimation SD is 0, return NaNs with note `'zero variance'`.
- `AR = r - mean(r_est)`, `L = win[1]-win[0]+1`, `car = Σ AR_win`.
- `t = car / (sd_est·√L)`, and `p_t` is two-sided with `t(df=n_est-1)`.
- `p_sign = scipy.stats.binomtest(#(AR_win > 0), L, 0.5).pvalue`.
- **Corrado rank test:**
  - Rank the ARs over est ∪ win with `rankdata` (average ranks).
  - `K̄ = (N+1)/2` and `S_K = sqrt(mean((K-K̄)²))` over all N.
  - `z_rank = Σ_win(K-K̄) / (√L·S_K)`, and `p_rank` is two-sided normal.
- `sign = int(np.sign(car))`.

**`stouffer`:** `z = Σz/√n`, with `p` two-sided normal. The caller converts each per-event result to a signed z as `sign·norm.isf(p/2)`.

**`permutation_alignment`**
- `stat(ev)` = the number of breaks `b` for which some `e` satisfies `0 ≤ b−e ≤ horizon`.
- Null: draw `offset ~ U{0..n-1}` from `np.random.default_rng(seed)`, set `ev' = (ev+offset) % n`, and repeat `n_perm` times.
- `p = (1 + #(null ≥ obs)) / (1 + n_perm)`.

- [ ] **Step 4: Run the tests and check they pass**

Run: `.venv/bin/python -m unittest tests.test_econ_breaktests -v`
Expected: 7 tests OK

- [ ] **Step 5: Commit**

```bash
git add econ/breaktests.py tests/test_econ_breaktests.py
git commit -m "Add Part B tests: Chow, event windows, Stouffer pooling, break-timing permutation"
```

---

### Task 7: Link table, BH correction and verdicts

**Files:**
- Create: `econ/results.py`
- Test: `tests/test_econ_results.py`

**Interfaces:**
- Consumes: nothing (it works on result rows)
- Produces:
  - `LINKS: list[dict]`, with keys `id, chain, x (list[str]), y (str), sign (+1/-1), freq ('D'/'M')`
  - `RESULT_COLUMNS = ['family','link','test','x','y','event','lag','window','statistic','p','q','sign','note']`
  - `add_bh(res: pd.DataFrame) -> pd.DataFrame`
  - `link_verdict(res: pd.DataFrame, link: dict, n_container_events: int) -> str`
  - `verdicts(res: pd.DataFrame, n_container_events: int) -> pd.DataFrame`, with columns `link, chain, x, y, verdict`

**`LINKS`, copied from spec §6.1.** The spec's T3 and S1 each cover two series, so here they are split: T3 is primary on WPI with CPI as T3b, and S1 is split by vessel type.

| id | chain | x | y | sign | freq |
|---|---|---|---|---|---|
| T1 | tanker | D_tanker, R_tanker | Brent | +1 | D |
| T2 | tanker | Brent | INRUSD | +1 | D |
| T3 | tanker | BrentINR | WPI_fuel | +1 | M |
| T3b | tanker | BrentINR | CPI_fuel_light | +1 | M |
| T4 | tanker | BrentINR | TBILL91 | +1 | D |
| T5 | tanker | BrentINR | NIFTY | −1 | D |
| C1 | container | D_container, R_container | DOCA_nonfuel | +1 | D |
| C2 | container | DOCA_nonfuel | TBILL91 | +1 | D |
| C3 | container | D_container, R_container | NIFTY | −1 | D |
| S1t | side | D_tanker | arrivals_tanker | −1 | D |
| S1c | side | D_container | arrivals_container | −1 | D |

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_econ_results.py
import unittest, numpy as np, pandas as pd
from econ.results import LINKS, RESULT_COLUMNS, add_bh, link_verdict

L = {l['id']: l for l in LINKS}
def row(**kw):
    base = dict.fromkeys(RESULT_COLUMNS, np.nan); base.update(note=''); base.update(kw); return base

class ResultTests(unittest.TestCase):
    def test_links_match_spec(self):
        self.assertEqual([l['id'] for l in LINKS], ['T1','T2','T3','T3b','T4','T5','C1','C2','C3','S1t','S1c'])
        self.assertEqual(L['T5']['sign'], -1); self.assertEqual(L['T3']['freq'], 'M')

    def test_bh_within_family_only(self):
        res = pd.DataFrame([row(family='chow', p=0.01), row(family='chow', p=0.04), row(family='granger', p=0.04)])
        q = add_bh(res).q.tolist()
        self.assertAlmostEqual(q[1], 0.04); self.assertAlmostEqual(q[2], 0.04); self.assertAlmostEqual(q[0], 0.02)

    def test_supported_needs_granger_and_two_events_with_right_sign(self):
        g = row(family='granger', link='T1', test='granger', x='D_tanker', y='Brent', q=0.001)
        ev = [row(family='chow', link='T1', test='chow_mean', y='Brent', event=e, q=0.01, sign=s)
              for e, s in [('russia_2022', 1), ('red_sea_2024', 1), ('hormuz_2026', -1)]]
        self.assertEqual(link_verdict(pd.DataFrame([g] + ev), L['T1'], 3), 'supported')
        self.assertEqual(link_verdict(pd.DataFrame([g] + ev[1:]), L['T1'], 3), 'partially supported')
        self.assertEqual(link_verdict(pd.DataFrame(ev[2:]), L['T1'], 3), 'not supported')

    def test_reverse_direction_granger_does_not_count(self):
        g = row(family='granger', link='T2', test='granger', x='INRUSD', y='Brent', q=0.001)
        self.assertEqual(link_verdict(pd.DataFrame([g]), L['T2'], 3), 'not supported')

    def test_container_needs_one_event_when_fewer_than_two_exist(self):
        g = row(family='granger', link='C1', test='granger', x='R_container', y='DOCA_nonfuel', q=0.01)
        e = row(family='event_window', link='C1', test='car_t', y='DOCA_nonfuel', event='c1', q=0.01, sign=1)
        self.assertEqual(link_verdict(pd.DataFrame([g, e]), L['C1'], 1), 'supported')

    def test_variance_rows_never_count_for_sign(self):
        g = row(family='granger', link='T4', test='granger', x='BrentINR', y='TBILL91', q=0.01)
        v = [row(family='chow', link='T4', test='chow_var', event=e, q=0.001, sign=1) for e in ['a', 'b']]
        self.assertEqual(link_verdict(pd.DataFrame([g] + v), L['T4'], 3), 'partially supported')
```

- [ ] **Step 2: Run the tests and check they fail**

Run: `.venv/bin/python -m unittest tests.test_econ_results -v`
Expected: ERROR `cannot import name 'LINKS'`

- [ ] **Step 3: Implement `econ/results.py`**

- **`add_bh`:** within each `family`, set `q = false_discovery_control(p)` on the non-NaN `p` values. Rows with NaN `p` keep NaN `q`.
- **`link_verdict`** follows spec §7:
  - **Criterion 1:** any row with `family == 'granger'` (the `test` column distinguishes `granger` from `toda_yamamoto`), `link == id`, `x ∈ link.x`, `y == link.y` and `q < 0.05`.
  - **Criterion 2:** count the distinct `event` values among rows with `link == id`, `family ∈ {'chow','event_window','monthly'}`, a `test` not ending in `_var`, `q < 0.05` and `sign == link.sign`.
    - Require ≥ 2 if `chain == 'tanker'`, or if `chain == 'container'` and `n_container_events ≥ 2`. Otherwise require ≥ 1.
    - Side links use the tanker rule.
  - Both criteria → `'supported'`. One → `'partially supported'`. Neither → `'not supported'`.
- **`verdicts`:** one row per link, built with `link_verdict`.

- [ ] **Step 4: Run the tests and check they pass**

Run: `.venv/bin/python -m unittest tests.test_econ_results -v`
Expected: 6 tests OK

- [ ] **Step 5: Commit**

```bash
git add econ/results.py tests/test_econ_results.py
git commit -m "Add link table, BH families and pre-registered verdict rule"
```

---

### Task 8: End-to-end run script

**Files:**
- Create: `scripts/run_transmission_tests.py`
- Outputs:
  - `data/transmission_daily.csv` (the aligned panel)
  - `data/transmission_results.csv` (`RESULT_COLUMNS` + `verdict`)
  - `data/transmission_verdicts.csv`
  - `data/transmission_partA.csv` (descriptives, unit roots, lag orders, Johansen tables, stacked with a `section` column)

**Interfaces:**
- Consumes: everything in Tasks 1–7
- Produces: the CSVs above. Each section is a function `section_*(panel, events) -> list[dict]` (rows in `RESULT_COLUMNS`) inside this one script.

- [ ] **Step 1: Write the script with this exact flow**

1. **Events:** if `data/transmission_events.csv` exists, read it. If it is missing, or `--rebuild-events` is passed, exit with a message pointing to Task 2. *The script never writes the event list.*
2. **Disruption variables.** For `n_tanker` and `n_container`:
   - `seasonal_factors` (mask Hormuz from `'2026-02-28'`) → `seasonal_adjust` → `trailing7`
   - → `D_<vessel>` and `R_<vessel>`, plus `arrivals_<vessel>` from `trailing7` of `load_india_ports`
3. **Outcome series.** Load them, compute `BrentINR` and `DOCA_nonfuel = doca_index(load_doca(), DOCA_CPI_WEIGHTS)`, and add the edible-oils sub-index as `DOCA_edible_oils`.
4. **Panel.** `align_daily` on `trading_calendar(load_nifty())`. Map event dates with `to_trading_day`. Save `transmission_daily.csv`.
5. **Part A,** per chain (tanker: `D_tanker, R_tanker, Brent, BrentINR, INRUSD, TBILL91, NIFTY, SENSEX`; container: `D_container, R_container, DOCA_nonfuel, TBILL91, NIFTY`):
   - `describe` on the stationary forms; `unit_roots` and `integration_order` per series
   - `log=True` for: Brent, BrentINR, INRUSD, NIFTY, SENSEX, DOCA_*, arrivals_*, CPI, WPI
   - `log=False` for: TBILL91, D_*, R_*
   - `lag_order(maxlags=10)`; use `bic` as the lag for Granger
   - `johansen` on the I(1) members, run twice: once without dummies, once with step dummies (0/1 from each headline event date)
   - for every daily link and every `x` in it: `granger(x→y)` and `granger(y→x)` on `gapfill`ed stationary forms, plus `toda_yamamoto` on `gapfill`ed levels (log where `log=True`), with `p = bic` lag and `dmax = 1`
   - store `n_filled` in `note`
6. **B1:** `zivot_andrews_test` on every panel series. Family `zivot_andrews`. Put `break_date` in the `event` column.
7. **B2:** for each daily link `y` (on its stationary form):
   - for each qualifying event (tanker links and side links: the 3 headline events; container links: the container events)
   - for `k ∈ {0, 5, 20, 60}` and `what ∈ {'mean', 'var'}`
   - → `chow`, with `test = f'chow_{what}'`
8. **B3:** for each outcome series:
   - prices and yields (Brent, BrentINR, INRUSD, TBILL91, NIFTY) → `variance_breaks` on stationary forms
   - D_* and DOCA changes → `mean_breaks(weekly means, rule='sd', min_move=0.5)`, with break positions mapped back to trading-day positions
   - pool the breaks per chain, then run `permutation_alignment` per chain against that chain's events, with `n = len(calendar)`
9. **B4:** `event_window` on the stationary forms of Brent, BrentINR, INRUSD, TBILL91, NIFTY, DOCA_nonfuel and DOCA_edible_oils, for each qualifying event and `win ∈ {(0, 5), (0, 20)}`.
   - Emit three rows per combination: `test ∈ {'car_t', 'sign', 'corrado'}`.
   - Also emit a `stouffer` pooled row per series and window, with `event = 'pooled'`.
   - Tag rows with the link whose `y` is that series (T1 for Brent, T2 for INRUSD, T4 for TBILL91, T5 for NIFTY, C1 for DOCA_nonfuel).
10. **Monthly (§6.6),** family `monthly`:
    - `to_monthly` of BrentINR, D_*, R_*; `load_wpi`, `load_cpi`
    - `unit_roots`; `lag_order(maxlags=6)`; `granger` and `toda_yamamoto` for T3 / T3b, recorded with `family = 'granger'` so they count for criterion 1
    - `chow` at event months with `half = 12` and `k ∈ {0, 1, 3}` (`family = 'monthly'`, `test = 'chow_mean'` / `'chow_var'`)
    - GSCPI correlation with monthly `R_container`, reported as a Part A diagnostic row
11. **Finish:** `add_bh`, then `verdicts`. Write the CSVs and print the verdict table.

- [ ] **Step 2: Run it end to end**

Run: `.venv/bin/python scripts/run_transmission_tests.py`
Expected:
- It exits with code 0 and prints 11 verdict rows.
- `data/transmission_results.csv` has no empty `family` or `link` (except Part A diagnostics).
- Every NaN `p` has a non-empty `note`.

- [ ] **Step 3: Check the review-focus conditions on real output**

Run:
```bash
.venv/bin/python -c "
import pandas as pd; r = pd.read_csv('data/transmission_results.csv')
print(r[r.p.isna()].note.value_counts()); assert r[r.p.isna()].note.notna().all()
print(r[(r.event=='hormuz_2026') & (r.lag==60)][['test','y','note']].head())"
```
Expected: the Hormuz rows with `lag == 60` show `window beyond data`. NaN `p` rows always carry a note.

- [ ] **Step 4: Run the full test suite**

Run: `.venv/bin/python -m unittest discover -s tests -v`
Expected: all tests pass, including the existing `test_api` and `test_network`.

- [ ] **Step 5: Commit**

```bash
git add scripts/run_transmission_tests.py data/transmission_daily.csv data/transmission_results.csv data/transmission_verdicts.csv data/transmission_partA.csv
git commit -m "Run transmission test battery end to end"
```

---

### Task 9: Presentation notebook and report

**Files:**
- Create: `notebooks/transmission_tests.ipynb`, `reports/transmission_report.md`

**Interfaces:**
- Consumes: the CSVs from Task 8 (read-only; the notebook recomputes nothing)

- [ ] **Step 1: Notebook.** Follow the existing notebooks' style: markdown sections with a **"Reading the table"** note under each result. The sections:
  0. Data and coverage, including the actual start date of each series
  1. Event list, with the D index for both vessel types plotted and the event lines marked
  2. Part A tables: descriptives (laid out as paper Table 2), unit roots, lag orders (as paper Table 3), Johansen with and without dummies, Granger + TY matrix per link
  3. Zivot–Andrews
  4. Chow
  5. Permutation
  6. Event windows: per event and pooled
  7. Monthly T3 and cross-check
  8. Verdict table

  Use the dataviz skill for the plots. Write the notes from the actual numbers; use "helps predict" wording.

- [ ] **Step 2: Report** `reports/transmission_report.md`, in the structure of `reports/tanker_disruption_report.md`:
  1. Summary verdict table (one row per link)
  2. Data and sources, with access dates and history starts
  3. Method, mirroring spec §6, with the decision rule quoted from §7
  4. Results per link
  5. Caveats: all of spec §8, plus the Johansen dummy critical-value caveat, the ICSS step-3 simplification, and any data skips or limits from Task 3
  6. Next steps: VECM and simultaneous equations, as in the paper

- [ ] **Step 3: Check the report against the CSV**

Run: `.venv/bin/python -c "import pandas as pd; print(pd.read_csv('data/transmission_verdicts.csv').to_string())"`
Expected: every verdict in the report's summary table matches this output exactly.

- [ ] **Step 4: Commit**

```bash
git add notebooks/transmission_tests.ipynb reports/transmission_report.md
git commit -m "Add transmission test notebook and report"
```
