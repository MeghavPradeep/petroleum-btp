"""Figures and generated table rows for reports/transmission_report_v4.

Reads the saved results in data/transmission (run rerun_event_tests.py, rerun_other_tests.py and
rerun_granger.py first). Writes figures/*.png and tables/*.tex inside the report folder. Return values are shown as
percentages, 100 * (exp(x) - 1); all tests use log returns.
"""
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from scipy import stats  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))
from econ import detect as D  # noqa: E402
from econ import stat as S  # noqa: E402
from econ import viz as V  # noqa: E402
from run_extra_tests import load_cpi  # noqa: E402

OUT = ROOT / 'data' / 'transmission'
REP = ROOT / 'reports' / 'transmission_report_v4'
FIG, TAB = REP / 'figures', REP / 'tables'
FIG.mkdir(parents=True, exist_ok=True)
TAB.mkdir(parents=True, exist_ok=True)
V.setup()
# the four tanker_*.png figures are saved files in FIG; this script does not draw them

EVENTS = ['Ever Given', 'Russia', 'Red Sea', 'Hormuz closure', 'Hormuz reopening', 'Hormuz re-closure',
          'Saudi blockade']
CODE = {e: f'E{i + 1}' for i, e in enumerate(EVENTS)}
NEWS = pd.to_datetime(['2021-03-23', '2022-02-24', '2023-12-15', '2026-02-28', '2026-06-14', '2026-07-12', '2026-07-20'])
TRAFFIC = pd.to_datetime(['2021-03-23', '2022-03-28', '2024-01-01', '2026-03-02', '2026-06-20', '2026-07-09', '2026-07-22'])
ev = pd.DataFrame({'short': ['E1', 'E2', 'E3', 'E4', 'E5–E7', '', ''], 'news': NEWS, 'traffic': TRAFFIC})
SER = ['Brent', 'WTI', 'OPEC', 'Brent_WTI', 'OPEC_Brent', 'Gold', 'SP500', 'INRUSD', 'NIFTY', 'SENSEX']
LABEL = {'Brent': 'Brent', 'WTI': 'WTI', 'OPEC': 'OPEC basket', 'Brent_WTI': 'Brent$-$WTI', 'OPEC_Brent': 'OPEC$-$Brent',
         'Gold': 'Gold', 'SP500': r'S\&P 500', 'INRUSD': 'INR per USD', 'NIFTY': 'NIFTY 50', 'SENSEX': 'SENSEX'}
PLAIN = {k: v.replace('$-$', '−').replace('\\', '') for k, v in LABEL.items()}
SPREADS = ['Brent_WTI', 'OPEC_Brent']
pct = lambda x: 100 * np.expm1(x)


def tex(name, rows):
    (TAB / f'{name}.tex').write_text('\n'.join(rows) + '\n', encoding='utf-8')


def num(x, d=1, sign=True):
    if not np.isfinite(x):
        return '--'
    s = f'{x:+.{d}f}' if sign else f'{x:.{d}f}'
    if float(s) == 0:
        s = f'{0:.{d}f}'
    return f'${s}$'


def pq(x):
    return '--' if not np.isfinite(x) else '$<$0.001' if x < .001 else f'{x:.3f}'


oil = pd.read_csv(OUT / 'oil_panel.csv', index_col=0, parse_dates=True)
india = pd.read_csv(OUT / 'india_panel.csv', index_col=0, parse_dates=True)
ship = pd.read_csv(OUT / 'shipping_daily.csv', index_col=0, parse_dates=True)

# ---------------------------------------------------------------- figures
fig, axes = plt.subplots(2, 1, figsize=(11, 6), sharex=True)
axes[0].plot(oil.Brent, label='Brent'); axes[0].plot(oil.WTI, label='WTI'); axes[0].plot(oil.OPEC, label='OPEC basket')
axes[0].set_title('Oil benchmarks, USD per barrel'); axes[0].legend(ncol=3, loc='upper left')
axes[1].plot(oil.Brent_WTI, label='Brent − WTI'); axes[1].plot(oil.OPEC_Brent, label='OPEC basket − Brent')
axes[1].axhline(0, color=V.INK2, lw=0.8); axes[1].set_title('Benchmark spreads, USD per barrel')
axes[1].legend(ncol=2, loc='upper left')
fig.savefig(FIG / 'oil_benchmarks.png', dpi=200); plt.close(fig)

