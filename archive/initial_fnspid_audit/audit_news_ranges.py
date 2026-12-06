"""Audit symbol coverage in FNSPID's large, symbol-sorted Nasdaq CSV via HTTP byte ranges.

Only small range requests are made. No article text is saved or published.
"""

import csv
import io
import json
import re
import threading
import urllib.request
from bisect import bisect_left, bisect_right
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

URL = 'https://huggingface.co/datasets/Zihan1004/FNSPID/resolve/main/Stock_news/nasdaq_exteral_data.csv?download=true'
SIZE = 23232979597
SORTED_END = int(SIZE * .75)
ROW_START = re.compile(rb'(?m)^([0-9]+\.0),20[0-9]{2}-[0-9]{2}-[0-9]{2} ')
CHUNK = 196608
lock = threading.Lock()
cache = {}


def record_after(offset):
    offset = max(0, min(offset, SORTED_END))
    with lock:
        if offset in cache:
            return cache[offset]
    req = urllib.request.Request(URL, headers={'Range': f'bytes={offset}-{offset + CHUNK - 1}', 'Accept-Encoding': 'identity'})
    with urllib.request.urlopen(req, timeout=45) as resp:
        raw = resp.read()
    matches = list(ROW_START.finditer(raw))
    if offset > 0:
        matches = [m for m in matches if m.start() > 0]
    for match in matches:
        try:
            text = raw[match.start():].decode('utf-8', 'replace')
            row = next(csv.reader(io.StringIO(text)))
            if len(row) >= 4 and row[3]:
                out = {'offset': offset + match.start(), 'row_index': int(float(row[0])), 'date': row[1], 'symbol': row[3]}
                with lock:
                    cache[offset] = out
                return out
        except Exception:
            continue
    raise RuntimeError(f'No complete indexed news record near byte {offset}')


def lower_bound(symbol, inclusive=True, left=0, right=SORTED_END):
    # Find the first row where the symbol is >= target (or > target).
    while right - left > 32768:
        mid = (left + right) // 2
        rec = record_after(mid)
        is_left = rec['symbol'] < symbol if inclusive else rec['symbol'] <= symbol
        if is_left:
            left = rec['offset'] + 1
        else:
            right = mid
    # Move to the first complete row after the last known smaller symbol.
    pos = left
    for _ in range(1000):
        rec = record_after(pos)
        match = rec['symbol'] >= symbol if inclusive else rec['symbol'] > symbol
        if match:
            return rec
        pos = rec['offset'] + 1
    raise RuntimeError(f'Could not find boundary for {symbol}')


def audit_one(symbol, coarse):
    # Coarse symbol index sharply reduces searches across the huge file.
    symbols = [x['symbol'] for x in coarse]
    k = bisect_left(symbols, symbol)
    left = coarse[max(0, k - 1)]['offset']
    right = coarse[min(len(coarse) - 1, k)]['offset']
    if left == right:
        right = SORTED_END
    first = lower_bound(symbol, True, left, right)
    if first['symbol'] != symbol:
        return {'ticker': symbol, 'news_rows': 0, 'first_row': first}
    j = bisect_right(symbols, symbol)
    upper = coarse[min(j, len(coarse) - 1)]['offset']
    if upper <= first['offset']:
        upper = SORTED_END
    last_next = lower_bound(symbol, False, first['offset'], upper)
    # The first record after a ticker gives the count and the end byte offset.
    return {
        'ticker': symbol,
        'news_rows': last_next['row_index'] - first['row_index'],
        'news_first_index': first['row_index'],
        'latest_date': first['date'],
        'news_start_byte': first['offset'],
        'news_end_byte': last_next['offset'],
        'approx_bytes': last_next['offset'] - first['offset'],
        'next_symbol': last_next['symbol'],
    }


if __name__ == '__main__':
    prices = json.loads(Path('work/fnspid_audit/price_audit.json').read_text(encoding='utf-8'))
    output = Path('work/fnspid_audit/news_audit.json')
    existing = {r['ticker']: r for r in json.loads(output.read_text(encoding='utf-8'))} if output.exists() else {}
    tickers = [r['ticker'] for r in prices if r.get('last_date', '') >= '2023-12-01' and r.get('first_date', '') <= '2017-01-03' and r['ticker'] not in existing]
    coarse = [record_after(int(SORTED_END * i / 75)) for i in range(76)]
    print('COARSE INDEX', len(coarse), coarse[0]['symbol'], coarse[-1]['symbol'], flush=True)
    results = list(existing.values())
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(audit_one, symbol, coarse): symbol for symbol in tickers}
        for future in as_completed(futures):
            symbol = futures[future]
            try:
                result = future.result()
            except Exception as e:
                result = {'ticker': symbol, 'error': str(e)}
            results.append(result)
            print(symbol, result.get('news_rows', 'ERROR'), result.get('latest_date', result.get('error','')), flush=True)
    results.sort(key=lambda r: r['ticker'])
    output.write_text(json.dumps(results, indent=2), encoding='utf-8')
