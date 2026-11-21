import unittest

import numpy as np
import pandas as pd

from econ import detect as D, stat as S

rng = np.random.default_rng(0)
idx = pd.date_range('2019-01-01', periods=1500, freq='B')


class DetectTests(unittest.TestCase):
    def test_mean_break_found_and_none_in_noise(self):
        x = np.r_[rng.normal(10, 1, 100), rng.normal(14, 1, 100)]
        ks, _, pv = D.mean_breaks(x)
        self.assertEqual(len(ks), 1); self.assertLessEqual(abs(ks[0] - 100), 2)
        self.assertEqual(D.mean_breaks(np.random.default_rng(1).normal(10, 1, 300))[0], [])

    def test_variance_break_found(self):
        r = np.r_[rng.normal(0, 1, 400), rng.normal(0, 3, 400)]
        self.assertTrue(any(abs(k - 400) <= 20 for k in D.variance_breaks(r)[0]))

    def test_seasonal_factor_recovers_month_effect(self):
        d = pd.date_range('2019-01-01', '2025-12-31', freq='D')
        p = pd.DataFrame({'A': 100 * np.where(d.month == 7, 1.5, 1.0) * rng.lognormal(0, .05, len(d))}, index=d)
        mf, wf, t = D.seasonal_factors(p)
        self.assertTrue(t.loc['A', 'adjust_month']); self.assertAlmostEqual(mf['A'][7] / mf['A'][1], 1.5, delta=.05)


class StatTests(unittest.TestCase):
    def test_orders_and_granger_direction(self):
        rw = pd.Series(np.cumsum(rng.normal(size=1500)) + 100, idx)
        self.assertEqual(S.integration_order(rw), 1)
        x = rng.normal(size=1500); y = np.r_[0, .8 * x[:-1]] + rng.normal(0, .5, 1500)
        df = pd.DataFrame({'x': x, 'y': y}, idx)
        self.assertLess(S.granger(df, 'y', 'x', 2)['p'], 1e-6)
        self.assertGreater(S.granger(df, 'x', 'y', 2)['p'], .01)
        self.assertLess(S.toda_yamamoto(df.cumsum(), 'y', 'x', 2)['p'], 1e-6)
        self.assertEqual(set(S.lag_order(df, 5)), {'aic', 'bic', 'hqic', 'fpe', 'lr'})

    def test_chow_and_edges(self):
        y = pd.Series(np.r_[rng.normal(0, 1, 300), rng.normal(1, 1, 300)], idx[:600])
        r = S.chow(y, 300); self.assertLess(r['p'], .01); self.assertEqual(r['sign'], 1)
        self.assertEqual(S.chow(y, 560, k=20)['note'], 'window beyond data')
        self.assertEqual(S.chow(pd.Series(5.0, idx[:600]), 300)['note'], 'zero variance')

    def test_event_window_jump(self):
        r = pd.Series(rng.normal(0, .01, 600), idx[:600]); r.iloc[300:306] += .03
        e = S.event_window(r, 300)
        self.assertLess(e['p_t'], .01); self.assertLess(e['p_rank'], .05); self.assertEqual(e['sign'], 1)

    def test_permutation(self):
        self.assertLess(S.permutation_alignment([110, 420, 730], [100, 400, 700], 3000)['p'], .05)
        self.assertGreater(S.permutation_alignment([300, 600, 900], [100, 400, 700], 3000)['p'], .5)


if __name__ == '__main__':
    unittest.main()