fig, axes = plt.subplots(3, 1, figsize=(11, 8), sharex=True)
axes[0].plot(ship.D_tanker, label='tankers'); axes[0].plot(ship.D_container, label='containers')
axes[0].set_title('Disruption index D'); axes[0].legend(ncol=2, loc='upper left'); V.event_lines(axes[0], ev)
axes[1].plot(100 * ship.share_tanker, label='tankers'); axes[1].plot(100 * ship.share_container, label='containers')
axes[1].set_title('Rerouting share: Cape / (Cape + Suez), %'); axes[1].legend(ncol=2, loc='upper left')
V.event_lines(axes[1], ev, label=False)
axes[2].plot(ship.arrivals_tanker / 1e6, label='tanker imports'); axes[2].plot(ship.arrivals_container / 1e6, label='container imports')
axes[2].set_title('India port imports, 7-day mean, seasonally adjusted (million tonnes per day)')
axes[2].legend(ncol=2, loc='upper left'); V.event_lines(axes[2], ev, label=False)
fig.savefig(FIG / 'disruption_index.png', dpi=200); plt.close(fig)

fig, axes = plt.subplots(4, 2, figsize=(11, 10), sharex=True)
r = np.log(oil.Brent).diff().fillna(0)
for ax, e, d, t in zip(axes.flat, EVENTS, NEWS, TRAFFIC):
    i = r.index.searchsorted(d)
    seg = r.iloc[i - 30:i + 61]
    cum = seg.cumsum() - seg.iloc[:30].sum()
    ax.plot(range(-30, -30 + len(seg)), pct(cum.values), color=V.SERIES[0])
    ax.axvline(0, color=V.INK2, ls='--', lw=1); ax.axhline(0, color=V.INK2, lw=0.6)
    k = r.index.searchsorted(t) - i
    if k:
        ax.axvline(k, color=V.SERIES[1], ls=':', lw=1.6)
    ax.set_title(f'{CODE[e]} {e} ({d.day} {d:%b %Y})', fontsize=10)
    ax.set_ylabel('change, %')
    ax.tick_params(labelbottom=True)
for ax in axes[-1]:
    ax.set_xlabel('trading days from news date')
axes.flat[-1].axis('off')
fig.savefig(FIG / 'paths_brent.png', dpi=200); plt.close(fig)

res = pd.read_csv(OUT / 'rerun_event_window.csv')
res['primary'] = res.primary.astype(bool)
prim = res[res.primary]
m = prim[prim.window == 'medium [0,+20]']
val = m.pivot(index='series', columns='short', values='car').loc[SER, EVENTS]
sig = m.pivot(index='series', columns='short', values='significant').loc[SER, EVENTS].astype(bool)
shown = val.copy()
for s in SER:
    if s not in SPREADS:
        shown.loc[s] = pct(val.loc[s])
z = shown.div(shown.abs().max(axis=1), axis=0)
fig, ax = plt.subplots(figsize=(11, 5.6))
ax.imshow(z.values.astype(float), cmap=V.DIVERGING, vmin=-1, vmax=1, aspect='auto')
for i, s in enumerate(SER):
    for j, e in enumerate(EVENTS):
        text = f'{round(float(shown.loc[s, e]), 1) + 0.0:+.1f}'.replace('+0.0', '0.0').replace('-0.0', '0.0') + ('' if s in SPREADS else '%') + (' ●' if sig.loc[s, e] else '')
        ax.text(j, i, text, ha='center', va='center', fontsize=8, fontweight='bold' if sig.loc[s, e] else 'normal', color=V.INK)
