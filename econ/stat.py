"""Test battery: Arora, Daniel & Aditya (2024) Part A plus event / break tests (Part B).

Every function takes pandas objects and returns plain dicts or DataFrames. Window functions work on
integer positions in a series that is already on its trading calendar; a window that falls outside
the data returns NaNs with note 'window beyond data' rather than a truncated window.
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from arch.unitroot import ADF, KPSS, PhillipsPerron
from scipy import stats
from statsmodels.stats.diagnostic import acorr_ljungbox, het_arch
from statsmodels.tsa.api import VAR
from statsmodels.tsa.stattools import zivot_andrews
from statsmodels.tsa.vector_ar.vecm import coint_johansen

NAN = float('nan')


# ---------------------------------------------------------------- Part A: paper's battery
def describe(df):
    rows = {}
    for c in df:
        x = df[c].dropna()
        jb = stats.jarque_bera(x)
        rows[c] = dict(n=len(x), mean=x.mean(), sd=x.std(), min=x.min(), max=x.max(), skew=stats.skew(x),
                       kurt=stats.kurtosis(x), jb=jb.statistic, jb_p=jb.pvalue)
    return pd.DataFrame(rows).T


def _ur(test, v):
    """Run an arch unit-root test; fall back to the fixed-rule lag (lags=-1) when the data-dependent
    bandwidth is infeasible, else NaN."""
    for kw in ({}, {'lags': -1}):
        try:
            t = test(v, trend='c', **kw); return t.stat, t.pvalue
        except Exception:
            continue
    return NAN, NAN


def unit_roots(s):
    x = s.dropna(); d = x.diff().dropna(); out = {}
    for tag, v in (('lvl', x), ('d1', d)):
        for name, test in (('adf', ADF), ('pp', PhillipsPerron), ('kpss', KPSS)):
            out[f'{name}_{tag}'], out[f'{name}_{tag}_p'] = _ur(test, v)
    return out


def integration_order(s=None, ur=None):
    ur = ur or unit_roots(s)
    if ur['adf_lvl_p'] < .05 and ur['pp_lvl_p'] < .05: return 0
    if ur['adf_d1_p'] < .05 and ur['pp_d1_p'] < .05: return 1
    return 2


def stationary(s, log, order):
    """Difference only if necessary: I(0) series are returned unchanged."""
    if order == 0: return s
    return np.log(s).diff() if log else s.diff()


def lag_order(df, maxlags, exog=None):
    x = df.dropna(); sel = VAR(x, exog=exog).select_order(maxlags)
    out = {k: int(v) for k, v in sel.selected_orders.items()}
    # sequential modified LR test (Sims), as EViews reports it; all orders on the same sample
    T, k = len(x) - maxlags, x.shape[1]
    ld = {p: np.linalg.slogdet(VAR(x.iloc[maxlags - p:]).fit(p, trend='c').sigma_u_mle)[1] if p else
          np.linalg.slogdet(np.cov(x.iloc[maxlags:].T, bias=True))[1] for p in range(maxlags + 1)}
    out['lr'] = next((p for p in range(maxlags, 0, -1)
                      if stats.chi2.sf((T - (1 + k * p)) * (ld[p - 1] - ld[p]), k * k) < .05), 0)
    return out


def johansen(df, k_ar_diff, dummies=None):
    x = df.dropna()
    if dummies is not None:
        # ponytail: partialling out step dummies shifts Johansen critical values (Johansen-Mosconi-Nielsen 2000)
        Z = sm.add_constant(dummies.reindex(x.index).fillna(0))
        x = x.apply(lambda c: sm.OLS(c, Z).fit().resid)
    j = coint_johansen(x, det_order=0, k_ar_diff=k_ar_diff)
    return pd.DataFrame({'r': range(x.shape[1]), 'trace': j.lr1, 'trace_crit95': j.cvt[:, 1],
                         'maxeig': j.lr2, 'maxeig_crit95': j.cvm[:, 1]})


def granger(df, caused, causing, lags):
    x = df[[caused, causing]].dropna()
    t = VAR(x).fit(lags, trend='c').test_causality(caused, [causing], kind='f')
    return dict(F=float(t.test_statistic), p=float(t.pvalue))


def toda_yamamoto(df, caused, causing, p, dmax=1):
    x = df[[caused, causing]].dropna(); L = p + dmax
    X = pd.concat({f'{c}_l{i}': x[c].shift(i) for c in (caused, causing) for i in range(1, L + 1)}, axis=1)
    d = pd.concat([x[caused], X], axis=1).dropna()
    m = sm.OLS(d[caused], sm.add_constant(d.drop(columns=caused))).fit()
    names = [f'{causing}_l{i}' for i in range(1, p + 1)]
    R = np.zeros((p, len(m.params))); cols = list(m.params.index)
    for i, n in enumerate(names): R[i, cols.index(n)] = 1
    w = m.wald_test(R, use_f=False, scalar=True)
    return dict(W=float(w.statistic), p=float(w.pvalue))


def za(s):
    x = s.dropna(); st, p, _, _, bp = zivot_andrews(x, regression='c', autolag='AIC')
    return dict(stat=st, p=p, break_date=x.index[bp])


def diagnostics(s, lags=10):
    x = s.dropna()
    lb = acorr_ljungbox(x, lags=[lags], return_df=True).iloc[0]
    lb2 = acorr_ljungbox(x ** 2, lags=[lags], return_df=True).iloc[0]
    lm, lmp, _, _ = het_arch(x, nlags=5)
    return dict(lb_q=lb.lb_stat, lb_p=lb.lb_pvalue, lb2_q=lb2.lb_stat, lb2_p=lb2.lb_pvalue, arch_lm=lm, arch_p=lmp)


# ---------------------------------------------------------------- Part B: event and break tests
def _empty(note, **keys):
    return {**{k: NAN for k in keys}, 'note': note}


def chow(y, pos, k=0, half=60, what='mean'):
    """Known-date shift in mean ('mean') or variance ('var') of y: before = [pos-half, pos), after = [pos+k, pos+k+half).
    k > 0 allows a delayed response without letting post-event days into the 'before' window. HAC errors."""
    keys = dict.fromkeys(['statistic', 'p', 'sign', 'coef', 'n'])
    if pos - half < 0 or pos + k + half > len(y): return _empty('window beyond data', **keys)
    w = pd.concat([y.iloc[pos - half:pos], y.iloc[pos + k:pos + k + half]])
    post = pd.Series(np.r_[np.zeros(half), np.ones(half)], index=w.index)
    ok = w.notna()
    if ok.sum() < 0.8 * 2 * half: return _empty('too many missing', **keys)
    z = w[ok] if what == 'mean' else (w[ok] - w[ok].mean()) ** 2
    if z.std() == 0: return _empty('zero variance', **keys)
    n = len(z); m = sm.OLS(z.values, sm.add_constant(post[ok].values)).fit(
        cov_type='HAC', cov_kwds={'maxlags': int(4 * (n / 100) ** (2 / 9))})
    return dict(statistic=m.tvalues[1], p=m.pvalues[1], sign=int(np.sign(m.params[1])), coef=m.params[1], n=n, note='')


def event_window(r, pos, est=(-120, -21), win=(0, 5), market=None):
    """Abnormal move = r minus its estimation-window mean (or minus a market model if `market` given)."""
    keys = dict.fromkeys(['car', 't', 'p_t', 'p_sign', 'z_rank', 'p_rank', 'p_emp', 'pct_emp', 'sign'])
    a, b = pos + est[0], pos + win[1]
    if a < 0 or b >= len(r): return _empty('window beyond data', **keys)
    e = r.iloc[pos + est[0]:pos + est[1] + 1]; w = r.iloc[pos + win[0]:pos + win[1] + 1]
    if market is not None:
        me, mw = market.iloc[pos + est[0]:pos + est[1] + 1], market.iloc[pos + win[0]:pos + win[1] + 1]
        d = pd.concat([e, me], axis=1).dropna()
        if len(d) < 30: return _empty('too many missing', **keys)
        beta = sm.OLS(d.iloc[:, 0], sm.add_constant(d.iloc[:, 1])).fit().params
        ar_e = (e - beta.iloc[0] - beta.iloc[1] * me).dropna(); ar_w = (w - beta.iloc[0] - beta.iloc[1] * mw).dropna()
    else:
        ar_e = (e - e.mean()).dropna(); ar_w = (w - e.mean()).dropna()
    sd = ar_e.std()
    if not sd > 0 or len(ar_w) == 0: return _empty('zero variance', **keys)
    L = len(ar_w); car = ar_w.sum(); t = car / (sd * np.sqrt(L))
    p_t = 2 * stats.t.sf(abs(t), len(ar_e) - 1)
    p_sign = stats.binomtest(int((ar_w > 0).sum()), L, 0.5).pvalue
    K = stats.rankdata(np.r_[ar_e.values, ar_w.values]); N = len(K); kbar = (N + 1) / 2
    sk = np.sqrt(np.mean((K - kbar) ** 2)); z = (K[-L:] - kbar).sum() / (np.sqrt(L) * sk)
    # empirical test: CAR vs every same-length window of abnormal moves in the whole sample (same normal model),
    # excluding windows that overlap the event window; robust to fat tails and volatility clustering
    if market is not None:
        ar_all = r - beta.iloc[0] - beta.iloc[1] * market
    else:
        ar_all = r - e.mean()
    roll = ar_all.rolling(win[1] - win[0] + 1, min_periods=int(0.8 * (win[1] - win[0] + 1))).sum()
    end = pos + win[1]; keep = np.abs(np.arange(len(roll)) - end) > (win[1] - win[0] + 1)
    null = roll[keep].dropna().values
    p_emp = min(1.0, 2 * min((null >= car).mean(), (null <= car).mean())) if len(null) else NAN
    return dict(car=car, t=t, p_t=p_t, p_sign=p_sign, z_rank=z, p_rank=2 * stats.norm.sf(abs(z)), p_emp=p_emp,
                pct_emp=(null < car).mean() if len(null) else NAN, sign=int(np.sign(car)), note='')


def stouffer(signed_z):
    z = np.asarray([v for v in signed_z if np.isfinite(v)])
    if not len(z): return NAN, NAN
    Z = z.sum() / np.sqrt(len(z)); return Z, 2 * stats.norm.sf(abs(Z))


def signed_z(p, sign):
    return sign * stats.norm.isf(p / 2) if np.isfinite(p) else NAN


def variance_change(y, pos, half=60):
    """Brown-Forsythe (median-centred Levene) test of equal variance before vs after pos."""
    if pos - half < 0 or pos + half > len(y): return _empty('window beyond data', statistic=None, p=None, ratio=None)
    a, b = y.iloc[pos - half:pos].dropna(), y.iloc[pos:pos + half].dropna()
    if a.std() == 0 and b.std() == 0: return _empty('zero variance', statistic=None, p=None, ratio=None)
    t = stats.levene(a, b, center='median')
    return dict(statistic=t.statistic, p=t.pvalue, ratio=b.var() / a.var() if a.var() > 0 else NAN, note='')


def corr_change(x, y, pos, half=60):
    """Fisher z-test that corr(x, y) differs before vs after pos."""
    keys = dict.fromkeys(['r_pre', 'r_post', 'z', 'p'])
    if pos - half < 0 or pos + half > len(x): return _empty('window beyond data', **keys)
    a = pd.concat([x.iloc[pos - half:pos], y.iloc[pos - half:pos]], axis=1).dropna()
    b = pd.concat([x.iloc[pos:pos + half], y.iloc[pos:pos + half]], axis=1).dropna()
    r1, r2 = a.corr().iloc[0, 1], b.corr().iloc[0, 1]
    z = (np.arctanh(r2) - np.arctanh(r1)) / np.sqrt(1 / (len(a) - 3) + 1 / (len(b) - 3))
    return dict(r_pre=r1, r_post=r2, z=z, p=2 * stats.norm.sf(abs(z)), note='')


def permutation_alignment(break_pos, event_pos, n, horizon=60, n_perm=10000, seed=0):
    br, ev = np.asarray(break_pos), np.asarray(event_pos)
    stat = lambda e: int(sum(((b - e >= 0) & (b - e <= horizon)).any() for b in br))
    obs = stat(ev); off = np.random.default_rng(seed).integers(0, n, n_perm)
    null = np.array([stat((ev + o) % n) for o in off])
    return dict(observed=obs, null_mean=null.mean(), p=(1 + (null >= obs).sum()) / (1 + n_perm))


def bh(p):
    """Benjamini-Hochberg q-values; NaN p stays NaN."""
    p = pd.Series(p, dtype=float); q = pd.Series(np.nan, index=p.index); ok = p.notna()
    if ok.any(): q[ok] = stats.false_discovery_control(p[ok])
    return q
