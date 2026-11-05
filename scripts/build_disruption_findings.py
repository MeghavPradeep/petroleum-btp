"""Merge CUSUM mean shifts + spikes (from notebooks/tanker_eda.ipynb section 4) into one annotated findings table."""
import pandas as pd, numpy as np
from scipy import stats

sh = pd.read_csv('data/tanker_mean_shifts.csv', parse_dates=['date'])
sp = pd.read_csv('data/tanker_spikes.csv', parse_dates=['start', 'end', 'peak_day'])
N_DAYS = 2792  # days per chokepoint series, for Bonferroni on spikes

a = pd.DataFrame(dict(
    type='mean_shift', chokepoint=sh.chokepoint, start=sh.date,
    end=sh.date + pd.to_timedelta(sh.new_level_weeks * 7 - 1, 'D'),
    duration_days=sh.new_level_weeks * 7, direction=np.where(sh['pct_change'] > 0, 'up', 'down'),
    level_before=sh.before, level_after_or_peak=sh.after, pct_change=sh['pct_change'],
    test='CUSUM (Newey-West LRV), BH-adjusted', significance=sh.q_value, outcome=sh.outcome, cause=sh.cause))
b = pd.DataFrame(dict(
    type='spike', chokepoint=sp.chokepoint, start=sp.start, end=sp.end, duration_days=sp.days,
    direction=sp.direction, level_before=sp.segment_level, level_after_or_peak=sp.peak_value,
    pct_change=sp.pct_vs_level, test='robust z, Bonferroni p (normal approx)',
    significance=np.minimum(1, 2 * stats.norm.sf(sp.peak_z.abs()) * N_DAYS),
    outcome='transient (back to segment level by ' + sp.end.dt.strftime('%Y-%m-%d') + ')', cause=sp.cause))
f = pd.concat([a, b], ignore_index=True)
f['peak_z'] = pd.concat([pd.Series(np.nan, index=a.index), sp.peak_z.set_axis(b.index + len(a))])

f['cause_source'] = np.select([f.cause.str.contains(r'\[added\]'), f.cause.str.startswith('no match')],
                              ['added: well-documented, not in news CSVs', 'unexplained'], 'news CSV')
f['cause'] = f.cause.str.replace(' [added]', '', regex=False)
f['classification'] = 'real disruption'
f['note'] = ''

def tag(mask, cause=None, source=None, cls=None, note=None):
    for col, v in [('cause', cause), ('cause_source', source), ('classification', cls), ('note', note)]:
        if v is not None: f.loc[mask, col] = v

ms, spk = f.type == 'mean_shift', f.type == 'spike'
yr = lambda s, e: f.start.between(s, e)
tag(ms & f.chokepoint.isin(['Malacca Strait', 'Taiwan Strait', 'Cape of Good Hope', 'Kerch Strait']) & yr('2021-10-15', '2021-12-31'),
    cause='Unexplained Nov-Dec 2021 cluster; route reallocation or chokepoint-boundary change (hypothesis)', source='hypothesis',
    note='Global tanker total has no jump, so not a dataset-wide artefact; Malacca up while Taiwan down')
tag(ms & (f.chokepoint == 'Strait of Hormuz') & yr('2025-09-25', '2025-10-15'),
    cause='Possible lead-in to 2026 Iran war (hypothesis)', source='hypothesis')
tag(ms & (f.chokepoint == 'Yucatan Channel') & yr('2026-03-01', '2026-03-20'),
    cause='More US Gulf exports replacing lost Gulf barrels (hypothesis)', source='hypothesis')
tag(ms & (f.chokepoint == 'Kerch Strait') & yr('2024-11-20', '2024-11-30'),
    note='Break precedes the 15 Dec wreck: timing coincidence, not cause')
tag(spk & (f.chokepoint == 'Strait of Hormuz') & yr('2026-03-01', '2026-08-31'),
    cause='Bursts of transits during the closure (hypothesis, unverified)', source='hypothesis')
tag(spk & (f.chokepoint == 'Kerch Strait'), cls='noise',
    cause='Low-count noise / spring reopening of navigation (base ~1 tanker/day)', source='hypothesis')
tag(spk & f.chokepoint.isin(['Cape of Good Hope', 'Panama Canal', 'Taiwan Strait', 'Makassar Strait']) & yr('2020-01-24', '2020-02-01'),
    cls='likely data artefact', cause='Simultaneous spikes in unrelated straits: likely data/AIS processing artefact', source='hypothesis')
tag(spk & (f.chokepoint == 'Korea Strait') & yr('2022-09-15', '2022-09-20'),
    note='Matched to Hinnamnor by ±14d window; more likely Typhoon Nanmadol (unverified)')
tag(ms & f.outcome.str.contains('pre-break'), note=f.note.where(f.note != '', 'Level later returned to pre-break value'))

sev = lambda x: 'extreme' if x >= 75 else 'severe' if x >= 40 else 'moderate'
f['severity'] = np.where(f.classification == 'real disruption', f['pct_change'].abs().map(sev), '-')
f.loc[f.end > '2026-08-23', 'end'] = pd.Timestamp('2026-08-23')
f = f.sort_values(['type', 'start']).round({'significance': 6, 'pct_change': 1})
cols = ['type', 'chokepoint', 'start', 'end', 'duration_days', 'direction', 'level_before', 'level_after_or_peak',
        'pct_change', 'severity', 'test', 'significance', 'peak_z', 'outcome', 'classification', 'cause', 'cause_source', 'note']
f[cols].to_csv('data/tanker_disruption_findings.csv', index=False, date_format='%Y-%m-%d')
print(f.groupby(['type', 'classification']).size().to_string())