ax.set_xticks(range(len(EVENTS)), [f'{CODE[e]} {e}' for e in EVENTS], rotation=20, ha='right')
ax.set_yticks(range(len(SER)), [PLAIN[s] for s in SER]); ax.grid(False)
fig.savefig(FIG / 'car_heatmap.png', dpi=200); plt.close(fig)

fig, axes = plt.subplots(2, 1, figsize=(11, 6.5), sharex=True)
for ax, s, title in [(axes[0], 'Brent_WTI', 'Brent − WTI'), (axes[1], 'OPEC_Brent', 'OPEC basket − Brent')]:
    w = oil[s][:'2026-01-31'].resample('W').mean().dropna()
    ks, mu, _ = D.mean_breaks(w.values, min_move=0.5, rule='sd')
    ax.plot(oil[s], color=V.SERIES[0], lw=0.8, alpha=0.6, label='daily')
    edges = [0] + ks + [len(w)]
    for a, b, level in zip(edges[:-1], edges[1:], mu):
        ax.hlines(level, w.index[a], w.index[b - 1], color=V.SERIES[1], lw=2.2)
    ax.plot([], [], color=V.SERIES[1], lw=2.2, label='CUSUM segment means (sample before February 2026)')
    V.event_lines(ax, ev); ax.axhline(0, color=V.INK2, lw=0.6)
    ax.set_title(f'{title}, USD per barrel'); ax.legend(loc='upper left', fontsize=8)
fig.savefig(FIG / 'spreads.png', dpi=200); plt.close(fig)

fig, axes = plt.subplots(3, 1, figsize=(11, 7.5), sharex=True)
for ax, s, series in [(axes[0], 'Brent', oil.Brent), (axes[1], 'INR per USD', india.INRUSD), (axes[2], 'NIFTY 50', india.NIFTY)]:
    x = np.log(series).diff().dropna()
    lo, hi = x.quantile([.01, .99])
    ks, _ = D.variance_breaks(x.clip(lo, hi).values)
    ax.plot(100 * x.rolling(20).std() * np.sqrt(252), color=V.SERIES[0], lw=1)
    for k in ks:
        ax.axvline(x.index[k], color=V.SERIES[1], lw=1.4, alpha=0.8)
    V.event_lines(ax, ev, label=(s == 'Brent'))
    ax.set_title(f'{s}: 20-day annualised volatility of log returns, %', fontsize=10)
fig.savefig(FIG / 'volatility.png', dpi=200); plt.close(fig)

cpi = load_cpi().loc['2019-07':]
infl = np.log(cpi).diff().dropna()          # log change; shown as a percentage
fig, axes = plt.subplots(1, 2, figsize=(11, 3.8), gridspec_kw={'width_ratios': [1, 2]})
by_month = pct(infl.groupby(infl.index.month)[['headline', 'core']].mean())
axes[0].bar(by_month.index - .2, by_month.headline, width=.4, label='headline')
axes[0].bar(by_month.index + .2, by_month.core, width=.4, label='core')
axes[0].set_xticks(range(1, 13), list('JFMAMJJASOND')); axes[0].set_title('Mean monthly inflation, %', fontsize=10); axes[0].legend(fontsize=8)
sa = infl.headline - infl.headline.groupby(infl.index.month).transform('mean') + infl.headline.mean()
axes[1].plot(pct(infl.headline), label='raw', alpha=.7); axes[1].plot(pct(sa), label='seasonally adjusted')
V.event_lines(axes[1], ev[ev.news <= infl.index.max()])
axes[1].set_title('Headline CPI, month-on-month change, %', fontsize=10); axes[1].legend(fontsize=8)
fig.savefig(FIG / 'cpi.png', dpi=200); plt.close(fig)

