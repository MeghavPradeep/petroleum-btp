"""API for the monthly country-to-country crude petroleum network."""

import csv
import io

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import PlainTextResponse
from fastapi.staticfiles import StaticFiles

from .network_builder import COMTRADE, build_network, method_catalog, source_snapshot


app = FastAPI(title='Country petroleum trade network', version='3.0.0')
cache = {}


def _network_cached(method, *, product, lookback_months):
    key = (product, method, source_snapshot(COMTRADE), lookback_months)
    if key not in cache:
        cache[key] = build_network(method, product=product,
                                   lookback_months=lookback_months)
    return cache[key]


def _get_graph(method, *, product, lookback_months):
    catalog = {item['id']: item for item in method_catalog(product)}
    if method not in catalog:
        raise HTTPException(404, 'Unknown method for this product')
    try:
        return _network_cached(method, product=product,
                               lookback_months=lookback_months)
    except FileNotFoundError as error:
        raise HTTPException(409, str(error)) from error
    except ValueError as error:
        raise HTTPException(422, str(error)) from error


@app.get('/api/methods')
def methods(product: str = 'country_hs2709'):
    try:
        return method_catalog(product)
    except KeyError as error:
        raise HTTPException(404, 'Unknown data product') from error


@app.get('/api/network/{method}')
def network(method: str, product: str = 'country_hs2709',
            lookback_months: int = Query(12, ge=1, le=60)):
    return _get_graph(method, product=product, lookback_months=lookback_months)


@app.get('/api/network/{method}/edges.csv')
def edges_csv(method: str, product: str = 'country_hs2709',
              lookback_months: int = Query(12, ge=1, le=60)):
    graph = _get_graph(method, product=product, lookback_months=lookback_months)
    meta = graph['metadata']
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(('source', 'target', 'weight', 'weight_unit', 'product',
                     'method', 'period', 'hs_code', 'lookback_months',
                     'source_snapshot', 'reconciliation_policy'))
    for edge in graph['edges']:
        writer.writerow((edge['source'], edge['target'], edge['weight'],
                         meta['weight_unit'], meta['product'], method,
                         meta['period'], meta['hs_code'], meta['lookback_months'],
                         meta['source_snapshot'], meta['reconciliation_policy']))
    return PlainTextResponse(output.getvalue(), media_type='text/csv')


app.mount('/', StaticFiles(directory='frontend', html=True), name='frontend')
