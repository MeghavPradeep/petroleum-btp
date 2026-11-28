"""Screen India-relevant chokepoints for unusual changes, and test news-first candidate dates."""
import numpy as np
import pandas as pd

R = r'C:\MAIN\btp\petroleum-btp\data'
d = pd.read_csv(R + r'\portwatch_chokepoints_global (1).csv', usecols=['date', 'portname', 'n_tanker'], parse_dates=['date'])
p = d.pivot_table(index='date', columns='portname', values='n_tanker').asfreq('D')
r7 = p.rolling(7, min_periods=7).mean()
base = p.shift(7).rolling(90, min_periods=60).median()
dev = r7 / base - 1
ROUTES = ['Strait of Hormuz', 'Bab el-Mandeb Strait', 'Suez Canal', 'Cape of Good Hope', 'Malacca Strait',
          'Bosporus Strait', 'Gibraltar Strait']

print('=== DATA FIRST: episodes where the 7-day average is in the most extreme 2.5% for that strait ===')
for c in ROUTES:
    x = dev[c]
    if c == 'Strait of Hormuz':
        x = x[:'2026-02-27']
    lo, hi = x.quantile(.025), x.quantile(.975)
    for label, hit in [('fall', x <= lo), ('rise', x >= hi)]:
        grp = (hit != hit.shift()).cumsum()
        runs = [g for _, g in x[hit].groupby(grp[hit])]
        merged = []
        for g in runs:  # join runs less than 14 days apart
            if merged and (g.index[0] - merged[-1].index[-1]).days <= 14:
                merged[-1] = pd.concat([merged[-1], g])
            else:
                merged.append(g)
        for g in merged:
            if len(g) < 4:
                continue
            ext = g.min() if label == 'fall' else g.max()
            print(f'{c:21s} {label} {g.index[0].date()} -> {g.index[-1].date()} days={len(g):3d} extreme={100*ext:+5.0f}% (cut {100*(lo if label=="fall" else hi):+.0f}%)')

CANDIDATES = [  # (news-first candidate, date, chokepoint)
    ('Fujairah tanker attacks', '2019-05-12', 'Strait of Hormuz'),
    ('Gulf of Oman tanker attacks', '2019-06-13', 'Strait of Hormuz'),
    ('Stena Impero seizure', '2019-07-19', 'Strait of Hormuz'),
    ('Abqaiq attack', '2019-09-14', 'Strait of Hormuz'),
    ('Soleimani killing', '2020-01-03', 'Strait of Hormuz'),
    ('Turkish Straits insurance queue', '2022-12-01', 'Bosporus Strait'),
    ('Galaxy Leader seizure', '2023-11-19', 'Bab el-Mandeb Strait'),
    ('MSC Aries seizure', '2024-04-13', 'Strait of Hormuz'),
    ('Iran missile strike on Israel', '2024-10-01', 'Strait of Hormuz'),
    ('Black Sea tanker drone strikes', '2025-11-28', 'Bosporus Strait'),
    ('Saudi blockade (corrected date)', '2026-07-20', 'Bab el-Mandeb Strait'),
]


def changes(c, t, w):
    b = p[c].loc[t - pd.Timedelta(days=60): t - pd.Timedelta(days=8)].mean()
    post = p[c].loc[t: t + pd.Timedelta(days=w - 1)]
    r = r7[c].loc[t + pd.Timedelta(days=6): t + pd.Timedelta(days=w - 1)]
    return r.min() / b - 1, post.mean() / b - 1


print('\n=== NEWS FIRST: fall after the date, against all ordinary start dates ===')
cache = {}
for name, date, c in CANDIDATES:
    t = pd.Timestamp(date)
    for w in (14, 30):
        if (c, w) not in cache:
            starts = pd.date_range(p.index[0] + pd.Timedelta(days=60), p.index[-1] - pd.Timedelta(days=w - 1))
            if c == 'Strait of Hormuz':
                starts = starts[starts < '2026-02-01']
            cache[c, w] = (starts, np.array([changes(c, s, w) for s in starts]))
        starts, x = cache[c, w]
        keep = np.abs((starts - t).days) > w
        worst, avg = changes(c, t, w)
        print(f'{name:32s} {c:21s} w={w:2d} worst7={100*worst:+5.0f}% (p={np.mean(x[keep,0] <= worst):.3f}) avg={100*avg:+5.0f}% (p={np.mean(x[keep,1] <= avg):.3f})')