# ---------------------------------------------------------------- tables
# descriptive statistics (returns as percentages; SD = 100 x SD of log returns)
P = pd.read_csv(OUT / 'stationary_panel.csv', index_col=0, parse_dates=True)
rows = []
for s, label, kind in [('Brent', 'Brent', 'r'), ('WTI', 'WTI', 'r'),
                       ('INRUSD', 'INR per USD', 'r'), ('NIFTY', 'NIFTY 50', 'r'), ('SENSEX', 'SENSEX', 'r'),
                       ('Gold', 'Gold', 'r'), ('SP500', r'S\&P 500', 'r'), ('Brent_WTI', r'Brent$-$WTI (USD)', 'l'),
                       ('OPEC_Brent', r'OPEC$-$Brent (USD)', 'l'), ('D_tanker', '$D$, tankers', 'l'),
                       ('D_container', '$D$, containers', 'l')]:
    x = P[s].dropna()
    if kind == 'r':
        cells = [f'{pct(x.mean()):.3f}', f'{100 * x.std():.2f}', num(pct(x.min())), num(pct(x.max()))]
    else:
        cells = [num(x.mean(), 2, False), f'{x.std():.2f}', num(x.min(), 2, False), num(x.max(), 2, False)]
    rows.append(f'{label} & {len(x)} & ' + ' & '.join(cells) + f' & {num(stats.skew(x), 2, False)} & {stats.kurtosis(x):.1f} \\\\')
tex('descriptive', rows)

diag = pd.read_csv(OUT / 'partA_diagnostics.csv', index_col=0)
diag = diag.drop(index='BrentINR', errors='ignore')
print('largest diagnostic p-values:', diag[['lb_p', 'lb2_p', 'arch_p']].max().to_dict())
for s in ['Brent', 'WTI', 'INRUSD', 'NIFTY', 'SENSEX', 'Gold', 'SP500', 'Brent_WTI', 'OPEC_Brent']:
    if s in P:
        print(s, 'Jarque-Bera p', stats.jarque_bera(P[s].dropna()).pvalue)
print(diag.loc[:, ['lb_p', 'lb2_p', 'arch_p']].round(4).to_string())

# unit roots
ur = pd.read_csv(OUT / 'partA_unit_roots.csv').set_index('series')
names = {'D_tanker': '$D$, tankers', 'D_container': '$D$, containers', 'R_tanker': 'Rerouting proxy, tankers',
         'R_container': 'Rerouting proxy, containers', 'arrivals_tanker': 'Tanker imports (log)',
         'arrivals_container': 'Container imports (log)', 'Brent': 'Brent (log)', 'WTI': 'WTI (log)',
         'INRUSD': 'INR per USD (log)', 'NIFTY': 'NIFTY 50 (log)',
         'SENSEX': 'SENSEX (log)', 'Gold': 'Gold (log)', 'SP500': r'S\&P 500 (log)', 'Brent_WTI': r'Brent$-$WTI',
         'OPEC_Brent': r'OPEC$-$Brent'}
f3 = lambda v: '$<$0.001' if v < .001 else f'{v:.3f}'
tex('unitroot', [f'{lab} & {f3(ur.adf_lvl_p[s])} & {f3(ur.pp_lvl_p[s])} & {f3(ur.kpss_lvl_p[s])} & {f3(ur.adf_d1_p[s])} & '
                 f'{f3(ur.pp_d1_p[s])} & {f3(ur.kpss_d1_p[s])} & I({int(ur.order[s])}) & {f3(ur.za_p[s])} & {ur.za_break[s]} \\\\'
                 for s, lab in names.items()])

# Granger and Toda-Yamamoto, both directions
gr = pd.read_csv(OUT / 'rerun_granger.csv')
nm = {'D_tanker': '$D_T$', 'D_container': '$D_C$', 'R_tanker': '$R_T$', 'R_container': '$R_C$', 'Brent': 'Brent',
      'INRUSD': 'INR', 'NIFTY': 'NIFTY', 'SENSEX': 'SENSEX', 'Brent_WTI': r'Brent$-$WTI',
      'OPEC_Brent': r'OPEC$-$Brent', 'Gold': 'Gold', 'SP500': r'S\&P 500', 'arrivals_tanker': 'tanker imports',
      'arrivals_container': 'container imports'}
