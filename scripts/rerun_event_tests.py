"""Rerun the event-by-event tests on the revised seven-event catalogue, with a false-alarm check
of every test on ordinary (non-event) dates. Writes data/transmission/rerun_*.csv only.

Event dates come from news reports; expected signs were fixed before the first run. The re-closure
date was moved from 8 to 12 July (confirmed by a wire report) after the first run; both are tested.
The catalogue itself was revised after the first results had been seen.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from econ import stat as S  # noqa: E402

OUT = ROOT / 'data' / 'transmission'

# id, label, episode, direction (+1 disruption, -1 reopening), news date, traffic date, alternative news date
EVENTS = [
    ('ever_given', 'Ever Given', 'Ever Given', 1, '2021-03-23', '2021-03-23', None),
    ('russia', 'Russia', 'Russia', 1, '2022-02-24', '2022-03-28', None),
    ('red_sea', 'Red Sea', 'Red Sea', 1, '2023-12-15', '2024-01-01', None),
    ('hormuz_close', 'Hormuz closure', '2026 war', 1, '2026-02-28', '2026-03-02', None),
    ('hormuz_open', 'Hormuz reopening', '2026 war', -1, '2026-06-14', '2026-06-20', None),
    ('hormuz_reclose', 'Hormuz re-closure', '2026 war', 1, '2026-07-12', '2026-07-09', '2026-07-08'),
    ('saudi', 'Saudi blockade', '2026 war', 1, '2026-07-20', '2026-07-22', None),
]

oil = pd.read_csv(OUT / 'oil_panel.csv', index_col=0, parse_dates=True)
india = pd.read_csv(OUT / 'india_panel.csv', index_col=0, parse_dates=True)

# ------------------------------------------------------------------ event study
R_oil = pd.DataFrame({c: np.log(oil[c]).diff() for c in ['Brent', 'WTI', 'OPEC', 'Gold', 'SP500']})
R_oil['Brent_WTI'], R_oil['OPEC_Brent'] = oil.Brent_WTI.diff(), oil.OPEC_Brent.diff()
R_ind = pd.DataFrame({c: np.log(india[c]).diff() for c in ['INRUSD', 'NIFTY', 'SENSEX']})
R_ind['SP500_prev'] = np.log(india.SP500_prev).diff()
SERIES = {'Brent': 'oil', 'WTI': 'oil', 'OPEC': 'oil', 'Brent_WTI': 'oil', 'OPEC_Brent': 'oil', 'Gold': 'oil',
          'SP500': 'oil', 'INRUSD': 'india', 'NIFTY': 'india', 'SENSEX': 'india'}
EXPECTED = {'Brent': 1, 'WTI': 1, 'OPEC': 1, 'Brent_WTI': 1, 'OPEC_Brent': 0, 'Gold': 1, 'SP500': -1,
            'INRUSD': 1, 'NIFTY': -1, 'SENSEX': -1}
EST = (-120, -21)
WINDOWS = {'pre [-20,-1]': (-20, -1), 'short [0,+5]': (0, 5), 'medium [0,+20]': (0, 20)}
PRIMARY_WINDOWS = ['short [0,+5]', 'medium [0,+20]']


def window_test(series, date, window, model):
    cal = SERIES[series]
    r = (R_oil if cal == 'oil' else R_ind)[series]
    market = R_oil.SP500 if cal == 'oil' else R_ind.SP500_prev
    return S.event_window(r, r.index.searchsorted(date), EST, WINDOWS[window],
                          market=market if model == 'market' else None)


def bh_by(df, by, p, q):
    df[q] = np.nan
    for _, g in df.groupby(by):
        df.loc[g.index, q] = S.bh(g[p]).values
    return df


rows = []
for eid, label, episode, direction, news, traffic, alt in EVENTS:
    dates = {'news': news}
    if traffic != news:
        dates['traffic'] = traffic
    if alt:
        dates['alternative news'] = alt
    for date_type, d in dates.items():
        for s in SERIES:
            for wn in WINDOWS:
                for model in ['mean', 'market']:
                    if model == 'market' and s == 'SP500':
                        continue
                    out = window_test(s, pd.Timestamp(d), wn, model)
                    rows.append(dict(event=eid, short=label, episode=episode, date_type=date_type, date=d, series=s,
                                     window=wn, model=model, expected=EXPECTED[s] * direction, **out))
res = pd.DataFrame(rows)
res['primary'] = ((res.date_type == 'news') & ((res.model == 'market') | (res.series == 'SP500'))
                  & res.window.isin(PRIMARY_WINDOWS))
# family = one event, one date type, primary specification or the rest
for t in ['t', 'emp']:
    res = bh_by(res, ['event', 'date_type', 'primary'], f'p_{t}', f'q_{t}')
res['significant'] = res.q_emp < .05
res['right_sign'] = (res.expected == 0) | (res.sign == res.expected)
res.to_csv(OUT / 'rerun_event_window.csv', index=False)

# ------------------------------------------------------------------ ordinary dates
news_dates = [pd.Timestamp(e[4]) for e in EVENTS]


def ordinary(index, gap):
    """Positions further than `gap` rows from every event news date."""
    keep = np.ones(len(index), bool)
    for d in news_dates:
        keep[np.abs(np.arange(len(index)) - index.searchsorted(d)) <= gap] = False
    return np.flatnonzero(keep)


calib = []
cal_rows = []
base = R_oil.index
for i in ordinary(base, 20):
    d = base[i]
    fam = []
    for s in SERIES:
        for wn in PRIMARY_WINDOWS:
            out = window_test(s, d, wn, 'mean' if s == 'SP500' else 'market')
            fam.append((out['p_t'], out['p_emp'], out['p_rank'], out['p_sign']))
    fam = np.array(fam, float)
    if np.isfinite(fam).all(1).sum() < 14:
        continue
    cal_rows.append(dict(date=d, tests=int(np.isfinite(fam[:, 0]).sum()),
                         t_raw=int((fam[:, 0] < .05).sum()), emp_raw=int((fam[:, 1] < .05).sum()),
                         t_bh=int((S.bh(fam[:, 0]) < .05).sum()), emp_bh=int((S.bh(fam[:, 1]) < .05).sum()),
                         rank_raw=int((fam[:, 2] < .05).sum()), rank_bh=int((S.bh(fam[:, 2]) < .05).sum()),
                         sign_raw=int((fam[:, 3] < .05).sum()), sign_bh=int((S.bh(fam[:, 3]) < .05).sum())))
c = pd.DataFrame(cal_rows)
e4 = res[res.primary & (res.event == 'hormuz_close')]
flags = int((e4.q_emp < .05).sum())
print('E4 empirical flags:', flags, 'of', len(e4), '| ordinary dates with at least as many:', int((c.emp_bh >= flags).sum()),
      'of', len(c), '| most flags on one date:', int(c.emp_bh.max()))
c.to_csv(OUT / 'rerun_calibration_by_date.csv', index=False)
for name, raw, adj in [('event study, t-test', 't_raw', 't_bh'), ('event study, empirical', 'emp_raw', 'emp_bh'),
                       ('event study, Corrado rank', 'rank_raw', 'rank_bh'), ('event study, sign test', 'sign_raw', 'sign_bh')]:
    calib.append(dict(test=name, ordinary_dates=len(c), uncorrected_rate=c[raw].sum() / c.tests.sum(),
                      corrected_rate=c[adj].sum() / c.tests.sum(), dates_with_any_flag=(c[adj] > 0).mean()))
print('event study calibration done')


# ------------------------------------------------------------------ shift tests, judged against ordinary dates
def empirical_p(observed, null):
    null = null[np.isfinite(null)]
    if not np.isfinite(observed) or not len(null):
        return np.nan
    return (1 + (np.abs(null) >= abs(observed)).sum()) / (1 + len(null))


def shift_family(name, specs, date_types, half=60):
    """specs: list of (key dict, function(position) -> (statistic, size, parametric p), index)."""
    grids = []
    for key, fun, index in specs:
        grid = np.full((len(index), 3), np.nan)
        for pos in range(half, len(index) - half + 1):
            grid[pos] = fun(pos)
        grids.append(grid)

    def at(pos_list, exclude_pos):
        out = []
        for (key, fun, index), grid, pos, ex in zip(specs, grids, pos_list, exclude_pos):
            stat, size, p = fun(pos)
            keep = np.abs(np.arange(len(index)) - ex) > half
            p1, p2 = empirical_p(stat, grid[keep, 0]), empirical_p(size, grid[keep, 1])
            # both the studentised statistic and the size of the shift must be rare
            out.append(dict(**key, statistic=stat, size=size, p_parametric=p, p_stat=p1, p_size=p2,
                            p_emp=np.nan if np.isnan(p1) or np.isnan(p2) else max(p1, p2)))
        return out

    rows = []
    for eid, label, episode, direction, news, traffic, alt in EVENTS:
        dates = {'news': news}
        if 'traffic' in date_types and traffic != news:
            dates['traffic'] = traffic
        if alt:
            dates['alternative news'] = alt
        for date_type, d in dates.items():
            positions = [index.searchsorted(pd.Timestamp(d)) for _, _, index in specs]
            for r in at(positions, positions):
                rows.append(dict(event=eid, short=label, episode=episode, date_type=date_type, **r))
    df = pd.DataFrame(rows)
    # family = one event: all series, delays and the news and traffic dates (alternative date separate)
    df['alternative'] = df.date_type == 'alternative news'
    df = bh_by(df, ['event', 'alternative'], 'p_emp', 'q_emp')
    df = bh_by(df, ['event', 'alternative'], 'p_parametric', 'q_parametric')

    index0 = specs[0][2]
    n_dates = tests = raw_par = raw_emp = adj_par = adj_emp = any_emp = 0
    for i in ordinary(index0, half):
        if i < half or i > len(index0) - 2 * half:
            continue
        positions = [index.searchsorted(index0[i]) for _, _, index in specs]
        fam = pd.DataFrame(at(positions, positions)).dropna(subset=['p_emp', 'p_parametric'])
        if fam.empty:
            continue
        qp, qe = S.bh(fam.p_parametric), S.bh(fam.p_emp)
        n_dates += 1
        tests += len(fam)
        raw_par += (fam.p_parametric < .05).sum()
        raw_emp += (fam.p_emp < .05).sum()
        adj_par += (qp < .05).sum()
        adj_emp += (qe < .05).sum()
        any_emp += (qe < .05).any()
    calib.append(dict(test=f'{name}, standard formula', ordinary_dates=n_dates, uncorrected_rate=raw_par / tests,
                      corrected_rate=adj_par / tests, dates_with_any_flag=np.nan))
    calib.append(dict(test=f'{name}, empirical', ordinary_dates=n_dates, uncorrected_rate=raw_emp / tests,
                      corrected_rate=adj_emp / tests, dates_with_any_flag=any_emp / n_dates))
    print(name, 'done')
    return df


# spread level shifts (Chow on levels; before = 60 days, after starts k days later)
def chow_fun(y, k):
    def fun(pos):
        r = S.chow(y, pos, k, 60, 'mean')
        return (r['statistic'], r['coef'], r['p']) if r['note'] == '' else (np.nan, np.nan, np.nan)
    return fun


spread = {s: oil[s] for s in ['Brent_WTI', 'OPEC_Brent']}
specs = [(dict(series=s, k=k), chow_fun(y, k), y.index) for s, y in spread.items() for k in [0, 5, 20, 60]]
shifts = shift_family('spread level shift', specs, ['news', 'traffic'])
shifts.to_csv(OUT / 'rerun_spread_shift.csv', index=False)

# variance change (Brown-Forsythe)
X = {'Brent': np.log(oil.Brent).diff(), 'WTI': np.log(oil.WTI).diff(), 'OPEC': np.log(oil.OPEC).diff(),
     'Brent_WTI': oil.Brent_WTI.diff(), 'OPEC_Brent': oil.OPEC_Brent.diff(), 'Gold': np.log(oil.Gold).diff(),
     'SP500': np.log(oil.SP500).diff(),
     **{c: np.log(india[c]).diff() for c in ['INRUSD', 'NIFTY', 'SENSEX']}}


def var_fun(y):
    def fun(pos):
        r = S.variance_change(y, pos, 60)
        if r['note'] != '' or not r['ratio'] > 0:
            return np.nan, np.nan, np.nan
        return r['statistic'], np.log(r['ratio']), r['p']
    return fun


var = shift_family('variance change', [(dict(series=s), var_fun(y), y.index) for s, y in X.items()], ['news'])
var['ratio'] = np.exp(var['size'])
var.to_csv(OUT / 'rerun_variance.csv', index=False)

# correlation change (Fisher z)
Ri = pd.DataFrame({c: np.log(india[c]).diff() for c in ['INRUSD', 'NIFTY']})
for c in ['Brent', 'SP500', 'Gold']:
    Ri[c] = np.log(india[f'{c}_prev']).diff()
PAIRS = [('Brent', 'NIFTY'), ('Brent', 'INRUSD'), ('Brent', 'SP500'), ('Brent', 'Gold')]


def corr_fun(a, b):
    def fun(pos):
        r = S.corr_change(Ri[a], Ri[b], pos, 60)
        return (r['z'], r['r_post'] - r['r_pre'], r['p']) if r['note'] == '' else (np.nan, np.nan, np.nan)
    return fun


corr = shift_family('correlation change', [(dict(series=f'{a} ~ {b}'), corr_fun(a, b), Ri.index) for a, b in PAIRS],
                    ['news'])
corr.to_csv(OUT / 'rerun_correlation.csv', index=False)

calib = pd.DataFrame(calib)
calib.to_csv(OUT / 'rerun_calibration.csv', index=False)

# ------------------------------------------------------------------ summary
pd.set_option('display.width', 220)
print('\nFALSE-ALARM CHECK ON ORDINARY DATES')
print(calib.to_string(index=False, float_format=lambda v: f'{v:.3f}'))

show = res[res.primary | ((res.date_type != 'news') & ((res.model == 'market') | (res.series == 'SP500'))
                          & res.window.isin(PRIMARY_WINDOWS))].copy()
# prices as percentages; spreads stay in USD per barrel
spread_series = show.series.isin(['Brent_WTI', 'OPEC_Brent'])
show['value'] = np.where(spread_series, show.car, 100 * np.expm1(show.car.astype(float)))
print('\nEVENT STUDY, primary: significant under the empirical test (q<0.05)')
cols = ['short', 'date_type', 'series', 'window', 'value', 'q_emp', 'right_sign']
print(show[show.primary & show.significant][cols].to_string(index=False, float_format=lambda v: f'{v:.3f}'))
print('\nEVENT STUDY, primary: only under the t-test (q<0.05)')
print(show[show.primary & ~show.significant & (show.q_t < .05)][cols + ['q_t']].to_string(index=False, float_format=lambda v: f'{v:.3f}'))
print('\nEVENT STUDY, other dates (traffic / alternative): significant under the empirical test')
print(show[~show.primary & show.significant][cols].to_string(index=False, float_format=lambda v: f'{v:.3f}'))
print('\nPRIMARY TABLE, medium window, news date (value; * empirical, + t only)')
m = show[show.primary & (show.window == 'medium [0,+20]')].copy()
m['cell'] = [f'{v:+.1f}' + ('*' if s else '+' if qt < .05 else '') for v, s, qt in zip(m.value, m.significant, m.q_t)]
order = [e[1] for e in EVENTS]
print(m.pivot(index='series', columns='short', values='cell').reindex(list(SERIES))[order].to_string())
m = show[show.primary & (show.window == 'short [0,+5]')].copy()
m['cell'] = [f'{v:+.1f}' + ('*' if s else '+' if qt < .05 else '') for v, s, qt in zip(m.value, m.significant, m.q_t)]
print('\nPRIMARY TABLE, short window')
print(m.pivot(index='series', columns='short', values='cell').reindex(list(SERIES))[order].to_string())

for title, df, extra in [('SPREAD LEVEL SHIFTS', shifts, ['series', 'k', 'size']), ('VARIANCE', var, ['series', 'ratio']),
                         ('CORRELATION', corr, ['series', 'size'])]:
    print(f'\n{title}: significant against ordinary dates (q<0.05)')
    print(df[df.q_emp < .05][['short', 'date_type'] + extra + ['p_stat', 'p_size', 'q_emp']].to_string(index=False, float_format=lambda v: f'{v:.4f}'))
    print(f'   tests: {df.p_emp.notna().sum()}, not testable: {df.p_emp.isna().sum()}, '
          f'significant by standard formula: {(df.q_parametric < .05).sum()}, uncorrected empirical p<0.05: {(df.p_emp < .05).sum()}')
    if title == 'SPREAD LEVEL SHIFTS':
        print(df[df.p_emp < .05][['short', 'date_type'] + extra + ['p_stat', 'p_size', 'q_emp']].to_string(index=False, float_format=lambda v: f'{v:.4f}'))
