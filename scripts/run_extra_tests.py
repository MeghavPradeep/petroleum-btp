"""Tests that need no new downloads: monthly CPI groups and break-robust cointegration.

All choices below were fixed before the first run.

Run from the repository root:  python scripts/run_extra_tests.py
Writes data/transmission/extra_*.csv.
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from econ import stat as S  # noqa: E402

warnings.filterwarnings('ignore')
DATA, OUT = ROOT / 'data', ROOT / 'data' / 'transmission'
SEED, B_JOH, B_GH = 20261126, 999, 499

# Official CPI 2012=100 combined weights of the groups outside food and fuel.
CORE_WEIGHTS = {'A.2)': 2.38, 'A.3)': 6.53, 'A.4)': 10.07, 'A.6)': 28.32}
CPI_SERIES = {'headline': 'A)', 'fuel_light': 'A.5)', 'transport_comm': 'A.6.3)'}
DRIVERS = ['Brent', 'GSCPI', 'D_tanker', 'D_container', 'R_tanker', 'R_container']


def load_cpi():
    """All-India combined CPI groups, monthly; the 'Final' row wins over 'Provisional'."""
    v = pd.read_excel(DATA / 'CPI - Rural, Urban, Combined.xlsx',
                      sheet_name='CPI - 2012=100 (All India) (1)', header=None)
    d = v.iloc[7:, [1, 2, 3, 8]].copy()
    d.columns = ['month', 'item', 'status', 'index']
    d = d[d.month.astype(str).str.match(r'^[A-Z]{3}-\d{4}')]
    d['date'] = pd.to_datetime(d.month.str.title(), format='%b-%Y')
    d['code'] = d['item'].str.strip().str.split(' ').str[0]
    d['index'] = pd.to_numeric(d['index'], errors='coerce')
    d = d.sort_values('status').drop_duplicates(['date', 'code'], keep='first')
    w = d.pivot(index='date', columns='code', values='index').sort_index()
    out = pd.DataFrame({k: w[c] for k, c in CPI_SERIES.items()})
    out['core'] = sum(w[c] * wt for c, wt in CORE_WEIGHTS.items()) / sum(CORE_WEIGHTS.values())
    return out.astype(float)


def monthly_tests():
    cpi = load_cpi()
    monthly = pd.read_csv(OUT / 'monthly.csv', index_col=0, parse_dates=True)
    ship = pd.read_csv(OUT / 'shipping_daily.csv', index_col=0, parse_dates=True)
    cat = pd.read_csv(OUT / 'events.csv', parse_dates=['news', 'traffic'])
    ev = cat[cat.role == 'event']

    M = monthly[['GSCPI', 'Brent']].join(cpi, how='left')
    for c in ['D_tanker', 'D_container', 'R_tanker', 'R_container']:
        M[c] = ship[c].resample('MS').mean()
    M = M.loc['2019-07':cpi.index.max()]

    # Inflation: 100 x log change; remove calendar-month means only where Kruskal-Wallis p < 0.05.
    infl, prep = {}, []
    for c in cpi.columns:
        x = (100 * np.log(M[c]).diff()).dropna()
        kw = stats.kruskal(*[g.values for _, g in x.groupby(x.index.month)])
        if kw.pvalue < .05:
            x = x - x.groupby(x.index.month).transform('mean') + x.mean()
        ur = S.unit_roots(x)
        order = S.integration_order(ur=ur)
        infl[c] = x if order == 0 else x.diff()
        prep.append(dict(series=f'{c} inflation', n=len(x), kw_H=kw.statistic, kw_p=kw.pvalue,
                         adjusted=bool(kw.pvalue < .05), adf_p=ur['adf_lvl_p'], pp_p=ur['pp_lvl_p'],
                         kpss_p=ur['kpss_lvl_p'], order=order))

    drivers, levels = {}, {}
    for c in DRIVERS:
        lv = np.log(M[c]) if c == 'Brent' else M[c]
        ur = S.unit_roots(lv)
        order = S.integration_order(ur=ur)
        scale = 100 if c == 'Brent' else 1
        drivers[c] = lv if order == 0 else scale * lv.diff()
        levels[c] = lv
        prep.append(dict(series=c, n=int(lv.notna().sum()), adf_p=ur['adf_lvl_p'], pp_p=ur['pp_lvl_p'],
                         kpss_p=ur['kpss_lvl_p'], order=order))
    pd.DataFrame(prep).to_csv(OUT / 'extra_monthly_prep.csv', index=False)

    # Granger and Toda-Yamamoto, driver -> inflation; one BH family across all monthly links.
    rows = []
    for y, yv in infl.items():
        for x in DRIVERS:
            st = pd.DataFrame({'y': yv, 'x': drivers[x]}).dropna()
            lv = pd.DataFrame({'y': yv, 'x': levels[x]}).dropna()
            p = max(S.lag_order(st, 6)['bic'], 1)
            g, ty = S.granger(st, 'y', 'x', p), S.toda_yamamoto(lv, 'y', 'x', p)
            from statsmodels.tsa.api import VAR
            coef = VAR(st[['y', 'x']]).fit(p, trend='c').params['y']
            rows.append(dict(outcome=y, driver=x, lag=p, n=len(st), coef_sum=sum(coef[f'L{i}.x'] for i in range(1, p + 1)),
                             F=g['F'], p_granger=g['p'], W_ty=ty['W'], p_ty=ty['p']))
    g = pd.DataFrame(rows)
    g['q_granger'], g['q_ty'] = S.bh(g.p_granger).values, S.bh(g.p_ty).values
    g.to_csv(OUT / 'extra_monthly_granger.csv', index=False)

    # Chow at news months. 12 months a side where the data allow it, 6 months as the short window.
    # BH within each (event, window length).
    rows = []
    for half in (12, 6):
        for _, e in ev.iterrows():
            for y, yv in infl.items():
                x = yv.dropna()
                month = e.news.to_period('M').to_timestamp()
                pos = x.index.searchsorted(month)
                for k in (0, 1, 3):
                    r = (S.chow(x, pos, k, half, 'mean') if month <= x.index.max()
                         else dict(statistic=np.nan, p=np.nan, sign=np.nan, coef=np.nan, n=np.nan, note='window beyond data'))
                    rows.append(dict(window_months=half, event=e.id, short=e.short, outcome=y, k=k, **r))
    c = pd.DataFrame(rows)
    c['q'] = c.groupby(['window_months', 'event']).p.transform(lambda s: S.bh(s).values)
    # Added AFTER the first run: the HAC p-value rejects far too often with 12 or 24 monthly points.
    # p_emp ranks |statistic| among the same test at every other feasible month (as the daily event study does).
    null = {}
    for half in (12, 6):
        for y, yv in infl.items():
            x = yv.dropna()
            for k in (0, 1, 3):
                null[half, y, k] = {x.index[pos]: S.chow(x, pos, k, half, 'mean')['statistic']
                                    for pos in range(half, len(x) - half - k + 1)}
    month_of = {e.id: e.news.to_period('M').to_timestamp() for _, e in ev.iterrows()}
    # Calibration: share of all feasible months that the HAC test flags at its nominal 5% level.
    pd.DataFrame([dict(window_months=half, outcome=y, k=k, months=len(d),
                       share_p_below_05=np.mean(np.abs(np.array(list(d.values()))) > stats.norm.isf(.025)))
                  for (half, y, k), d in null.items()]).to_csv(OUT / 'extra_monthly_chow_calibration.csv', index=False)

    def empirical(row):
        if not np.isfinite(row.statistic):
            return pd.Series({'p_emp': np.nan, 'n_null': np.nan})
        month = month_of[row.event]
        others = np.array([v for d, v in null[row.window_months, row.outcome, row.k].items()
                           if abs((d.year - month.year) * 12 + d.month - month.month) > row.k and np.isfinite(v)])
        return pd.Series({'p_emp': (1 + (np.abs(others) >= abs(row.statistic)).sum()) / (1 + len(others)),
                          'n_null': len(others)})

    c = c.join(c.apply(empirical, axis=1))
    c['q_emp'] = c.groupby(['window_months', 'event']).p_emp.transform(lambda s: S.bh(s).values)
    c.to_csv(OUT / 'extra_monthly_chow.csv', index=False)
    return pd.DataFrame(prep), g, c


# ------------------------------------------------------------------ cointegration
def trace_stats(x, kd, steps):
    j = S.johansen(x, kd, steps)
    return j.trace.values


def bootstrap_trace(X, kd, steps, r, rng):
    """Wild-bootstrap p-value of the trace statistic for H0: rank <= r, using the same statistic
    (step dummies partialled out of levels) that notebook 03 computes. The data-generating model has
    rank r and, when dummies are used, impulse terms at the step dates."""
    obs = trace_stats(X, kd, steps)[r]
    if steps is None:
        Z, impulses = X.values.copy(), np.zeros((len(X), 0))
    else:
        D = np.column_stack([np.ones(len(X)), steps.values])
        Z = X.values - D @ np.linalg.lstsq(D, X.values, rcond=None)[0]
        impulses = np.diff(steps.values, axis=0, prepend=steps.values[:1])
    n = Z.shape[1]
    dZ = np.diff(Z, axis=0)
    T = len(dZ)
    lags = [dZ[kd - i:T - i] for i in range(1, kd + 1)]
    parts = [np.ones((T - kd, 1))] + lags + [impulses[1:][kd:]]
    beta = None
    if r > 0:
        from statsmodels.tsa.vector_ar.vecm import coint_johansen
        beta = coint_johansen(pd.DataFrame(Z), 0, kd).evec[:, :r]
        parts.append(Z[kd:-1] @ beta)
    W = np.column_stack(parts)
    coef = np.linalg.lstsq(W, dZ[kd:], rcond=None)[0]
    resid = dZ[kd:] - W @ coef
    n_imp = impulses.shape[1]
    c = coef[0]
    G = [coef[1 + i * n:1 + (i + 1) * n] for i in range(kd)]
    imp = coef[1 + kd * n:1 + kd * n + n_imp]
    alpha = coef[1 + kd * n + n_imp:] if r else None
    count = 0
    for _ in range(B_JOH):
        e = resid * rng.choice([-1.0, 1.0], size=(len(resid), 1))
        Zs = np.empty_like(Z)
        Zs[:kd + 1] = Z[:kd + 1]
        for t in range(kd, T):
            d = c + e[t - kd]
            for i in range(kd):
                d = d + (Zs[t - i] - Zs[t - i - 1]) @ G[i]
            if n_imp:
                d = d + impulses[t + 1] @ imp
            if r:
                d = d + (Zs[t] @ beta) @ alpha
            Zs[t + 1] = Zs[t] + d
        count += trace_stats(pd.DataFrame(Zs, index=X.index, columns=X.columns), kd, steps)[r] >= obs
    return obs, (1 + count) / (1 + B_JOH)


def gh_stat(y, X, k, model, grid):
    """Gregory-Hansen ADF*: smallest ADF t-statistic on cointegrating residuals over break dates.
    model 'C' = level shift, 'CS' = regime (level and slope) shift."""
    T = len(y)
    best, where = np.inf, None
    for tb in grid:
        d = (np.arange(T) >= tb).astype(float)[:, None]
        cols = [np.ones((T, 1)), d, X] + ([X * d] if model == 'CS' else [])
        Z = np.hstack(cols)
        u = y - Z @ np.linalg.lstsq(Z, y, rcond=None)[0]
        du = np.diff(u)
        A = np.column_stack([u[k:-1]] + [du[k - i:len(du) - i] for i in range(1, k + 1)])
        b = du[k:]
        AtA_inv = np.linalg.inv(A.T @ A)
        coef = AtA_inv @ (A.T @ b)
        e = b - A @ coef
        t = coef[0] / np.sqrt(e @ e / (len(b) - A.shape[1]) * AtA_inv[0, 0])
        if t < best:
            best, where = t, tb
    return best, where


def gregory_hansen(Y, k, model, rng):
    """Bootstrap p-value under the null of no cointegration: independent random walks built from
    wild-bootstrapped differences (each column gets its own signs). Break grid: middle 70%, every 5th day."""
    v = Y.values
    T = len(v)
    grid = range(int(.15 * T), int(.85 * T), 5)
    obs, tb = gh_stat(v[:, 0], v[:, 1:], k, model, grid)
    d = np.diff(v, axis=0)
    d = d - d.mean(axis=0)
    count = 0
    for _ in range(B_GH):
        ds = d * rng.choice([-1.0, 1.0], size=d.shape)
        s = np.vstack([v[0], v[0] + np.cumsum(ds, axis=0)])
        count += gh_stat(s[:, 0], s[:, 1:], k, model, grid)[0] <= obs
    return obs, Y.index[tb], (1 + count) / (1 + B_GH)


def vector_check():
    """Added AFTER the first run: with step dummies, is the first cointegrating vector a relation between
    series, or one series that is already stationary around the steps? Saves each series' correlation
    with the combination and its ADF statistic next to the combination's."""
    from arch.unitroot import ADF
    from statsmodels.tsa.vector_ar.vecm import coint_johansen
    P = pd.read_csv(OUT / 'levels_panel.csv', index_col=0, parse_dates=True)
    cat = pd.read_csv(OUT / 'events.csv', parse_dates=['news'])
    shifts = cat[(cat.role == 'event') & (cat['type'] == 'shift')].news
    steps = np.column_stack([np.ones(len(P))] + [(P.index >= d).astype(float) for d in shifts])
    rows = []
    for name, members, kd in [('Tanker chain', ['Brent', 'INRUSD', 'NIFTY'], 1),
                              ('Container chain', ['R_container', 'NIFTY'], 5)]:
        X = pd.DataFrame({c: P[c] if c.startswith('R_') else np.log(P[c]) for c in members}).ffill(limit=3).dropna()
        D = steps[P.index.get_indexer(X.index)]
        Z = X.values - D @ np.linalg.lstsq(D, X.values, rcond=None)[0]
        comb = Z @ np.real(coint_johansen(pd.DataFrame(Z), 0, kd).evec[:, 0])
        for i, c in enumerate(members):
            rows.append(dict(system=name, series=c, corr_with_vector=np.corrcoef(Z[:, i], comb)[0, 1],
                             adf_series=ADF(Z[:, i], lags=kd).stat, adf_vector=ADF(comb, lags=kd).stat))
    v = pd.DataFrame(rows)
    v.to_csv(OUT / 'extra_cointegration_vector.csv', index=False)
    return v