hyp = {'T5b': 'T5', 'S1t': 'S1', 'S1c': 'S1'}
b = lambda v: f'\\textbf{{{f3(v)}}}' if v < .05 else f3(v)
order = ['T1', 'G1', 'G2', 'G3', 'G4', 'T2', 'T5', 'T5b', 'C3', 'S1t', 'S1c']
rows = []
for link in order:
    f = gr[(gr.link == link) & (gr.direction == 'forward')]
    for _, a in f.iterrows():
        rv = gr[(gr.link == link) & (gr.direction == 'reverse') & (gr.y == a.x) & (gr.x == a.y)].iloc[0]
        rows.append(f'{hyp.get(link, link)} & {nm[a.x]} $\\rightarrow$ {nm[a.y]} & {a.lag} & {a.F:.2f} & {b(a.q_granger)} & '
                    f'{b(a.q_ty)} & {b(rv.q_granger)} & {b(rv.q_ty)} \\\\')
tex('granger', rows)

# event study
def mark(row):
    return '*' if row.significant else r'\dag' if row.q_t < .05 else ''


for win, name in [('short [0,+5]', 'car_short'), ('medium [0,+20]', 'car_medium')]:
    g = prim[prim.window == win].set_index(['series', 'short'])
    rows = []
    for s in SER:
        cells = []
        for e in EVENTS:
            row = g.loc[(s, e)]
            v = row.car if s in SPREADS else pct(row.car)
            cells.append(num(v) + (r'$^{%s}$' % mark(row) if mark(row) else ''))
        rows.append(f'{LABEL[s]} & ' + ' & '.join(cells) + r' \\')
    tex(name, rows)

# every rule, every specification: how many tests are flagged
res['q_rank'] = np.nan
res['q_sign'] = np.nan
for _, g in res.groupby(['event', 'date_type', 'primary']):
    res.loc[g.index, 'q_rank'] = S.bh(g.p_rank).values
    res.loc[g.index, 'q_sign'] = S.bh(g.p_sign).values
sets = {'Primary (market model)': res[res.primary],
        'Mean-adjusted model': res[(res.date_type == 'news') & (res.model == 'mean') & res.window.isin(['short [0,+5]', 'medium [0,+20]'])],
        'Pre-event window': res[(res.date_type == 'news') & (res.window == 'pre [-20,-1]') & ((res.model == 'market') | (res.series == 'SP500'))],
        'Traffic date': res[(res.date_type == 'traffic') & ((res.model == 'market') | (res.series == 'SP500')) & res.window.isin(['short [0,+5]', 'medium [0,+20]'])],
        'Re-closure at 8 July': res[(res.date_type == 'alternative news') & ((res.model == 'market') | (res.series == 'SP500')) & res.window.isin(['short [0,+5]', 'medium [0,+20]'])]}
rows = []
for name, g in sets.items():
    # correct within event over the tests of that set, one rule at a time
    out = []
    for p in ['p_emp', 'p_t', 'p_rank', 'p_sign']:
        q = g.groupby(['event', 'date_type'])[p].transform(lambda x: S.bh(x).values)
        out.append(int((q < .05).sum()))
    hit = g[g.groupby(['event', 'date_type'])['p_emp'].transform(lambda x: S.bh(x).values) < .05]
    where = ', '.join(sorted({CODE[s] for s in hit.short})) or 'none'
    rows.append(f'{name} & {int(g.p_emp.notna().sum())} & ' + ' & '.join(map(str, out)) + f' & {where} \\\\')
    print('rules', name, out, where)
tex('rules', rows)

