"""Remaining event-dependent tests on the seven-event catalogue.

Variance Chow tests, before/after Granger tests, break-timing permutation test, pooled (Stouffer)
tests, cointegration with step dummies at the revised shift dates (wild bootstrap), and the shipping
evidence behind each event. Reads rerun_event_window.csv, so run rerun_event_tests.py first.
Writes data/transmission/rerun_*.csv only.
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))
from econ import detect as D  # noqa: E402
from econ import stat as S  # noqa: E402
import run_extra_tests as X0  # noqa: E402

warnings.filterwarnings('ignore')
OUT = ROOT / 'data' / 'transmission'
NEWS = {'Ever Given': '2021-03-23', 'Russia': '2022-02-24', 'Red Sea': '2023-12-15', 'Hormuz closure': '2026-02-28',
        'Hormuz reopening': '2026-06-14', 'Hormuz re-closure': '2026-07-12', 'Saudi blockade': '2026-07-20'}
TRAFFIC = {'Ever Given': '2021-03-23', 'Russia': '2022-03-28', 'Red Sea': '2024-01-01', 'Hormuz closure': '2026-03-02',
           'Hormuz reopening': '2026-06-20', 'Hormuz re-closure': '2026-07-09', 'Saudi blockade': '2026-07-22'}
news = pd.to_datetime(pd.Series(NEWS))
part = sys.argv[1] if len(sys.argv) > 1 else 'main'

oil = pd.read_csv(OUT / 'oil_panel.csv', index_col=0, parse_dates=True)
india = pd.read_csv(OUT / 'india_panel.csv', index_col=0, parse_dates=True)

if part == 'main':
    X = {'Brent': np.log(oil.Brent).diff(), 'WTI': np.log(oil.WTI).diff(), 'OPEC': np.log(oil.OPEC).diff(),
         'Brent_WTI': oil.Brent_WTI.diff(), 'OPEC_Brent': oil.OPEC_Brent.diff(), 'Gold': np.log(oil.Gold).diff(),
         'SP500': np.log(oil.SP500).diff(),
         **{c: np.log(india[c]).diff() for c in ['INRUSD', 'NIFTY', 'SENSEX']}}

    # 1. variance Chow tests, judged by the formula and against ordinary dates (both statistic and size)
    grids = {}
    for s, x in X.items():
        for k in [0, 5, 20, 60]:
            g = np.full((len(x), 3), np.nan)
            for pos in range(60, len(x) - 60 - k + 1):
                r = S.chow(x, pos, k, 60, 'var')
                if r['note'] == '':
                    g[pos] = r['statistic'], r['coef'], r['p']
            grids[s, k] = g
    rows = []
    for e, d in news.items():
        for date_type, date in [('news', d), ('traffic', pd.Timestamp(TRAFFIC[e]))]:
            if date_type == 'traffic' and date == d:
                continue
            for (s, k), g in grids.items():
                x = X[s]
                pos = x.index.searchsorted(date)
                r = S.chow(x, pos, k, 60, 'var')
                if r['note'] != '':
                    continue
                keep = np.abs(np.arange(len(x)) - pos) > 60
                ps = []
                for col, obs in [(0, r['statistic']), (1, r['coef'])]:
                    null = g[keep, col][np.isfinite(g[keep, col])]
                    ps.append((1 + (np.abs(null) >= abs(obs)).sum()) / (1 + len(null)))
                rows.append(dict(short=e, date_type=date_type, series=s, k=k, p_parametric=r['p'], p_emp=max(ps)))
    v = pd.DataFrame(rows)
    for col in ['p_parametric', 'p_emp']:
        v[col.replace('p_', 'q_')] = v.groupby('short')[col].transform(lambda p: S.bh(p).values)
    v.to_csv(OUT / 'rerun_variance_chow.csv', index=False)
    stat = np.concatenate([g[:, 2][np.isfinite(g[:, 2])] for g in grids.values()])
    print('variance Chow: tests', len(v), '| formula q<.05:', (v.q_parametric < .05).sum(), '| empirical q<.05:',
          (v.q_emp < .05).sum(), '| formula rate on all dates p<.05:', round(float((stat < .05).mean()), 3))

    # 2. Granger tests in 120-day windows before and after each news date
    STp = pd.read_csv(OUT / 'stationary_panel.csv', index_col=0, parse_dates=True)
    links = [('D_tanker', 'Brent'), ('D_tanker', 'Brent_WTI'), ('Brent', 'INRUSD'), ('Brent', 'NIFTY')]
    rows = []
    for e, d in news.items():
        pos = STp.index.searchsorted(d)
        for side, sl in [('before', slice(max(pos - 120, 0), pos)), ('after', slice(pos, pos + 120))]:
            for x, y in links:
                z = STp.iloc[sl][[y, x]].ffill(limit=3).dropna()
                p = S.granger(z, y, x, 2)['p'] if len(z) >= 100 else np.nan
                rows.append(dict(short=e, side=side, link=f'{x} -> {y}', n=len(z), p=p))
    g = pd.DataFrame(rows)
    g['q'] = g.groupby('short').p.transform(lambda p: S.bh(p).values)
    g.to_csv(OUT / 'rerun_granger_subsample.csv', index=False)
    print(g[g.p < .05].to_string(index=False), '\n   testable:', g.p.notna().sum(), 'of', len(g))

    # 3. do volatility breaks follow the events more often than chance?
    cal = india.index
    pos_of = lambda dates: [cal.searchsorted(pd.Timestamp(d)) for d in dates]
    breaks, listed = [], []
    for s in ['Brent', 'INRUSD', 'NIFTY']:
        r = (X[s] if s != 'Brent' else X[s].reindex(cal)).dropna()
        lo, hi = r.quantile([.01, .99])
        idx = r.index[D.variance_breaks(r.clip(lo, hi).values)[0]]
        listed += [(s, i.date()) for i in idx]
        breaks += pos_of(idx)
    sb = pd.read_csv(OUT / 'spread_breaks.csv', parse_dates=['break_date'])
    breaks += pos_of(sb[(sb.spread == 'Brent_WTI') & (sb['sample'] == 'full sample')].break_date)
    breaks = sorted(set(breaks))
    perm = []
    for label, dates in [('seven events, news dates', NEWS.values()), ('seven events, traffic dates', TRAFFIC.values())]:
        o = S.permutation_alignment(breaks, pos_of(dates), len(cal), horizon=60)
        perm.append(dict(event_set=label, events=len(list(dates)), outcome_breaks=len(breaks), **o))
    perm = pd.DataFrame(perm)
    perm['q'] = S.bh(perm.p).values
    perm.to_csv(OUT / 'rerun_permutation.csv', index=False)
    print(perm.to_string(index=False))
    print(listed)

    # 4. pooled evidence: all seven events, and the first event of each of the four episodes
    res = pd.read_csv(OUT / 'rerun_event_window.csv')
    res = res[(res.date_type == 'news') & ((res.model == 'market') | (res.series == 'SP500'))]
    first = ['Ever Given', 'Russia', 'Red Sea', 'Hormuz closure']
    pool = []
    for label, sub in [('seven events', res), ('first event per episode', res[res.short.isin(first)])]:
        for (s, w), z in sub.groupby(['series', 'window']):
            # a reopening is expected to move prices the other way, so its sign is flipped before pooling
            direction = np.where(z.short == 'Hormuz reopening', -1, 1)
            zz = [S.signed_z(p, sg * dr) for p, sg, dr in zip(z.p_emp, z.sign, direction)]
            Z, p = S.stouffer(zz)
            pool.append(dict(set=label, series=s, window=w, events=int(np.isfinite(zz).sum()), stouffer_z=Z, p=p))
    pool = pd.DataFrame(pool)
    pool['q'] = pool.groupby('set').p.transform(lambda p: S.bh(p).values)
    pool.to_csv(OUT / 'rerun_pooled.csv', index=False)
    print(pool[(pool.q < .05) | (pool.stouffer_z.abs() > 2)].to_string(index=False))

    # 5. shipping evidence for the two 2026 events judged against the preceding closure regime
    d = pd.read_csv(ROOT / 'data' / 'portwatch_chokepoints_global (1).csv', usecols=['date', 'portname', 'n_tanker'],
                    parse_dates=['date'])
    h = d[d.portname == 'Strait of Hormuz'].set_index('date').n_tanker.sort_index()
    for name, a, b, c, e in [('reopening', '2026-05-18', '2026-06-17', '2026-06-18', '2026-07-08'),
                             ('re-closure', '2026-06-18', '2026-07-08', '2026-07-09', '2026-08-08')]:
        before, after = h[a:b].mean(), h[c:e].mean()
        n0, n1 = len(h[a:b]), len(h[c:e])
        ratio = after / before
        null = (h.rolling(n1).mean().shift(-n1 + 1) / h.rolling(n0).mean().shift(1))[:'2026-01-31'].dropna()
        share = (null >= ratio).mean() if ratio > 1 else (null <= ratio).mean()
        print(f'{name}: {before:.1f} -> {after:.1f} per day ({100 * (ratio - 1):+.0f}%), share of pre-2026 dates as extreme {share:.4f}')

if part == 'coint':
    # 6. Johansen with step dummies at the revised shift events
    P = pd.read_csv(OUT / 'levels_panel.csv', index_col=0, parse_dates=True)
    shifts = [d for e, d in news.items() if e != 'Ever Given']
    steps = pd.DataFrame({f'step_{d.date()}': (P.index >= d).astype(float) for d in shifts}, index=P.index)
    systems = {'Replication': (['SENSEX', 'INRUSD', 'Gold', 'WTI'], 1), 'Tanker chain': (['Brent', 'INRUSD', 'NIFTY'], 1),
               'Container chain': (['R_container', 'NIFTY'], 5)}
    rng = np.random.default_rng(X0.SEED)
    rows, vec = [], []
    from arch.unitroot import ADF
    from statsmodels.tsa.vector_ar.vecm import coint_johansen
    for name, (members, kd) in systems.items():
        Y = pd.DataFrame({c: P[c] if c.startswith('R_') else np.log(P[c]) for c in members}).ffill(limit=3).dropna()
        st = steps.reindex(Y.index)
        for r in range(len(members)):
            obs, p = X0.bootstrap_trace(Y, kd, st, r, rng)
            tab = S.johansen(Y, kd, st)
            rows.append(dict(system=name, rank_null=r, trace=obs, standard_crit95=tab.trace_crit95[r],
                             maxeig=tab.maxeig[r], maxeig_crit95=tab.maxeig_crit95[r], p_boot=p, n=len(Y)))
            print(rows[-1], flush=True)
            if p >= .05:
                break
        Dm = np.column_stack([np.ones(len(Y)), st.values])
        Z = Y.values - Dm @ np.linalg.lstsq(Dm, Y.values, rcond=None)[0]
        comb = Z @ np.real(coint_johansen(pd.DataFrame(Z), 0, kd).evec[:, 0])
        for i, c in enumerate(members):
            vec.append(dict(system=name, series=c, corr_with_vector=np.corrcoef(Z[:, i], comb)[0, 1],
                            adf_series=ADF(Z[:, i], lags=kd).stat, adf_vector=ADF(comb, lags=kd).stat))
        # standard critical values: rank implied by sequential trace tests
        full = S.johansen(Y, kd, st)
        rank = next((i for i in range(len(members)) if full.trace[i] < full.trace_crit95[i]), len(members))
        print(name, 'rank implied by standard critical values:', rank)
    j = pd.DataFrame(rows)
    gh = pd.read_csv(OUT / 'extra_gregory_hansen.csv')  # does not depend on the event catalogue
    first = j[j.rank_null == 0]
    q = S.bh(np.r_[first.p_boot.values, gh.p_boot.values]).values
    j.loc[first.index, 'q_family'] = q[:len(first)]
    gh['q_family'] = q[len(first):]
    j.to_csv(OUT / 'rerun_johansen_bootstrap.csv', index=False)
    gh.to_csv(OUT / 'rerun_gregory_hansen.csv', index=False)
    pd.DataFrame(vec).to_csv(OUT / 'rerun_cointegration_vector.csv', index=False)
    print(j.to_string(index=False))
    print(gh.to_string(index=False))
    print(pd.DataFrame(vec).round(3).to_string(index=False))