def cointegration_tests():
    P = pd.read_csv(OUT / 'levels_panel.csv', index_col=0, parse_dates=True)
    cat = pd.read_csv(OUT / 'events.csv', parse_dates=['news', 'traffic'])
    shifts = cat[(cat.role == 'event') & (cat['type'] == 'shift')].news
    steps = pd.DataFrame({f'step_{d.date()}': (P.index >= d).astype(float) for d in shifts}, index=P.index)
    # (members with the Gregory-Hansen dependent variable listed separately, SIC lag from notebook 03)
    systems = {'Replication': (['SENSEX', 'INRUSD', 'Gold', 'WTI'], 'SENSEX', 1),
               'Tanker chain': (['Brent', 'INRUSD', 'NIFTY'], 'NIFTY', 1),
               'Container chain': (['R_container', 'NIFTY'], 'NIFTY', 5)}
    log = {'SENSEX', 'INRUSD', 'Gold', 'WTI', 'Brent', 'NIFTY'}
    rng = np.random.default_rng(SEED)
    jrows, grows = [], []
    for name, (members, dep, kd) in systems.items():
        X = pd.DataFrame({c: np.log(P[c]) if c in log else P[c] for c in members}).ffill(limit=3).dropna()
        for dummies in (False, True):
            st = steps.reindex(X.index) if dummies else None
            for r in range(len(members)):
                obs, p = bootstrap_trace(X, kd, st, r, rng)
                crit = S.johansen(X, kd, st).trace_crit95.values[r]
                jrows.append(dict(system=name, dummies=dummies, rank_null=r, trace=obs, standard_crit95=crit,
                                  p_boot=p, n=len(X)))
                print(jrows[-1], flush=True)
                if p >= .05:
                    break
        Y = X[[dep] + [m for m in members if m != dep]]
        for model in ('C', 'CS'):
            obs, date, p = gregory_hansen(Y, kd, model, rng)
            grows.append(dict(system=name, dependent=dep, model=model, adf_star=obs, break_date=date.date(),
                              p_boot=p, n=len(Y)))
            print(grows[-1], flush=True)
    j, g = pd.DataFrame(jrows), pd.DataFrame(grows)
    # One BH family: the break-robust tests of "no cointegration".
    first = j[j.dummies & (j.rank_null == 0)]
    q = S.bh(np.r_[first.p_boot.values, g.p_boot.values]).values
    j.loc[first.index, 'q_family'] = q[:len(first)]
    g['q_family'] = q[len(first):]
    j.to_csv(OUT / 'extra_johansen_bootstrap.csv', index=False)
    g.to_csv(OUT / 'extra_gregory_hansen.csv', index=False)
    return j, g


if __name__ == '__main__':
    pd.set_option('display.width', 220)
    pd.set_option('display.max_rows', 300)
    if 'coint' not in sys.argv:
        prep, g, c = monthly_tests()
        print(prep.round(4).to_string(index=False))
        print(g.round(4).to_string(index=False))
        print(c[c.p.notna()].round(4).to_string(index=False))
    if 'monthly' not in sys.argv:
        j, gh = cointegration_tests()
        print(j.round(4).to_string(index=False))
        print(gh.round(4).to_string(index=False))
        print(vector_check().round(3).to_string(index=False))
