import csv
import io
import unittest
from unittest.mock import patch

from backend import app as service


class ApiTests(unittest.TestCase):
    def setUp(self):
        service.cache.clear()

    def test_cache_key_includes_month_lookback(self):
        def fake_builder(method, **kwargs):
            return {'method': method, 'nodes': [], 'edges': [],
                    'metadata': {'available': True, 'lookback_months': kwargs['lookback_months']}}

        with patch.object(service, 'build_network', side_effect=fake_builder) as builder:
            first = service._network_cached('comtrade_observed',
                                            product='country_hs2709', lookback_months=1)
            second = service._network_cached('comtrade_observed',
                                             product='country_hs2709', lookback_months=12)
            again = service._network_cached('comtrade_observed',
                                            product='country_hs2709', lookback_months=1)
        self.assertEqual(builder.call_count, 2)
        self.assertIs(first, again)
        self.assertNotEqual(first['metadata']['lookback_months'], second['metadata']['lookback_months'])

    def test_csv_has_observed_edge_and_window_provenance(self):
        graph = {'method': 'comtrade_observed', 'nodes': [],
                 'edges': [{'source': 'USA', 'target': 'CAN', 'weight': 2.5}],
                 'metadata': {'available': True, 'product': 'country_hs2709',
                              'weight_unit': 'USD', 'period': '202501–202502',
                              'hs_code': 'HS2709', 'lookback_months': 2,
                              'source_snapshot': 'fixture',
                              'reconciliation_policy': 'monthly mirror max'}}
        with patch.object(service, '_network_cached', return_value=graph):
            response = service.edges_csv('comtrade_observed', product='country_hs2709',
                                          lookback_months=2)
        rows = list(csv.DictReader(io.StringIO(response.body.decode())))
        self.assertEqual(len(rows), len(graph['edges']))
        self.assertEqual(rows[0]['weight_unit'], 'USD')
        self.assertEqual(rows[0]['lookback_months'], '2')
        self.assertEqual(rows[0]['weight'], '2.5')


if __name__ == '__main__':
    unittest.main()
