"""Daily Granger and Toda-Yamamoto tests with oil priced in US dollars.

Same method as notebooks/transmission/03_part_a_paper_battery.ipynb, on the same saved panels.
The links with a rupee-priced oil series are replaced: Brent (previous day, USD) drives the equity
indices, and the separate disruption -> rupee-priced oil link is dropped. The script first reruns the
notebook's own link list and checks that it reproduces partA_granger.csv.
Writes data/transmission/rerun_granger.csv.
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from econ import stat as S  # noqa: E402

warnings.filterwarnings('ignore')
OUT = ROOT / 'data' / 'transmission'
P = pd.read_csv(OUT / 'levels_panel.csv', index_col=0, parse_dates=True)
ST = pd.read_csv(OUT / 'stationary_panel.csv', index_col=0, parse_dates=True)
LOG = {'Brent', 'WTI', 'Gold', 'SP500', 'BrentINR', 'INRUSD', 'NIFTY', 'SENSEX', 'arrivals_tanker', 'arrivals_container'}
levels = pd.DataFrame({c: np.log(P[c]) if c in LOG else P[c] for c in P})

OIL = [('T1', 'D_tanker', 'Brent'), ('T1', 'R_tanker', 'Brent'), ('T2', 'Brent', 'INRUSD')]
OTHER = [('C3', 'D_container', 'NIFTY'), ('C3', 'R_container', 'NIFTY'), ('S1t', 'D_tanker', 'arrivals_tanker'),
         ('S1c', 'D_container', 'arrivals_container'), ('G1', 'D_tanker', 'Brent_WTI'), ('G2', 'D_tanker', 'OPEC_Brent'),
         ('G3', 'D_tanker', 'Gold'), ('G4', 'D_tanker', 'SP500')]
ORIGINAL = OIL + [('T5', 'BrentINR', 'NIFTY'), ('T5b', 'BrentINR', 'SENSEX'), ('T1b', 'D_tanker', 'BrentINR')] + OTHER
USD = OIL + [('T5', 'Brent', 'NIFTY'), ('T5b', 'Brent', 'SENSEX')] + OTHER


def fill(df):
    return df.ffill(limit=3).dropna()


def run(links):
    rows = []
    for link, x, y in links:
        for a, b, d in [(x, y, 'forward'), (y, x, 'reverse')]:
            st = fill(ST[[b, a]])
            p = max(S.lag_order(st, 10)['bic'], 1)
            g, ty = S.granger(st, b, a, p), S.toda_yamamoto(fill(levels[[b, a]]), b, a, p)
            rows.append(dict(link=link, direction=d, x=a, y=b, lag=p, F=g['F'], p_granger=g['p'], W_ty=ty['W'],
                             p_ty=ty['p'], n=len(st)))
    out = pd.DataFrame(rows)
    out['q_granger'], out['q_ty'] = S.bh(out.p_granger).values, S.bh(out.p_ty).values
    return out


key = ['link', 'direction', 'x', 'y']
saved = pd.read_csv(OUT / 'partA_granger.csv').set_index(key)
again = run(ORIGINAL).set_index(key).loc[saved.index]
cols = ['lag', 'F', 'p_granger', 'p_ty', 'q_granger', 'q_ty']
print(f'replication of partA_granger.csv: largest difference = {(again[cols] - saved[cols]).abs().max().max():.2e}')
new = run(USD)
new.to_csv(OUT / 'rerun_granger.csv', index=False)
pd.set_option('display.width', 200)
print(new[['link', 'direction', 'x', 'y', 'lag', 'F', 'p_granger', 'q_granger', 'p_ty', 'q_ty']].round(4).to_string(index=False))
