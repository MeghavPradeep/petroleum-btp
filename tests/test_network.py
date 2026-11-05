import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from backend.network_builder import build_network, method_catalog, monthly_comtrade_truth


def row(period, reporter, partner, flow, value):
    return {'period': period, 'hs_code': '2709', 'reporterISO3': reporter,
            'partnerISO3': partner, 'flow': flow, 'tradeValueUSD': value}


class MonthlyTradeTests(unittest.TestCase):
    def test_window_aggregates_observed_bilateral_values_and_mirror_max(self):
        frame = pd.DataFrame([
            row('202501', 'USA', 'CAN', 'export', 10),
            row('202501', 'CAN', 'USA', 'import', 12),
            row('202502', 'USA', 'CAN', 'export', 20),
            row('202412', 'USA', 'CAN', 'export', 100),
        ])
        countries, matrix, coverage = monthly_comtrade_truth(
            frame, lookback_months=2, latest_period='202502')
        self.assertEqual(countries, ['CAN', 'USA'])
        self.assertEqual(matrix[1, 0], 32)
        self.assertEqual(matrix[0, 1], 0)
        self.assertEqual(coverage['start_period'], '202501')
        self.assertEqual(coverage['end_period'], '202502')

    def test_single_month_lookback_includes_latest_month_only(self):
        frame = pd.DataFrame([row('202412', 'USA', 'CAN', 'export', 100),
                              row('202501', 'USA', 'CAN', 'export', 10)])
        _, matrix, coverage = monthly_comtrade_truth(frame, lookback_months=1)
        self.assertEqual(matrix.sum(), 10)
        self.assertEqual(coverage['start_period'], '202501')

    def test_country_network_returns_observed_edges_and_provenance(self):
        flows = pd.DataFrame([row('202501', 'USA', 'CAN', 'export', 11),
                              row('202501', 'CAN', 'USA', 'import', 13)])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'comtrade.csv'
            flows.to_csv(path, index=False)
            graph = build_network('comtrade_observed', product='country_hs2709',
                                  lookback_months=1, comtrade_path=path)
        self.assertEqual(graph['edges'], [{'source': 'USA', 'target': 'CAN', 'weight': 13.0}])
        self.assertEqual(graph['metadata']['period'], '202501–202501')
        self.assertEqual(graph['metadata']['weight_unit'], 'USD')
        self.assertEqual(graph['metadata']['observed_or_inferred'], 'observed')

    def test_bad_schema_and_lookback_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'lookback_months'):
            monthly_comtrade_truth(pd.DataFrame([row('202501', 'USA', 'CAN', 'export', 1)]),
                                   lookback_months=0)
        invalid = pd.DataFrame([row('202501', 'USA', 'CAN', 'export', np.nan)])
        with self.assertRaisesRegex(ValueError, 'finite and nonnegative'):
            monthly_comtrade_truth(invalid)

    def test_method_catalog_contains_only_country_observed_product(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'missing.csv'
            catalog = method_catalog('country_hs2709', comtrade_path=path)
        self.assertEqual([item['id'] for item in catalog], ['comtrade_observed'])
        self.assertFalse(catalog[0]['available'])
        self.assertIn('download_comtrade.py', catalog[0]['reason'])


if __name__ == '__main__':
    unittest.main()
