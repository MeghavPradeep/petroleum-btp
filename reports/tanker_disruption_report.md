# Tanker disruptions at global chokepoints (seasonally adjusted)

**Data:** PortWatch chokepoints, `n_tanker` (daily tanker transits), 28 chokepoints, 2019-01-01 to 2026-08-23.
**Code:** `notebooks/tanker_eda.ipynb` section 4 (detection) and `scripts/build_disruption_findings.py` (merge and annotation).
**Findings table:** `data/tanker_disruption_findings.csv`, 76 rows, one per detected shift or spike.

## 1. Summary

| | Count | Notes |
|---|---|---|
| Mean shifts (lasting level changes) | **23** | All BH q < 0.01 and a level move of at least 15% |
| Spikes: real disruptions | **27** | Robust z ≥ 5, Bonferroni p < 0.001 |
| Spikes: noise | 23 | All in Kerch, on a base of about 1 tanker a day |
| Spikes: likely data artefact | 3 | Simultaneous spikes in unrelated straits, late Jan 2020 |

Three structural events dominate:

1. **Hormuz closure (Mar 2026):** −94%, still in place at the end of the data.
2. **Houthi Red Sea campaign (Jan 2024):** Bab el-Mandeb −52% and Suez −38%, with the Cape of Good Hope +90% as traffic rerouted. Still in place after about 138 weeks.
3. **Russia-sanctions rerouting (Mar 2022):** Suez +50%, Bab el-Mandeb +40%, Gibraltar +24%, Dover +16%.

Most short spikes in East Asia are **typhoons**. Traffic falls 80–100% for 1–6 days, then recovers.

## 2. Method

**Seasonal adjustment.**
- Divide `n_tanker` by the month-of-year factor, only where the annual effect was significant (Friedman test, q < 0.05), and by the weekday factor, only where the weekly effect was significant.
- Factors come from section 3 of the notebook and are floored at 0.1.
- No detrending, because level shifts are what we're trying to detect.

**Mean shifts (CUSUM).**
- Run on weekly means of the adjusted series. The test statistic is `max|S_k| / sqrt(n·σ²_LR)`, where `S_k` is the cumulative sum of deviations from the mean.
- `σ²_LR` is the Newey–West (Bartlett) long-run variance, so serial correlation doesn't inflate significance.
- Under H0 (no change) the statistic follows the sup of a Brownian bridge, i.e. the Kolmogorov distribution, which gives the p-value.
- **Binary segmentation:** split at the most significant point and recurse into each part. Thresholds: α = 0.01 and at least 8 weeks per segment.
- **Practical filter:** keep a break only if the segment mean moves at least 15%. Smaller breaks are merged into their neighbours.
- **Multiple testing:** Benjamini–Hochberg across all breaks.
- **Persistence:** the new level lasts until the next break. It counts as having "returned" if the following segment is within 10% of the pre-break level.

**Spikes.**
- Computed on the daily residual, i.e. the adjusted value minus its segment level.
- Robust z = residual ÷ max(1.4826·MAD, √level). The √level term is a Poisson floor, because MAD is 0 when counts are tiny.
- A spike needs |z| ≥ 5, which is above the Bonferroni cutoff for about 2,800 daily tests at 5% (z ≈ 4.6).
- Each spike's extent is the run of consecutive days with |z| ≥ 2.
- Only run where the mean is at least 5 tankers a day.

**Severity** (by |% change|): moderate is 15–40%, severe is 40–75%, extreme is 75% or more. Rows classified as noise or artefact get no severity.

**How causes were attributed** (`cause_source` column):
- **`news CSV`:** matched by chokepoint and date (±35 days for a break, ±14 for a spike) to `data/tanker_disruption_events.csv` or `data/tanker_disruption_episodes_all.csv`.
- **`added`:** well-documented events that aren't in those CSVs, namely the Russia-sanctions rerouting and named typhoons. They were not web-verified in this round.
- **`hypothesis`:** a plausible mechanism that hasn't been tested.
- **`unexplained`:** no candidate cause.

## 3. Mean shifts

