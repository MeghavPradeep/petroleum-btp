"""For each candidate event: how unusual is the tanker fall, compared with all ordinary start dates?"""
import numpy as np
import pandas as pd

R = r'C:\MAIN\btp\petroleum-btp\data'
d = pd.read_csv(R + r'\portwatch_chokepoints_global (1).csv', usecols=['date', 'portname', 'n_tanker'], parse_dates=['date'])
p = d.pivot_table(index='date', columns='portname', values='n_tanker').asfreq('D')
r7 = p.rolling(7).mean()

# (event, date, window days, chokepoint)
EVENTS = [
    ('Winter Storm Uri', '2021-02-14', 14, 'Yucatan Channel'),
    ('Ever Given', '2021-03-23', 14, 'Suez Canal'),
    ('Russia invasion', '2022-02-24', 60, 'Bosporus Strait'),
    ('Russia invasion', '2022-02-24', 60, 'Kerch Strait'),
    ('Typhoon Mawar', '2023-05-27', 14, 'Luzon Strait'),
    ('Panama drought', '2023-08-01', 180, 'Panama Canal'),
    ('Red Sea', '2023-12-15', 120, 'Bab el-Mandeb Strait'),
    ('Red Sea', '2023-12-15', 120, 'Suez Canal'),
    ('12-day war', '2025-06-13', 14, 'Strait of Hormuz'),
    ('Hormuz closure', '2026-02-28', 120, 'Strait of Hormuz'),
    ('Kerch suspension', '2026-07-10', 30, 'Kerch Strait'),
    ('Saudi blockade', '2026-07-22', 30, 'Bab el-Mandeb Strait'),
]


def changes(c, t, w):
    """(worst 7-day average, whole-window average) relative to the mean of days -60..-8."""
    base = p[c].loc[t - pd.Timedelta(days=60): t - pd.Timedelta(days=8)].mean()
    post = p[c].loc[t: t + pd.Timedelta(days=w - 1)]
    r = r7[c].loc[t + pd.Timedelta(days=6): t + pd.Timedelta(days=w - 1)]
    if not base > 0:
        return np.nan, np.nan
    return r.min() / base - 1, post.mean() / base - 1


for name, date, w, c in EVENTS:
    t = pd.Timestamp(date)
    worst, avg = changes(c, t, w)
    starts = pd.date_range(p.index[0] + pd.Timedelta(days=60), p.index[-1] - pd.Timedelta(days=w - 1))
    other = [s for s in starts if abs((s - t).days) > w]
    x = np.array([changes(c, s, w) for s in other])
    x = x[np.isfinite(x).all(1)]
    base = p[c].loc[t - pd.Timedelta(days=60): t - pd.Timedelta(days=8)].mean()
    print(f'{name:17s} {c:21s} w={w:3d} base={base:5.1f}/day worst7={100*worst:+6.1f}% (p={np.mean(x[:,0] <= worst):.3f}) '
          f'avg={100*avg:+6.1f}% (p={np.mean(x[:,1] <= avg):.3f})')