# spread level shifts, news date: shift by delay, with three verdicts
sh = pd.read_csv(OUT / 'rerun_spread_shift.csv')
sh['q_size'] = sh.groupby(['event', 'alternative']).p_size.transform(lambda p: S.bh(p).values)
rows = []
for e in EVENTS:
    for s in SPREADS:
        cells = []
        for k in [0, 5, 20, 60]:
            g = sh[(sh.short == e) & (sh.series == s) & (sh.k == k) & (sh.date_type == 'news')]
            if g.empty or not np.isfinite(g['size'].iloc[0]):
                cells.append('--')
                continue
            row = g.iloc[0]
            marks = ('*' if row.q_emp < .05 else '') + (r'\ddag' if row.q_size < .05 else '') + (r'\dag' if row.q_parametric < .05 else '')
            cells.append(num(row['size'], 2) + (f'$^{{{marks}}}$' if marks else ''))
        rows.append(f'{CODE[e]} {e} & {LABEL[s]} & ' + ' & '.join(cells) + r' \\')
tex('spread_shift', rows)
sh_news = sh[sh.date_type == 'news']
print('spread shift all dates: tests', sh.p_emp.notna().sum(), 'formula', (sh.q_parametric < .05).sum(), 'both', (sh.q_emp < .05).sum(),
      'size', (sh.q_size < .05).sum())
print(sh[sh.q_size < .05].groupby(['short', 'series', 'date_type'])['size'].agg(['min', 'max', 'count']).to_string())

# variance ratios
va = pd.read_csv(OUT / 'rerun_variance.csv')
va = va[va.date_type == 'news'].set_index(['series', 'short'])
rows = []
for s in SER:
    cells = []
    for e in EVENTS:
        row = va.loc[(s, e)]
        marks = ('*' if row.q_emp < .05 else '') + (r'\dag' if row.q_parametric < .05 else '')
        cells.append(f'{row.ratio:.2f}' + (f'$^{{{marks}}}$' if marks else ''))
    rows.append(f'{LABEL[s]} & ' + ' & '.join(cells) + r' \\')
tex('variance', rows)
alt = pd.read_csv(OUT / 'rerun_variance.csv')
print('variance alternative date flags', int(((alt.date_type != 'news') & (alt.q_emp < .05)).sum()))

# correlations
Ri = pd.DataFrame({c: np.log(india[c]).diff() for c in ['INRUSD', 'NIFTY']})
for c in ['Brent', 'SP500', 'Gold']:
    Ri[c] = np.log(india[f'{c}_prev']).diff()
co = pd.read_csv(OUT / 'rerun_correlation.csv')
plain = {'Brent': 'Brent', 'NIFTY': 'NIFTY', 'INRUSD': 'INR', 'SP500': r'S\&P', 'Gold': 'gold'}
rows = []
for pair in co.series.unique():
    a, c2 = pair.split(' ~ ')
    cells = []
    for e, d in zip(EVENTS, NEWS):
        r = S.corr_change(Ri[a], Ri[c2], Ri.index.searchsorted(d), 60)
        row = co[(co.series == pair) & (co.short == e) & (co.date_type == 'news')].iloc[0]
        marks = ('*' if row.q_emp < .05 else '') + (r'\dag' if row.q_parametric < .05 else '')
        cells.append('--' if r['note'] else f"{num(r['r_pre'], 2)}/{num(r['r_post'], 2)}" + (f'$^{{{marks}}}$' if marks else ''))
    rows.append(f'{plain[a]}, {plain[c2]} & ' + ' & '.join(cells) + r' \\')
tex('correlation', rows)

# before/after Granger
sg = pd.read_csv(OUT / 'rerun_granger_subsample.csv')
lk = {'D_tanker -> Brent': r'$D_T\rightarrow$ Brent', 'D_tanker -> Brent_WTI': r'$D_T\rightarrow$ Brent$-$WTI',
      'Brent -> INRUSD': r'Brent $\rightarrow$ INR', 'Brent -> NIFTY': r'Brent $\rightarrow$ NIFTY'}
rows = []
for link, lab in lk.items():
    for side in ['before', 'after']:
        cells = []
        for e in EVENTS:
            row = sg[(sg.link == link) & (sg.side == side) & (sg.short == e)].iloc[0]
            cells.append(pq(row.p) + (r'$^{*}$' if row.q < .05 else ''))
        rows.append(f'{lab} & {side} & ' + ' & '.join(cells) + r' \\')
