"""Download five years of monthly bilateral HS 2709 trade from UN Comtrade.

Set COMTRADE_API_KEY to a free UN Comtrade API key before running this script.
"""

import csv
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path


OUTPUT = Path('data/raw/comtrade_hs2709_monthly.csv')
FIELDS = ('period', 'hs_code', 'reporterISO3', 'partnerISO3', 'flow', 'tradeValueUSD')
REFERENCE = 'https://comtradeapi.un.org/files/v1/app/reference'


def month_range(end_period, months=60):
    year, month = int(end_period[:4]), int(end_period[4:])
    value = year * 12 + month - 1
    for offset in range(months - 1, -1, -1):
        current = value - offset
        y, m0 = divmod(current, 12)
        yield f'{y:04d}{m0 + 1:02d}'


def reference_codes(filename, code_field, iso_field):
    url = f'{REFERENCE}/{filename}'
    request = urllib.request.Request(url, headers={'User-Agent': 'petroleum-trade-network/1.0'})
    with urllib.request.urlopen(request, timeout=60) as response:
        results = json.load(response)['results']
    return sorted({str(row[code_field]) for row in results
                   if row.get(code_field) is not None
                   and row.get('isGroup') is not True
                   and len(str(row.get(iso_field, '')).strip()) == 3
                   and str(row.get(iso_field, '')).strip().isalpha()})


def chunks(values, size):
    for offset in range(0, len(values), size):
        yield values[offset:offset + size]


def fetch_month(period, api_key, reporter_codes, partner_codes):
    output = []
    # Use numeric code groups rather than unsupported "all" selectors. Keeping
    # each side bounded avoids URL-length errors and response row caps.
    for reporters in chunks(reporter_codes, 100):
        for partners in chunks(partner_codes, 100):
            query = urllib.parse.urlencode({
                'cmdCode': '2709', 'period': period,
                'reporterCode': ','.join(reporters),
                'partnerCode': ','.join(partners),
                'flowCode': 'X,M', 'maxRecords': '100000',
                'subscription-key': api_key,
            })
            url = f'https://comtradeapi.un.org/data/v1/get/C/M/HS?{query}'
            request = urllib.request.Request(url, headers={'User-Agent': 'petroleum-trade-network/1.0'})
            with urllib.request.urlopen(request, timeout=90) as response:
                payload = json.load(response)
            rows = payload.get('data', [])
            count = int(payload.get('count', len(rows)))
            if payload.get('error') or count > len(rows):
                raise RuntimeError(f'{period}: Comtrade returned {len(rows)} of {count} rows; reduce code group size')
            for item in rows:
                reporter, partner = item.get('reporterISO'), item.get('partnerISO')
                if not reporter or not partner or len(reporter) != 3 or len(partner) != 3:
                    continue
                if reporter == partner:
                    continue
                flow = {'X': 'export', 'M': 'import'}.get(item.get('flowCode'))
                value = item.get('primaryValue')
                if flow and value is not None:
                    output.append({'period': period, 'hs_code': '2709',
                                   'reporterISO3': reporter, 'partnerISO3': partner,
                                   'flow': flow, 'tradeValueUSD': value})
    return output


def main():
    api_key = os.environ.get('COMTRADE_API_KEY')
    if not api_key and Path('.env').is_file():
        for line in Path('.env').read_text(encoding='utf-8').splitlines():
            name, separator, value = line.partition('=')
            if separator and name.strip() == 'COMTRADE_API_KEY':
                api_key = value.strip().strip('"\'')
                break
    if not api_key:
        raise SystemExit('Set COMTRADE_API_KEY in .env or the process environment.')
    # Include the current month in the request range; months not published yet
    # return no rows, and the network uses the latest month actually present.
    periods = list(month_range(date.today().strftime('%Y%m'), 60))
    reporter_codes = reference_codes('Reporters.json', 'reporterCode', 'reporterCodeIsoAlpha3')
    partner_codes = reference_codes('partnerAreas.json', 'PartnerCode', 'PartnerCodeIsoAlpha3')
    records = []
    for period in periods:
        print(f'Downloading HS 2709 {period}...', file=sys.stderr)
        try:
            records.extend(fetch_month(period, api_key, reporter_codes, partner_codes))
        except urllib.error.HTTPError as error:
            raise SystemExit(f'Comtrade request failed for {period}: HTTP {error.code}') from error
        except (TimeoutError, urllib.error.URLError) as error:
            raise SystemExit(
                f'Comtrade timed out while retrieving {period}; no complete dataset was written. '
                'Retry later or use a Comtrade bulk/large-data export.'
            ) from error
    if not records:
        raise SystemExit('UN Comtrade returned no bilateral HS 2709 rows for the requested period.')
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temporary = OUTPUT.with_suffix('.csv.tmp')
    with temporary.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)
    temporary.replace(OUTPUT)
    print(f'Wrote {len(records)} rows for {len({row["period"] for row in records})} months to {OUTPUT}')


if __name__ == '__main__':
    main()
