import csv
import io
import json
import re
import urllib.request
from pathlib import Path

URL = 'https://huggingface.co/datasets/Zihan1004/FNSPID/resolve/main/Stock_news/nasdaq_exteral_data.csv?download=true'
START = re.compile(rb'(?m)^([0-9]+\.0),20[0-9]{2}-[0-9]{2}-[0-9]{2} ')
path = Path('work/fnspid_audit/news_audit.json')
items = json.loads(path.read_text(encoding='utf-8'))

def records_in_range(start, end):
    req = urllib.request.Request(URL, headers={'Range': f'bytes={start}-{end}', 'Accept-Encoding': 'identity'})
    with urllib.request.urlopen(req, timeout=45) as resp:
        raw = resp.read()
    result = []
    for m in START.finditer(raw):
        try:
            row = next(csv.reader(io.StringIO(raw[m.start():].decode('utf-8', 'replace'))))
            if len(row) >= 4:
                result.append({'index': int(float(row[0])), 'date': row[1], 'title': row[2], 'ticker': row[3]})
        except Exception:
            pass
    return result

for item in items:
    if item.get('news_rows',0) <= 0:
        continue
    start = max(0, item['news_end_byte'] - 500000)
    end = item['news_end_byte'] + 10000
    rows = [r for r in records_in_range(start, end) if r['ticker'] == item['ticker']]
    if rows:
        item['earliest_date'] = rows[-1]['date']
        item['last_title'] = rows[-1]['title'][:120]
    print(item['ticker'], item.get('news_rows'), item.get('earliest_date', 'NO LAST ROW'), item.get('latest_date'))

path.write_text(json.dumps(items, indent=2), encoding='utf-8')
