"""Observed monthly country-to-country crude petroleum trade networks."""

from pathlib import Path

import numpy as np
import pandas as pd


COMTRADE = Path('data/raw/comtrade_hs2709_monthly.csv')
COMTRADE_COLUMNS = {'period', 'hs_code', 'reporterISO3', 'partnerISO3', 'flow', 'tradeValueUSD'}
_VALIDATION_CACHE = {}


def source_snapshot(path):
    path = Path(path)
    if not path.is_file():
        return None
    stat = path.stat()
    return f'{path.resolve()}:{stat.st_size}:{stat.st_mtime_ns}'


def _validate_frame(frame):
    missing = COMTRADE_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError(f'Comtrade columns missing: {sorted(missing)}')
    if frame.empty:
        raise ValueError('Comtrade extract contains no rows')
    periods = frame['period'].astype(str).str.strip()
    if not periods.str.fullmatch(r'\d{6}').all():
        raise ValueError('Comtrade period must use YYYYMM')
    parsed = pd.to_datetime(periods + '01', format='%Y%m%d', errors='coerce')
    if parsed.isna().any():
        raise ValueError('Comtrade period contains an invalid month')
    codes = frame['hs_code'].astype(str).str.upper().str.removeprefix('HS')
    if not codes.eq('2709').all():
        raise ValueError('Comtrade extract must contain only HS 2709')
    for column in ('reporterISO3', 'partnerISO3'):
        values = frame[column].astype(str).str.strip().str.upper()
        if not values.str.fullmatch(r'[A-Z]{3}').all():
            raise ValueError('Comtrade partners must use three-letter ISO3 codes')
        frame[column] = values
    if (frame['reporterISO3'] == frame['partnerISO3']).any():
        raise ValueError('Comtrade self trade is not a bilateral country link')
    frame['flow'] = frame['flow'].astype(str).str.strip().str.lower()
    if not frame['flow'].isin(('export', 'import')).all():
        raise ValueError('Comtrade flow must be export or import')
    values = pd.to_numeric(frame['tradeValueUSD'], errors='coerce')
    if values.isna().any() or not np.isfinite(values.to_numpy(float)).all() or (values < 0).any():
        raise ValueError('Comtrade USD values must be finite and nonnegative')
    frame['tradeValueUSD'] = values
    frame['period'] = periods
    return frame


def _source_reason(path):
    snapshot = source_snapshot(path)
    if snapshot is None:
        return f'{path} is required; run scripts/download_comtrade.py'
    if snapshot in _VALIDATION_CACHE:
        return _VALIDATION_CACHE[snapshot]
    try:
        _validate_frame(pd.read_csv(path, dtype=str))
        reason = None
    except (ValueError, OSError, pd.errors.ParserError) as error:
        reason = f'Comtrade validation failed: {error}'
    _VALIDATION_CACHE[snapshot] = reason
    return reason


def method_catalog(product='country_hs2709', *, comtrade_path=COMTRADE):
    if product != 'country_hs2709':
        raise KeyError(product)
    reason = _source_reason(comtrade_path)
    return [{'id': 'comtrade_observed', 'label': 'Observed UN Comtrade flows',
             'kind': 'observed', 'source': 'UN Comtrade monthly HS 2709 bilateral reports',
             'available': reason is None, 'reason': reason}]


def _month_number(period):
    period = int(period)
    return period // 100 * 12 + period % 100 - 1


def _period_from_number(number):
    year, month0 = divmod(number, 12)
    return f'{year:04d}{month0 + 1:02d}'