| Start | Chokepoint | Before → after (tankers/day) | Change | Lasted | Outcome | q | Cause (source) |
|---|---|---|---|---|---|---|---|
| 2019-11-25 | Bohai | 28.2 → 37.5 | +33% | 352 wk | persistent | 5e-3 | Unexplained |
| 2020-06-08 | Hormuz | 42.0 → 53.0 | +26% | 278 wk | returned to the earlier level | 5e-5 | Unexplained |
| 2021-11-01 | Cape of Good Hope | 12.3 → 9.5 | −22% | 113 wk | changed again (Houthi) | 2e-6 | Nov–Dec 2021 cluster (hypothesis) |
| 2021-11-08 | Malacca | 65.4 → 81.6 | +25% | 250 wk | persistent | 1e-10 | Nov–Dec 2021 cluster (hypothesis) |
| 2021-11-08 | Kerch | 12.6 → 5.9 | −53% | 70 wk | changed again | 1e-10 | Nov–Dec 2021 cluster (hypothesis) |
| 2021-12-13 | Taiwan | 62.2 → 51.7 | −17% | 245 wk | persistent | 5e-10 | Nov–Dec 2021 cluster (hypothesis) |
| 2022-03-28 | Suez | 16.1 → 24.1 | **+50%** | 93 wk | returned to the earlier level | 9e-9 | Russia-sanctions rerouting (added) |
| 2022-03-28 | Bab el-Mandeb | 17.8 → 24.9 | +40% | 92 wk | changed again (Houthi) | 7e-9 | Russia-sanctions rerouting (added) |
| 2022-03-28 | Gibraltar | 37.9 → 47.0 | +24% | 230 wk | persistent | 1e-10 | Russia-sanctions rerouting (added) |
| 2022-04-11 | Dover | 53.1 → 61.5 | +16% | 228 wk | persistent | 1e-10 | Unexplained. Timing fits Russia rerouting. |
| 2022-09-05 | Windward Passage | 2.3 → 1.8 | −22% | 207 wk | persistent | 3e-7 | Unexplained (low count) |
| 2023-03-13 | Kerch | 5.9 → 1.2 | −80% | 89 wk | changed again | 8e-5 | Unexplained |
| 2024-01-01 | Bab el-Mandeb | 24.9 → 11.9 | **−52%** | 138 wk | persistent | 2e-8 | Houthi Red Sea campaign (CSV) |
| 2024-01-01 | Cape of Good Hope | 9.5 → 18.1 | **+90%** | 138 wk | persistent | 6e-10 | Houthi campaign, rerouting (CSV) |
| 2024-01-08 | Suez | 24.1 → 14.9 | **−38%** | 137 wk | persistent | 2e-3 | Houthi Red Sea campaign (CSV) |
| 2024-01-29 | Yucatán | 22.1 → 25.7 | +17% | 110 wk | changed again | 4e-8 | Unexplained |
| 2024-02-19 | Mindoro | 4.0 → 3.2 | −20% | 131 wk | persistent | 8e-4 | Unexplained (low count) |
| 2024-11-25 | Kerch | 1.2 → 3.3 | +175% | 91 wk | persistent | 2e-3 | CSV match to the Volgoneft wreck, but the break **comes before** the 15 Dec wreck, so this is a timing coincidence |
| 2025-10-06 | Hormuz | 53.0 → 42.1 | −21% | 21 wk | changed again (closure) | 1e-3 | Possible lead-in to the 2026 war (hypothesis) |
| 2025-10-20 | Korea | 64.1 → 54.3 | −15% | 44 wk | persistent | 2e-3 | Unexplained |
| 2025-12-22 | Øresund | 11.8 → 9.9 | −16% | 35 wk | persistent | 9e-3 | Unexplained |
| 2026-03-02 | Hormuz | 42.1 → 2.7 | **−94%** | 25 wk+ | persistent | 5e-3 | US/Israel strikes; IRGC closes Hormuz (CSV) |
| 2026-03-09 | Yucatán | 25.7 → 30.9 | +20% | 24 wk+ | persistent | 5e-3 | More US Gulf exports replacing Gulf barrels (hypothesis) |

## 4. Spikes classified as real disruptions (27)

**Typhoons (East Asia).** These are the clearest group: near-total stoppage for 1–6 days.

