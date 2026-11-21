"""Break detection and seasonal adjustment.

lrv / cusum / binseg are lifted unchanged from notebooks/tanker_eda.ipynb (partner's detector);
mean_breaks generalises its merge rule, variance_breaks reuses it on squared residuals.
"""
import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import kstwobign


def lrv(x):
    x = x - x.mean(); n = len(x); L = int(4 * (n / 100) ** (2 / 9))
    g = [x[k:] @ x[:n - k] / n for k in range(L + 1)]
    return g[0] + 2 * sum((1 - k / (L + 1)) * g[k] for k in range(1, L + 1))


def cusum(x):
    S = np.cumsum(x - x.mean())
    v = lrv(x)
    if not v > 0:
        return 0, 1.0
    stat = np.abs(S[:-1]).max() / np.sqrt(v * len(x))
    return int(np.abs(S[:-1]).argmax()) + 1, kstwobign.sf(stat)


def binseg(x, lo, hi, out, alpha=0.01, minseg=8):
    if hi - lo < 2 * minseg: return
    k, pv = cusum(x[lo:hi]); k += lo
    if pv < alpha and k - lo >= minseg and hi - k >= minseg:
        out[k] = pv; binseg(x, lo, k, out, alpha, minseg); binseg(x, k, hi, out, alpha, minseg)


def mean_breaks(x, min_move=0.15, rule='ratio', alpha=0.01, minseg=8):
    """Partner's breaks(); rule='ratio' keeps |mu1/mu0-1|>=min_move, rule='sd' keeps |mu1-mu0|>=min_move*sd(x)."""
    x = np.asarray(x, float)
    bp = {}; binseg(x, 0, len(x), bp, alpha, minseg)
    ks = sorted(bp); sd = np.std(x)
    while True:
        edges = [0] + ks + [len(x)]
        mu = [x[a:b].mean() for a, b in zip(edges, edges[1:])]
        if rule == 'ratio':
            mv = [abs(mu[i + 1] / mu[i] - 1) if mu[i] > 0 else np.inf for i in range(len(ks))]
        else:
            mv = [abs(mu[i + 1] - mu[i]) / sd for i in range(len(ks))]
        if not ks or min(mv) >= min_move: return ks, mu, {k: bp[k] for k in ks}
        ks.pop(int(np.argmin(mv)))


def variance_breaks(r, alpha=0.01, minseg=20):
    """CUSUM of squared demeaned returns with Bartlett LRV = Sanso-Arago-Carrion kappa-2 statistic,
    applied by binary segmentation (ICSS steps 1-2)."""
    # ponytail: ICSS without the step-3 refinement pass; add it if neighbouring breaks look duplicated
    r = np.asarray(r, float); e = (r - r.mean()) ** 2
    bp = {}; binseg(e, 0, len(e), bp, alpha, minseg)
    return sorted(bp), bp


def seasonal_factors(p, mask=None, years=(2019, 2025)):
    """Month-of-year and day-of-week factors per column, kept only where a Friedman test is significant
    (BH q < 0.05), month factors floored at 0.1. Returns (month_factors, weekday_factors, table)."""
    P = p.copy()
    for c, d in (mask or {}).items():
        if c in P: P.loc[d:, c] = np.nan
    trend = P.rolling(365, center=True, min_periods=180).mean()
    R = (P / trend); R = R[(R.index.year >= years[0]) & (R.index.year <= years[1])]
    M, W, rows = {}, {}, []
    for c in P:
        s = R[c].replace([np.inf, -np.inf], np.nan).dropna()
        m = s.groupby([s.index.year, s.index.month]).mean().unstack().dropna()
        iso = s.index.isocalendar()
        w = s.groupby([iso.year.values, iso.week.values, s.index.dayofweek]).mean().unstack().dropna()
        fa = stats.friedmanchisquare(*m.T.values) if len(m) > 1 else None
        fw = stats.friedmanchisquare(*w.T.values) if len(w) > 1 else None
        M[c], W[c] = m.mean(), w.mean()
        rows.append(dict(series=c, annual_p=fa.pvalue if fa else np.nan, weekly_p=fw.pvalue if fw else np.nan,
                         annual_amp_pct=100 * (m.mean().max() - m.mean().min()),
                         weekly_amp_pct=100 * (w.mean().max() - w.mean().min())))
    t = pd.DataFrame(rows).set_index('series')
    t['annual_q'] = stats.false_discovery_control(t.annual_p.fillna(1))
    t['weekly_q'] = stats.false_discovery_control(t.weekly_p.fillna(1))
    t['adjust_month'] = t.annual_q < .05; t['adjust_weekday'] = t.weekly_q < .05
    mf = {c: M[c].clip(lower=.1) if t.loc[c, 'adjust_month'] else pd.Series(1.0, range(1, 13)) for c in P}
    wf = {c: W[c].clip(lower=.1) if t.loc[c, 'adjust_weekday'] else pd.Series(1.0, range(7)) for c in P}
    return mf, wf, t


def seasonal_adjust(p, mf, wf):
    return pd.DataFrame({c: p[c] / mf[c].reindex(p.index.month).values / wf[c].reindex(p.index.dayofweek).values
                         for c in p}, index=p.index)