tex('granger_sub', rows)

# pooled
po = pd.read_csv(OUT / 'rerun_pooled.csv')
rows = []
for s in SER:
    cells = []
    for st in ['seven events', 'first event per episode']:
        for w in ['short [0,+5]', 'medium [0,+20]']:
            row = po[(po.set == st) & (po.series == s) & (po.window == w)].iloc[0]
            cells.append(num(row.stouffer_z, 2) + (r'$^{*}$' if row.q < .05 else ''))
    rows.append(f'{LABEL[s]} & ' + ' & '.join(cells) + r' \\')
tex('pooled', rows)

# monthly CPI
prep = pd.read_csv(OUT / 'extra_monthly_prep.csv')
pn = {'headline inflation': 'Headline inflation', 'fuel_light inflation': 'Fuel and light inflation',
      'transport_comm inflation': 'Transport and communication inflation', 'core inflation': 'Core inflation',
      'Brent': 'Brent (log)', 'GSCPI': 'GSCPI', 'D_tanker': '$D$, tankers', 'D_container': '$D$, containers',
      'R_tanker': 'Rerouting proxy, tankers', 'R_container': 'Rerouting proxy, containers'}
rows = []
for _, p in prep.iterrows():
    kw = f'{p.kw_H:.1f} ({f3(p.kw_p)})' if np.isfinite(p.kw_H) else '--'
    rows.append(f'{pn[p.series]} & {int(p.n)} & {kw} & {f3(p.adf_p)} & {f3(p.pp_p)} & {f3(p.kpss_p)} & I({int(p.order)}) \\\\')
tex('monthly_prep', rows)
mg = pd.read_csv(OUT / 'extra_monthly_granger.csv')
on = {'headline': 'Headline', 'fuel_light': 'Fuel and light', 'transport_comm': 'Transport', 'core': 'Core'}
dn = {'Brent': 'Brent', 'GSCPI': 'GSCPI', 'D_tanker': '$D_T$', 'D_container': '$D_C$', 'R_tanker': '$R_T$', 'R_container': '$R_C$'}
tex('monthly_granger', [f'{on[a.outcome]} & {dn[a.driver]} & {a.lag} & {"$+$" if a.coef_sum > 0 else "$-$"} & {f3(a.p_granger)} & '
                        f'{f3(a.q_granger)} & {f3(a.p_ty)} & {f3(a.q_ty)} \\\\' for _, a in mg.iterrows()])
mc = pd.read_csv(OUT / 'extra_monthly_chow.csv')
mc = mc[mc.event.isin(['ever_given_2021', 'russia_2022', 'red_sea_2023'])]
print('monthly shift tests', mc.p.notna().sum(), 'formula flags', int((mc.q < .05).sum()), 'empirical flags', int((mc.q_emp < .05).sum()))
print(mc[(mc.q < .05) | (mc.p_emp < .05)][['short', 'outcome', 'window_months', 'k', 'coef', 'q', 'p_emp', 'q_emp']].to_string(index=False))
rows = []
for e, lab in [('ever_given_2021', 'E1'), ('russia_2022', 'E2'), ('red_sea_2023', 'E3')]:
    for o in on:
        cells = []
        for w in [12, 6]:
            for k in [0, 1, 3]:
                a = mc[(mc.event == e) & (mc.outcome == o) & (mc.window_months == w) & (mc.k == k)].iloc[0]
                marks = ('*' if a.q_emp < .05 else '') + (r'\dag' if a.q < .05 else '')
                cells.append(num(a.coef, 2) + (f'$^{{{marks}}}$' if marks else ''))
        rows.append(f'{lab} & {on[o]} & ' + ' & '.join(cells) + r' \\')
tex('monthly_shift', rows)
cal = pd.read_csv(OUT / 'extra_monthly_chow_calibration.csv')
print(cal.groupby('window_months').share_p_below_05.agg(['min', 'max', 'mean']))
print('figures and tables written to', REP)