| Dates | Chokepoint | Peak vs level | z | Cause (added) |
|---|---|---|---|---|
| 2020-09-01 – 09-06 | Korea | −98% | −6.5 | Typhoons Maysak / Haishen |
| 2022-09-04 – 09-07 | Korea | −100% | −6.6 | Typhoon Hinnamnor |
| 2022-09-17 – 09-20 | Korea | −84% | −5.6 | Matched to Hinnamnor by date window, though more likely Typhoon Nanmadol (unverified) |
| 2023-07-26 – 07-29 | Taiwan | −90%, then a +148% catch-up | −5.3 / +8.5 | Typhoon Doksuri |
| 2023-08-08 – 08-11 | Korea | −98% | −6.5 | Typhoon Khanun |
| 2024-07-24 – 07-26 | Taiwan | −92% | −5.4 | Typhoon Gaemi |
| 2024-10-01 – 10-05 | Taiwan | −96% | −5.6 | Typhoon Krathon |

**Hormuz during the closure (hypothesis: bursts of transits).** Spikes on 2026-04-18 (z 5.8), 04-29 (z 12.2, 21.7 tankers vs a closure level of 2.7) and 06-20 (z 5.4), plus a **17-day run from 06-22 to 07-08** (peak 18.5 tankers a day, z 10.2). These need a news check.

**Unexplained spikes (11).** Most are 1–6 days long.
- Korea: 2019-09-20 (+125%), 2019-10-02 (−78%), 2021-09-15 (−80%). Plausibly typhoons (Tapah, Mitag, Chanthu), but not verified.
- Taiwan: 2023-08-31 (+109%, 6 days), 2023-10-04 (−87%), 2025-07-05 (−88%), 2025-11-10 (−87%).
- Tsugaru: 2019-01-25, 2025-02-15 and 2026-01-15, all about +200% for 1–2 days in winter. These look like storm-delayed queues clearing.
- Dover 2019-04-30 (−75%); Cape of Good Hope 2024-07-11 (+171%); Bohai 2024-09-23 (+185%, 4 days); Panama 2026-07-12 (+182%).

## 5. Spikes classified as noise or artefact (26)

- **Kerch (23 spikes):** the base is about 1.2 tankers a day, so +5 tankers gives z ≥ 5. These cluster in spring 2023 and 2024, which fits the reopening of navigation and the overdispersion of small counts. They are **not disruptions**.
- **Late Jan 2020 (3 spikes):** Panama, Taiwan and the Cape of Good Hope spike within days of each other, with Makassar showing a weaker one. Four unrelated straits at once point to a **data or AIS-processing artefact**.

## 6. Caveats

- **The CSV causes aren't independent evidence.** They were compiled earlier from this same dataset plus news searches, so a match confirms the timing, not the cause.
- **The `added` causes** (Russia rerouting, typhoon names) are well documented but were not web-verified in this round.
- **The Nov–Dec 2021 cluster is the main open question.** Global tanker totals show no jump then, so it isn't a dataset-wide artefact. Malacca rising while Taiwan falls points to route reallocation or a change in a chokepoint's boundary.
- **Break dates are located at weekly resolution** (±1 week). The binary segmentation was tuned in advance (α = 0.01, 8-week minimum, 15% move), not chosen after seeing results.
- **Spike p-values use a normal approximation** to the robust z. Daily counts have fat tails, so treat them as ordinal, not exact.
- **Low-count straits** (Windward, Mindoro, Kerch after 2023) produce statistically significant but economically small shifts.

## 7. CSV columns (`data/tanker_disruption_findings.csv`)

| Column | Meaning |
|---|---|
| `type` | `mean_shift` or `spike` |
| `start`, `end`, `duration_days` | Shift: how long the new level held (until the next break or end of data). Spike: the run of days with \|z\| ≥ 2. |
| `level_before`, `level_after_or_peak` | Seasonally adjusted tankers per day. Shift: the old and new segment means. Spike: the segment level and the peak day's value. |
| `pct_change`, `severity` | Size of the move and its severity bucket |
| `test`, `significance`, `peak_z` | Shift: BH q-value. Spike: Bonferroni p, plus the robust z. |
| `outcome` | Persistence or reversion |
| `classification` | `real disruption`, `noise` or `likely data artefact` |
| `cause`, `cause_source`, `note` | Attributed cause, where it came from, and caveats |

## 8. Next steps

1. Run a news check on the **Nov–Dec 2021 cluster**, and check PortWatch release notes for changes to chokepoint boundaries.
2. Verify the **Hormuz surges during the closure** (Apr–Jul 2026) against news on convoys and escorted transits.
3. Verify the remaining typhoon candidates (Korea, Sep 2019 / Sep 2021) against JMA best-track dates.