def monthly_comtrade_truth(frame, *, lookback_months=12, latest_period=None):
    """Aggregate observed bilateral HS 2709 value over a trailing month window.

    For each month and country pair, reconcile exporter exports with importer
    mirror imports using the larger report, then sum the reconciled months.
    """
    if not isinstance(lookback_months, int) or not 1 <= lookback_months <= 60:
        raise ValueError('lookback_months must be an integer from 1 to 60')
    chosen = _validate_frame(frame.copy())
    end = str(latest_period or chosen['period'].max())
    if not pd.Series([end]).str.fullmatch(r'\d{6}').all():
        raise ValueError('latest_period must use YYYYMM')
    try:
        pd.to_datetime(end + '01', format='%Y%m%d')
    except ValueError as error:
        raise ValueError('latest_period contains an invalid month') from error
    start = _period_from_number(_month_number(end) - lookback_months + 1)
    chosen = chosen.loc[chosen['period'].between(start, end)].copy()
    if chosen.empty:
        raise ValueError(f'No Comtrade rows between {start} and {end}')

    chosen['exporter'] = np.where(chosen['flow'].eq('export'),
                                  chosen['reporterISO3'], chosen['partnerISO3'])
    chosen['importer'] = np.where(chosen['flow'].eq('export'),
                                  chosen['partnerISO3'], chosen['reporterISO3'])
    monthly = chosen.groupby(['period', 'exporter', 'importer', 'flow'])['tradeValueUSD'].sum().unstack('flow', fill_value=0)
    exports = monthly['export'] if 'export' in monthly else pd.Series(0.0, index=monthly.index)
    imports = monthly['import'] if 'import' in monthly else pd.Series(0.0, index=monthly.index)
    monthly_values = pd.concat([exports.rename('export'), imports.rename('import')], axis=1)
    monthly_values['value'] = monthly_values.max(axis=1)
    reconciled = monthly_values['value'].groupby(level=['exporter', 'importer']).sum()
    countries = sorted(set(reconciled.index.get_level_values('exporter')) |
                       set(reconciled.index.get_level_values('importer')))
    indices = {country: i for i, country in enumerate(countries)}
    matrix = np.zeros((len(countries), len(countries)), dtype=float)
    for (exporter, importer), value in reconciled.items():
        matrix[indices[exporter], indices[importer]] = float(value)
    coverage = {'start_period': start, 'end_period': end,
                'months_with_data': sorted(chosen['period'].unique().tolist()),
                'reporter_count': int(chosen['reporterISO3'].nunique()),
                'country_count': len(countries)}
    return countries, matrix, coverage


def build_network(method='comtrade_observed', *,
                  product='country_hs2709', lookback_months=12,
                  comtrade_path=COMTRADE):
    if product != 'country_hs2709' or method != 'comtrade_observed':
        raise KeyError('Only the observed country_hs2709 product is available')
    reason = _source_reason(comtrade_path)
    if reason:
        raise FileNotFoundError(reason)
    frame = pd.read_csv(comtrade_path, dtype=str)
    countries, matrix, coverage = monthly_comtrade_truth(
        frame, lookback_months=lookback_months)
    edges = [{'source': countries[i], 'target': countries[j], 'weight': float(matrix[i, j])}
             for i, j in np.argwhere(matrix > 0) if i != j]
    nodes = [{'id': country, 'export_total': float(matrix[i].sum()),
              'import_total': float(matrix[:, i].sum())}
             for i, country in enumerate(countries)]
    snapshot = source_snapshot(comtrade_path)
    return {'method': method, 'nodes': nodes, 'edges': edges, 'metadata': {
        'available': True, 'method_label': 'Observed UN Comtrade flows',
        'kind': 'observed', 'observed_or_inferred': 'observed',
        'product': product, 'node_type': 'country', 'commodity': 'crude petroleum (HS 2709)',
        'hs_code': 'HS2709', 'weight_unit': 'USD', 'unit': 'USD',
        'period': f"{coverage['start_period']}–{coverage['end_period']}",
        'coverage': coverage, 'lookback_months': lookback_months,
        'latest_available_period': coverage['end_period'],
        'source': str(comtrade_path), 'source_snapshot': snapshot,
        'reconciliation_policy': 'per month and directed country pair: max(export report, mirror import report), then sum months',
        'edge_count': len(edges), 'node_count': len(nodes),
        'reported_value_usd': float(matrix.sum())}} 
